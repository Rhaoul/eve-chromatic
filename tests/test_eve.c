#include "eve.h"
#include <assert.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>

static void same_cells(const EveState *a, const EveState *b, unsigned offset) {
    unsigned i;
    for (i = 0; i < EVE_CELLS; ++i) {
        unsigned j = (i + offset) % EVE_CELLS;
        assert(a->cells[i].signal == b->cells[j].signal);
        assert(a->cells[i].charge == b->cells[j].charge);
    }
}

static void same(const EveState *a, const EveState *b) {
    assert(a->tick == b->tick);
    same_cells(a, b, 0);
}

static void test_silence(void) {
    EveState a, b;
    const uint8_t zero[EVE_CELLS] = {0};
    unsigned i, t;
    memset(&a, 255, sizeof a);
    eve_init(&a);
    eve_init(&b);
    for (t = 0; t <= 128u; ++t) {
        same(&a, &b);
        assert(a.tick == t);
        for (i = 0; i < EVE_CELLS; ++i) {
            assert(a.cells[i].signal == 0 && a.cells[i].charge == 0);
        }
        eve_step(&a, NULL);
        eve_step(&b, zero);
    }
}

static void test_clipping_and_rounding(void) {
    /* Each row specifies the old neighbourhood and the new centre. */
    static const struct {
        uint8_t left, right, signal, charge, input, next_signal, next_charge;
    } cases[] = {
        {0, 0, 0, 255, 0, 0, 247},
        {0, 0, 0, 0, 3, 0, 0},
        {0, 0, 0, 0, 4, 0, 0},
        {0, 0, 0, 0, 5, 1, 0},
        {1, 2, 0, 1, 254, 251, 24},
        {7, 7, 0, 0, 251, 254, 23},
        {7, 7, 0, 0, 252, 255, 23},
        {7, 7, 0, 0, 253, 255, 23},
        {0, 0, 0, 7, 0, 0, 0},
        {0, 0, 0, 8, 0, 0, 0},
        {0, 0, 0, 9, 0, 0, 1},
        {255, 255, 255, 231, 255, 255, 254},
        {255, 255, 255, 232, 255, 255, 255},
        {255, 255, 255, 233, 255, 255, 255},
        {255, 255, 255, 0, 255, 255, 23}
    };
    size_t i;
    for (i = 0; i < sizeof cases / sizeof cases[0]; ++i) {
        EveState state;
        uint8_t input[EVE_CELLS] = {0};
        eve_init(&state);
        state.cells[EVE_CELLS - 1u].signal = cases[i].left;
        state.cells[1].signal = cases[i].right;
        state.cells[0].signal = cases[i].signal;
        state.cells[0].charge = cases[i].charge;
        input[0] = cases[i].input;
        eve_step(&state, input);
        assert(state.cells[0].signal == cases[i].next_signal);
        assert(state.cells[0].charge == cases[i].next_charge);
    }
}

static void test_synchronous_wave(void) {
    /* Distance from cell 0 on the ring, after a single external pulse. */
    const uint8_t signal[3][3] = {{124, 0, 0}, {57, 58, 0}, {81, 53, 25}};
    const uint8_t centre_charge[3] = {7, 6, 8};
    uint8_t pulse[EVE_CELLS] = {128};
    EveState state;
    unsigned i, t;
    eve_init(&state);
    for (t = 0; t < 3u; ++t) {
        eve_step(&state, t == 0u ? pulse : NULL);
        for (i = 0; i < EVE_CELLS; ++i) {
            unsigned d = i <= EVE_CELLS / 2u ? i : EVE_CELLS - i;
            assert(state.cells[i].signal == (d < 3u ? signal[t][d] : 0u));
            assert(state.cells[i].charge == (d == 0u ? centre_charge[t] : 0u));
        }
    }
}

static void test_rotation_and_input(void) {
    unsigned offset, i, t;
    for (offset = 0; offset < EVE_CELLS; ++offset) {
        EveState a, b;
        eve_init(&a);
        eve_init(&b);
        for (i = 0; i < EVE_CELLS; ++i) {
            a.cells[i].signal = (uint8_t)(19u * i);
            a.cells[i].charge = (uint8_t)(13u * i + 37u);
            b.cells[(i + offset) % EVE_CELLS] = a.cells[i];
        }
        for (t = 0; t < 8u; ++t) {
            uint8_t field[EVE_CELLS], rotated[EVE_CELLS], copy[EVE_CELLS];
            for (i = 0; i < EVE_CELLS; ++i) {
                field[i] = (uint8_t)((i * 11u + t * 7u) % 31u);
                rotated[(i + offset) % EVE_CELLS] = field[i];
            }
            memcpy(copy, field, sizeof field);
            eve_step(&a, field);
            assert(memcmp(copy, field, sizeof field) == 0);
            eve_step(&b, rotated);
            same_cells(&a, &b, offset);
            assert(a.tick == b.tick);
        }
    }
}

static void test_saturated_state(void) {
    EveState state, saturated;
    uint8_t input[EVE_CELLS];
    unsigned i, t;
    eve_init(&saturated);
    for (i = 0; i < EVE_CELLS; ++i) {
        saturated.cells[i].signal = 255;
        saturated.cells[i].charge = 255;
        input[i] = (uint8_t)(17u * i);
    }
    state = saturated;
    for (t = 0; t < 16u; ++t) {
        eve_step(&state, t % 2u ? input : NULL);
        same_cells(&state, &saturated, 0);
    }
}

static void test_tick_wrap(void) {
    EveState high, low;
    const uint8_t pulse[EVE_CELLS] = {128};
    const uint32_t expected[] = {UINT32_MAX, 0, 1};
    unsigned t;
    eve_init(&low);
    high = low;
    high.tick = UINT32_MAX - UINT32_C(1);
    for (t = 0; t < 3u; ++t) {
        eve_step(&low, t == 0u ? pulse : NULL);
        eve_step(&high, t == 0u ? pulse : NULL);
        assert(high.tick == expected[t]);
        assert(low.tick == t + 1u);
        same_cells(&low, &high, 0);
    }
}

static void test_determinism(void) {
    EveState a, b;
    uint8_t input[EVE_CELLS] = {0};
    unsigned t;
    eve_init(&a);
    eve_init(&b);
    for (t = 0; t < 10000u; ++t) {
        input[t % EVE_CELLS] = (uint8_t)(t & 255u);
        eve_step(&a, input);
        eve_step(&b, input);
        same(&a, &b);
    }
    assert(a.tick == 10000u);
}

int main(void) {
    test_silence();
    test_clipping_and_rounding();
    test_synchronous_wave();
    test_rotation_and_input();
    test_saturated_state();
    test_tick_wrap();
    test_determinism();
    printf("E0 tests OK; sizeof(EveCell)=%zu; sizeof(EveState)=%zu bytes on host\n",
           sizeof(EveCell), sizeof(EveState));
    return 0;
}
