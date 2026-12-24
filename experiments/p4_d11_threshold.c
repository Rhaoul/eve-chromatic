/* Host only, inclusive 18 through 22. Restore or reconstruct the donor state, then edit energy once. */
#include "frozen_predictors.h"

enum { WIDTH=180 };
static uint8_t branch[HORIZON+1][WIDTH];

static void run(uint32_t seed,const uint8_t *pre,int base,int energy,int replay) {
    uint8_t row[WIDTH];
    override_reads=0;
    if (replay) {
        prepare(seed,'P',4);
        for (int t=1;t<=14;t++) {
            override_reads=(t==13);
            incoming_l=incoming_r=(uint8_t)base;
            step(t==11);
        }
    } else {
        restore(pre);
    }
    p10_pack_payload(row);
    assert(!memcmp(row,pre,148));
    assert(!override_reads && pre[2]==(base==33 ? 18 : 22));
    p10_organism.cells[0].energy=(uint8_t)energy;
    p10_pack_payload(row);
    for (int j=0;j<148;j++) assert(row[j]==(j==2 ? energy : pre[j]));
    for (int t=15;t<=HORIZON;t++) {
        step(0);
        p10_pack_payload(row);
        memcpy(row+148,p10_input,16);
        memcpy(row+164,p10_uptake,16);
        if (replay) assert(!memcmp(row,branch[t],WIDTH));
        else memcpy(branch[t],row,WIDTH);
    }
}

int main(void) {
    unsigned seed;
    while (scanf("%u",&seed)==1) {
        for (int base=33;base<=34;base++) {
            uint8_t pre[148];
            for (int j=0;j<148;j++) {
                unsigned x;
                if (scanf("%2x",&x)!=1) return 2;
                pre[j]=(uint8_t)x;
            }
            for (int energy=18;energy<=22;energy++) {
                run(seed,pre,base,energy,0);
                run(seed,pre,base,energy,1);
                for (int t=15;t<=HORIZON;t++)
                    for (int j=0;j<WIDTH;j++) printf("%02x",(unsigned)branch[t][j]);
            }
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
