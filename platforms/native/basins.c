/* Exhaustive host measurements of the unmodified witness, outside the ROM. */
#include "eve.h"
#include <inttypes.h>
#include <stdio.h>
#include <string.h>

#define UNIFORM_STATES UINT32_C(65536)

static uint16_t successor[UNIFORM_STATES];
static uint16_t representative[UNIFORM_STATES];
/* 0 = unseen, 1 = on the current walk, 2 = basin assigned. */
static uint8_t visited[UNIFORM_STATES];
static uint32_t period[UNIFORM_STATES];
static uint32_t basin_size[UNIFORM_STATES];

static int uniform(const EveState *state) {
    unsigned i;
    for (i = 1; i < EVE_CELLS; ++i) {
        if (state->cells[i].signal != state->cells[0].signal ||
            state->cells[i].charge != state->cells[0].charge) return 0;
    }
    return 1;
}

static uint16_t pair_id(const EveCell *cell) {
    return (uint16_t)((uint16_t)cell->signal * 256u + cell->charge);
}

static int uniform_basins(void) {
    uint32_t id;
    EveState state;
    for (id = 0; id < UNIFORM_STATES; ++id) {
        unsigned i;
        eve_init(&state);
        for (i = 0; i < EVE_CELLS; ++i) {
            state.cells[i].signal = (uint8_t)(id / 256u);
            state.cells[i].charge = (uint8_t)(id % 256u);
        }
        eve_step(&state, NULL);
        if (!uniform(&state)) {
            fputs("Uniformity invariant failed\n", stderr);
            return 1;
        }
        successor[id] = pair_id(&state.cells[0]);
    }
    for (id = 0; id < UNIFORM_STATES; ++id) {
        uint16_t node = (uint16_t)id, root;
        if (visited[node] == 2) continue;
        while (visited[node] == 0) {
            visited[node] = 1;
            node = successor[node];
        }
        if (visited[node] == 2) {
            root = representative[node];
        } else {
            uint16_t member = node;
            uint32_t length = 0;
            root = node;
            do {
                if (member < root) root = member;
                ++length;
                member = successor[member];
            } while (member != node);
            period[root] = length;
        }
        node = (uint16_t)id;
        while (visited[node] == 1) {
            visited[node] = 2;
            representative[node] = root;
            ++basin_size[root];
            node = successor[node];
        }
    }
    puts("signal,charge,period,basin_size");
    for (id = 0; id < UNIFORM_STATES; ++id) {
        if (period[id] != 0)
            printf("%u,%u,%" PRIu32 ",%" PRIu32 "\n", (unsigned)(id / 256u),
                   (unsigned)(id % 256u), period[id], basin_size[id]);
    }
    return 0;
}

static void impulse_sweep(void) {
    unsigned amplitude;
    puts("amplitude,outcome,observation_tick");
    for (amplitude = 0; amplitude <= 255u; ++amplitude) {
        EveState state;
        uint8_t input[EVE_CELLS] = {0};
        const char *outcome = "censored";
        eve_init(&state);
        input[0] = (uint8_t)amplitude;
        do {
            eve_step(&state, state.tick == 0 ? input : NULL);
            if (uniform(&state)) {
                uint16_t id = pair_id(&state.cells[0]);
                if (id == 0 || id == UINT16_MAX) {
                    outcome = id == 0 ? "rest" : "lock";
                    break;
                }
            }
        } while (state.tick < 1024u);
        printf("%u,%s,%" PRIu32 "\n", amplitude, outcome, state.tick);
    }
}

int main(int argc, char **argv) {
    if (argc == 2 && strcmp(argv[1], "uniform") == 0) return uniform_basins();
    if (argc == 2 && strcmp(argv[1], "impulse") == 0) {
        impulse_sweep();
        return 0;
    }
    fputs("Usage: eve_basins uniform|impulse\n", stderr);
    return 2;
}
