#include <stdint.h>

#ifdef P09_GBC
#include <gb/gb.h>
#include <gb/cgb.h>
#else
#include <stdio.h>
#endif

#define P09_CELLS 16u
#define P09_POOL_MAX 64u
#define P09_UPTAKE_CAP 12u
#define P09_BASAL_COST 2u
#define P09_W_MIN 8u
#define P09_W_MAX 56u
#define P09_W_INIT 32u
#define P09_LAGS 8u
#define P09_EM_THRESH 84u
#define P09_M_ON 1536u
#define P09_M_OFF 768u
#define P09_K 16u
#define P09_LAG_NONE 0xFFu
#define P09_ERR_INIT 16384u
#define P09_PARITY_BYTES 144u

typedef struct {
    uint8_t signal;
    uint8_t charge;
    uint8_t energy;
    uint8_t w_left;
} E2Cell;

typedef struct {
    E2Cell cells[P09_CELLS];
    uint32_t tick;
} E2State;

typedef struct {
    uint8_t base[2];
    uint8_t tables[P09_LAGS][4];
    uint16_t err_ewma[1u + P09_LAGS];
    uint8_t em_hist;
    uint8_t prev_y;
    uint8_t best_lag;
    uint8_t cand_lag;
    uint8_t active_lag;
    uint8_t lock_streak;
    uint8_t omega;
} E5ClosedLoop;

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

void e2_init(E2State *st, uint8_t pool[P09_CELLS]) {
    uint8_t i;
    st->tick = 0u;
    for (i = 0u; i < P09_CELLS; ++i) {
        st->cells[i].signal = 64u;
        st->cells[i].charge = 0u;
        st->cells[i].energy = 128u;
        st->cells[i].w_left = P09_W_INIT;
        pool[i] = 32u;
    }
}

void e5_closed_loop_init(E5ClosedLoop *pred) {
    uint8_t i, k;
    pred->base[0] = pred->base[1] = 128u;
    pred->err_ewma[0] = P09_ERR_INIT;
    for (i = 0u; i < P09_LAGS; ++i) {
        pred->err_ewma[i + 1u] = P09_ERR_INIT;
        for (k = 0u; k < 4u; ++k) pred->tables[i][k] = 128u;
    }
    pred->em_hist = 0u;
    pred->prev_y = 0u;
    pred->best_lag = 0u;
    pred->cand_lag = 0u;
    pred->active_lag = P09_LAG_NONE;
    pred->lock_streak = 0u;
    pred->omega = 0u;
}

void e2_step(E2State *state, const uint8_t input[P09_CELLS],
             const uint8_t resource[P09_CELLS], uint8_t uptake_out[P09_CELLS]) {
    E2Cell next[P09_CELLS];
    uint8_t i;
    for (i = 0u; i < P09_CELLS; ++i) {
        const E2Cell *cell = &state->cells[i];
        uint8_t demand = 0u;
        uint8_t room = (uint8_t)(255u - cell->energy);
        uint8_t uptake, e_mid, c_basal, e_avail, x_next, c_act, w_next;
        uint8_t left = (uint8_t)((i + P09_CELLS - 1u) & 15u);
        uint8_t right = (uint8_t)((i + 1u) & 15u);
        uint8_t x_l = state->cells[left].signal;
        uint8_t x_r = state->cells[right].signal;

        if (cell->signal > 0u) {
            demand = min_u8(P09_UPTAKE_CAP, (uint8_t)((cell->signal >> 4) + 4u));
        }
        uptake = min_u8(demand, min_u8(resource[i], room));
        e_mid = (uint8_t)(cell->energy + uptake);
        c_basal = min_u8(e_mid, P09_BASAL_COST);
        e_avail = (uint8_t)(e_mid - c_basal);

        if (e_avail == 0u) {
            x_next = 0u;
            c_act = 0u;
        } else {
            uint16_t wl = cell->w_left;
            uint16_t wr = (uint16_t)(64u - wl);
            uint16_t diffuse = (wl * (uint16_t)x_l + wr * (uint16_t)x_r +
                                ((uint16_t)cell->signal << 6)) >> 7;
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
            if ((uint16_t)x_l >= (uint16_t)x_r + 8u && w_next < P09_W_MAX) {
                ++w_next;
            } else if ((uint16_t)x_r >= (uint16_t)x_l + 8u && w_next > P09_W_MIN) {
                --w_next;
            }
        }

        next[i].signal = x_next;
        next[i].energy = (uint8_t)(e_avail - c_act);
        next[i].charge = clip_u8((int16_t)cell->charge - 8 +
                                 (int16_t)(x_next >> 3));
        next[i].w_left = w_next;
        uptake_out[i] = uptake;
    }
    for (i = 0u; i < P09_CELLS; ++i) state->cells[i] = next[i];
    state->tick += UINT32_C(1);
}

void e2_env_apply(uint8_t pool[P09_CELLS], const uint8_t uptake[P09_CELLS],
                  uint8_t regen) {
    uint8_t i;
    for (i = 0u; i < P09_CELLS; ++i) {
        uint8_t after = (uint8_t)(pool[i] - uptake[i]);
        uint8_t add = min_u8(regen, (uint8_t)(P09_POOL_MAX - after));
        pool[i] = (uint8_t)(after + add);
    }
}

void e5_closed_loop_step(E5ClosedLoop *pred, uint8_t em_bit, uint8_t y_bit) {
    uint8_t i, y255 = y_bit ? 255u : 0u;
    uint8_t py = pred->prev_y;
    uint8_t hist = (uint8_t)((pred->em_hist << 1) | (em_bit & 1u));
    uint16_t best_err = UINT16_MAX;
    uint8_t best_i = 0u;
    uint16_t gap;

    pred->em_hist = hist;
    pred->err_ewma[0] = ewma128_u16(pred->err_ewma[0], brier_err(pred->base[py], y255));
    pred->base[py] = ewma_upd(pred->base[py], y255);

    for (i = 0u; i < P09_LAGS; ++i) {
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

    if (pred->active_lag == P09_LAG_NONE) {
        if (gap >= P09_M_ON) {
            if (pred->lock_streak > 0u && pred->cand_lag == best_i) {
                ++pred->lock_streak;
            } else {
                pred->cand_lag = best_i;
                pred->lock_streak = 1u;
            }
            if (pred->lock_streak >= P09_K) {
                pred->active_lag = best_i;
                pred->lock_streak = 0u;
            }
        } else {
            pred->lock_streak = 0u;
        }
    } else {
        uint16_t act_err = pred->err_ewma[1u + pred->active_lag];
        if (pred->err_ewma[0] <= act_err ||
            (uint16_t)(pred->err_ewma[0] - act_err) <= P09_M_OFF) {
            pred->active_lag = P09_LAG_NONE;
            pred->lock_streak = 0u;
        } else if (best_i != pred->active_lag && gap >= P09_M_ON) {
            if (pred->lock_streak > 0u && pred->cand_lag == best_i) {
                ++pred->lock_streak;
            } else {
                pred->cand_lag = best_i;
                pred->lock_streak = 1u;
            }
            if (pred->lock_streak >= P09_K) {
                pred->active_lag = best_i;
                pred->lock_streak = 0u;
            }
        } else {
            pred->lock_streak = 0u;
        }
    }

    if (pred->active_lag == P09_LAG_NONE) {
        pred->omega = 0u;
    } else {
        uint16_t act_err = pred->err_ewma[1u + pred->active_lag];
        uint16_t gap_act = pred->err_ewma[0] > act_err
                         ? (uint16_t)(pred->err_ewma[0] - act_err)
                         : 0u;
        uint16_t above = gap_act > P09_M_OFF ? (uint16_t)(gap_act - P09_M_OFF) : 0u;
        uint16_t scaled = (uint16_t)(above >> 4);
        pred->omega = scaled > 255u ? 255u : (uint8_t)scaled;
    }
    pred->prev_y = y_bit;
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

E2State p09_organism;
E5ClosedLoop p09_pred;
uint8_t p09_pool[P09_CELLS];
uint8_t p09_parity_buf[P09_PARITY_BYTES];
static uint8_t p09_input[P09_CELLS];
static uint8_t p09_uptake[P09_CELLS];

static void clear_input(void) {
    uint8_t i;
    for (i = 0u; i < P09_CELLS; ++i) p09_input[i] = 0u;
}

static void run_boot_parity(void) {
    uint32_t rng_endo = (UINT32_C(801) * UINT32_C(0x9e3779b9)) ^ UINT32_C(0x11223344);
    uint32_t rng_src = (UINT32_C(801) * UINT32_C(0xc2b2ae35)) ^ UINT32_C(0x99aabbcc);
    uint8_t t, i, k, *p = p09_parity_buf;

    e2_init(&p09_organism, p09_pool);
    e5_closed_loop_init(&p09_pred);

    for (t = 0u; t < 7u; ++t) {
        uint8_t b = (uint8_t)((xorshift32(&rng_endo) >> 24) & 1u);
        uint8_t em;
        clear_input();
        if (b) p09_input[8] = 64u;
        e2_step(&p09_organism, p09_input, p09_pool, p09_uptake);
        e2_env_apply(p09_pool, p09_uptake, 6u);
        em = (uint8_t)(p09_organism.cells[8].signal >= P09_EM_THRESH);
        p09_pred.em_hist = (uint8_t)((p09_pred.em_hist << 1) | em);
    }

    for (t = 0u; t < 160u; ++t) {
        uint8_t b = (uint8_t)((xorshift32(&rng_endo) >> 24) & 1u);
        uint8_t roll = (uint8_t)(xorshift32(&rng_src) >> 24);
        uint8_t em, next_hist, y_bit;

        clear_input();
        if (b) p09_input[8] = (uint8_t)(64u + (p09_pred.omega >> 2));
        if (p09_pred.prev_y) p09_input[0] = 128u;
        e2_step(&p09_organism, p09_input, p09_pool, p09_uptake);
        e2_env_apply(p09_pool, p09_uptake, 6u);
        em = (uint8_t)(p09_organism.cells[8].signal >= P09_EM_THRESH);
        next_hist = (uint8_t)((p09_pred.em_hist << 1) | em);
        if (roll < 128u) y_bit = (uint8_t)((next_hist >> 3) & 1u);
        else if (roll < 224u) y_bit = p09_pred.prev_y;
        else y_bit = (uint8_t)(roll & 1u);
        e5_closed_loop_step(&p09_pred, em, y_bit);
    }

    for (i = 0u; i < P09_CELLS; ++i) {
        *p++ = p09_organism.cells[i].signal;
        *p++ = p09_organism.cells[i].charge;
        *p++ = p09_organism.cells[i].energy;
        *p++ = p09_organism.cells[i].w_left;
    }
    for (i = 0u; i < P09_CELLS; ++i) *p++ = p09_pool[i];
    *p++ = p09_pred.base[0];
    *p++ = p09_pred.base[1];
    for (i = 0u; i < P09_LAGS; ++i) {
        for (k = 0u; k < 4u; ++k) *p++ = p09_pred.tables[i][k];
    }
    for (i = 0u; i <= P09_LAGS; ++i) {
        encode16(p, p09_pred.err_ewma[i]);
        p += 2;
    }
    *p++ = p09_pred.em_hist;
    *p++ = p09_pred.prev_y;
    *p++ = p09_pred.best_lag;
    *p++ = p09_pred.cand_lag;
    *p++ = p09_pred.active_lag;
    *p++ = p09_pred.lock_streak;
    *p++ = p09_pred.omega;
    *p++ = 0u;
    encode32(p, p09_organism.tick);
}

#ifdef P09_GBC
volatile uint8_t p09_ready;
volatile uint8_t p09_frames;
uint8_t p09_view_diag;
uint8_t p09_muted;

static void on_vblank(void) {
    ++p09_frames;
}

/* 6 CGB palettes:
 * 0: amber (signal / normal active)
 * 1: magenta (refractory charge r >= 96)
 * 2: emerald (energy e >= 128)
 * 3: red/cyan (mycelium w_L bias)
 * 4: slate-blue (famine e < 48)
 * 5: bright cyan-white (omega halo)
 */
static const palette_color_t palettes[24] = {
    RGB(3, 3, 5), RGB(16, 10, 2), RGB(26, 18, 4), RGB(31, 27, 10),
    RGB(3, 3, 5), RGB(12, 5, 16), RGB(22, 10, 26), RGB(30, 18, 31),
    RGB(3, 3, 5), RGB(4, 14, 8), RGB(8, 24, 12), RGB(16, 31, 18),
    RGB(3, 3, 5), RGB(28, 8, 8), RGB(8, 22, 30), RGB(26, 26, 28),
    RGB(3, 3, 5), RGB(5, 7, 12), RGB(8, 11, 18), RGB(12, 16, 24),
    RGB(3, 3, 5), RGB(6, 18, 22), RGB(14, 27, 30), RGB(28, 31, 31)
};

/* Ring coordinates on 20x18 tile grid (cell 0 at top-center, cell 8 at bottom-center) */
static const uint8_t ring_x[P09_CELLS] = {
    9u, 11u, 13u, 13u, 13u, 13u, 13u, 11u,
    9u,  7u,  5u,  5u,  5u,  5u,  5u,  7u
};
static const uint8_t ring_y[P09_CELLS] = {
    4u,  4u,  4u,  6u,  8u, 10u, 12u, 12u,
    12u, 12u, 12u, 10u,  8u,  6u,  4u,  4u
};
/* Midpoints between cell i and cell (i+1)&15 for mycelium w_L flow tiles */
static const uint8_t edge_x[P09_CELLS] = {
    10u, 12u, 13u, 13u, 13u, 13u, 12u, 10u,
     8u,  6u,  5u,  5u,  5u,  5u,  6u,  8u
};
static const uint8_t edge_y[P09_CELLS] = {
     4u,  4u,  5u,  7u,  9u, 11u, 12u, 12u,
    12u, 12u, 11u,  9u,  7u,  5u,  4u,  4u
};
/* 4 discrete omega halo positions around sensory cell 0 and motor cell 8 */
static const uint8_t halo_x[4] = { 9u, 9u, 9u, 9u };
static const uint8_t halo_y[4] = { 2u, 5u, 11u, 14u };

static void apply_view_attributes(uint8_t diag) {
    uint8_t i, attr;
    VBK_REG = 1u;
    fill_bkg_rect(0u, 0u, 20u, 18u, 0u);
    if (diag) {
        fill_bkg_rect(2u, 5u, P09_CELLS, 1u, 0u);
        fill_bkg_rect(2u, 7u, P09_CELLS, 1u, 1u);
        fill_bkg_rect(2u, 9u, P09_CELLS, 1u, 2u);
        fill_bkg_rect(2u, 11u, P09_CELLS, 1u, 3u);
    } else {
        attr = 3u;
        for (i = 0u; i < P09_CELLS; ++i) {
            set_bkg_tiles(edge_x[i], edge_y[i], 1u, 1u, &attr);
        }
        attr = 5u;
        for (i = 0u; i < 4u; ++i) {
            set_bkg_tiles(halo_x[i], halo_y[i], 1u, 1u, &attr);
        }
    }
    VBK_REG = 0u;
    fill_bkg_rect(0u, 0u, 20u, 18u, 0u);
}

static void prepare_display(void) {
    uint8_t tile[16];
    uint8_t level, row, idx;
    DISPLAY_OFF;

    for (idx = 0u; idx < 16u; ++idx) tile[idx] = 0u;
    set_bkg_data(0u, 1u, tile);

    /* Tiles 1..8: density bars / cells */
    for (level = 0u; level < 8u; ++level) {
        for (row = 0u; row < 7u; ++row) {
            uint8_t px = row >= 7u - level ? 0x7eu : 0u;
            tile[2u * row] = px;
            tile[2u * row + 1u] = px;
        }
        tile[14] = 0x7eu;
        tile[15] = 0u;
        set_bkg_data((uint8_t)(1u + level), 1u, tile);
    }

    /* Tiles 9..17: mycelium directional bias */
    for (level = 0u; level < 9u; ++level) {
        for (idx = 0u; idx < 16u; ++idx) tile[idx] = 0u;
        if (level == 4u) {
            tile[6] = 0x18u; tile[7] = 0x18u;
            tile[8] = 0x18u; tile[9] = 0x18u;
        } else if (level < 4u) {
            uint8_t span = (uint8_t)(4u - level);
            uint8_t mask = (uint8_t)((0x10u << span) - 0x10u);
            tile[6] = mask; tile[8] = mask;
        } else {
            uint8_t span = (uint8_t)(level - 4u);
            uint8_t mask = (uint8_t)(0x10u - (0x10u >> span));
            tile[7] = mask; tile[9] = mask;
        }
        set_bkg_data((uint8_t)(9u + level), 1u, tile);
    }

    set_bkg_palette(0u, 6u, palettes);
    apply_view_attributes(p09_view_diag);
    move_bkg(0u, 0u);
    SHOW_BKG;
    DISPLAY_ON;
}

static void prepare_audio(void) {
    NR52_REG = 0x80u;
    NR50_REG = 0x77u;
    NR51_REG = 0xFFu;
}

void p09_audio_step(const E2State *state, const E5ClosedLoop *pred,
                    uint8_t em_bit, uint8_t muted) {
    uint16_t sum_x = 0u, sum_r = 0u, sum_e = 0u, sum_w = 0u;
    uint8_t i, max_r = 0u, mean_x, mean_r, mean_e, mean_w;
    uint16_t p1, p2, p3;
    uint8_t duty1, sweep1, vol1, vol2, vol4, shift4;
    volatile uint8_t *wave_ram = (volatile uint8_t *)0xFF30u;

    for (i = 0u; i < P09_CELLS; ++i) {
        const E2Cell *c = &state->cells[i];
        sum_x += c->signal;
        sum_r += c->charge;
        sum_e += c->energy;
        sum_w += c->w_left;
        if (c->charge > max_r) max_r = c->charge;
    }
    mean_x = (uint8_t)(sum_x >> 4);
    mean_r = (uint8_t)(sum_r >> 4);
    mean_e = (uint8_t)(sum_e >> 4);
    mean_w = (uint8_t)(sum_w >> 4);

    NR51_REG = muted ? 0x00u : 0xFFu;

    /* CH1: Pulse 1 — motor cell 8 + omega contingency timbre & sweep */
    p1 = 1024u + ((uint16_t)state->cells[8].signal << 2);
    if (p1 > 1980u) p1 = 1980u;
    duty1 = pred->omega == 0u ? 0x00u : (pred->omega < 128u ? 0x40u : 0x80u);
    sweep1 = pred->omega == 0u ? 0x00u : (uint8_t)(0x10u | (1u + (pred->omega >> 6)));
    vol1 = em_bit ? 10u : 4u;
    NR10_REG = sweep1;
    NR11_REG = (uint8_t)(duty1 | 0x20u);
    NR12_REG = (uint8_t)((vol1 << 4) | 0x01u);
    NR13_REG = (uint8_t)(p1 & 0xFFu);
    NR14_REG = (uint8_t)(0x80u | ((p1 >> 8) & 0x07u));

    /* CH2: Pulse 2 — mycelium w_L bias + metabolic energy volume */
    {
        int16_t bias = (int16_t)mean_w - 32;
        p2 = (uint16_t)(1408 + (bias << 3) + (bias << 2));
    }
    vol2 = (uint8_t)(mean_e >> 4);
    NR21_REG = 0x80u;
    NR22_REG = (uint8_t)(vol2 << 4);
    NR23_REG = (uint8_t)(p2 & 0xFFu);
    NR24_REG = (uint8_t)((vol2 ? 0x80u : 0x00u) | ((p2 >> 8) & 0x07u));

    /* CH3: Wave — living 16-cell ring waveform projected into Wave RAM */
    NR30_REG = 0x00u;
    for (i = 0u; i < P09_CELLS; ++i) {
        uint8_t nib = (uint8_t)(state->cells[i].signal >> 4);
        wave_ram[i] = (uint8_t)((nib << 4) | nib);
    }
    NR30_REG = 0x80u;
    NR31_REG = 0x00u;
    NR32_REG = mean_e < 32u ? 0x00u : (mean_e < 96u ? 0x60u : 0x40u);
    p3 = 1280u + ((uint16_t)mean_x << 1);
    NR33_REG = (uint8_t)(p3 & 0xFFu);
    NR34_REG = (uint8_t)(0x80u | ((p3 >> 8) & 0x07u));

    /* CH4: Noise — refractory charge grain */
    vol4 = mean_r >= 16u ? min_u8(12u, (uint8_t)(mean_r >> 3)) : 0u;
    shift4 = (uint8_t)(7u - (max_r >> 5));
    NR41_REG = 0x20u;
    NR42_REG = (uint8_t)((vol4 << 4) | 0x01u);
    NR43_REG = (uint8_t)((shift4 << 4) | 0x0Bu);
    NR44_REG = vol4 ? 0x80u : 0x00u;
}

void p09_render(const E2State *state, const E5ClosedLoop *pred, uint8_t diag) {
    uint8_t i;
    if (diag) {
        uint8_t row_x[P09_CELLS], row_r[P09_CELLS], row_e[P09_CELLS], row_w[P09_CELLS];
        for (i = 0u; i < P09_CELLS; ++i) {
            row_x[i] = (uint8_t)(1u + (state->cells[i].signal >> 5));
            row_r[i] = (uint8_t)(1u + (state->cells[i].charge >> 5));
            row_e[i] = (uint8_t)(1u + (state->cells[i].energy >> 5));
            row_w[i] = (uint8_t)(9u + ((uint8_t)(state->cells[i].w_left - P09_W_MIN) / 6u));
        }
        set_bkg_tiles(2u, 5u, P09_CELLS, 1u, row_x);
        set_bkg_tiles(2u, 7u, P09_CELLS, 1u, row_r);
        set_bkg_tiles(2u, 9u, P09_CELLS, 1u, row_e);
        set_bkg_tiles(2u, 11u, P09_CELLS, 1u, row_w);
    } else {
        uint8_t pal_buf[P09_CELLS];
        uint8_t halo_tile = pred->omega == 0u ? 0u : (uint8_t)(1u + (pred->omega >> 5));
        for (i = 0u; i < P09_CELLS; ++i) {
            const E2Cell *c = &state->cells[i];
            set_bkg_tile_xy(ring_x[i], ring_y[i], (uint8_t)(1u + (c->signal >> 5)));
            set_bkg_tile_xy(edge_x[i], edge_y[i], (uint8_t)(9u + ((uint8_t)(c->w_left - P09_W_MIN) / 6u)));
            pal_buf[i] = c->energy < 48u ? 4u : (c->charge >= 96u ? 1u : (c->energy >= 128u ? 2u : 0u));
        }
        for (i = 0u; i < 4u; ++i) {
            set_bkg_tile_xy(halo_x[i], halo_y[i], halo_tile);
        }
        VBK_REG = 1u;
        for (i = 0u; i < P09_CELLS; ++i) {
            set_bkg_tile_xy(ring_x[i], ring_y[i], pal_buf[i]);
        }
        VBK_REG = 0u;
    }
}

void main(void) {
    uint32_t rng_endo = (UINT32_C(801) * UINT32_C(0x9e3779b9)) ^ UINT32_C(0x11223344);
    uint8_t mark, current, previous, cursor = 0u;
    cpu_slow();
    disable_interrupts();
    p09_ready = 0u;
    p09_view_diag = 0u;
    p09_muted = 0u;
    run_boot_parity();
    e2_init(&p09_organism, p09_pool);
    e5_closed_loop_init(&p09_pred);
    clear_input();
    prepare_display();
    prepare_audio();
    p09_render(&p09_organism, &p09_pred, p09_view_diag);

    add_VBL(on_vblank);
    set_interrupts(VBL_IFLAG);
    enable_interrupts();
    vsync();
    previous = joypad();
    mark = p09_frames;
    p09_ready = 1u;

    for (;;) {
        uint8_t b = (uint8_t)((xorshift32(&rng_endo) >> 24) & 1u);
        uint8_t em, y_bit, regen;
        current = joypad();
        if ((current & J_SELECT) && !(previous & J_SELECT)) {
            p09_view_diag ^= 1u;
            apply_view_attributes(p09_view_diag);
        }
        if ((current & J_B) && !(previous & J_B)) {
            p09_muted ^= 1u;
        }
        previous = current;

        regen = (current & J_DOWN) ? 0u : 6u;
        clear_input();
        if (b) p09_input[8] = (uint8_t)(64u + (p09_pred.omega >> 2));
        if (p09_pred.prev_y) p09_input[0] = 128u;
        if (current & J_RIGHT) {
            p09_input[cursor] = 128u;
            cursor = (uint8_t)((cursor + 1u) & 15u);
        } else if (current & J_LEFT) {
            p09_input[cursor] = 128u;
            cursor = (uint8_t)((cursor + P09_CELLS - 1u) & 15u);
        }
        e2_step(&p09_organism, p09_input, p09_pool, p09_uptake);
        e2_env_apply(p09_pool, p09_uptake, regen);
        em = (uint8_t)(p09_organism.cells[8].signal >= P09_EM_THRESH);
        y_bit = (current & J_A) ? 1u : 0u;
        e5_closed_loop_step(&p09_pred, em, y_bit);
        p09_render(&p09_organism, &p09_pred, p09_view_diag);
        p09_audio_step(&p09_organism, &p09_pred, em, p09_muted);

        while ((uint8_t)(p09_frames - mark) < 6u) vsync();
        mark = (uint8_t)(mark + 6u);
    }
}
#else
int main(int argc, char **argv) {
    FILE *out;
    if (argc != 2 || (out = fopen(argv[1], "wb")) == NULL) return 1;
    run_boot_parity();
    if (fwrite(p09_parity_buf, 1, P09_PARITY_BYTES, out) != P09_PARITY_BYTES) return 1;
    return fclose(out) == 0 ? 0 : 1;
}
#endif
