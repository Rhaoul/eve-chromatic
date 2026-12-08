#include "eve.h"
#include <assert.h>
#include <stddef.h>
#include <stdio.h>

static void same(const EveState *a, const EveState *b) {
    uint8_t i;
    assert(a->tick == b->tick);
    for (i = 0; i < EVE_CELLS; ++i) {
        assert(a->cells[i].signal == b->cells[i].signal);
        assert(a->cells[i].charge == b->cells[i].charge);
    }
}

int main(void) {
    EveState a, b;
    uint8_t input[EVE_CELLS] = {0};
    unsigned t;
    eve_init(&a); eve_init(&b);
    same(&a, &b);
    eve_step(&a, NULL); eve_step(&b, input); same(&a, &b);
    assert(a.tick == 1 && a.cells[0].signal == 0);
    input[0] = 128;
    eve_step(&a, input); eve_step(&b, input); same(&a, &b);
    assert(a.cells[0].signal == 124 && a.cells[0].charge == 7);
    assert(a.cells[1].signal == 0 && a.cells[15].signal == 0);
    eve_step(&a, NULL); eve_step(&b, NULL); same(&a, &b);
    assert(a.cells[1].signal == 58 && a.cells[15].signal == 58);
    assert(a.cells[2].signal == 0);
    for (t = 0; t < 10000u; ++t) {
        input[t % EVE_CELLS] = (uint8_t)(t & 255u);
        eve_step(&a, input); eve_step(&b, input); same(&a, &b);
    }
    assert(a.tick == 10003u);
    a.tick = UINT32_MAX; eve_step(&a, NULL); assert(a.tick == 0);
    eve_init(&a); eve_init(&b); same(&a, &b);
    printf("E0 smoke tests OK; sizeof(EveState)=%zu bytes on host\n", sizeof a);
    return 0;
}
