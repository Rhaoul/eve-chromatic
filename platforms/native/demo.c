#include "eve.h"
#include <inttypes.h>
#include <stdio.h>

int main(void) {
    EveState state;
    uint8_t input[EVE_CELLS] = {0};
    unsigned t, i;
    eve_init(&state);
    puts("tick,cell,input,signal,charge");
    for (t = 0; t < 128u; ++t) {
        input[0] = (t == 0u) ? 128u : 0u;
        eve_step(&state, input);
        for (i = 0; i < EVE_CELLS; ++i) {
            printf("%" PRIu32 ",%u,%u,%u,%u\n", state.tick, i,
                   (unsigned)input[i], (unsigned)state.cells[i].signal,
                   (unsigned)state.cells[i].charge);
        }
    }
    return 0;
}
