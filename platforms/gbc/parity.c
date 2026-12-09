#include "parity.h"

/* Encoding is independent of host byte order and structure padding. */
static void encode_state(const EveState *state, uint8_t *out) {
    uint8_t i;
    for (i = 0u; i < EVE_CELLS; ++i) {
        *out++ = state->cells[i].signal;
        *out++ = state->cells[i].charge;
    }
    *out++ = (uint8_t)state->tick;
    *out++ = (uint8_t)(state->tick >> 8);
    *out++ = (uint8_t)(state->tick >> 16);
    *out = (uint8_t)(state->tick >> 24);
}

static void stimulus(uint8_t scenario, uint8_t step, uint8_t input[EVE_CELLS]) {
    uint8_t i;
    for (i = 0u; i < EVE_CELLS; ++i) input[i] = 0u;
    if (scenario == 1u && step == 1u) input[0] = 128u;
    if (scenario == 2u) {
        if (step == 1u) {
            input[15] = 8u;
            input[0] = 17u;
            input[7] = 12u;
        }
        if (step == 2u) input[6] = 64u;
        if (step == 8u) input[2] = 32u;
        if (step == 27u) input[9] = 255u;
    }
}

void parity_run(EveState *state, uint8_t input[EVE_CELLS],
                uint8_t snapshots[PARITY_BYTES]) {
    uint8_t *cursor = snapshots;
    uint8_t scenario, step;
    for (scenario = 0u; scenario < PARITY_CASES; ++scenario) {
        eve_init(state);
        if (scenario == 2u) state->tick = UINT32_MAX - UINT32_C(1);
        for (step = 1u; step <= 28u; ++step) {
            stimulus(scenario, step, input);
            eve_step(state, input);
            if (step == 1u || step == 2u || step == 8u || step == 28u) {
                encode_state(state, cursor);
                cursor += PARITY_STATE_BYTES;
            }
        }
    }
}
