/* Host only. Restore after 600 or 601 and let the closed loop run. */
#include "frozen_predictors.h"

int main(void) {
    unsigned cut, v;
    while (scanf("%u", &cut) == 1) {
        uint8_t pre[148], row[180];
        assert(cut == 600 || cut == 601);
        for (unsigned j = 0; j < sizeof pre; ++j) {
            if (scanf("%2x", &v) != 1) return 2;
            pre[j] = (uint8_t)v;
        }
        restore(pre);
        uint32_t rng = p10_rng_endo;
        for (unsigned t = cut + 1; t <= 1113; ++t) {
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
