/* Host only. Restore both states and stop on full deterministic reunion. */
#include "frozen_predictors.h"

static void stimulate(uint8_t strength) {
    if (!strength) {
        step(0);
        return;
    }
    unsigned bit = (xorshift32(&p10_rng_endo) >> 24) & 1u;
    memset(p10_input, 0, sizeof p10_input);
    if (bit) p10_input[8] = (uint8_t)(64u + (p10_pred.omega >> 2));
    if (p10_pred.prev_y) p10_input[0] = 128u;
    p10_input[5] = strength;
    e2_step(&p10_organism, p10_input, p10_pool, p10_uptake);
    e2_env_apply(p10_pool, p10_uptake, 6u);
    e5_closed_loop_step(&p10_pred, p10_organism.cells[8].signal >= P10_EM_THRESH, 0);
}

int main(void) {
    unsigned cut, first, last, strength, v;
    while (scanf("%u %u %u %u", &cut, &first, &last, &strength) == 4) {
        uint8_t rows[2][180];
        assert((cut == 611 || cut == 612) && strength <= 255);
        for (unsigned side = 0; side < 2; ++side) {
            for (unsigned j = 0; j < 148; ++j) {
                if (scanf("%2x", &v) != 1) return 2;
                rows[side][j] = (uint8_t)v;
            }
        }
        for (unsigned t = cut+1; t <= 1132; ++t) {
            for (unsigned side = 0; side < 2; ++side) {
                uint8_t *row = rows[side];
                restore(row);
                uint32_t rng = p10_rng_endo;
                stimulate((uint8_t)((first <= t && t <= last) ? strength : 0));
                xorshift32(&rng);
                assert(rng == p10_rng_endo);
                p10_pack_payload(row);
                memcpy(row+148, p10_input, 16);
                memcpy(row+164, p10_uptake, 16);
                for (unsigned j = 0; j < 180; ++j) printf("%02x", (unsigned)row[j]);
            }
            if (!memcmp(rows[0], rows[1], 148)) break;
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
