/* Host-only receiver-zero read substitution, with continuous replay. */
#include "frozen_predictors.h"

enum { CUT=13, WIDTH=180 };
static uint8_t branch[HORIZON+1][WIDTH];

static void run(uint32_t seed,const uint8_t *pre,int value,int replay) {
    uint8_t row[WIDTH];
    override_reads=0;
    if (replay) {
        prepare(seed,'P',4);
        for (int t=1;t<CUT;t++) step(t==11);
    } else {
        restore(pre);
    }
    p10_pack_payload(row);
    assert(!memcmp(row,pre,148));
    for (int t=CUT;t<=HORIZON;t++) {
        override_reads=(t==CUT && value!=0);
        incoming_l=incoming_r=(uint8_t)value;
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
    const int arms[]={0,33,34};
    while (scanf("%u",&seed)==1) {
        uint8_t pre[148];
        for (int j=0;j<148;j++) {
            unsigned x;
            if (scanf("%2x",&x)!=1) return 2;
            pre[j]=(uint8_t)x;
        }
        for (int k=0;k<3;k++) {
            run(seed,pre,arms[k],0);
            run(seed,pre,arms[k],1);
            for (int t=CUT;t<=HORIZON;t++)
                for (int j=0;j<WIDTH;j++) printf("%02x",(unsigned)branch[t][j]);
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
