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

enum Scenario {
    INIT_HIGH,
    INIT_HIGH_COLD,
    INIT_HALF_RING,
    INIT_ALT,
    INIT_GRAD,
    INIT_RAND,
    TOPO_SINGLE,
    TOPO_PAIR_ADJ,
    TOPO_ANTIPODAL,
    TOPO_QUAD,
    TOPO_HALF,
    TOPO_ALL,
    TOPO_WAVE,
    TOPO_RANDOM_FIELD,
    REEX_SAME_8,
    REEX_SAME_16,
    REEX_SAME_32,
    REEX_SAME_64,
    REEX_OPP_8,
    REEX_OPP_16,
    REEX_OPP_32,
    REEX_OPP_64,
    REEX_MID_8,
    REEX_MID_16,
    REEX_MID_32,
    REEX_MID_64,
    SCENARIO_COUNT
};

static const char *const scenario_names[SCENARIO_COUNT] = {
    "init-high", "init-high-cold", "init-half-ring", "init-alt", "init-grad",
    "init-rand",
    "topo-single", "topo-pair-adj", "topo-antipodal", "topo-quad", "topo-half",
    "topo-all", "topo-wave", "topo-random-field",
    "reex-same-8", "reex-same-16", "reex-same-32", "reex-same-64",
    "reex-opp-8", "reex-opp-16", "reex-opp-32", "reex-opp-64",
    "reex-mid-8", "reex-mid-16", "reex-mid-32", "reex-mid-64"
};

static uint8_t clip_u8(int16_t value) {
    if (value < 0) return 0u;
    if (value > 255) return 255u;
    return (uint8_t)value;
}

static uint32_t xorshift32(uint32_t *rng) {
    *rng ^= *rng << 13;
    *rng ^= *rng >> 17;
    *rng ^= *rng << 5;
    return *rng;
}

static void step_parametric(uint8_t k, EveState *state,
                            const uint8_t input[EVE_CELLS]) {
    EveCell next[EVE_CELLS];
    uint8_t i;
    for (i = 0u; i < EVE_CELLS; ++i) {
        const EveCell *cell = &state->cells[i];
        uint8_t left = (uint8_t)((i + EVE_CELLS - 1u) % EVE_CELLS);
        uint8_t right = (uint8_t)((i + 1u) % EVE_CELLS);
        int16_t drive = (int16_t)(((uint16_t)state->cells[left].signal +
                                   state->cells[right].signal) / 2u);
        drive += (int16_t)(cell->signal / 2u);
        if (input != NULL) drive += (int16_t)input[i];
        drive -= (int16_t)(((uint16_t)k * (uint16_t)cell->charge) / 8u + 4u);
        next[i].signal = clip_u8(drive);
        next[i].charge = clip_u8((int16_t)cell->charge - 8 +
                                 (int16_t)(next[i].signal / 8u));
    }
    for (i = 0u; i < EVE_CELLS; ++i) state->cells[i] = next[i];
    state->tick += UINT32_C(1);
}

static int step_k(uint8_t k, EveState *state, const uint8_t input[EVE_CELLS]) {
    if (k == 2u) {
        EveState check = *state;
        eve_step(state, input);
        step_parametric(2u, &check, input);
        if (memcmp(state, &check, sizeof(EveState)) != 0) return 0;
        return 1;
    }
    step_parametric(k, state, input);
    return 1;
}

static int find_scenario(const char *arg) {
    int i;
    for (i = 0; i < SCENARIO_COUNT; ++i) {
        if (strcmp(arg, scenario_names[i]) == 0) return i;
    }
    return -1;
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

static void init_scenario(enum Scenario scenario, uint32_t *rng, EveState *state) {
    uint8_t i;
    eve_init(state);
    switch (scenario) {
    case INIT_HIGH:
        for (i = 0u; i < EVE_CELLS; ++i) {
            state->cells[i].signal = 255u;
            state->cells[i].charge = 255u;
        }
        break;
    case INIT_HIGH_COLD:
        for (i = 0u; i < EVE_CELLS; ++i) {
            state->cells[i].signal = 255u;
            state->cells[i].charge = 0u;
        }
        break;
    case INIT_HALF_RING:
        for (i = 0u; i < 8u; ++i) {
            state->cells[i].signal = 255u;
            state->cells[i].charge = 255u;
        }
        break;
    case INIT_ALT:
        for (i = 0u; i < EVE_CELLS; ++i) {
            if ((i & 1u) == 0u) {
                state->cells[i].signal = 255u;
                state->cells[i].charge = 0u;
            } else {
                state->cells[i].signal = 0u;
                state->cells[i].charge = 255u;
            }
        }
        break;
    case INIT_GRAD:
        for (i = 0u; i < EVE_CELLS; ++i) {
            state->cells[i].signal = (uint8_t)(16u * i);
            state->cells[i].charge = (uint8_t)(16u * (15u - i));
        }
        break;
    case INIT_RAND:
        for (i = 0u; i < EVE_CELLS; ++i) {
            state->cells[i].signal = (uint8_t)(xorshift32(rng) & 255u);
            state->cells[i].charge = (uint8_t)(xorshift32(rng) & 255u);
        }
        break;
    default:
        break;
    }
}

static void stimulus(enum Scenario scenario, uint32_t tick, uint32_t *rng,
                     uint8_t amplitude, uint8_t input[EVE_CELLS]) {
    uint8_t i;
    memset(input, 0, EVE_CELLS);
    switch (scenario) {
    case TOPO_SINGLE:
        if (tick == 1u) input[0] = amplitude;
        break;
    case TOPO_PAIR_ADJ:
        if (tick == 1u) {
            input[0] = amplitude;
            input[1] = amplitude;
        }
        break;
    case TOPO_ANTIPODAL:
        if (tick == 1u) {
            input[0] = amplitude;
            input[8] = amplitude;
        }
        break;
    case TOPO_QUAD:
        if (tick == 1u) {
            input[0] = amplitude;
            input[4] = amplitude;
            input[8] = amplitude;
            input[12] = amplitude;
        }
        break;
    case TOPO_HALF:
        if (tick == 1u) {
            for (i = 0u; i < 8u; ++i) input[i] = amplitude;
        }
        break;
    case TOPO_ALL:
        if (tick == 1u) {
            for (i = 0u; i < EVE_CELLS; ++i) input[i] = amplitude;
        }
        break;
    case TOPO_WAVE:
        if (tick >= 1u && tick <= 32u) {
            input[(tick - 1u) & 15u] = amplitude;
        }
        break;
    case TOPO_RANDOM_FIELD:
        if (tick <= 256u) {
            for (i = 0u; i < EVE_CELLS; ++i) {
                if ((xorshift32(rng) & 31u) == 0u) input[i] = amplitude;
            }
        }
        break;
    case REEX_SAME_8:
    case REEX_SAME_16:
    case REEX_SAME_32:
    case REEX_SAME_64: {
        uint32_t probe = scenario == REEX_SAME_8 ? 9u
                       : scenario == REEX_SAME_16 ? 17u
                       : scenario == REEX_SAME_32 ? 33u : 65u;
        if (tick == 1u || tick == probe) input[0] = amplitude;
        break;
    }
    case REEX_OPP_8:
    case REEX_OPP_16:
    case REEX_OPP_32:
    case REEX_OPP_64: {
        uint32_t probe = scenario == REEX_OPP_8 ? 9u
                       : scenario == REEX_OPP_16 ? 17u
                       : scenario == REEX_OPP_32 ? 33u : 65u;
        if (tick == 1u) input[0] = amplitude;
        if (tick == probe) input[8] = amplitude;
        break;
    }
    case REEX_MID_8:
    case REEX_MID_16:
    case REEX_MID_32:
    case REEX_MID_64: {
        uint32_t probe = scenario == REEX_MID_8 ? 9u
                       : scenario == REEX_MID_16 ? 17u
                       : scenario == REEX_MID_32 ? 33u : 65u;
        if (tick == 1u) {
            input[0] = amplitude;
            input[8] = amplitude;
        }
        if (tick == probe) input[4] = amplitude;
        break;
    }
    default:
        break;
    }
}

static int emit_state(const EveState *state) {
    uint8_t buf[2u * EVE_CELLS];
    uint8_t i;
    for (i = 0u; i < EVE_CELLS; ++i) {
        buf[2u * i] = state->cells[i].signal;
        buf[2u * i + 1u] = state->cells[i].charge;
    }
    return fwrite(buf, 1, sizeof buf, stdout) == sizeof buf;
}

static int emit_step(const EveState *state, const uint8_t input[EVE_CELLS], int packed) {
    uint8_t i;
    if (packed) {
        uint8_t record[3u * EVE_CELLS];
        memcpy(record, input, EVE_CELLS);
        for (i = 0u; i < EVE_CELLS; ++i) {
            record[EVE_CELLS + 2u * i] = state->cells[i].signal;
            record[EVE_CELLS + 2u * i + 1u] = state->cells[i].charge;
        }
        return fwrite(record, 1, sizeof record, stdout) == sizeof record;
    }
    for (i = 0u; i < EVE_CELLS; ++i) {
        if (printf("%" PRIu32 ",%u,%u,%u,%u\n", state->tick, (unsigned)i,
                   (unsigned)input[i], (unsigned)state->cells[i].signal,
                   (unsigned)state->cells[i].charge) < 0) return 0;
    }
    return 1;
}

int main(int argc, char **argv) {
    int scenario, packed;
    uint32_t k_val, seed, ticks, amplitude = 128u;
    uint8_t input[EVE_CELLS];
    EveState state;

    if (argc < 5 || argc > 7) goto usage;
    if (!parse_u32(argv[1], &k_val) || k_val < 2u || k_val > 8u) goto usage;
    scenario = find_scenario(argv[2]);
    if (scenario < 0 || !parse_u32(argv[3], &seed) ||
        !parse_u32(argv[4], &ticks) || ticks == 0u ||
        ((scenario == INIT_RAND || scenario == TOPO_RANDOM_FIELD) && seed == 0u)) {
        goto usage;
    }
    if (argc >= 6 && (!parse_u32(argv[5], &amplitude) || amplitude > 255u)) goto usage;
    packed = argc == 7;
    if (packed && strcmp(argv[6], "packed") != 0) goto usage;

#ifdef _WIN32
    if (packed && _setmode(_fileno(stdout), _O_BINARY) < 0) return EXIT_FAILURE;
#endif

    init_scenario((enum Scenario)scenario, &seed, &state);
    if (packed) {
        if (!emit_state(&state)) return EXIT_FAILURE;
    } else {
        if (puts("tick,cell,input,signal,charge") == EOF) return EXIT_FAILURE;
    }

    while (state.tick < ticks) {
        stimulus((enum Scenario)scenario, state.tick + UINT32_C(1), &seed,
                 (uint8_t)amplitude, input);
        if (!step_k((uint8_t)k_val, &state, input)) {
            fputs("Internal parity failure for k=2\n", stderr);
            return EXIT_FAILURE;
        }
        if (!emit_step(&state, input, packed)) return EXIT_FAILURE;
    }
    return fflush(stdout) == 0 ? EXIT_SUCCESS : EXIT_FAILURE;

usage:
    fputs("Usage: eve_pass01b K SCENARIO SEED TICKS [AMPLITUDE [packed]]\n"
          "K: integer 2..8 (inhibition floor(K*r/8)).\n", stderr);
    return EXIT_FAILURE;
}
