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

#define E4_POOL_MAX 64u
#define E4_UPTAKE_CAP 12u
#define E4_BASAL_COST 2u
#define E4_W_MIN 8u
#define E4_W_MAX 56u
#define E4_W_INIT 32u
#define E4_P1_END 512u
#define E4_P2_END 768u
#define E4_P3_END 896u

typedef struct {
    uint8_t signal;
    uint8_t charge;
    uint8_t energy;
    uint8_t w_left;
} EveE4Cell;

typedef struct {
    EveE4Cell cells[EVE_CELLS];
    uint32_t tick;
} EveE4State;

enum EnvHistory {
    ENV_CW,
    ENV_CCW,
    ENV_HOTSPOT0,
    ENV_HOTSPOT8,
    ENV_COUNT
};

enum Arm {
    ARM_PLASTIC,
    ARM_FROZEN,
    ARM_COUNT
};

static const char *const env_names[ENV_COUNT] = {
    "env-cw", "env-ccw", "env-hotspot0", "env-hotspot8"
};

static const char *const arm_names[ARM_COUNT] = {
    "plastic", "frozen"
};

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

static int e4_step(EveE4State *state, const uint8_t input[EVE_CELLS],
                   uint8_t pool[EVE_CELLS], uint8_t regen, int plastic_on) {
    EveE4Cell next[EVE_CELLS];
    uint8_t i;
    int32_t e_before = 0, e_after = 0, p_before = 0, p_after = 0;
    int32_t sum_up = 0, sum_cb = 0, sum_ca = 0, sum_rg = 0;

    for (i = 0u; i < EVE_CELLS; ++i) {
        const EveE4Cell *cell = &state->cells[i];
        uint8_t demand = 0u;
        uint8_t room = (uint8_t)(255u - cell->energy);
        uint8_t uptake, e_mid, c_basal, e_avail, x_next, c_act, w_next;
        uint8_t left = (uint8_t)((i + EVE_CELLS - 1u) & 15u);
        uint8_t right = (uint8_t)((i + 1u) & 15u);
        uint8_t x_l = state->cells[left].signal;
        uint8_t x_r = state->cells[right].signal;

        e_before += cell->energy;
        p_before += pool[i];

        if (cell->signal > 0u) {
            demand = min_u8(E4_UPTAKE_CAP, (uint8_t)((cell->signal >> 4) + 4u));
        }
        uptake = min_u8(demand, min_u8(pool[i], room));
        e_mid = (uint8_t)(cell->energy + uptake);
        c_basal = min_u8(e_mid, E4_BASAL_COST);
        e_avail = (uint8_t)(e_mid - c_basal);

        if (e_avail == 0u) {
            x_next = 0u;
            c_act = 0u;
        } else {
            uint16_t wl = cell->w_left;
            uint16_t wr = (uint16_t)(64u - wl);
            uint16_t diffuse = (wl * (uint16_t)x_l + wr * (uint16_t)x_r +
                                64u * (uint16_t)cell->signal) >> 7;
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
            if ((uint16_t)x_l >= (uint16_t)x_r + 8u && w_next < E4_W_MAX) {
                ++w_next;
            } else if ((uint16_t)x_r >= (uint16_t)x_l + 8u && w_next > E4_W_MIN) {
                --w_next;
            }
        }

        next[i].signal = x_next;
        next[i].energy = (uint8_t)(e_avail - c_act);
        next[i].charge = clip_u8((int16_t)cell->charge - 8 +
                                 (int16_t)(x_next >> 3));
        next[i].w_left = w_next;

        {
            uint8_t after = (uint8_t)(pool[i] - uptake);
            uint8_t add = min_u8(regen, (uint8_t)(E4_POOL_MAX - after));
            pool[i] = (uint8_t)(after + add);
            sum_rg += add;
            p_after += pool[i];
        }
        e_after += next[i].energy;
        sum_up += uptake;
        sum_cb += c_basal;
        sum_ca += c_act;
    }

    for (i = 0u; i < EVE_CELLS; ++i) state->cells[i] = next[i];
    state->tick += UINT32_C(1);

    return (e_after - e_before == sum_up - sum_cb - sum_ca) &&
           (p_after - p_before == sum_rg - sum_up);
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

int main(int argc, char **argv) {
    static const uint8_t hot0[4] = {0u, 0u, 15u, 1u};
    static const uint8_t hot8[4] = {8u, 8u, 7u, 9u};
    int env, arm;
    uint32_t seed, rng, t, events = 0u;
    uint8_t pos, i;
    EveE4State state;
    uint8_t pool[EVE_CELLS], input[EVE_CELLS];
    uint8_t w_768[EVE_CELLS], x_768[EVE_CELLS], rec[4u * EVE_CELLS];

    if (argc != 4) goto usage;
    env = find_name(argv[1], env_names, ENV_COUNT);
    if (!parse_u32(argv[2], &seed) || seed == 0u) goto usage;
    arm = find_name(argv[3], arm_names, ARM_COUNT);
    if (env < 0 || arm < 0) goto usage;

#ifdef _WIN32
    if (_setmode(_fileno(stdout), _O_BINARY) < 0) return EXIT_FAILURE;
#endif

    state.tick = 0u;
    for (i = 0u; i < EVE_CELLS; ++i) {
        state.cells[i].signal = 64u;
        state.cells[i].charge = 0u;
        state.cells[i].energy = 128u;
        state.cells[i].w_left = E4_W_INIT;
        pool[i] = 32u;
    }

    rng = seed;
    pos = (uint8_t)(rng & 15u);

    /* Phase 1: 512 ticks, exactly 128 impulses */
    for (t = 1u; t <= E4_P1_END; ++t) {
        memset(input, 0, EVE_CELLS);
        if (((t - 1u) & 3u) == 0u) {
            uint32_t r = xorshift32(&rng);
            if (env == ENV_CW) {
                pos = (r & 3u) != 0u ? (uint8_t)((pos + 1u) & 15u)
                                     : (uint8_t)((r >> 4) & 15u);
            } else if (env == ENV_CCW) {
                pos = (r & 3u) != 0u ? (uint8_t)((pos + 15u) & 15u)
                                     : (uint8_t)((r >> 4) & 15u);
            } else if (env == ENV_HOTSPOT0) {
                pos = (r & 3u) != 0u ? hot0[(r >> 2) & 3u]
                                     : (uint8_t)((r >> 4) & 15u);
            } else {
                pos = (r & 3u) != 0u ? hot8[(r >> 2) & 3u]
                                     : (uint8_t)((r >> 4) & 15u);
            }
            input[pos] = 128u;
            ++events;
        }
        if (!e4_step(&state, input, pool, 6u, arm == ARM_PLASTIC)) {
            fputs("Phase 1 conservation failure\n", stderr);
            return EXIT_FAILURE;
        }
    }
    if (events != 128u) {
        fputs("Impulse budget mismatch\n", stderr);
        return EXIT_FAILURE;
    }

    /* Phase 2: 256 ticks of silence */
    memset(input, 0, EVE_CELLS);
    for (t = E4_P1_END + 1u; t <= E4_P2_END; ++t) {
        if (!e4_step(&state, input, pool, 6u, arm == ARM_PLASTIC)) {
            fputs("Phase 2 conservation failure\n", stderr);
            return EXIT_FAILURE;
        }
    }

    for (i = 0u; i < EVE_CELLS; ++i) {
        w_768[i] = state.cells[i].w_left;
        x_768[i] = state.cells[i].signal;
    }
    if (fwrite(w_768, 1, EVE_CELLS, stdout) != EVE_CELLS ||
        fwrite(x_768, 1, EVE_CELLS, stdout) != EVE_CELLS) {
        return EXIT_FAILURE;
    }

    /* Phase 3: common 4-probe battery (769..896, plasticity frozen) */
    for (t = E4_P2_END + 1u; t <= E4_P3_END; ++t) {
        memset(input, 0, EVE_CELLS);
        if (t == 769u) input[0] = 128u;
        else if (t == 801u) input[4] = 128u;
        else if (t == 833u) input[8] = 128u;
        else if (t == 865u) input[12] = 128u;

        if (!e4_step(&state, input, pool, 6u, 0)) {
            fputs("Phase 3 conservation failure\n", stderr);
            return EXIT_FAILURE;
        }
        memcpy(rec, input, EVE_CELLS);
        for (i = 0u; i < EVE_CELLS; ++i) {
            rec[EVE_CELLS + 3u * i] = state.cells[i].signal;
            rec[EVE_CELLS + 3u * i + 1u] = state.cells[i].charge;
            rec[EVE_CELLS + 3u * i + 2u] = state.cells[i].energy;
        }
        if (fwrite(rec, 1, sizeof rec, stdout) != sizeof rec) return EXIT_FAILURE;
    }
    return fflush(stdout) == 0 ? EXIT_SUCCESS : EXIT_FAILURE;

usage:
    fputs("Usage: eve_pass05 ENV SEED ARM\n", stderr);
    return EXIT_FAILURE;
}
