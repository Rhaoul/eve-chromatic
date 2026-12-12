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

#define E5_POOL_MAX 64u
#define E5_UPTAKE_CAP 12u
#define E5_BASAL_COST 2u
#define E5_W_MIN 8u
#define E5_W_MAX 56u
#define E5_W_INIT 32u
#define E5_LAGS 8u
#define E5_PREFILL 7u
#define E5_TRAIN 256u
#define E5_TOTAL 512u
#define E5_EM_THRESH 84u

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
    uint8_t tables[E5_LAGS][4];
    uint32_t errors[1u + E5_LAGS];
    uint8_t em_hist;
    uint8_t prev_y;
    uint8_t best_lag;
} E5Predictor;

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

static void e2_init(EveStateE2 *st, uint8_t pool[EVE_CELLS]) {
    uint8_t i;
    st->tick = 0u;
    for (i = 0u; i < EVE_CELLS; ++i) {
        st->cells[i].signal = 64u;
        st->cells[i].charge = 0u;
        st->cells[i].energy = 128u;
        st->cells[i].w_left = E5_W_INIT;
        pool[i] = 32u;
    }
}

static void e5_init(E5Predictor *pred) {
    uint8_t i, k;
    pred->base[0] = pred->base[1] = 128u;
    pred->errors[0] = 0u;
    for (i = 0u; i < E5_LAGS; ++i) {
        pred->errors[i + 1u] = 0u;
        for (k = 0u; k < 4u; ++k) pred->tables[i][k] = 128u;
    }
    pred->em_hist = 0u;
    pred->prev_y = 0u;
    pred->best_lag = 0u;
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
            demand = min_u8(E5_UPTAKE_CAP, (uint8_t)((cell->signal >> 4) + 4u));
        }
        uptake = min_u8(demand, min_u8(pool[i], room));
        e_mid = (uint8_t)(cell->energy + uptake);
        c_basal = min_u8(e_mid, E5_BASAL_COST);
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
            if ((uint16_t)x_l >= (uint16_t)x_r + 8u && w_next < E5_W_MAX) {
                ++w_next;
            } else if ((uint16_t)x_r >= (uint16_t)x_l + 8u && w_next > E5_W_MIN) {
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
            uint8_t add = min_u8(regen, (uint8_t)(E5_POOL_MAX - after));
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

static int run_source(enum Source src, uint32_t seed,
                      uint8_t reactive_tape[E5_TOTAL], uint8_t rec_out[96]) {
    EveStateE2 st;
    E5Predictor pred;
    uint8_t pool[EVE_CELLS], input[EVE_CELLS], tape_pack[64];
    uint32_t rng_endo, rng_src;
    uint32_t eval_base = 0u, eval_lag = 0u, em_ones = 0u;
    uint16_t t, viable_ticks = 0u;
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

    /* Prefill 7 ticks */
    for (t = 0u; t < E5_PREFILL; ++t) {
        uint8_t b = (uint8_t)((xorshift32(&rng_endo) >> 24) & 1u);
        uint8_t em;
        memset(input, 0, EVE_CELLS);
        if (b) input[8] = 64u;
        if (!e2_step(&st, input, pool, 6u, NULL)) cons_ok = 0u;
        em = (uint8_t)(st.cells[8].signal >= E5_EM_THRESH);
        pred.em_hist = (uint8_t)((pred.em_hist << 1) | em);
    }

    /* Main 512 ticks */
    for (t = 0u; t < E5_TOTAL; ++t) {
        uint8_t b = (uint8_t)((xorshift32(&rng_endo) >> 24) & 1u);
        uint8_t em, y_bit, y255;
        int is_viable = 0;

        memset(input, 0, EVE_CELLS);
        if (b) input[8] = 64u;
        if (pred.prev_y) input[0] = 128u;

        if (!e2_step(&st, input, pool, 6u, &is_viable)) cons_ok = 0u;
        if (is_viable) ++viable_ticks;

        em = (uint8_t)(st.cells[8].signal >= E5_EM_THRESH);
        if (em) ++em_ones;
        pred.em_hist = (uint8_t)((pred.em_hist << 1) | em);

        if (src == SRC_REACTIVE_D3) {
            uint8_t roll = (uint8_t)(xorshift32(&rng_src) >> 24);
            if (roll < 128u) y_bit = (uint8_t)((pred.em_hist >> 3) & 1u);
            else if (roll < 224u) y_bit = pred.prev_y;
            else y_bit = (uint8_t)(roll & 1u);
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
        y255 = y_bit ? 255u : 0u;

        if (t < E5_TRAIN) {
            pred.errors[0] += brier_err(pred.base[pred.prev_y], y255);
            pred.base[pred.prev_y] = ewma_upd(pred.base[pred.prev_y], y255);
            for (i = 0u; i < E5_LAGS; ++i) {
                uint8_t em_l = (uint8_t)((pred.em_hist >> i) & 1u);
                uint8_t k = (uint8_t)(2u * pred.prev_y + em_l);
                pred.errors[i + 1u] += brier_err(pred.tables[i][k], y255);
                pred.tables[i][k] = ewma_upd(pred.tables[i][k], y255);
            }
            if (t == E5_TRAIN - 1u) {
                uint32_t best = UINT32_MAX;
                pred.best_lag = 0u;
                for (i = 0u; i < E5_LAGS; ++i) {
                    if (pred.errors[i + 1u] < best) {
                        best = pred.errors[i + 1u];
                        pred.best_lag = i;
                    }
                }
            }
        } else {
            uint8_t em_l = (uint8_t)((pred.em_hist >> pred.best_lag) & 1u);
            uint8_t k = (uint8_t)(2u * pred.prev_y + em_l);
            eval_base += brier_err(pred.base[pred.prev_y], y255);
            eval_lag += brier_err(pred.tables[pred.best_lag][k], y255);
        }
        pred.prev_y = y_bit;
    }

    memcpy(rec_out, tape_pack, 64u);
    for (i = 0u; i < EVE_CELLS; ++i) rec_out[64u + i] = st.cells[i].w_left;
    rec_out[80] = pred.best_lag;
    rec_out[81] = cons_ok;
    encode16(rec_out + 82, viable_ticks);
    encode32(rec_out + 84, eval_base);
    encode32(rec_out + 88, eval_lag);
    encode32(rec_out + 92, em_ones);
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
    uint8_t reactive_tape[E5_TOTAL];
    uint8_t rec[96];
    int s;

    if (argc != 2 || !parse_u32(argv[1], &seed) || seed == 0u) {
        fputs("Usage: eve_pass06 SEED\n", stderr);
        return EXIT_FAILURE;
    }
#ifdef _WIN32
    if (_setmode(_fileno(stdout), _O_BINARY) < 0) return EXIT_FAILURE;
#endif
    for (s = 0; s < SRC_COUNT; ++s) {
        if (!run_source((enum Source)s, seed, reactive_tape, rec)) {
            fputs("Conservation failure\n", stderr);
            return EXIT_FAILURE;
        }
        if (fwrite(rec, 1, sizeof rec, stdout) != sizeof rec) return EXIT_FAILURE;
    }
    return fflush(stdout) == 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}
