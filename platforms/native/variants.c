#include "variants.h"

static uint8_t clip(int16_t value) {
    if (value < 0) return 0;
    if (value > 255) return 255;
    return (uint8_t)value;
}

void e0_variant_step(E0Variant variant, EveState *state,
                     const uint8_t input[EVE_CELLS]) {
    EveCell next[EVE_CELLS];
    unsigned i;
    uint16_t neighbour_divisor, charge_divisor;

    if (variant == E0_CONTROL) {
        eve_step(state, input);
        return;
    }

    neighbour_divisor = variant == E0_LOW_GAIN ? 4u : 2u;
    charge_divisor = 4u;
    if (variant == E0_INHIBIT_HALF) charge_divisor = 2u;
    if (variant == E0_INHIBIT_FULL) charge_divisor = 1u;
    for (i = 0; i < EVE_CELLS; ++i) {
        const EveCell *cell = &state->cells[i];
        int16_t drive = (int16_t)(cell->signal / 2u) - 4;
        if (input) drive += input[i];
        if (variant != E0_ISOLATED) {
            unsigned left = (i + EVE_CELLS - 1u) % EVE_CELLS;
            unsigned right = (i + 1u) % EVE_CELLS;
            uint16_t neighbours = (uint16_t)state->cells[left].signal
                                + state->cells[right].signal;
            drive += (int16_t)(neighbours / neighbour_divisor);
        }
        if (variant != E0_NO_CHARGE) {
            drive -= (int16_t)(cell->charge / charge_divisor);
        }
        next[i].signal = clip(drive);
        next[i].charge = variant == E0_NO_CHARGE ? 0u
            : clip((int16_t)cell->charge - 8 + (int16_t)(next[i].signal / 8u));
    }
    for (i = 0; i < EVE_CELLS; ++i) state->cells[i] = next[i];
    state->tick += UINT32_C(1);
}
