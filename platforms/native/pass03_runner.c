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

#define E2_POOL_MAX 64u
#define E2_UPTAKE_CAP 12u
#define E2_BASAL_COST 2u
#define E2_W_MIN 8u
#define E2_W_MAX 56u
#define E2_W_INIT 32u
#define E2_PHASE1_TICKS 512u
#define E2_PHASE2_TICKS 256u

typedef struct {
    uint8_t signal;
    uint8_t charge;
    uint8_t energy;
    uint8_t w_left;
} EveE2Cell;

typedef struct {
    EveE2Cell cells[EVE_CELLS];
    uint32_t tick;
} EveE2State;

enum History {
    HIST_STEADY,
    HIST_WAVE_CW,
    HIST_WAVE_CCW,
    HIST_SOURCE_0,
    HIST_SOURCE_0_8,
    HIST_ISO_RANDOM,
    HIST_COUNT
};

enum Condition {
    COND_PLASTIC,
    COND_FIXED,
    COND_SHUFFLED,
    COND_COUNT
};

enum Probe {
    PROBE_PULSE0,
    PROBE_WAVE_CW,
    PROBE_WAVE_CCW,
    PROBE_COUNT
};

static const char *const hist_names[HIST_COUNT] = {
    "steady", "wave-cw", "wave-ccw", "source-0", "source-0-8", "iso-random"
};

static const char *const cond_names[COND_COUNT] = {
    "plastic", "fixed", "shuffled"
};

static const char *const probe_names[PROBE_COUNT] = {
    "probe-pulse0", "probe-wave-cw", "probe-wave-ccw"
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

static void reset_dynamics(EveE2State *state, uint8_t pool[EVE_CELLS], int reset_w) {
    uint8_t i;
    for (i = 0u; i < EVE_CELLS; ++i) {
        state->cells[i].signal = 64u;
        state->cells[i].charge = 0u;
        state->cells[i].energy = 128u;
        if (reset_w) state->cells[i].w_left = E2_W_INIT;
        pool[i] = 32u;
    }
}

/* Pure E2 step: returns 1 if exact conservation holds, 0 otherwise. */
static int e2_step(EveE2State *state, const uint8_t input[EVE_CELLS],
                   uint8_t pool[EVE_CELLS], uint8_t regen, int plastic_on) {
    EveE2Cell next[EVE_CELLS];
    uint8_t i;
    int32_t e_before = 0, e_after = 0, p_before = 0, p_after = 0;
    int32_t sum_up = 0, sum_cb = 0, sum_ca = 0, sum_rg = 0;

    for (i = 0u; i < EVE_CELLS; ++i) {
        const EveE2Cell *cell = &state->cells[i];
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
            demand = min_u8(E2_UPTAKE_CAP, (uint8_t)((cell->signal >> 4) + 4u));
        }
        uptake = min_u8(demand, min_u8(pool[i], room));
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

        {
            uint8_t after = (uint8_t)(pool[i] - uptake);
            uint8_t add = min_u8(regen, (uint8_t)(E2_POOL_MAX - after));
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

static void phase1_input(enum History hist, uint32_t t, uint32_t *rng,
                         uint8_t input[EVE_CELLS]) {
    memset(input, 0, EVE_CELLS);
    switch (hist) {
    case HIST_STEADY:
        break;
    case HIST_WAVE_CW:
        if ((t & 1u) == 1u) {
            input[((t - 1u) >> 1) & 15u] = 128u;
        }
        break;
    case HIST_WAVE_CCW:
        if ((t & 1u) == 1u) {
            uint8_t idx = (uint8_t)((16u - (((t - 1u) >> 1) & 15u)) & 15u);
            input[idx] = 128u;
        }
        break;
    case HIST_SOURCE_0:
        if (((t - 1u) & 15u) == 0u) input[0] = 128u;
        break;
    case HIST_SOURCE_0_8:
        if (((t - 1u) & 15u) == 0u) input[0] = 128u;
        else if (((t - 1u) & 15u) == 8u) input[8] = 128u;
        break;
    case HIST_ISO_RANDOM:
        if (((t - 1u) & 3u) == 0u) {
            input[xorshift32(rng) & 15u] = 128u;
        }
        break;
    default:
        break;
    }
}

static void phase2_input(enum Probe probe, uint32_t t, uint8_t input[EVE_CELLS]) {
    memset(input, 0, EVE_CELLS);
    switch (probe) {
    case PROBE_PULSE0:
        if (t == 1u) input[0] = 128u;
        break;
    case PROBE_WAVE_CW:
        if (t <= 64u && (t & 1u) == 1u) {
            input[((t - 1u) >> 1) & 15u] = 96u;
        }
        break;
    case PROBE_WAVE_CCW:
        if (t <= 64u && (t & 1u) == 1u) {
            uint8_t idx = (uint8_t)((16u - (((t - 1u) >> 1) & 15u)) & 15u);
            input[idx] = 96u;
        }
        break;
    default:
        break;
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

int main(int argc, char **argv) {
    int hist, cond, probe;
    uint32_t seed, t;
    EveE2State state;
    uint8_t pool[EVE_CELLS], input[EVE_CELLS];
    uint8_t w_raw[EVE_CELLS], w_p2[EVE_CELLS], rec[4u * EVE_CELLS];
    uint8_t i;

    if (argc != 5) goto usage;
    hist = find_name(argv[1], hist_names, HIST_COUNT);
    if (!parse_u32(argv[2], &seed) || (hist == HIST_ISO_RANDOM && seed == 0u)) goto usage;
    cond = find_name(argv[3], cond_names, COND_COUNT);
    probe = find_name(argv[4], probe_names, PROBE_COUNT);
    if (hist < 0 || cond < 0 || probe < 0) goto usage;

#ifdef _WIN32
    if (_setmode(_fileno(stdout), _O_BINARY) < 0) return EXIT_FAILURE;
#endif

    state.tick = 0u;
    reset_dynamics(&state, pool, 1);

    /* Phase 1: differentiation (512 ticks) */
    for (t = 1u; t <= E2_PHASE1_TICKS; ++t) {
        phase1_input((enum History)hist, t, &seed, input);
        if (!e2_step(&state, input, pool, 6u, cond != COND_FIXED)) {
            fputs("Phase 1 conservation failure\n", stderr);
            return EXIT_FAILURE;
        }
    }

    for (i = 0u; i < EVE_CELLS; ++i) w_raw[i] = state.cells[i].w_left;
    if (cond == COND_FIXED) {
        for (i = 0u; i < EVE_CELLS; ++i) w_p2[i] = E2_W_INIT;
    } else if (cond == COND_SHUFFLED) {
        for (i = 0u; i < EVE_CELLS; ++i) w_p2[i] = w_raw[(i * 5u + 3u) & 15u];
    } else {
        for (i = 0u; i < EVE_CELLS; ++i) w_p2[i] = w_raw[i];
    }
    for (i = 0u; i < EVE_CELLS; ++i) state.cells[i].w_left = w_p2[i];

    if (fwrite(w_raw, 1, EVE_CELLS, stdout) != EVE_CELLS ||
        fwrite(w_p2, 1, EVE_CELLS, stdout) != EVE_CELLS) {
        return EXIT_FAILURE;
    }

    /* Reset dynamics before Phase 2; keep frozen weights only */
    reset_dynamics(&state, pool, 0);
    for (t = 1u; t <= E2_PHASE2_TICKS; ++t) {
        phase2_input((enum Probe)probe, t, input);
        if (!e2_step(&state, input, pool, 6u, 0)) {
            fputs("Phase 2 conservation failure\n", stderr);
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
    fputs("Usage: eve_pass03 HISTORY SEED CONDITION PROBE\n", stderr);
    return EXIT_FAILURE;
}
