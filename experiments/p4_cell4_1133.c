/* Host only. One common external input in cell 4, then autonomous steps. */
#include "frozen_predictors.h"

static void stimulate_four(uint8_t strength) {
    unsigned bit = (xorshift32(&p10_rng_endo) >> 24) & 1u;
    memset(p10_input, 0, sizeof p10_input);
    if (bit) p10_input[8] = (uint8_t)(64u + (p10_pred.omega >> 2));
    if (p10_pred.prev_y) p10_input[0] = 128u;
    p10_input[4] = strength;
    e2_step(&p10_organism, p10_input, p10_pool, p10_uptake);
    e2_env_apply(p10_pool, p10_uptake, 6u);
    e5_closed_loop_step(&p10_pred, p10_organism.cells[8].signal >= P10_EM_THRESH, 0);
}

int main(void) {
    unsigned strength, duration, v;
    while (scanf("%u %u", &strength, &duration) == 2) {
        uint8_t pre[148], row[180];
        assert(strength <= 255 && duration <= 16);
        for (unsigned j = 0; j < sizeof pre; ++j) {
            if (scanf("%2x", &v) != 1) return 2;
            pre[j] = (uint8_t)v;
        }
        restore(pre);
        uint32_t rng = p10_rng_endo;
        for (unsigned i = 0; i < 512; ++i) {
            if (i < duration) stimulate_four((uint8_t)strength);
            else step(0);
            xorshift32(&rng);
            assert(rng == p10_rng_endo);
            p10_pack_payload(row);
            memcpy(row + 148, p10_input, 16);
            memcpy(row + 164, p10_uptake, 16);
            for (unsigned j = 0; j < sizeof row; ++j) printf("%02x", (unsigned)row[j]);
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
