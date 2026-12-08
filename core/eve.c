#include "eve.h"
#include <stddef.h>

static uint8_t clip_u8(int16_t value) {
    if (value < 0) return 0;
    if (value > 255) return 255;
    return (uint8_t)value;
}

void eve_init(EveState *state) {
    uint8_t i;
    state->tick = 0;
    for (i = 0; i < EVE_CELLS; ++i) {
        state->cells[i].signal = 0;
        state->cells[i].charge = 0;
    }
}

void eve_step(EveState *state, const uint8_t input[EVE_CELLS]) {
    EveCell next[EVE_CELLS];
    uint8_t i;
    for (i = 0; i < EVE_CELLS; ++i) {
        const EveCell *cell = &state->cells[i];
        uint8_t left = (uint8_t)((i + EVE_CELLS - 1u) % EVE_CELLS);
        uint8_t right = (uint8_t)((i + 1u) % EVE_CELLS);
        int16_t drive = (int16_t)(((uint16_t)state->cells[left].signal +
                                  state->cells[right].signal) / 2u);
        drive += (int16_t)(cell->signal / 2u);
        if (input != NULL) drive += input[i];
        drive -= (int16_t)(cell->charge / 4u + 4u);
        next[i].signal = clip_u8(drive);
        next[i].charge = clip_u8((int16_t)cell->charge - 8 +
                                (int16_t)(next[i].signal / 8u));
    }
    for (i = 0; i < EVE_CELLS; ++i) state->cells[i] = next[i];
    state->tick += UINT32_C(1);
}
