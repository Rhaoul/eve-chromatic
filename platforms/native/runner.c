#include "variants.h"
#include <errno.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif

enum Scenario { SILENCE, HIGH, PULSE, PAIR8, PAIR64, PERIODIC, RANDOM_INPUT };
static const char *const variant_names[E0_VARIANT_COUNT] = {
    "control", "no-charge", "isolated", "low-gain", "inhibit-half", "inhibit-full"
};
static const char *const scenario_names[] = {
    "silence", "high", "pulse", "pair8", "pair64", "periodic", "random"
};

static int find_name(const char *arg, const char *const names[], size_t count) {
    size_t i;
    for (i = 0; i < count; ++i) {
        if (strcmp(arg, names[i]) == 0) return (int)i;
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

static void stimulus(enum Scenario scenario, uint32_t tick, uint32_t *rng,
                     uint8_t amplitude, uint8_t input[EVE_CELLS]) {
    memset(input, 0, EVE_CELLS);
    switch (scenario) {
    case PULSE:
    case PAIR8:
    case PAIR64:
        if (tick == 1u || (scenario == PAIR8 && tick == 9u)
                       || (scenario == PAIR64 && tick == 65u)) {
            input[0] = amplitude;
        }
        break;
    case PERIODIC:
        if (tick <= 768u && (tick - 1u) % 32u == 0u) input[0] = amplitude;
        break;
    case RANDOM_INPUT:
        if (tick <= 768u) {
            *rng ^= *rng << 13;
            *rng ^= *rng >> 17;
            *rng ^= *rng << 5;
            if ((*rng & 15u) == 0u) input[(*rng >> 4) & 15u] = amplitude;
        }
        break;
    case SILENCE:
    case HIGH:
        break;
    }
}

static int emit(const EveState *state, const uint8_t input[EVE_CELLS], int packed) {
    unsigned i;
    if (packed) {
        uint8_t record[3u * EVE_CELLS];
        memcpy(record, input, EVE_CELLS);
        for (i = 0; i < EVE_CELLS; ++i) {
            record[EVE_CELLS + 2u * i] = state->cells[i].signal;
            record[EVE_CELLS + 2u * i + 1u] = state->cells[i].charge;
        }
        return fwrite(record, 1, sizeof record, stdout) == sizeof record;
    }
    for (i = 0; i < EVE_CELLS; ++i) {
        if (printf("%" PRIu32 ",%u,%u,%u,%u\n", state->tick, i,
                   (unsigned)input[i], (unsigned)state->cells[i].signal,
                   (unsigned)state->cells[i].charge) < 0) return 0;
    }
    return 1;
}

int main(int argc, char **argv) {
    int variant, scenario, packed;
    uint32_t seed, ticks, amplitude = 128u;
    uint8_t input[EVE_CELLS];
    EveState state;
    unsigned i;
    if (argc < 5 || argc > 7) goto usage;
    variant = find_name(argv[1], variant_names, E0_VARIANT_COUNT);
    scenario = find_name(argv[2], scenario_names, sizeof scenario_names / sizeof scenario_names[0]);
    if (variant < 0 || scenario < 0 || !parse_u32(argv[3], &seed) ||
        !parse_u32(argv[4], &ticks) || ticks == 0u ||
        (scenario == RANDOM_INPUT && seed == 0u)) goto usage;
    if (argc >= 6 && (!parse_u32(argv[5], &amplitude) || amplitude > 255u)) goto usage;
    packed = argc == 7;
    if (packed && strcmp(argv[6], "packed") != 0) goto usage;
#ifdef _WIN32
    if (packed && _setmode(_fileno(stdout), _O_BINARY) < 0) return EXIT_FAILURE;
#endif
    if (!packed && puts("tick,cell,input,signal,charge") == EOF) return EXIT_FAILURE;
    eve_init(&state);
    if (scenario == HIGH) {
        for (i = 0; i < EVE_CELLS; ++i) {
            state.cells[i].signal = 255u;
            state.cells[i].charge = 255u;
        }
    }
    while (state.tick < ticks) {
        stimulus((enum Scenario)scenario, state.tick + UINT32_C(1), &seed,
                 (uint8_t)amplitude, input);
        e0_variant_step((E0Variant)variant, &state, input);
        if (!emit(&state, input, packed)) return EXIT_FAILURE;
    }
    return fflush(stdout) == 0 ? EXIT_SUCCESS : EXIT_FAILURE;

usage:
    fputs("Usage: eve_runner VARIANT SCENARIO SEED TICKS [AMPLITUDE [packed]]\n"
          "Variants: control no-charge isolated low-gain inhibit-half inhibit-full\n"
          "Scenarios: silence high pulse pair8 pair64 periodic random\n"
          "Decimal SEED and TICKS (1..4294967295 ticks, nonzero seed for random); "
          "AMPLITUDE 0..255, default 128. Default output is CSV.\n", stderr);
    return EXIT_FAILURE;
}
