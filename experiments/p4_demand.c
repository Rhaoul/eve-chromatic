/* Passive P4 census. Pre-step signal, energy, pool and measured uptake. */
#include "frozen_predictors.h"

enum { FIRST=770001, SEEDS=128, WIDTH=148 };

static void record(const uint8_t *pre) {
    for (int j=0;j<3;j++) {
        int i=j==2 ? 15 : j;
        printf("%02x%02x%02x%02x",(unsigned)pre[4*i],(unsigned)pre[4*i+2],
               (unsigned)pre[64+i],(unsigned)p10_uptake[i]);
    }
}

int main(void) {
    uint8_t row[WIDTH];
    for (uint32_t n=FIRST;n<FIRST+SEEDS;n++) {
        prepare(n,'P',4);
        p10_cold_init();
        p10_rng_endo=(n*UINT32_C(0x9e3779b9))^UINT32_C(0x11223344);
        p10_pack_payload(row);
        printf("L,%lu,0,0,",(unsigned long)n);
        for (int t=1;t<=260;t++) {
            step((t>=244 && t<=255) || t>256);
            record(row);
            p10_pack_payload(row);
        }
        putchar('\n');
        assert(!memcmp(row,start,WIDTH));
        for (int d=1;d<=32;d++) {
            int death_tick=reference(0,d);
            restore(start);
            printf("L,%lu,%d,%d,",(unsigned long)n,d,death_tick);
            for (int t=1;t<=HORIZON;t++) {
                step(t==d);
                assert(!override_reads);
                p10_pack_payload(row);
                assert(!memcmp(row,states[0][t],WIDTH));
                record(states[0][t-1]);
            }
            putchar('\n');
            if ((n-FIRST)%32==0 && (d==1 || d==10 || d==22 || d==32)) {
                printf("T,%lu,%d,%d,",(unsigned long)n,d,death_tick);
                for (int t=0;t<=HORIZON;t++)
                    for (int j=0;j<WIDTH;j++)
                        printf("%02x",(unsigned)states[0][t][j]);
                putchar('\n');
            }
        }
    }
    return ferror(stdout)!=0;
}
