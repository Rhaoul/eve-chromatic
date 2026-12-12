#include <stdint.h>

#ifdef E2_GBC
#include <gb/gb.h>
#include <gb/cgb.h>
#else
#include <stdio.h>
#endif

#define E2_CELLS 16u
#define E2_POOL_MAX 64u
#define E2_UPTAKE_CAP 12u
#define E2_BASAL_COST 2u
#define E2_W_MIN 8u
#define E2_W_MAX 56u
#define E2_W_INIT 32u
#define E2_SNAP_BYTES 84u
#define E2_SNAP_COUNT 12u
#define E2_TOTAL_BYTES (E2_SNAP_BYTES * E2_SNAP_COUNT)

typedef struct {
    uint8_t signal;
    uint8_t charge;
    uint8_t energy;
    uint8_t w_left;
} E2Cell;

typedef struct {
    E2Cell cells[E2_CELLS];
    uint32_t tick;
} E2State;

static uint8_t clip_u8(int16_t value) {
    if (value < 0) return 0u;
    if (value > 255) return 255u;
    return (uint8_t)value;
}

static uint8_t min_u8(uint8_t a, uint8_t b) {
    return a < b ? a : b;
}

void e2_init(E2State *state, uint8_t pool[E2_CELLS], uint32_t tick_init) {
    uint8_t i;
    state->tick = tick_init;
    for (i = 0u; i < E2_CELLS; ++i) {
        state->cells[i].signal = 64u;
        state->cells[i].charge = 0u;
        state->cells[i].energy = 128u;
        state->cells[i].w_left = E2_W_INIT;
        pool[i] = 32u;
    }
}

void e2_step(E2State *state, const uint8_t input[E2_CELLS],
             const uint8_t resource[E2_CELLS], uint8_t uptake_out[E2_CELLS],
             uint8_t plastic_on) {
    E2Cell next[E2_CELLS];
    uint8_t i;
    for (i = 0u; i < E2_CELLS; ++i) {
        const E2Cell *cell = &state->cells[i];
        uint8_t demand = 0u;
        uint8_t room = (uint8_t)(255u - cell->energy);
        uint8_t uptake, e_mid, c_basal, e_avail, x_next, c_act, w_next;
        uint8_t left = (uint8_t)((i + E2_CELLS - 1u) & 15u);
        uint8_t right = (uint8_t)((i + 1u) & 15u);
        uint8_t x_l = state->cells[left].signal;
        uint8_t x_r = state->cells[right].signal;

        if (cell->signal > 0u) {
            demand = min_u8(E2_UPTAKE_CAP, (uint8_t)((cell->signal >> 4) + 4u));
        }
        uptake = min_u8(demand, min_u8(resource[i], room));
        e_mid = (uint8_t)(cell->energy + uptake);
        c_basal = min_u8(e_mid, E2_BASAL_COST);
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
        if (plastic_on && e_avail >= 32u && x_next > cell->signal) {
            if ((uint16_t)x_l >= (uint16_t)x_r + 8u && w_next < E2_W_MAX) {
                ++w_next;
            } else if ((uint16_t)x_r >= (uint16_t)x_l + 8u && w_next > E2_W_MIN) {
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
    for (i = 0u; i < E2_CELLS; ++i) state->cells[i] = next[i];
    state->tick += UINT32_C(1);
}

void e2_env_apply(uint8_t pool[E2_CELLS], const uint8_t uptake[E2_CELLS],
                  uint8_t regen) {
    uint8_t i;
    for (i = 0u; i < E2_CELLS; ++i) {
        uint8_t after = (uint8_t)(pool[i] - uptake[i]);
        uint8_t add = min_u8(regen, (uint8_t)(E2_POOL_MAX - after));
        pool[i] = (uint8_t)(after + add);
    }
}

static void encode_snapshot(uint8_t *out, const E2State *state,
                            const uint8_t pool[E2_CELLS]) {
    uint8_t i;
    uint32_t t = state->tick;
    for (i = 0u; i < E2_CELLS; ++i) {
        out[4u * i] = state->cells[i].signal;
        out[4u * i + 1u] = state->cells[i].charge;
        out[4u * i + 2u] = state->cells[i].energy;
        out[4u * i + 3u] = state->cells[i].w_left;
    }
    for (i = 0u; i < E2_CELLS; ++i) {
        out[64u + i] = pool[i];
    }
    out[80] = (uint8_t)t;
    out[81] = (uint8_t)(t >> 8);
    out[82] = (uint8_t)(t >> 16);
    out[83] = (uint8_t)(t >> 24);
}

uint8_t e2_snapshots[E2_TOTAL_BYTES];
E2State e2_organism;
uint8_t e2_pool[E2_CELLS];
static uint8_t e2_input[E2_CELLS];
static uint8_t e2_uptake[E2_CELLS];

static void clear_input(void) {
    uint8_t i;
    for (i = 0u; i < E2_CELLS; ++i) e2_input[i] = 0u;
}

static void run_parity_suite(void) {
    uint8_t step, snap = 0u;

    /* 1. steady: captures at 1, 8, 32, 64 */
    e2_init(&e2_organism, e2_pool, UINT32_C(0));
    clear_input();
    for (step = 1u; step <= 64u; ++step) {
        e2_step(&e2_organism, e2_input, e2_pool, e2_uptake, 1u);
        e2_env_apply(e2_pool, e2_uptake, 6u);
        if (step == 1u || step == 8u || step == 32u || step == 64u) {
            encode_snapshot(&e2_snapshots[(uint16_t)snap * E2_SNAP_BYTES],
                            &e2_organism, e2_pool);
            ++snap;
        }
    }

    /* 2. wave-cw-plastic: captures at 16, 32, 64, 128 */
    e2_init(&e2_organism, e2_pool, UINT32_C(0));
    for (step = 1u; step <= 128u; ++step) {
        clear_input();
        if ((step & 1u) == 1u) {
            e2_input[((step - 1u) >> 1) & 15u] = 128u;
        }
        e2_step(&e2_organism, e2_input, e2_pool, e2_uptake, 1u);
        e2_env_apply(e2_pool, e2_uptake, 6u);
        if (step == 16u || step == 32u || step == 64u || step == 128u) {
            encode_snapshot(&e2_snapshots[(uint16_t)snap * E2_SNAP_BYTES],
                            &e2_organism, e2_pool);
            ++snap;
        }
    }

    /* 3. source0-famine-wrap: tick_init = 2^32 - 2; captures at 1, 2, 32, 64 */
    e2_init(&e2_organism, e2_pool, UINT32_C(4294967294));
    for (step = 1u; step <= 64u; ++step) {
        uint8_t regen = (step >= 17u && step <= 32u) ? 0u : 6u;
        clear_input();
        if (((step - 1u) & 15u) == 0u) e2_input[0] = 128u;
        e2_step(&e2_organism, e2_input, e2_pool, e2_uptake, 1u);
        e2_env_apply(e2_pool, e2_uptake, regen);
        if (step == 1u || step == 2u || step == 32u || step == 64u) {
            encode_snapshot(&e2_snapshots[(uint16_t)snap * E2_SNAP_BYTES],
                            &e2_organism, e2_pool);
            ++snap;
        }
    }
}

#ifdef E2_GBC
volatile uint8_t e2_ready;

static const palette_color_t palettes[16] = {
    /* 0: signal (warm amber) */
    RGB(3, 3, 5), RGB(16, 10, 2), RGB(26, 18, 4), RGB(31, 27, 10),
    /* 1: charge (violet) */
    RGB(3, 3, 5), RGB(12, 5, 16), RGB(22, 10, 26), RGB(30, 18, 31),
    /* 2: energy (emerald) */
    RGB(3, 3, 5), RGB(4, 14, 8), RGB(8, 24, 12), RGB(16, 31, 18),
    /* 3: mycelium w_L (cyan/red contrast) */
    RGB(3, 3, 5), RGB(28, 8, 8), RGB(8, 22, 30), RGB(26, 26, 28)
};

static void prepare_display(void) {
    uint8_t tile[16];
    uint8_t level, row, idx;
    DISPLAY_OFF;
    VBK_REG = 1u;
    fill_bkg_rect(0u, 0u, 20u, 18u, 0u);
    /* Assign hardware CGB palette per row: y=5 signal, y=7 charge, y=9 energy, y=11 w_L */
    fill_bkg_rect(2u, 5u, E2_CELLS, 1u, 0u);
    fill_bkg_rect(2u, 7u, E2_CELLS, 1u, 1u);
    fill_bkg_rect(2u, 9u, E2_CELLS, 1u, 2u);
    fill_bkg_rect(2u, 11u, E2_CELLS, 1u, 3u);
    VBK_REG = 0u;
    fill_bkg_rect(0u, 0u, 20u, 18u, 0u);

    /* Tile 0: blank background */
    for (idx = 0u; idx < 16u; ++idx) tile[idx] = 0u;
    set_bkg_data(0u, 1u, tile);

    /* Tiles 1..8: vertical bar height 0..7 for signal, charge, energy */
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

    /* Tiles 9..17: directional polarization (w_L - 8) / 6 in 0..8
       9..12 = CCW (red color 1, left-extending bar),
       13 = neutral (white center dot, color 3),
       14..17 = CW (cyan color 2, right-extending bar). */
    for (level = 0u; level < 9u; ++level) {
        for (idx = 0u; idx < 16u; ++idx) tile[idx] = 0u;
        if (level == 4u) {
            tile[6] = 0x18u; tile[7] = 0x18u;
            tile[8] = 0x18u; tile[9] = 0x18u;
        } else if (level < 4u) {
            uint8_t span = (uint8_t)(4u - level); /* 1..4 */
            uint8_t mask = (uint8_t)((0x10u << span) - 0x10u);
            tile[6] = mask; tile[8] = mask;
        } else {
            uint8_t span = (uint8_t)(level - 4u); /* 1..4 */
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
    uint8_t row_x[E2_CELLS], row_r[E2_CELLS], row_e[E2_CELLS], row_w[E2_CELLS];
    uint8_t i;
    for (i = 0u; i < E2_CELLS; ++i) {
        row_x[i] = (uint8_t)(1u + (state->cells[i].signal >> 5));
        row_r[i] = (uint8_t)(1u + (state->cells[i].charge >> 5));
        row_e[i] = (uint8_t)(1u + (state->cells[i].energy >> 5));
        row_w[i] = (uint8_t)(9u + ((uint8_t)(state->cells[i].w_left - E2_W_MIN) / 6u));
    }
    set_bkg_tiles(2u, 5u, E2_CELLS, 1u, row_x);
    set_bkg_tiles(2u, 7u, E2_CELLS, 1u, row_r);
    set_bkg_tiles(2u, 9u, E2_CELLS, 1u, row_e);
    set_bkg_tiles(2u, 11u, E2_CELLS, 1u, row_w);
}

void main(void) {
    uint8_t frames = 0u, pending_a = 0u, pending_b = 0u;
    uint8_t cursor = 0u, previous, current;
    cpu_slow();
    e2_ready = 0u;
    run_parity_suite();
    e2_init(&e2_organism, e2_pool, UINT32_C(0));
    clear_input();
    prepare_display();
    e2_render(&e2_organism);
    previous = joypad();
    e2_ready = 1u;

    for (;;) {
        vsync();
        current = joypad();
        if ((current & J_A) && !(previous & J_A)) pending_a = 128u;
        if ((current & J_B) && !(previous & J_B)) pending_b = 128u;
        previous = current;
        if (++frames == 6u) {
            uint8_t regen = (current & J_DOWN) ? 0u : 6u;
            frames = 0u;
            clear_input();
            if (pending_a) {
                e2_input[0] = pending_a;
                pending_a = 0u;
            }
            if (pending_b) {
                e2_input[8] = pending_b;
                pending_b = 0u;
            }
            if (current & J_RIGHT) {
                e2_input[cursor] = 128u;
                cursor = (uint8_t)((cursor + 1u) & 15u);
            } else if (current & J_LEFT) {
                e2_input[cursor] = 128u;
                cursor = (uint8_t)((cursor + E2_CELLS - 1u) & 15u);
            }
            e2_step(&e2_organism, e2_input, e2_pool, e2_uptake, 1u);
            e2_env_apply(e2_pool, e2_uptake, regen);
            e2_render(&e2_organism);
        }
    }
}
#else
int main(int argc, char **argv) {
    FILE *out;
    if (argc != 2 || (out = fopen(argv[1], "wb")) == NULL) return 1;
    run_parity_suite();
    if (fwrite(e2_snapshots, 1, E2_TOTAL_BYTES, out) != E2_TOTAL_BYTES) return 1;
    return fclose(out) == 0 ? 0 : 1;
}
#endif
