#include <gb/gb.h>
#include <gb/cgb.h>
#include "parity.h"

/* The boot fixture and interactive loop reuse the same state and input. */
static EveState organism;
static uint8_t field[EVE_CELLS];
uint8_t diagnostic_snapshots[PARITY_BYTES];
volatile uint8_t diagnostic_ready;

static const palette_color_t palette[] = {
    RGB(31, 31, 31), RGB(21, 21, 21), RGB(12, 12, 12), RGB(0, 0, 0)
};

static void prepare_display(void) {
    uint8_t tile[16] = {0};
    uint8_t level, row;
    DISPLAY_OFF;
    VBK_REG = 1u;
    fill_bkg_rect(0u, 0u, 20u, 18u, 0u);
    VBK_REG = 0u;
    fill_bkg_rect(0u, 0u, 20u, 18u, 0u);
    set_bkg_data(0u, 1u, tile);
    for (level = 0u; level < 8u; ++level) {
        for (row = 0u; row < 7u; ++row) {
            uint8_t pixels = row >= 7u - level ? 0x7eu : 0u;
            tile[2u * row] = pixels;
            tile[2u * row + 1u] = pixels;
        }
        tile[14] = 0x7eu; /* Light baseline remains visible at zero. */
        tile[15] = 0u;
        set_bkg_data((uint8_t)(1u + level), 1u, tile);
    }
    set_bkg_palette(0u, 1u, palette);
    move_bkg(0u, 0u);
    SHOW_BKG;
    DISPLAY_ON;
}

static void render(const EveState *state) {
    uint8_t tiles[2u * EVE_CELLS], i;
    for (i = 0u; i < EVE_CELLS; ++i) {
        tiles[i] = (uint8_t)(1u + (state->cells[i].signal >> 5));
        tiles[EVE_CELLS + i] = (uint8_t)(1u + (state->cells[i].charge >> 5));
    }
    set_bkg_tiles(2u, 8u, EVE_CELLS, 2u, tiles);
}

void main(void) {
    uint8_t frames = 0u, pending = 0u, previous, current, i;
    cpu_slow();
    diagnostic_ready = 0u;
    parity_run(&organism, field, diagnostic_snapshots);
    eve_init(&organism);
    for (i = 0u; i < EVE_CELLS; ++i) field[i] = 0u;
    prepare_display();
    render(&organism);
    previous = joypad();
    diagnostic_ready = 1u;
    for (;;) {
        vsync();
        current = joypad();
        if ((current & J_A) && !(previous & J_A)) pending = 128u;
        previous = current;
        if (++frames == 6u) {
            frames = 0u;
            field[0] = pending;
            pending = 0u;
            eve_step(&organism, field);
            render(&organism);
        }
    }
}
