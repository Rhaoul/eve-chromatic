/* Replay cold start, P4 conditioning and one pulse at d=11. */
#include "frozen_predictors.h"

int main(void) {
    unsigned n;
    uint8_t row[180];
    while (scanf("%u",&n)==1) {
        prepare(n,'P',4);
        reference(0,11);
        p10_cold_init();
        p10_rng_endo=(n*UINT32_C(0x9e3779b9))^UINT32_C(0x11223344);
        memset(row,0,sizeof row);
        for (int t=0;t<=260+HORIZON;t++) {
            if (t) {
                step((t>=244 && t<=255) || (t>=257 && t<=260) || t==271);
                assert(!override_reads);
                memcpy(row+148,p10_input,16);
                memcpy(row+164,p10_uptake,16);
            }
            p10_pack_payload(row);
            if (t>=260) assert(!memcmp(row,states[0][t-260],148));
            for (int j=0;j<180;j++) printf("%02x",(unsigned)row[j]);
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
