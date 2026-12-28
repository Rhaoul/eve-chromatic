/* Autonomous host replay after tick 665, with no new stimulus. */
#include "frozen_predictors.h"

int main(void) {
    unsigned v;
    while (scanf("%2x", &v) == 1) {
        uint8_t pre[148], row[180];
        pre[0] = (uint8_t)v;
        for (unsigned j = 1; j < sizeof pre; ++j) {
            if (scanf("%2x", &v) != 1) return 2;
            pre[j] = (uint8_t)v;
        }
        restore(pre);
        uint32_t rng = p10_rng_endo;
        for (unsigned t = 666; t <= 709; ++t) {
            step(0);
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
