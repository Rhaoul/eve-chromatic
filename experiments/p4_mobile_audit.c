/* Additional check of atypical curves. Replay every amplitude from P4. */
#include "frozen_predictors.h"

int main(void) {
    unsigned long seed;
    int d,cut;
    while (scanf("%lu %d %d",&seed,&d,&cut)==3) {
        if (seed<764001UL || seed>764128UL || d<1 || d>32 || cut<16 || cut>26)
            return 2;
        for (int v=0;v<=255;v++) {
            prepare((uint32_t)seed,'P',4);
            int first=0;
            for (int t=1;t<=HORIZON;t++) {
                override_reads=(t==cut);
                if (override_reads) incoming_l=incoming_r=(uint8_t)v;
                step(t==d);
                if (t==cut) printf("%02x",(unsigned)p10_organism.cells[0].signal);
                if (!first && dead(0)) first=t;
            }
            printf("%03x",(unsigned)first);
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
