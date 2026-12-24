/* Host only. Reuse the archived +1 pulse and the same closed loop. */
#include "pulse_576.h"

int main(void) {
    unsigned cut, probe, v;
    while (scanf("%u %u", &cut, &probe) == 2) {
        uint8_t pre[148], row[180];
        assert(cut >= 576 && cut <= 600 && probe <= 1);
        for (unsigned j = 0; j < sizeof pre; ++j) {
            if (scanf("%2x", &v) != 1) return 2;
            pre[j] = (uint8_t)v;
        }
        restore(pre);
        for (unsigned t = cut + 1; t <= 601; ++t) {
            if (probe && t == 577) plus_one();
            else step(0);
            p10_pack_payload(row);
            memcpy(row + 148, p10_input, 16);
            memcpy(row + 164, p10_uptake, 16);
            for (unsigned j = 0; j < sizeof row; ++j) printf("%02x", (unsigned)row[j]);
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
