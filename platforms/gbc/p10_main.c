#define EVE_STORAGE_VERSION 2u
#define EVE_STORAGE_PAYLOAD_LEN 148u

#include <stdint.h>
#include <gb/gb.h>
#include <gb/cgb.h>
#include "storage.h"

#define P10_CELLS 16u
#define P10_POOL_MAX 64u
#define P10_UPTAKE_CAP 12u
#define P10_BASAL_COST 2u
#define P10_W_MIN 8u
#define P10_W_MAX 56u
#define P10_W_INIT 32u
#define P10_LAGS 8u
#define P10_EM_THRESH 84u
#define P10_M_ON 1536u
#define P10_M_OFF 768u
#define P10_K 16u
#define P10_LAG_NONE 0xFFu
#define P10_ERR_INIT 16384u
#define P10_SRAM_ADDR ((uint8_t *)0xA000u)

typedef struct {
    uint8_t signal;
    uint8_t charge;
    uint8_t energy;
    uint8_t w_left;
} E2Cell;

typedef struct {
    E2Cell cells[P10_CELLS];
    uint32_t tick;
} E2State;

typedef struct {
    uint8_t base[2];
    uint8_t tables[P10_LAGS][4];
    uint16_t err_ewma[1u + P10_LAGS];
    uint8_t em_hist;
    uint8_t prev_y;
    uint8_t best_lag;
    uint8_t cand_lag;
    uint8_t active_lag;
    uint8_t lock_streak;
    uint8_t omega;
} E5ClosedLoop;

E2State p10_organism;
E5ClosedLoop p10_pred;
uint8_t p10_pool[P10_CELLS];
uint32_t p10_rng_endo;
EveStorageMeta p10_meta;
volatile uint8_t p10_ready;
volatile uint8_t p10_frames;
volatile uint8_t p10_latched;
volatile uint8_t p10_save_count;
uint8_t p10_view_diag;
uint8_t p10_muted;

static uint8_t p10_input[P10_CELLS];
static uint8_t p10_uptake[P10_CELLS];
static uint8_t p10_payload[EVE_STORAGE_PAYLOAD_LEN];
static uint8_t p10_wave_cache[P10_CELLS];
static uint8_t p10_wave_valid;
static uint8_t p10_ch2_idx;
static uint8_t p10_ch2_vol;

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

static void put_u16(uint8_t *dst, uint16_t v) {
    dst[0] = (uint8_t)v;
    dst[1] = (uint8_t)(v >> 8);
}

static uint16_t get_u16(const uint8_t *src) {
    return (uint16_t)src[0] | ((uint16_t)src[1] << 8);
}

static void put_u32(uint8_t *dst, uint32_t v) {
    dst[0] = (uint8_t)v;
    dst[1] = (uint8_t)(v >> 8);
    dst[2] = (uint8_t)(v >> 16);
    dst[3] = (uint8_t)(v >> 24);
}

static uint32_t get_u32(const uint8_t *src) {
    return (uint32_t)src[0]
         | ((uint32_t)src[1] << 8)
         | ((uint32_t)src[2] << 16)
         | ((uint32_t)src[3] << 24);
}

static void p10_cold_init(void) {
    uint8_t i, k;
    p10_organism.tick = 0u;
    for (i = 0u; i < P10_CELLS; ++i) {
        p10_organism.cells[i].signal = 64u;
        p10_organism.cells[i].charge = 0u;
        p10_organism.cells[i].energy = 128u;
        p10_organism.cells[i].w_left = P10_W_INIT;
        p10_pool[i] = 32u;
    }
    p10_pred.base[0] = p10_pred.base[1] = 128u;
    p10_pred.err_ewma[0] = P10_ERR_INIT;
    for (i = 0u; i < P10_LAGS; ++i) {
        p10_pred.err_ewma[i + 1u] = P10_ERR_INIT;
        for (k = 0u; k < 4u; ++k) p10_pred.tables[i][k] = 128u;
    }
    p10_pred.em_hist = 0u;
    p10_pred.prev_y = 0u;
    p10_pred.best_lag = 0u;
    p10_pred.cand_lag = 0u;
    p10_pred.active_lag = P10_LAG_NONE;
    p10_pred.lock_streak = 0u;
    p10_pred.omega = 0u;
    p10_rng_endo = (UINT32_C(801) * UINT32_C(0x9e3779b9)) ^ UINT32_C(0x11223344);
}

static void p10_pack_payload(uint8_t out[EVE_STORAGE_PAYLOAD_LEN]) {
    uint8_t i, k, *p = out;
    for (i = 0u; i < P10_CELLS; ++i) {
        *p++ = p10_organism.cells[i].signal;
        *p++ = p10_organism.cells[i].charge;
        *p++ = p10_organism.cells[i].energy;
        *p++ = p10_organism.cells[i].w_left;
    }
    for (i = 0u; i < P10_CELLS; ++i) *p++ = p10_pool[i];
    *p++ = p10_pred.base[0];
    *p++ = p10_pred.base[1];
    for (i = 0u; i < P10_LAGS; ++i) {
        for (k = 0u; k < 4u; ++k) *p++ = p10_pred.tables[i][k];
    }
    for (i = 0u; i <= P10_LAGS; ++i) {
        put_u16(p, p10_pred.err_ewma[i]);
        p += 2;
    }
    *p++ = p10_pred.em_hist;
    *p++ = p10_pred.prev_y;
    *p++ = p10_pred.best_lag;
    *p++ = p10_pred.cand_lag;
    *p++ = p10_pred.active_lag;
    *p++ = p10_pred.lock_streak;
    *p++ = p10_pred.omega;
    *p++ = 0u;
    put_u32(p, p10_organism.tick);
    p += 4;
    put_u32(p, p10_rng_endo);
}

static void p10_unpack_payload(const uint8_t in[EVE_STORAGE_PAYLOAD_LEN]) {
    uint8_t i, k;
    const uint8_t *p = in;
    for (i = 0u; i < P10_CELLS; ++i) {
        p10_organism.cells[i].signal = *p++;
        p10_organism.cells[i].charge = *p++;
        p10_organism.cells[i].energy = *p++;
        p10_organism.cells[i].w_left = *p++;
    }
    for (i = 0u; i < P10_CELLS; ++i) p10_pool[i] = *p++;
    p10_pred.base[0] = *p++;
    p10_pred.base[1] = *p++;
    for (i = 0u; i < P10_LAGS; ++i) {
        for (k = 0u; k < 4u; ++k) p10_pred.tables[i][k] = *p++;
    }
    for (i = 0u; i <= P10_LAGS; ++i) {
        p10_pred.err_ewma[i] = get_u16(p);
        p += 2;
    }
    p10_pred.em_hist = *p++;
    p10_pred.prev_y = *p++;
    p10_pred.best_lag = *p++;
    p10_pred.cand_lag = *p++;
    p10_pred.active_lag = *p++;
    p10_pred.lock_streak = *p++;
    p10_pred.omega = *p++;
    ++p; /* reserved */
    p10_organism.tick = get_u32(p);
    p += 4;
    p10_rng_endo = get_u32(p);
}

void p10_load_state(void) {
    EveBootStatus st;
    ENABLE_RAM;
    st = eve_storage_load(P10_SRAM_ADDR, p10_payload, &p10_meta);
    DISABLE_RAM;
    if (st == EVE_BOOT_COLD_INIT) {
        p10_cold_init();
    } else {
        p10_unpack_payload(p10_payload);
    }
}

void p10_save_state(void) {
    uint8_t ok;
    p10_pack_payload(p10_payload);
    ENABLE_RAM;
    ok = eve_storage_save(P10_SRAM_ADDR, p10_payload, &p10_meta);
    DISABLE_RAM;
    if (ok) ++p10_save_count;
}

void e2_step(E2State *state, const uint8_t input[P10_CELLS],
             const uint8_t resource[P10_CELLS], uint8_t uptake_out[P10_CELLS]) {
    E2Cell next[P10_CELLS];
    uint8_t i;
    for (i = 0u; i < P10_CELLS; ++i) {
        const E2Cell *cell = &state->cells[i];
        uint8_t demand = 0u;
        uint8_t room = (uint8_t)(255u - cell->energy);
        uint8_t uptake, e_mid, c_basal, e_avail, x_next, c_act, w_next;
        uint8_t left = (uint8_t)((i + P10_CELLS - 1u) & 15u);
        uint8_t right = (uint8_t)((i + 1u) & 15u);
        uint8_t x_l = state->cells[left].signal;
        uint8_t x_r = state->cells[right].signal;

        if (cell->signal > 0u) {
            demand = min_u8(P10_UPTAKE_CAP, (uint8_t)((cell->signal >> 4) + 4u));
        }
        uptake = min_u8(demand, min_u8(resource[i], room));
        e_mid = (uint8_t)(cell->energy + uptake);
        c_basal = min_u8(e_mid, P10_BASAL_COST);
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
            if ((uint16_t)x_l >= (uint16_t)x_r + 8u && w_next < P10_W_MAX) {
                ++w_next;
            } else if ((uint16_t)x_r >= (uint16_t)x_l + 8u && w_next > P10_W_MIN) {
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
    for (i = 0u; i < P10_CELLS; ++i) state->cells[i] = next[i];
    state->tick += UINT32_C(1);
}

void e2_env_apply(uint8_t pool[P10_CELLS], const uint8_t uptake[P10_CELLS],
                  uint8_t regen) {
    uint8_t i;
    for (i = 0u; i < P10_CELLS; ++i) {
        uint8_t after = (uint8_t)(pool[i] - uptake[i]);
        uint8_t add = min_u8(regen, (uint8_t)(P10_POOL_MAX - after));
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

    for (i = 0u; i < P10_LAGS; ++i) {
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

    if (pred->active_lag == P10_LAG_NONE) {
        if (gap >= P10_M_ON) {
            if (pred->lock_streak > 0u && pred->cand_lag == best_i) {
                ++pred->lock_streak;
            } else {
                pred->cand_lag = best_i;
                pred->lock_streak = 1u;
            }
            if (pred->lock_streak >= P10_K) {
                pred->active_lag = best_i;
                pred->lock_streak = 0u;
            }
        } else {
            pred->lock_streak = 0u;
        }
    } else {
        uint16_t act_err = pred->err_ewma[1u + pred->active_lag];
        if (pred->err_ewma[0] <= act_err ||
            (uint16_t)(pred->err_ewma[0] - act_err) <= P10_M_OFF) {
            pred->active_lag = P10_LAG_NONE;
            pred->lock_streak = 0u;
        } else if (best_i != pred->active_lag && gap >= P10_M_ON) {
            if (pred->lock_streak > 0u && pred->cand_lag == best_i) {
                ++pred->lock_streak;
            } else {
                pred->cand_lag = best_i;
                pred->lock_streak = 1u;
            }
            if (pred->lock_streak >= P10_K) {
                pred->active_lag = best_i;
                pred->lock_streak = 0u;
            }
        } else {
            pred->lock_streak = 0u;
        }
    }

    if (pred->active_lag == P10_LAG_NONE) {
        pred->omega = 0u;
    } else {
        uint16_t act_err = pred->err_ewma[1u + pred->active_lag];
        uint16_t gap_act = pred->err_ewma[0] > act_err
                         ? (uint16_t)(pred->err_ewma[0] - act_err)
                         : 0u;
        uint16_t above = gap_act > P10_M_OFF ? (uint16_t)(gap_act - P10_M_OFF) : 0u;
        uint16_t scaled = (uint16_t)(above >> 4);
        pred->omega = scaled > 255u ? 255u : (uint8_t)scaled;
    }
    pred->prev_y = y_bit;
}

static void on_vblank(void) {
    ++p10_frames;
    p10_latched |= joypad();
}

/* C minor pentatonic (C3..C6) 11-bit GBC APU periods */
static const uint16_t scale_p[16] = {
    1046u, 1205u, 1297u, 1379u, 1486u,
    1547u, 1627u, 1673u, 1714u, 1767u,
    1797u, 1837u, 1860u, 1881u, 1907u, 1923u
};

static const palette_color_t palettes[24] = {
    RGB(3, 3, 5), RGB(16, 10, 2), RGB(26, 18, 4), RGB(31, 27, 10),
    RGB(3, 3, 5), RGB(12, 5, 16), RGB(22, 10, 26), RGB(30, 18, 31),
    RGB(3, 3, 5), RGB(4, 14, 8), RGB(8, 24, 12), RGB(16, 31, 18),
    RGB(3, 3, 5), RGB(28, 8, 8), RGB(8, 22, 30), RGB(26, 26, 28),
    RGB(3, 3, 5), RGB(5, 7, 12), RGB(8, 11, 18), RGB(12, 16, 24),
    RGB(3, 3, 5), RGB(6, 18, 22), RGB(14, 27, 30), RGB(28, 31, 31)
};

static const uint8_t ring_x[P10_CELLS] = {
    9u, 11u, 13u, 13u, 13u, 13u, 13u, 11u,
    9u,  7u,  5u,  5u,  5u,  5u,  5u,  7u
};
static const uint8_t ring_y[P10_CELLS] = {
    4u,  4u,  4u,  6u,  8u, 10u, 12u, 12u,
    12u, 12u, 12u, 10u,  8u,  6u,  4u,  4u
};
static const uint8_t edge_x[P10_CELLS] = {
    10u, 12u, 13u, 13u, 13u, 13u, 12u, 10u,
     8u,  6u,  5u,  5u,  5u,  5u,  6u,  8u
};
static const uint8_t edge_y[P10_CELLS] = {
     4u,  4u,  5u,  7u,  9u, 11u, 12u, 12u,
    12u, 12u, 11u,  9u,  7u,  5u,  4u,  4u
};
static const uint8_t halo_x[4] = { 9u, 9u, 9u, 9u };
static const uint8_t halo_y[4] = { 2u, 5u, 11u, 14u };

static void apply_view_attributes(uint8_t diag) {
    uint8_t i, attr;
    VBK_REG = 1u;
    fill_bkg_rect(0u, 0u, 20u, 18u, 0u);
    fill_bkg_rect(18u, 2u, 1u, 1u, 2u); /* save indicator */
    if (diag) {
        fill_bkg_rect(2u, 5u, P10_CELLS, 1u, 0u);
        fill_bkg_rect(2u, 7u, P10_CELLS, 1u, 1u);
        fill_bkg_rect(2u, 9u, P10_CELLS, 1u, 2u);
        fill_bkg_rect(2u, 11u, P10_CELLS, 1u, 3u);
    } else {
        attr = 3u;
        for (i = 0u; i < P10_CELLS; ++i) {
            set_bkg_tile_xy(edge_x[i], edge_y[i], attr);
        }
        attr = 5u;
        for (i = 0u; i < 4u; ++i) {
            set_bkg_tile_xy(halo_x[i], halo_y[i], attr);
        }
        set_bkg_tile_xy(9u, 13u, 0u); /* motor em_t indicator */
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
    apply_view_attributes(p10_view_diag);
    move_bkg(0u, 0u);
    SHOW_BKG;
    DISPLAY_ON;
}

static void prepare_audio(void) {
    NR52_REG = 0x80u;
    NR50_REG = 0x77u;
    NR51_REG = 0xFFu;
    p10_wave_valid = 0u;
    p10_ch2_idx = 0xFFu;
    p10_ch2_vol = 0xFFu;
}

void p10_audio_step(const E2State *state, const E5ClosedLoop *pred,
                    uint8_t em_bit, uint8_t muted) {
    uint16_t sum_x = 0u, sum_r = 0u, sum_e = 0u, sum_w = 0u;
    uint8_t i, max_r = 0u, mean_x, mean_r, mean_e, mean_w;
    uint8_t wave_changed = (uint8_t)(!p10_wave_valid);
    uint16_t p1, p2, p3;
    uint8_t duty1, sweep1, idx2, vol2, vol4, shift4;
    volatile uint8_t *wave_ram = (volatile uint8_t *)0xFF30u;

    for (i = 0u; i < P10_CELLS; ++i) {
        const E2Cell *c = &state->cells[i];
        uint8_t nib = (uint8_t)(c->signal >> 4);
        uint8_t wb = (uint8_t)((nib << 4) | nib);
        sum_x += c->signal;
        sum_r += c->charge;
        sum_e += c->energy;
        sum_w += c->w_left;
        if (c->charge > max_r) max_r = c->charge;
        if (p10_wave_cache[i] != wb) {
            p10_wave_cache[i] = wb;
            wave_changed = 1u;
        }
    }
    mean_x = (uint8_t)(sum_x >> 4);
    mean_r = (uint8_t)(sum_r >> 4);
    mean_e = (uint8_t)(sum_e >> 4);
    mean_w = (uint8_t)(sum_w >> 4);

    NR51_REG = muted ? 0x00u : 0xFFu;

    /* CH1: Pulse 1 — harmonic motor voice articulated on em_bit == 1 */
    p1 = scale_p[state->cells[8].signal >> 4];
    duty1 = pred->omega == 0u ? 0x00u : (pred->omega < 128u ? 0x40u : 0x80u);
    sweep1 = pred->omega == 0u ? 0x00u : (uint8_t)(0x10u | (1u + (pred->omega >> 6)));
    NR10_REG = sweep1;
    NR11_REG = (uint8_t)(duty1 | 0x20u);
    if (em_bit) {
        NR12_REG = 0xA2u; /* vol 10, gentle decay 2 */
        NR13_REG = (uint8_t)(p1 & 0xFFu);
        NR14_REG = (uint8_t)(0x80u | ((p1 >> 8) & 0x07u));
    }

    /* CH2: Pulse 2 — smooth harmonic mycelium pad (re-trigger only on pitch/vol change) */
    {
        int16_t step = 5 + (((int16_t)mean_w - 32) / 3);
        if (step < 0) step = 0;
        if (step > 15) step = 15;
        idx2 = (uint8_t)step;
    }
    vol2 = (uint8_t)(mean_e >> 5); /* 0..7 */
    if (idx2 != p10_ch2_idx || vol2 != p10_ch2_vol) {
        p10_ch2_idx = idx2;
        p10_ch2_vol = vol2;
        p2 = scale_p[idx2];
        NR21_REG = 0x80u;
        NR22_REG = (uint8_t)(vol2 << 4);
        NR23_REG = (uint8_t)(p2 & 0xFFu);
        NR24_REG = (uint8_t)((vol2 ? 0x80u : 0x00u) | ((p2 >> 8) & 0x07u));
    }

    /* CH3: Wave — harmonic bass octave + living ring waveform (write only on change) */
    p3 = scale_p[mean_x >> 4];
    if (wave_changed) {
        NR30_REG = 0x00u;
        for (i = 0u; i < P10_CELLS; ++i) wave_ram[i] = p10_wave_cache[i];
        NR30_REG = 0x80u;
        NR31_REG = 0x00u;
        NR32_REG = mean_e < 32u ? 0x00u : (mean_e < 96u ? 0x60u : 0x40u);
        NR33_REG = (uint8_t)(p3 & 0xFFu);
        NR34_REG = (uint8_t)(0x80u | ((p3 >> 8) & 0x07u));
        p10_wave_valid = 1u;
    } else {
        NR32_REG = mean_e < 32u ? 0x00u : (mean_e < 96u ? 0x60u : 0x40u);
        NR33_REG = (uint8_t)(p3 & 0xFFu);
        NR34_REG = (uint8_t)((p3 >> 8) & 0x07u);
    }

    /* CH4: Noise — soft refractory grain */
    vol4 = mean_r >= 24u ? min_u8(8u, (uint8_t)(mean_r >> 4)) : 0u;
    shift4 = (uint8_t)(7u - (max_r >> 5));
    NR41_REG = 0x20u;
    NR42_REG = (uint8_t)((vol4 << 4) | 0x01u);
    NR43_REG = (uint8_t)((shift4 << 4) | 0x0Bu);
    NR44_REG = vol4 ? 0x80u : 0x00u;
}

void p10_render(const E2State *state, const E5ClosedLoop *pred,
                uint8_t em_bit, uint8_t diag) {
    uint8_t i;
    if (diag) {
        uint8_t row_x[P10_CELLS], row_r[P10_CELLS], row_e[P10_CELLS], row_w[P10_CELLS];
        for (i = 0u; i < P10_CELLS; ++i) {
            row_x[i] = (uint8_t)(1u + (state->cells[i].signal >> 5));
            row_r[i] = (uint8_t)(1u + (state->cells[i].charge >> 5));
            row_e[i] = (uint8_t)(1u + (state->cells[i].energy >> 5));
            row_w[i] = (uint8_t)(9u + ((uint8_t)(state->cells[i].w_left - P10_W_MIN) / 6u));
        }
        set_bkg_tiles(2u, 5u, P10_CELLS, 1u, row_x);
        set_bkg_tiles(2u, 7u, P10_CELLS, 1u, row_r);
        set_bkg_tiles(2u, 9u, P10_CELLS, 1u, row_e);
        set_bkg_tiles(2u, 11u, P10_CELLS, 1u, row_w);
    } else {
        uint8_t pal_buf[P10_CELLS];
        uint8_t halo_tile = pred->omega == 0u ? 0u : (uint8_t)(1u + (pred->omega >> 5));
        for (i = 0u; i < P10_CELLS; ++i) {
            const E2Cell *c = &state->cells[i];
            set_bkg_tile_xy(ring_x[i], ring_y[i], (uint8_t)(1u + (c->signal >> 5)));
            set_bkg_tile_xy(edge_x[i], edge_y[i], (uint8_t)(9u + ((uint8_t)(c->w_left - P10_W_MIN) / 6u)));
            pal_buf[i] = c->energy < 48u ? 4u : (c->charge >= 96u ? 1u : (c->energy >= 128u ? 2u : 0u));
        }
        for (i = 0u; i < 4u; ++i) {
            set_bkg_tile_xy(halo_x[i], halo_y[i], halo_tile);
        }
        set_bkg_tile_xy(9u, 13u, em_bit ? 4u : 0u);
        VBK_REG = 1u;
        for (i = 0u; i < P10_CELLS; ++i) {
            set_bkg_tile_xy(ring_x[i], ring_y[i], pal_buf[i]);
        }
        VBK_REG = 0u;
    }
}

void main(void) {
    uint8_t mark, current, previous, cursor = 0u, blink = 0u, i;
    cpu_slow();
    disable_interrupts();
    p10_ready = 0u;
    p10_latched = 0u;
    p10_save_count = 0u;
    p10_view_diag = 0u;
    p10_muted = 0u;
    p10_load_state();
    prepare_display();
    prepare_audio();
    p10_render(&p10_organism, &p10_pred, 0u, p10_view_diag);

    add_VBL(on_vblank);
    set_interrupts(VBL_IFLAG);
    enable_interrupts();
    vsync();
    previous = joypad();
    p10_latched = 0u;
    mark = p10_frames;
    p10_ready = 1u;

    for (;;) {
        uint8_t held = joypad();
        uint8_t em = 0u, y_bit, regen, save_req = 0u;
        current = (uint8_t)(held | p10_latched);
        p10_latched = 0u;

        if ((current & J_START) && !(previous & J_START)) save_req = 1u;
        if ((current & J_SELECT) && !(previous & J_SELECT)) {
            p10_view_diag ^= 1u;
            apply_view_attributes(p10_view_diag);
        }
        if ((current & J_B) && !(previous & J_B)) {
            p10_muted ^= 1u;
        }
        previous = current;

        if (save_req) {
            p10_save_state();
            blink = 2u;
        } else {
            uint8_t b = (uint8_t)((xorshift32(&p10_rng_endo) >> 24) & 1u);
            regen = (held & J_DOWN) ? 0u : 6u;
            for (i = 0u; i < P10_CELLS; ++i) p10_input[i] = 0u;
            if (b) p10_input[8] = (uint8_t)(64u + (p10_pred.omega >> 2));
            if (p10_pred.prev_y) p10_input[0] = 128u;
            if (held & J_RIGHT) {
                p10_input[cursor] = 128u;
                cursor = (uint8_t)((cursor + 1u) & 15u);
            } else if (held & J_LEFT) {
                p10_input[cursor] = 128u;
                cursor = (uint8_t)((cursor + P10_CELLS - 1u) & 15u);
            }
            e2_step(&p10_organism, p10_input, p10_pool, p10_uptake);
            e2_env_apply(p10_pool, p10_uptake, regen);
            em = (uint8_t)(p10_organism.cells[8].signal >= P10_EM_THRESH);
            y_bit = (current & J_A) ? 1u : 0u;
            e5_closed_loop_step(&p10_pred, em, y_bit);
            p10_render(&p10_organism, &p10_pred, em, p10_view_diag);
            p10_audio_step(&p10_organism, &p10_pred, em, p10_muted);
        }

        set_bkg_tile_xy(18u, 2u, blink ? 8u : 0u);
        if (blink) --blink;

        while ((uint8_t)(p10_frames - mark) < 6u) vsync();
        mark = (uint8_t)(mark + 6u);
    }
}
