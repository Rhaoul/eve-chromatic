#include "eve.h"
#include <errno.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif

#define P08_POOL_MAX 64u
#define P08_UPTAKE_CAP 12u
#define P08_BASAL_COST 2u
#define P08_W_MIN 8u
#define P08_W_MAX 56u
#define P08_W_INIT 32u
#define P08_LAGS 8u
#define P08_PREFILL 7u
#define P08_TOTAL 512u
#define P08_PROBE_SILENT 64u
#define P08_PROBE_POST 64u
#define P08_EM_THRESH 84u
#define P08_M_ON 1536u
#define P08_M_OFF 768u
#define P08_K 16u
#define P08_LAG_NONE 0xFFu
#define P08_ERR_INIT 16384u

typedef struct {
    uint8_t signal;
    uint8_t charge;
    uint8_t energy;
    uint8_t w_left;
} EveCellE2;

typedef struct {
    EveCellE2 cells[EVE_CELLS];
    uint32_t tick;
} EveStateE2;

typedef struct {
    uint8_t base[2];
    uint8_t tables[P08_LAGS][4];
    uint16_t err_ewma[1u + P08_LAGS];
    uint8_t em_hist;
    uint8_t prev_y;
    uint8_t best_lag;
    uint8_t cand_lag;
    uint8_t active_lag;
    uint8_t lock_streak;
    uint8_t omega;
} E5ClosedLoop;

enum Source {
    SRC_REACTIVE_D3,
    SRC_REPLAY_EXACT,
    SRC_SHIFTED,
    SRC_PERIODIC,
    SRC_NOISE,
    SRC_COUNT
};

static uint8_t clip_u8(int16_t v) {
    if (v < 0) return 0u;
    if (v > 255) return 255u;
    return (uint8_t)v;
}

static uint8_t min_u8(uint8_t a, uint8_t b) {
    return a < b ? a : b;
}

static uint32_t xorshift32(uint32_t *rng) {
    *rng ^= *rng << 13;
    *rng ^= *rng >> 17;
    *rng ^= *rng << 5;
    return *rng;
}

static uint16_t brier_err(uint8_t p, uint8_t y255) {
    uint16_t d = p > y255 ? (uint16_t)(p - y255) : (uint16_t)(y255 - p);
    return (uint16_t)(d * d);
}

static uint8_t ewma_upd(uint8_t p, uint8_t y255) {
    return (uint8_t)((7u * (uint16_t)p + (uint16_t)y255 + 4u) >> 3);
}

static uint16_t ewma128_u16(uint16_t acc, uint16_t val) {
    uint32_t tmp = ((uint32_t)acc << 7) - (uint32_t)acc + (uint32_t)val + 64u;
    return (uint16_t)(tmp >> 7);
}

static void e2_init(EveStateE2 *st, uint8_t pool[EVE_CELLS]) {
    uint8_t i;
    st->tick = 0u;
    for (i = 0u; i < EVE_CELLS; ++i) {
        st->cells[i].signal = 64u;
        st->cells[i].charge = 0u;
        st->cells[i].energy = 128u;
        st->cells[i].w_left = P08_W_INIT;
        pool[i] = 32u;
    }
}

static void e5_init(E5ClosedLoop *pred) {
    uint8_t i, k;
    pred->base[0] = pred->base[1] = 128u;
    pred->err_ewma[0] = P08_ERR_INIT;
    for (i = 0u; i < P08_LAGS; ++i) {
        pred->err_ewma[i + 1u] = P08_ERR_INIT;
        for (k = 0u; k < 4u; ++k) pred->tables[i][k] = 128u;
    }
    pred->em_hist = 0u;
    pred->prev_y = 0u;
    pred->best_lag = 0u;
    pred->cand_lag = 0u;
    pred->active_lag = P08_LAG_NONE;
    pred->lock_streak = 0u;
    pred->omega = 0u;
}

static void e5_closed_loop_step(E5ClosedLoop *pred, uint8_t em_bit, uint8_t y_bit) {
    uint8_t i, y255 = y_bit ? 255u : 0u;
    uint8_t py = pred->prev_y;
    uint8_t hist = (uint8_t)((pred->em_hist << 1) | (em_bit & 1u));
    uint16_t best_err = UINT16_MAX;
    uint8_t best_i = 0u;
    uint16_t gap;

    pred->em_hist = hist;
    pred->err_ewma[0] = ewma128_u16(pred->err_ewma[0], brier_err(pred->base[py], y255));
    pred->base[py] = ewma_upd(pred->base[py], y255);

    for (i = 0u; i < P08_LAGS; ++i) {
        uint8_t k = (uint8_t)((py << 1) | ((hist >> i) & 1u));
        uint16_t e = ewma128_u16(pred->err_ewma[i + 1u], brier_err(pred->tables[i][k], y255));
        pred->err_ewma[i + 1u] = e;
        pred->tables[i][k] = ewma_upd(pred->tables[i][k], y255);
        if (e < best_err) {
            best_err = e;
            best_i = i;
        }
    }
    pred->best_lag = best_i;
    gap = pred->err_ewma[0] > best_err ? (uint16_t)(pred->err_ewma[0] - best_err) : 0u;

    if (pred->active_lag == P08_LAG_NONE) {
        if (gap >= P08_M_ON) {
            if (pred->lock_streak > 0u && pred->cand_lag == best_i) {
                ++pred->lock_streak;
            } else {
                pred->cand_lag = best_i;
                pred->lock_streak = 1u;
            }
            if (pred->lock_streak >= P08_K) {
                pred->active_lag = best_i;
                pred->lock_streak = 0u;
            }
        } else {
            pred->lock_streak = 0u;
        }
    } else {
        uint16_t act_err = pred->err_ewma[1u + pred->active_lag];
        if (pred->err_ewma[0] <= act_err ||
            (uint16_t)(pred->err_ewma[0] - act_err) <= P08_M_OFF) {
            pred->active_lag = P08_LAG_NONE;
            pred->lock_streak = 0u;
        } else if (best_i != pred->active_lag && gap >= P08_M_ON) {
            if (pred->lock_streak > 0u && pred->cand_lag == best_i) {
                ++pred->lock_streak;
            } else {
                pred->cand_lag = best_i;
                pred->lock_streak = 1u;
            }
            if (pred->lock_streak >= P08_K) {
                pred->active_lag = best_i;
                pred->lock_streak = 0u;
            }
        } else {
            pred->lock_streak = 0u;
        }
    }

    if (pred->active_lag == P08_LAG_NONE) {
        pred->omega = 0u;
    } else {
        uint16_t act_err = pred->err_ewma[1u + pred->active_lag];
        uint16_t gap_act = pred->err_ewma[0] > act_err
                         ? (uint16_t)(pred->err_ewma[0] - act_err)
                         : 0u;
        uint16_t above = gap_act > P08_M_OFF ? (uint16_t)(gap_act - P08_M_OFF) : 0u;
        uint16_t scaled = (uint16_t)(above >> 4);
        pred->omega = scaled > 255u ? 255u : (uint8_t)scaled;
    }
    pred->prev_y = y_bit;
}

static int e2_step(EveStateE2 *state, const uint8_t input[EVE_CELLS],
                   uint8_t pool[EVE_CELLS], uint8_t regen, int *viable_out) {
    EveCellE2 next[EVE_CELLS];
    uint8_t i;
    int32_t e_before = 0, e_after = 0, p_before = 0, p_after = 0;
    int32_t sum_up = 0, sum_cb = 0, sum_ca = 0, sum_rg = 0;
    uint16_t sum_x = 0u, sum_e = 0u;
    uint8_t sat_cnt = 0u;

    for (i = 0u; i < EVE_CELLS; ++i) {
        const EveCellE2 *cell = &state->cells[i];
        uint8_t demand = 0u;
        uint8_t room = (uint8_t)(255u - cell->energy);
        uint8_t uptake, e_mid, c_basal, e_avail, x_next, c_act, w_next;
        uint8_t left = (uint8_t)((i + EVE_CELLS - 1u) & 15u);
        uint8_t right = (uint8_t)((i + 1u) & 15u);
        uint8_t x_l = state->cells[left].signal;
        uint8_t x_r = state->cells[right].signal;

        e_before += cell->energy;
        p_before += pool[i];

        if (cell->signal > 0u) {
            demand = min_u8(P08_UPTAKE_CAP, (uint8_t)((cell->signal >> 4) + 4u));
        }
        uptake = min_u8(demand, min_u8(pool[i], room));
        e_mid = (uint8_t)(cell->energy + uptake);
        c_basal = min_u8(e_mid, P08_BASAL_COST);
        e_avail = (uint8_t)(e_mid - c_basal);

        if (e_avail == 0u) {
            x_next = 0u;
            c_act = 0u;
        } else {
            uint16_t wl = cell->w_left;
            uint16_t wr = (uint16_t)(64u - wl);
            uint16_t diffuse = (wl * (uint16_t)x_l + wr * (uint16_t)x_r +
                                64u * (uint16_t)cell->signal) >> 7;
            int16_t drive = (int16_t)diffuse - (int16_t)(cell->signal >> 2)
                          + (int16_t)input[i] - 4
                          - (int16_t)(cell->charge >> 2)
                          + (int16_t)((e_avail >> 3) + 4u);
            uint8_t raw_x = clip_u8(drive);
            if ((uint8_t)(raw_x >> 4) > e_avail) {
                x_next = (uint8_t)((e_avail << 4) + 15u);
            } else {
                x_next = raw_x;
            }
            c_act = (uint8_t)(x_next >> 4);
        }

        w_next = cell->w_left;
        if (e_avail >= 32u && x_next > cell->signal) {
            if ((uint16_t)x_l >= (uint16_t)x_r + 8u && w_next < P08_W_MAX) {
                ++w_next;
            } else if ((uint16_t)x_r >= (uint16_t)x_l + 8u && w_next > P08_W_MIN) {
                --w_next;
            }
        }

        next[i].signal = x_next;
        next[i].energy = (uint8_t)(e_avail - c_act);
        next[i].charge = clip_u8((int16_t)cell->charge - 8 +
                                 (int16_t)(x_next >> 3));
        next[i].w_left = w_next;

        sum_x += x_next;
        sum_e += next[i].energy;
        if (x_next == 255u) ++sat_cnt;

        {
            uint8_t after = (uint8_t)(pool[i] - uptake);
            uint8_t add = min_u8(regen, (uint8_t)(P08_POOL_MAX - after));
            pool[i] = (uint8_t)(after + add);
            sum_rg += add;
            p_after += pool[i];
        }
        e_after += next[i].energy;
        sum_up += uptake;
        sum_cb += c_basal;
        sum_ca += c_act;
    }

    for (i = 0u; i < EVE_CELLS; ++i) state->cells[i] = next[i];
    state->tick += UINT32_C(1);

    if (viable_out) {
        *viable_out = (sum_x > 0u) && (sat_cnt < EVE_CELLS) && (sum_e > 0u);
    }
    return (e_after - e_before == sum_up - sum_cb - sum_ca) &&
           (p_after - p_before == sum_rg - sum_up);
}

static void encode16(uint8_t *out, uint16_t v) {
    out[0] = (uint8_t)v;
    out[1] = (uint8_t)(v >> 8);
}

static void encode32(uint8_t *out, uint32_t v) {
    out[0] = (uint8_t)v;
    out[1] = (uint8_t)(v >> 8);
    out[2] = (uint8_t)(v >> 16);
    out[3] = (uint8_t)(v >> 24);
}

static uint8_t reactive_response(uint32_t *rng_src, uint8_t next_hist,
                                 uint8_t prev_y, uint8_t lag) {
    uint8_t roll = (uint8_t)(xorshift32(rng_src) >> 24);
    if (roll < 128u) return (uint8_t)((next_hist >> lag) & 1u);
    if (roll < 224u) return prev_y;
    return (uint8_t)(roll & 1u);
}

static int run_a1_source(enum Source src, uint32_t seed, uint8_t closed_loop,
                         uint8_t reactive_tape[P08_TOTAL], uint8_t rec_out[112]) {
    EveStateE2 st;
    E5ClosedLoop pred;
    uint8_t pool[EVE_CELLS], input[EVE_CELLS], tape_pack[64], w_end[EVE_CELLS], probe_x4[EVE_CELLS];
    uint32_t rng_endo, rng_src;
    uint32_t sum_x8_256 = 0u;
    uint16_t t, viable_ticks = 0u, lock_ticks = 0u, em_256 = 0u, em_tot = 0u;
    uint8_t i, cons_ok = 1u;

    rng_endo = src == SRC_REPLAY_EXACT
             ? ((uint32_t)(seed * UINT32_C(0x85ebca6b)) ^ UINT32_C(0x55667788))
             : ((uint32_t)(seed * UINT32_C(0x9e3779b9)) ^ UINT32_C(0x11223344));
    rng_src = (uint32_t)(seed * UINT32_C(0xc2b2ae35)) ^ UINT32_C(0x99aabbcc);
    if (rng_endo == 0u) rng_endo = 1u;
    if (rng_src == 0u) rng_src = 1u;

    e2_init(&st, pool);
    e5_init(&pred);
    memset(tape_pack, 0, sizeof tape_pack);
    memset(probe_x4, 0, sizeof probe_x4);

    for (t = 0u; t < P08_PREFILL; ++t) {
        uint8_t b = (uint8_t)((xorshift32(&rng_endo) >> 24) & 1u);
        uint8_t em;
        memset(input, 0, EVE_CELLS);
        if (b) input[8] = 64u;
        if (!e2_step(&st, input, pool, 6u, NULL)) cons_ok = 0u;
        em = (uint8_t)(st.cells[8].signal >= P08_EM_THRESH);
        pred.em_hist = (uint8_t)((pred.em_hist << 1) | em);
    }

    for (t = 0u; t < P08_TOTAL; ++t) {
        uint8_t b = (uint8_t)((xorshift32(&rng_endo) >> 24) & 1u);
        uint8_t em, y_bit, next_hist;
        int is_viable = 0;

        memset(input, 0, EVE_CELLS);
        if (b) {
            input[8] = closed_loop ? (uint8_t)(64u + (pred.omega >> 2)) : 64u;
        }
        if (pred.prev_y) input[0] = 128u;

        if (!e2_step(&st, input, pool, 6u, &is_viable)) cons_ok = 0u;
        if (is_viable) ++viable_ticks;

        em = (uint8_t)(st.cells[8].signal >= P08_EM_THRESH);
        if (em) ++em_tot;
        if (t >= 256u) {
            if (em) ++em_256;
            sum_x8_256 += st.cells[8].signal;
        }
        next_hist = (uint8_t)((pred.em_hist << 1) | em);

        if (src == SRC_REACTIVE_D3) {
            y_bit = reactive_response(&rng_src, next_hist, pred.prev_y, 3u);
            reactive_tape[t] = y_bit;
        } else if (src == SRC_REPLAY_EXACT) {
            y_bit = reactive_tape[t];
        } else if (src == SRC_SHIFTED) {
            y_bit = reactive_tape[(t + 17u) & 511u];
        } else if (src == SRC_PERIODIC) {
            y_bit = (uint8_t)((t & 3u) == 0u);
        } else {
            uint8_t roll = (uint8_t)(xorshift32(&rng_src) >> 24);
            y_bit = (uint8_t)(roll & 1u);
        }

        if (y_bit) tape_pack[t >> 3] |= (uint8_t)(1u << (t & 7u));
        e5_closed_loop_step(&pred, em, y_bit);
        if (t >= 128u && pred.active_lag != P08_LAG_NONE) ++lock_ticks;
    }

    for (i = 0u; i < EVE_CELLS; ++i) w_end[i] = st.cells[i].w_left;

    /* Post-session standardized probe: 64 silent + 1 impulse at cell 8 + 63 silent */
    for (t = 0u; t < P08_PROBE_SILENT + P08_PROBE_POST; ++t) {
        int is_viable = 0;
        memset(input, 0, EVE_CELLS);
        if (t == P08_PROBE_SILENT) input[8] = 128u;
        if (!e2_step(&st, input, pool, 6u, &is_viable)) cons_ok = 0u;
        if (is_viable) ++viable_ticks;
        if (t == P08_PROBE_SILENT + 4u) {
            for (i = 0u; i < EVE_CELLS; ++i) probe_x4[i] = st.cells[i].signal;
        }
    }

    memcpy(rec_out, tape_pack, 64u);
    memcpy(rec_out + 64u, w_end, 16u);
    memcpy(rec_out + 80u, probe_x4, 16u);
    rec_out[96] = pred.active_lag;
    rec_out[97] = pred.best_lag;
    rec_out[98] = pred.omega;
    rec_out[99] = cons_ok;
    encode16(rec_out + 100, viable_ticks);
    encode16(rec_out + 102, lock_ticks);
    encode16(rec_out + 104, em_256);
    encode16(rec_out + 106, em_tot);
    encode32(rec_out + 108, sum_x8_256);
    return cons_ok ? 1 : 0;
}

static int run_a2_switch(uint32_t seed, uint8_t closed_loop, uint8_t rec_out[16]) {
    EveStateE2 st;
    E5ClosedLoop pred;
    uint8_t pool[EVE_CELLS], input[EVE_CELLS];
    uint32_t rng_endo = (uint32_t)(seed * UINT32_C(0x9e3779b9)) ^ UINT32_C(0x11223344);
    uint32_t rng_src = (uint32_t)(seed * UINT32_C(0xc2b2ae35)) ^ UINT32_C(0x99aabbcc);
    uint32_t sum_x8_tail = 0u;
    uint16_t t, viable_ticks = 0u, switch_lat = 0xFFFFu, lag5_tail = 0u;
    uint8_t cons_ok = 1u, lag_512 = P08_LAG_NONE, omega_512 = 0u;

    if (rng_endo == 0u) rng_endo = 1u;
    if (rng_src == 0u) rng_src = 1u;
    e2_init(&st, pool);
    e5_init(&pred);

    for (t = 0u; t < P08_PREFILL; ++t) {
        uint8_t b = (uint8_t)((xorshift32(&rng_endo) >> 24) & 1u);
        uint8_t em;
        memset(input, 0, EVE_CELLS);
        if (b) input[8] = 64u;
        if (!e2_step(&st, input, pool, 6u, NULL)) cons_ok = 0u;
        em = (uint8_t)(st.cells[8].signal >= P08_EM_THRESH);
        pred.em_hist = (uint8_t)((pred.em_hist << 1) | em);
    }

    for (t = 0u; t < 1024u; ++t) {
        uint8_t b = (uint8_t)((xorshift32(&rng_endo) >> 24) & 1u);
        uint8_t em, y_bit, next_hist;
        int is_viable = 0;

        memset(input, 0, EVE_CELLS);
        if (b) input[8] = closed_loop ? (uint8_t)(64u + (pred.omega >> 2)) : 64u;
        if (pred.prev_y) input[0] = 128u;
        if (!e2_step(&st, input, pool, 6u, &is_viable)) cons_ok = 0u;
        if (is_viable) ++viable_ticks;

        em = (uint8_t)(st.cells[8].signal >= P08_EM_THRESH);
        next_hist = (uint8_t)((pred.em_hist << 1) | em);
        y_bit = reactive_response(&rng_src, next_hist, pred.prev_y, t < 512u ? 3u : 5u);
        e5_closed_loop_step(&pred, em, y_bit);

        if (t == 511u) {
            lag_512 = pred.active_lag;
            omega_512 = pred.omega;
        }
        if (t >= 512u && switch_lat == 0xFFFFu && pred.active_lag == 5u) {
            switch_lat = (uint16_t)(t - 512u);
        }
        if (t >= 768u) {
            if (pred.active_lag == 5u) ++lag5_tail;
            sum_x8_tail += st.cells[8].signal;
        }
    }

    rec_out[0] = lag_512;
    rec_out[1] = pred.active_lag;
    rec_out[2] = omega_512;
    rec_out[3] = pred.omega;
    rec_out[4] = cons_ok;
    rec_out[5] = 0u;
    encode16(rec_out + 6, viable_ticks);
    encode16(rec_out + 8, switch_lat);
    encode16(rec_out + 10, lag5_tail);
    encode32(rec_out + 12, sum_x8_tail);
    return cons_ok ? 1 : 0;
}

static int run_a2_decouple(uint32_t seed, uint8_t closed_loop, uint8_t rec_out[16]) {
    EveStateE2 st;
    E5ClosedLoop pred;
    uint8_t pool[EVE_CELLS], input[EVE_CELLS];
    uint32_t rng_endo = (uint32_t)(seed * UINT32_C(0x9e3779b9)) ^ UINT32_C(0x11223344);
    uint32_t rng_src = (uint32_t)(seed * UINT32_C(0xc2b2ae35)) ^ UINT32_C(0x99aabbcc);
    uint32_t sum_x8_tail = 0u;
    uint16_t t, viable_ticks = 0u, unlock_lat = 0xFFFFu, relock_lat = 0xFFFFu;
    uint8_t cons_ok = 1u, lag_512 = P08_LAG_NONE, lag_1024 = P08_LAG_NONE, omega_1024 = 0u;

    if (rng_endo == 0u) rng_endo = 1u;
    if (rng_src == 0u) rng_src = 1u;
    e2_init(&st, pool);
    e5_init(&pred);

    for (t = 0u; t < P08_PREFILL; ++t) {
        uint8_t b = (uint8_t)((xorshift32(&rng_endo) >> 24) & 1u);
        uint8_t em;
        memset(input, 0, EVE_CELLS);
        if (b) input[8] = 64u;
        if (!e2_step(&st, input, pool, 6u, NULL)) cons_ok = 0u;
        em = (uint8_t)(st.cells[8].signal >= P08_EM_THRESH);
        pred.em_hist = (uint8_t)((pred.em_hist << 1) | em);
    }

    for (t = 0u; t < 1536u; ++t) {
        uint8_t b = (uint8_t)((xorshift32(&rng_endo) >> 24) & 1u);
        uint8_t em, y_bit, next_hist;
        int is_viable = 0;

        memset(input, 0, EVE_CELLS);
        if (b) input[8] = closed_loop ? (uint8_t)(64u + (pred.omega >> 2)) : 64u;
        if (pred.prev_y) input[0] = 128u;
        if (!e2_step(&st, input, pool, 6u, &is_viable)) cons_ok = 0u;
        if (is_viable) ++viable_ticks;

        em = (uint8_t)(st.cells[8].signal >= P08_EM_THRESH);
        next_hist = (uint8_t)((pred.em_hist << 1) | em);
        if (t < 512u || t >= 1024u) {
            y_bit = reactive_response(&rng_src, next_hist, pred.prev_y, 3u);
        } else {
            uint8_t roll = (uint8_t)(xorshift32(&rng_src) >> 24);
            y_bit = (uint8_t)(roll & 1u);
        }
        e5_closed_loop_step(&pred, em, y_bit);

        if (t == 511u) lag_512 = pred.active_lag;
        if (t == 1023u) {
            lag_1024 = pred.active_lag;
            omega_1024 = pred.omega;
        }
        if (t >= 512u && t < 1024u && unlock_lat == 0xFFFFu && pred.active_lag == P08_LAG_NONE) {
            unlock_lat = (uint16_t)(t - 512u);
        }
        if (t >= 1024u && relock_lat == 0xFFFFu && pred.active_lag == 3u) {
            relock_lat = (uint16_t)(t - 1024u);
        }
        if (t >= 1280u) sum_x8_tail += st.cells[8].signal;
    }

    rec_out[0] = lag_512;
    rec_out[1] = lag_1024;
    rec_out[2] = pred.active_lag;
    rec_out[3] = omega_1024;
    rec_out[4] = pred.omega;
    rec_out[5] = cons_ok;
    encode16(rec_out + 6, viable_ticks);
    encode16(rec_out + 8, unlock_lat);
    encode16(rec_out + 10, relock_lat);
    encode32(rec_out + 12, sum_x8_tail);
    return cons_ok ? 1 : 0;
}

static int parse_u32(const char *str, uint32_t *value) {
    char *end;
    uintmax_t parsed;
    if (*str < '0' || *str > '9') return 0;
    errno = 0;
    parsed = strtoumax(str, &end, 10);
    if (*end || errno == ERANGE || parsed > UINT32_MAX) return 0;
    *value = (uint32_t)parsed;
    return 1;
}

int main(int argc, char **argv) {
    uint32_t seed;
    uint8_t reactive_tape[P08_TOTAL];
    uint8_t rec_a1[112], rec_a2[16];
    int arm, s;

    if (argc != 2 || !parse_u32(argv[1], &seed) || seed == 0u) {
        fputs("Usage: eve_pass08 SEED\n", stderr);
        return EXIT_FAILURE;
    }
#ifdef _WIN32
    if (_setmode(_fileno(stdout), _O_BINARY) < 0) return EXIT_FAILURE;
#endif
    for (arm = 0; arm < 2; ++arm) {
        uint8_t closed_loop = (uint8_t)(arm == 0);
        for (s = 0; s < SRC_COUNT; ++s) {
            if (!run_a1_source((enum Source)s, seed, closed_loop, reactive_tape, rec_a1)) {
                fputs("Conservation failure in A1\n", stderr);
                return EXIT_FAILURE;
            }
            if (fwrite(rec_a1, 1, sizeof rec_a1, stdout) != sizeof rec_a1) return EXIT_FAILURE;
        }
        if (!run_a2_switch(seed, closed_loop, rec_a2)) {
            fputs("Conservation failure in A2 switch\n", stderr);
            return EXIT_FAILURE;
        }
        if (fwrite(rec_a2, 1, sizeof rec_a2, stdout) != sizeof rec_a2) return EXIT_FAILURE;
        if (!run_a2_decouple(seed, closed_loop, rec_a2)) {
            fputs("Conservation failure in A2 decouple\n", stderr);
            return EXIT_FAILURE;
        }
        if (fwrite(rec_a2, 1, sizeof rec_a2, stdout) != sizeof rec_a2) return EXIT_FAILURE;
    }
    return fflush(stdout) == 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}
