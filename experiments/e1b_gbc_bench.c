#include <stdint.h>
#include <string.h>

#ifdef E1B_GBC
#include <gb/gb.h>
#include <gb/cgb.h>
#else
#include <stdio.h>
#endif

#define E1B_CELLS 16u
#define E1B_POOL_MAX 64u
#define E1B_UPTAKE_CAP 12u
#define E1B_BASAL_COST 2u
#define E1B_SNAP_BYTES 68u
#define E1B_SNAP_COUNT 12u
#define E1B_TOTAL_BYTES (E1B_SNAP_BYTES * E1B_SNAP_COUNT)

typedef struct {
    uint8_t signal;
    uint8_t charge;
    uint8_t energy;
} E1bCell;

typedef struct {
    E1bCell cells[E1B_CELLS];
    uint32_t tick;
} E1bState;

static uint8_t clip_u8(int16_t value) {
    if (value < 0) return 0u;
    if (value > 255) return 255u;
    return (uint8_t)value;
}

static uint8_t min_u8(uint8_t a, uint8_t b) {
    return a < b ? a : b;
}

void e1b_init(E1bState *state, uint8_t pool[E1B_CELLS], uint32_t tick_init) {
    uint8_t i;
    state->tick = tick_init;
    for (i = 0u; i < E1B_CELLS; ++i) {
        state->cells[i].signal = 64u;
        state->cells[i].charge = 0u;
        state->cells[i].energy = 128u;
        pool[i] = 32u;
    }
}

void e1b_step(E1bState *state, const uint8_t input[E1B_CELLS],
              const uint8_t resource[E1B_CELLS], uint8_t uptake_out[E1B_CELLS]) {
    E1bCell next[E1B_CELLS];
    uint8_t i;
    for (i = 0u; i < E1B_CELLS; ++i) {
        const E1bCell *cell = &state->cells[i];
        uint8_t demand = 0u;
        uint8_t room = (uint8_t)(255u - cell->energy);
        uint8_t uptake, e_mid, c_basal, e_avail, x_next, c_act;

        if (cell->signal > 0u) {
            demand = min_u8(E1B_UPTAKE_CAP, (uint8_t)((cell->signal >> 4) + 4u));
        }
        uptake = min_u8(demand, min_u8(resource[i], room));
        e_mid = (uint8_t)(cell->energy + uptake);
        c_basal = min_u8(e_mid, E1B_BASAL_COST);
        e_avail = (uint8_t)(e_mid - c_basal);

        if (e_avail == 0u) {
            x_next = 0u;
            c_act = 0u;
        } else {
            uint8_t left = (uint8_t)((i + E1B_CELLS - 1u) & 15u);
            uint8_t right = (uint8_t)((i + 1u) & 15u);
            uint16_t diffuse = ((uint16_t)state->cells[left].signal +
                                (uint16_t)state->cells[right].signal +
                                ((uint16_t)cell->signal << 1)) >> 2;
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

        next[i].signal = x_next;
        next[i].energy = (uint8_t)(e_avail - c_act);
        next[i].charge = clip_u8((int16_t)cell->charge - 8 +
                                 (int16_t)(x_next >> 3));
        uptake_out[i] = uptake;
    }
    for (i = 0u; i < E1B_CELLS; ++i) state->cells[i] = next[i];
    state->tick += UINT32_C(1);
}

void e1b_env_apply(uint8_t pool[E1B_CELLS], const uint8_t uptake[E1B_CELLS],
                   uint8_t regen) {
    uint8_t i;
    for (i = 0u; i < E1B_CELLS; ++i) {
        uint8_t after = (uint8_t)(pool[i] - uptake[i]);
        uint8_t add = min_u8(regen, (uint8_t)(E1B_POOL_MAX - after));
        pool[i] = (uint8_t)(after + add);
    }
}

static void encode_snapshot(uint8_t *out, const E1bState *state,
                            const uint8_t pool[E1B_CELLS]) {
    uint8_t i;
    uint32_t t = state->tick;
    for (i = 0u; i < E1B_CELLS; ++i) {
        out[3u * i] = state->cells[i].signal;
        out[3u * i + 1u] = state->cells[i].charge;
        out[3u * i + 2u] = state->cells[i].energy;
    }
    for (i = 0u; i < E1B_CELLS; ++i) {
        out[48u + i] = pool[i];
    }
    out[64] = (uint8_t)t;
    out[65] = (uint8_t)(t >> 8);
    out[66] = (uint8_t)(t >> 16);
    out[67] = (uint8_t)(t >> 24);
}

uint8_t e1b_snapshots[E1B_TOTAL_BYTES];
static E1bState bench_state;
static uint8_t bench_pool[E1B_CELLS];
static uint8_t bench_input[E1B_CELLS];
static uint8_t bench_uptake[E1B_CELLS];

static void clear_input(void) {
    uint8_t i;
    for (i = 0u; i < E1B_CELLS; ++i) bench_input[i] = 0u;
}

static void run_parity_suite(void) {
    uint8_t step, snap = 0u, i;

    /* 1. steady-tight: captures at 1, 8, 32, 64 */
    e1b_init(&bench_state, bench_pool, UINT32_C(0));
    clear_input();
    for (step = 1u; step <= 64u; ++step) {
        e1b_step(&bench_state, bench_input, bench_pool, bench_uptake);
        e1b_env_apply(bench_pool, bench_uptake, 6u);
        if (step == 1u || step == 8u || step == 32u || step == 64u) {
            encode_snapshot(&e1b_snapshots[(uint16_t)snap * E1B_SNAP_BYTES],
                            &bench_state, bench_pool);
            ++snap;
        }
    }

    /* 2. famine-recovery: regen=0 on 1..32, regen=6 on 33..64; captures at 16, 32, 48, 64 */
    e1b_init(&bench_state, bench_pool, UINT32_C(0));
    clear_input();
    for (step = 1u; step <= 64u; ++step) {
        uint8_t regen = step <= 32u ? 0u : 6u;
        e1b_step(&bench_state, bench_input, bench_pool, bench_uptake);
        e1b_env_apply(bench_pool, bench_uptake, regen);
        if (step == 16u || step == 32u || step == 48u || step == 64u) {
            encode_snapshot(&e1b_snapshots[(uint16_t)snap * E1B_SNAP_BYTES],
                            &bench_state, bench_pool);
            ++snap;
        }
    }

    /* 3. shock-wrap: tick_init = 2^32 - 2; captures at 1, 2, 16, 32 */
    e1b_init(&bench_state, bench_pool, UINT32_C(4294967294));
    for (step = 1u; step <= 32u; ++step) {
        clear_input();
        if (step == 1u) bench_input[0] = 128u;
        else if (step == 2u) bench_input[8] = 128u;
        else if (step == 16u) {
            for (i = 0u; i < E1B_CELLS; ++i) bench_input[i] = 128u;
        } else if (step == 32u) bench_input[4] = 255u;
        e1b_step(&bench_state, bench_input, bench_pool, bench_uptake);
        e1b_env_apply(bench_pool, bench_uptake, 6u);
        if (step == 1u || step == 2u || step == 16u || step == 32u) {
            encode_snapshot(&e1b_snapshots[(uint16_t)snap * E1B_SNAP_BYTES],
                            &bench_state, bench_pool);
            ++snap;
        }
    }
}

#ifdef E1B_GBC
volatile uint8_t e1b_ready;
volatile uint8_t e1b_paced_done;
volatile uint8_t e1b_frames;

static void on_vblank(void) {
    ++e1b_frames;
}

void main(void) {
    uint8_t step, i, mark;
    cpu_slow();
    disable_interrupts();
    run_parity_suite();
    e1b_init(&bench_state, bench_pool, UINT32_C(0));
    e1b_ready = 1u;

    add_VBL(on_vblank);
    set_interrupts(VBL_IFLAG);
    enable_interrupts();
    vsync();
    mark = e1b_frames;

    for (step = 1u; step <= 64u; ++step) {
        uint8_t regen = (step >= 33u && step <= 48u) ? 0u : 6u;
        clear_input();
        if (step == 17u) bench_input[0] = 128u;
        else if (step == 24u) {
            for (i = 0u; i < E1B_CELLS; ++i) bench_input[i] = 128u;
        }
        e1b_step(&bench_state, bench_input, bench_pool, bench_uptake);
        e1b_env_apply(bench_pool, bench_uptake, regen);
        if (step == 64u) break;
        while ((uint8_t)(e1b_frames - mark) < 6u) vsync();
        mark = (uint8_t)(mark + 6u);
    }
    e1b_paced_done = 1u;
    for (;;) vsync();
}
#else
int main(int argc, char **argv) {
    FILE *out;
    if (argc != 2 || (out = fopen(argv[1], "wb")) == NULL) return 1;
    run_parity_suite();
    if (fwrite(e1b_snapshots, 1, E1B_TOTAL_BYTES, out) != E1B_TOTAL_BYTES) return 1;
    return fclose(out) == 0 ? 0 : 1;
}
#endif
