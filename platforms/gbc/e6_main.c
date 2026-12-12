#include <stdint.h>
#include <gb/gb.h>
#include <gb/cgb.h>
#include "storage.h"

#define E6_CELLS 16u
#define E6_POOL_MAX 64u
#define E6_UPTAKE_CAP 12u
#define E6_BASAL_COST 2u
#define E6_W_MIN 8u
#define E6_W_MAX 56u
#define E6_W_INIT 32u
#define E6_LAGS 8u
#define E6_EM_THRESH 84u
#define E6_SRAM_ADDR ((uint8_t *)0xA000u)

typedef struct {
    uint8_t signal;
    uint8_t charge;
    uint8_t energy;
    uint8_t w_left;
} E2Cell;

typedef struct {
    E2Cell cells[E6_CELLS];
    uint32_t tick;
} E2State;

typedef struct {
    uint8_t base[2];
    uint8_t tables[E6_LAGS][4];
    uint32_t errors[1u + E6_LAGS];
    uint8_t em_hist;
    uint8_t prev_y;
    uint8_t best_lag;
} E5Online;

E2State e6_organism;
E5Online e6_pred;
uint8_t e6_pool[E6_CELLS];
uint32_t e6_rng_endo;
EveStorageMeta e6_meta;
volatile uint8_t e6_ready;
volatile uint8_t e6_frames;
volatile uint8_t e6_save_count;

static uint8_t e6_input[E6_CELLS];
static uint8_t e6_uptake[E6_CELLS];
static uint8_t e6_payload[EVE_STORAGE_PAYLOAD_LEN];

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

static void e6_cold_init(void) {
    uint8_t i, k;
    e6_organism.tick = 0u;
    for (i = 0u; i < E6_CELLS; ++i) {
        e6_organism.cells[i].signal = 64u;
        e6_organism.cells[i].charge = 0u;
        e6_organism.cells[i].energy = 128u;
        e6_organism.cells[i].w_left = E6_W_INIT;
        e6_pool[i] = 32u;
    }
    e6_pred.base[0] = e6_pred.base[1] = 128u;
    e6_pred.errors[0] = 0u;
    for (i = 0u; i < E6_LAGS; ++i) {
        e6_pred.errors[i + 1u] = 0u;
        for (k = 0u; k < 4u; ++k) e6_pred.tables[i][k] = 128u;
    }
    e6_pred.em_hist = 0u;
    e6_pred.prev_y = 0u;
    e6_pred.best_lag = 0u;
    e6_rng_endo = (UINT32_C(701) * UINT32_C(0x9e3779b9)) ^ UINT32_C(0x11223344);
}

static void e6_pack_payload(uint8_t out[EVE_STORAGE_PAYLOAD_LEN]) {
    uint8_t i, k, *p = out;
    for (i = 0u; i < E6_CELLS; ++i) {
        *p++ = e6_organism.cells[i].signal;
        *p++ = e6_organism.cells[i].charge;
        *p++ = e6_organism.cells[i].energy;
        *p++ = e6_organism.cells[i].w_left;
    }
    for (i = 0u; i < E6_CELLS; ++i) *p++ = e6_pool[i];
    *p++ = e6_pred.base[0];
    *p++ = e6_pred.base[1];
    for (i = 0u; i < E6_LAGS; ++i) {
        for (k = 0u; k < 4u; ++k) *p++ = e6_pred.tables[i][k];
    }
    for (i = 0u; i <= E6_LAGS; ++i) {
        put_u32(p, e6_pred.errors[i]);
        p += 4;
    }
    *p++ = e6_pred.em_hist;
    *p++ = e6_pred.prev_y;
    *p++ = e6_pred.best_lag;
    *p++ = 0u;
    put_u32(p, e6_organism.tick);
    p += 4;
    put_u32(p, e6_rng_endo);
}

static void e6_unpack_payload(const uint8_t in[EVE_STORAGE_PAYLOAD_LEN]) {
    uint8_t i, k;
    const uint8_t *p = in;
    for (i = 0u; i < E6_CELLS; ++i) {
        e6_organism.cells[i].signal = *p++;
        e6_organism.cells[i].charge = *p++;
        e6_organism.cells[i].energy = *p++;
        e6_organism.cells[i].w_left = *p++;
    }
    for (i = 0u; i < E6_CELLS; ++i) e6_pool[i] = *p++;
    e6_pred.base[0] = *p++;
    e6_pred.base[1] = *p++;
    for (i = 0u; i < E6_LAGS; ++i) {
        for (k = 0u; k < 4u; ++k) e6_pred.tables[i][k] = *p++;
    }
    for (i = 0u; i <= E6_LAGS; ++i) {
        e6_pred.errors[i] = get_u32(p);
        p += 4;
    }
    e6_pred.em_hist = *p++;
    e6_pred.prev_y = *p++;
    e6_pred.best_lag = *p++;
    ++p; /* reserved */
    e6_organism.tick = get_u32(p);
    p += 4;
    e6_rng_endo = get_u32(p);
}

void e6_load_state(void) {
    EveBootStatus st;
    ENABLE_RAM;
    st = eve_storage_load(E6_SRAM_ADDR, e6_payload, &e6_meta);
    DISABLE_RAM;
    if (st == EVE_BOOT_COLD_INIT) {
        e6_cold_init();
    } else {
        e6_unpack_payload(e6_payload);
    }
}

void e6_save_state(void) {
    uint8_t ok;
    e6_pack_payload(e6_payload);
    ENABLE_RAM;
    ok = eve_storage_save(E6_SRAM_ADDR, e6_payload, &e6_meta);
    DISABLE_RAM;
    if (ok) ++e6_save_count;
}

void e2_step(E2State *state, const uint8_t input[E6_CELLS],
             const uint8_t resource[E6_CELLS], uint8_t uptake_out[E6_CELLS]) {
    E2Cell next[E6_CELLS];
    uint8_t i;
    for (i = 0u; i < E6_CELLS; ++i) {
        const E2Cell *cell = &state->cells[i];
        uint8_t demand = 0u;
        uint8_t room = (uint8_t)(255u - cell->energy);
        uint8_t uptake, e_mid, c_basal, e_avail, x_next, c_act, w_next;
        uint8_t left = (uint8_t)((i + E6_CELLS - 1u) & 15u);
        uint8_t right = (uint8_t)((i + 1u) & 15u);
        uint8_t x_l = state->cells[left].signal;
        uint8_t x_r = state->cells[right].signal;

        if (cell->signal > 0u) {
            demand = min_u8(E6_UPTAKE_CAP, (uint8_t)((cell->signal >> 4) + 4u));
        }
        uptake = min_u8(demand, min_u8(resource[i], room));
        e_mid = (uint8_t)(cell->energy + uptake);
        c_basal = min_u8(e_mid, E6_BASAL_COST);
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
            if ((uint16_t)x_l >= (uint16_t)x_r + 8u && w_next < E6_W_MAX) {
                ++w_next;
            } else if ((uint16_t)x_r >= (uint16_t)x_l + 8u && w_next > E6_W_MIN) {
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
    for (i = 0u; i < E6_CELLS; ++i) state->cells[i] = next[i];
    state->tick += UINT32_C(1);
}

void e2_env_apply(uint8_t pool[E6_CELLS], const uint8_t uptake[E6_CELLS],
                  uint8_t regen) {
    uint8_t i;
    for (i = 0u; i < E6_CELLS; ++i) {
        uint8_t after = (uint8_t)(pool[i] - uptake[i]);
        uint8_t add = min_u8(regen, (uint8_t)(E6_POOL_MAX - after));
        pool[i] = (uint8_t)(after + add);
    }
}

void e5_online_step(E5Online *pred, uint8_t em_bit, uint8_t y_bit) {
    uint8_t i, y255 = y_bit ? 255u : 0u;
    uint8_t py = pred->prev_y;
    uint8_t hist = (uint8_t)((pred->em_hist << 1) | (em_bit & 1u));
    uint32_t best = UINT32_MAX;
    uint8_t best_i = 0u;

    pred->em_hist = hist;
    pred->errors[0] += brier_err(pred->base[py], y255);
    pred->base[py] = ewma_upd(pred->base[py], y255);

    for (i = 0u; i < E6_LAGS; ++i) {
        uint8_t k = (uint8_t)((py << 1) | ((hist >> i) & 1u));
        uint32_t err;
        pred->errors[i + 1u] += brier_err(pred->tables[i][k], y255);
        pred->tables[i][k] = ewma_upd(pred->tables[i][k], y255);
        err = pred->errors[i + 1u];
        if (err < best) {
            best = err;
            best_i = i;
        }
    }
    pred->best_lag = best_i;
    pred->prev_y = y_bit;
}

static void on_vblank(void) {
    ++e6_frames;
}

static const palette_color_t palettes[16] = {
    RGB(3, 3, 5), RGB(16, 10, 2), RGB(26, 18, 4), RGB(31, 27, 10),
    RGB(3, 3, 5), RGB(12, 5, 16), RGB(22, 10, 26), RGB(30, 18, 31),
    RGB(3, 3, 5), RGB(4, 14, 8), RGB(8, 24, 12), RGB(16, 31, 18),
    RGB(3, 3, 5), RGB(28, 8, 8), RGB(8, 22, 30), RGB(26, 26, 28)
};

static void prepare_display(void) {
    uint8_t tile[16];
    uint8_t level, row, idx;
    DISPLAY_OFF;
    VBK_REG = 1u;
    fill_bkg_rect(0u, 0u, 20u, 18u, 0u);
    fill_bkg_rect(2u, 5u, E6_CELLS, 1u, 0u);
    fill_bkg_rect(2u, 7u, E6_CELLS, 1u, 1u);
    fill_bkg_rect(2u, 9u, E6_CELLS, 1u, 2u);
    fill_bkg_rect(2u, 11u, E6_CELLS, 1u, 3u);
    fill_bkg_rect(18u, 2u, 1u, 1u, 2u); /* discrete save indicator */
    VBK_REG = 0u;
    fill_bkg_rect(0u, 0u, 20u, 18u, 0u);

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

    set_bkg_palette(0u, 4u, palettes);
    move_bkg(0u, 0u);
    SHOW_BKG;
    DISPLAY_ON;
}

void e2_render(const E2State *state) {
    uint8_t row_x[E6_CELLS], row_r[E6_CELLS], row_e[E6_CELLS], row_w[E6_CELLS];
    uint8_t i;
    for (i = 0u; i < E6_CELLS; ++i) {
        row_x[i] = (uint8_t)(1u + (state->cells[i].signal >> 5));
        row_r[i] = (uint8_t)(1u + (state->cells[i].charge >> 5));
        row_e[i] = (uint8_t)(1u + (state->cells[i].energy >> 5));
        row_w[i] = (uint8_t)(9u + ((uint8_t)(state->cells[i].w_left - E6_W_MIN) / 6u));
    }
    set_bkg_tiles(2u, 5u, E6_CELLS, 1u, row_x);
    set_bkg_tiles(2u, 7u, E6_CELLS, 1u, row_r);
    set_bkg_tiles(2u, 9u, E6_CELLS, 1u, row_e);
    set_bkg_tiles(2u, 11u, E6_CELLS, 1u, row_w);
}

void main(void) {
    uint8_t mark, current, previous, cursor = 0u, blink = 0u, i;
    cpu_slow();
    disable_interrupts();
    e6_ready = 0u;
    e6_save_count = 0u;
    e6_load_state();
    prepare_display();
    e2_render(&e6_organism);

    add_VBL(on_vblank);
    set_interrupts(VBL_IFLAG);
    enable_interrupts();
    vsync();
    previous = joypad();
    mark = e6_frames;
    e6_ready = 1u;

    for (;;) {
        uint8_t b = (uint8_t)((xorshift32(&e6_rng_endo) >> 24) & 1u);
        uint8_t em, y_bit, regen, save_req = 0u;
        current = joypad();
        if ((current & J_START) && !(previous & J_START)) save_req = 1u;
        previous = current;

        if (save_req) {
            e6_save_state();
            blink = 2u;
        } else {
            regen = (current & J_DOWN) ? 0u : 6u;
            for (i = 0u; i < E6_CELLS; ++i) e6_input[i] = 0u;
            if (b) e6_input[8] = 64u;
            if (e6_pred.prev_y) e6_input[0] = 128u;
            if (current & J_RIGHT) {
                e6_input[cursor] = 128u;
                cursor = (uint8_t)((cursor + 1u) & 15u);
            } else if (current & J_LEFT) {
                e6_input[cursor] = 128u;
                cursor = (uint8_t)((cursor + E6_CELLS - 1u) & 15u);
            }
            e2_step(&e6_organism, e6_input, e6_pool, e6_uptake);
            e2_env_apply(e6_pool, e6_uptake, regen);
            em = (uint8_t)(e6_organism.cells[8].signal >= E6_EM_THRESH);
            y_bit = (current & J_A) ? 1u : 0u;
            e5_online_step(&e6_pred, em, y_bit);
            e2_render(&e6_organism);
        }

        {
            uint8_t ind = blink ? 8u : 0u;
            set_bkg_tiles(18u, 2u, 1u, 1u, &ind);
            if (blink) --blink;
        }

        while ((uint8_t)(e6_frames - mark) < 6u) vsync();
        mark = (uint8_t)(mark + 6u);
    }
}
