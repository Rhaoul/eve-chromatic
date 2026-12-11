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

#define E1B_POOL_MAX 64u
#define E1B_UPTAKE_CAP 12u
#define E1B_BASAL_COST 2u

typedef struct {
    uint8_t signal;
    uint8_t charge;
    uint8_t energy;
} EveE1Cell;

typedef struct {
    EveE1Cell cells[EVE_CELLS];
    uint32_t tick;
} EveE1State;

typedef struct {
    uint8_t uptake[EVE_CELLS];
    uint8_t c_basal[EVE_CELLS];
    uint8_t c_act[EVE_CELLS];
} EveE1Flux;

enum Law {
    LAW_REGULATED,
    LAW_REGULATED_INHIBIT,
    LAW_UNREGULATED,
    LAW_NO_METABOLIC_DRIVE,
    LAW_COUNT
};

enum Scenario {
    SCEN_STARVED,
    SCEN_STEADY_RICH,
    SCEN_STEADY_TIGHT,
    SCEN_STEADY_SCARCE,
    SCEN_STEADY_MINIMAL,
    SCEN_FAMINE_32,
    SCEN_FAMINE_64,
    SCEN_FAMINE_128,
    SCEN_FAMINE_HALF_64,
    SCEN_SHOCK_SINGLE,
    SCEN_SHOCK_ALL,
    SCEN_PERIODIC_SHOCK,
    SCEN_RANDOM_SHOCK,
    SCEN_COLD_START,
    SCEN_COUNT
};

static const char *const law_names[LAW_COUNT] = {
    "regulated", "regulated-inhibit", "unregulated", "no-metabolic-drive"
};

static const char *const scenario_names[SCEN_COUNT] = {
    "starved", "steady-rich", "steady-tight", "steady-scarce", "steady-minimal",
    "famine-32", "famine-64", "famine-128", "famine-half-64",
    "shock-single", "shock-all", "periodic-shock", "random-shock",
    "cold-start"
};

static uint8_t clip_u8(int16_t value) {
    if (value < 0) return 0u;
    if (value > 255) return 255u;
    return (uint8_t)value;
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

/* Pure E1b organism step: bounded numeric fields only, exact flux accounting. */
static void e1b_step(enum Law law, EveE1State *state,
                     const uint8_t input[EVE_CELLS],
                     const uint8_t resource[EVE_CELLS],
                     EveE1Flux *flux) {
    EveE1Cell next[EVE_CELLS];
    uint8_t i;
    for (i = 0u; i < EVE_CELLS; ++i) {
        const EveE1Cell *cell = &state->cells[i];
        uint8_t demand = 0u;
        uint8_t room = (uint8_t)(255u - cell->energy);
        uint8_t uptake, e_mid, c_basal, e_avail, x_next, c_act;

        if (cell->signal > 0u) {
            demand = min_u8(E1B_UPTAKE_CAP, (uint8_t)(cell->signal / 16u + 4u));
        }
        uptake = min_u8(demand, min_u8(resource[i], room));
        e_mid = (uint8_t)(cell->energy + uptake);
        c_basal = min_u8(e_mid, E1B_BASAL_COST);
        e_avail = (uint8_t)(e_mid - c_basal);

        if (e_avail == 0u) {
            x_next = 0u;
            c_act = 0u;
        } else {
            uint8_t left = (uint8_t)((i + EVE_CELLS - 1u) % EVE_CELLS);
            uint8_t right = (uint8_t)((i + 1u) % EVE_CELLS);
            uint16_t diffuse = ((uint16_t)state->cells[left].signal +
                                (uint16_t)state->cells[right].signal +
                                2u * (uint16_t)cell->signal) / 4u;
            int16_t drive = (int16_t)diffuse - (int16_t)(cell->signal / 4u)
                          + (int16_t)input[i] - 4;
            uint8_t raw_x;

            if (law == LAW_REGULATED_INHIBIT) {
                drive -= (int16_t)(cell->charge / 4u);
            }
            if (law == LAW_REGULATED || law == LAW_REGULATED_INHIBIT) {
                drive += (int16_t)(e_avail / 8u + 4u);
            } else if (law == LAW_UNREGULATED) {
                drive += 20;
            }
            raw_x = clip_u8(drive);
            if ((uint8_t)(raw_x / 16u) > e_avail) {
                x_next = (uint8_t)(e_avail * 16u + 15u);
            } else {
                x_next = raw_x;
            }
            c_act = (uint8_t)(x_next / 16u);
        }

        next[i].signal = x_next;
        next[i].energy = (uint8_t)(e_avail - c_act);
        if (law == LAW_REGULATED_INHIBIT) {
            next[i].charge = clip_u8((int16_t)cell->charge - 8 +
                                     (int16_t)(x_next / 8u));
        } else {
            next[i].charge = 0u;
        }
        flux->uptake[i] = uptake;
        flux->c_basal[i] = c_basal;
        flux->c_act[i] = c_act;
    }
    for (i = 0u; i < EVE_CELLS; ++i) state->cells[i] = next[i];
    state->tick += UINT32_C(1);
}

static void init_run(enum Scenario scenario, EveE1State *state,
                     uint8_t pool[EVE_CELLS]) {
    uint8_t i;
    state->tick = 0u;
    for (i = 0u; i < EVE_CELLS; ++i) {
        state->cells[i].charge = 0u;
        if (scenario == SCEN_COLD_START) {
            state->cells[i].signal = 16u;
            state->cells[i].energy = 64u;
            pool[i] = 32u;
        } else {
            state->cells[i].signal = 64u;
            state->cells[i].energy = 128u;
            pool[i] = scenario == SCEN_STARVED ? 0u : 32u;
        }
    }
}

static void env_fields(enum Scenario scenario, uint32_t tick, uint32_t *rng,
                       uint8_t input[EVE_CELLS], uint8_t regen[EVE_CELLS]) {
    uint8_t i;
    uint8_t base_regen = 6u;
    memset(input, 0, EVE_CELLS);

    switch (scenario) {
    case SCEN_STARVED:
        base_regen = 0u;
        break;
    case SCEN_STEADY_RICH:
        base_regen = 8u;
        break;
    case SCEN_STEADY_SCARCE:
        base_regen = 4u;
        break;
    case SCEN_STEADY_MINIMAL:
        base_regen = 3u;
        break;
    default:
        base_regen = 6u;
        break;
    }
    for (i = 0u; i < EVE_CELLS; ++i) regen[i] = base_regen;

    switch (scenario) {
    case SCEN_FAMINE_32:
        if (tick >= 257u && tick <= 288u) {
            for (i = 0u; i < EVE_CELLS; ++i) regen[i] = 0u;
        }
        break;
    case SCEN_FAMINE_64:
        if (tick >= 257u && tick <= 320u) {
            for (i = 0u; i < EVE_CELLS; ++i) regen[i] = 0u;
        }
        break;
    case SCEN_FAMINE_128:
        if (tick >= 257u && tick <= 384u) {
            for (i = 0u; i < EVE_CELLS; ++i) regen[i] = 0u;
        }
        break;
    case SCEN_FAMINE_HALF_64:
        if (tick >= 257u && tick <= 320u) {
            for (i = 0u; i < 8u; ++i) regen[i] = 0u;
        }
        break;
    case SCEN_SHOCK_SINGLE:
        if (tick == 257u) input[0] = 128u;
        break;
    case SCEN_SHOCK_ALL:
        if (tick == 257u) {
            for (i = 0u; i < EVE_CELLS; ++i) input[i] = 128u;
        }
        break;
    case SCEN_PERIODIC_SHOCK:
        if (tick >= 257u && tick <= 737u && ((tick - 257u) % 32u) == 0u) {
            input[0] = 128u;
        }
        break;
    case SCEN_RANDOM_SHOCK:
        if (tick >= 257u && tick <= 768u) {
            for (i = 0u; i < EVE_CELLS; ++i) {
                if ((xorshift32(rng) & 31u) == 0u) input[i] = 128u;
            }
        }
        break;
    default:
        break;
    }
}

static void env_apply(uint8_t pool[EVE_CELLS], const uint8_t uptake[EVE_CELLS],
                      const uint8_t regen[EVE_CELLS],
                      uint8_t regen_applied[EVE_CELLS]) {
    uint8_t i;
    for (i = 0u; i < EVE_CELLS; ++i) {
        uint8_t after = (uint8_t)(pool[i] - uptake[i]);
        uint8_t add = min_u8(regen[i], (uint8_t)(E1B_POOL_MAX - after));
        pool[i] = (uint8_t)(after + add);
        regen_applied[i] = add;
    }
}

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

static int emit_header(const EveE1State *state, const uint8_t pool[EVE_CELLS]) {
    uint8_t buf[4u * EVE_CELLS];
    uint8_t i;
    for (i = 0u; i < EVE_CELLS; ++i) {
        buf[3u * i] = state->cells[i].signal;
        buf[3u * i + 1u] = state->cells[i].charge;
        buf[3u * i + 2u] = state->cells[i].energy;
    }
    memcpy(buf + 3u * EVE_CELLS, pool, EVE_CELLS);
    return fwrite(buf, 1, sizeof buf, stdout) == sizeof buf;
}

static int emit_tick(const EveE1State *state, const uint8_t pool[EVE_CELLS],
                     const uint8_t input[EVE_CELLS], const EveE1Flux *flux,
                     const uint8_t regen_applied[EVE_CELLS], int packed) {
    uint8_t i;
    if (packed) {
        uint8_t rec[9u * EVE_CELLS];
        memcpy(rec, input, EVE_CELLS);
        memcpy(rec + EVE_CELLS, flux->uptake, EVE_CELLS);
        memcpy(rec + 2u * EVE_CELLS, flux->c_basal, EVE_CELLS);
        memcpy(rec + 3u * EVE_CELLS, flux->c_act, EVE_CELLS);
        memcpy(rec + 4u * EVE_CELLS, regen_applied, EVE_CELLS);
        for (i = 0u; i < EVE_CELLS; ++i) {
            rec[5u * EVE_CELLS + 3u * i] = state->cells[i].signal;
            rec[5u * EVE_CELLS + 3u * i + 1u] = state->cells[i].charge;
            rec[5u * EVE_CELLS + 3u * i + 2u] = state->cells[i].energy;
        }
        memcpy(rec + 8u * EVE_CELLS, pool, EVE_CELLS);
        return fwrite(rec, 1, sizeof rec, stdout) == sizeof rec;
    }
    for (i = 0u; i < EVE_CELLS; ++i) {
        if (printf("%" PRIu32 ",%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",
                   state->tick, (unsigned)i, (unsigned)input[i],
                   (unsigned)flux->uptake[i], (unsigned)flux->c_basal[i],
                   (unsigned)flux->c_act[i], (unsigned)regen_applied[i],
                   (unsigned)state->cells[i].signal,
                   (unsigned)state->cells[i].charge,
                   (unsigned)state->cells[i].energy,
                   (unsigned)pool[i]) < 0) {
            return 0;
        }
    }
    return 1;
}

int main(int argc, char **argv) {
    int law, scenario, packed;
    uint32_t seed, ticks;
    EveE1State state;
    EveE1Flux flux;
    uint8_t pool[EVE_CELLS], input[EVE_CELLS], regen[EVE_CELLS], regen_applied[EVE_CELLS];

    if (argc < 5 || argc > 6) goto usage;
    law = find_name(argv[1], law_names, LAW_COUNT);
    scenario = find_name(argv[2], scenario_names, SCEN_COUNT);
    if (law < 0 || scenario < 0 || !parse_u32(argv[3], &seed) ||
        !parse_u32(argv[4], &ticks) || ticks == 0u ||
        (scenario == SCEN_RANDOM_SHOCK && seed == 0u)) {
        goto usage;
    }
    packed = argc == 6;
    if (packed && strcmp(argv[5], "packed") != 0) goto usage;

#ifdef _WIN32
    if (packed && _setmode(_fileno(stdout), _O_BINARY) < 0) return EXIT_FAILURE;
#endif

    init_run((enum Scenario)scenario, &state, pool);
    if (packed) {
        if (!emit_header(&state, pool)) return EXIT_FAILURE;
    } else {
        if (puts("tick,cell,input,uptake,c_basal,c_act,regen,signal,charge,energy,pool") == EOF) {
            return EXIT_FAILURE;
        }
    }

    while (state.tick < ticks) {
        env_fields((enum Scenario)scenario, state.tick + UINT32_C(1), &seed,
                   input, regen);
        e1b_step((enum Law)law, &state, input, pool, &flux);
        env_apply(pool, flux.uptake, regen, regen_applied);
        if (!emit_tick(&state, pool, input, &flux, regen_applied, packed)) {
            return EXIT_FAILURE;
        }
    }
    return fflush(stdout) == 0 ? EXIT_SUCCESS : EXIT_FAILURE;

usage:
    fputs("Usage: eve_pass02b LAW SCENARIO SEED TICKS [packed]\n", stderr);
    return EXIT_FAILURE;
}
