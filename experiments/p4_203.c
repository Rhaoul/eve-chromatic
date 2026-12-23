/* C99 host only. Record payload, input and uptake for each relative update. */
#include "frozen_predictors.h"

enum { CUT=16, WIDTH=180 };
static uint8_t branch[HORIZON+1][WIDTH];

static void run(int v, int replay) {
    uint8_t row[WIDTH];
    const uint8_t *pre=states[0][CUT-1];
    restore(replay ? start : pre);
    for (int t=replay ? 1 : CUT;t<=HORIZON;t++) {
        override_reads=(t==CUT);
        if (override_reads) {
            incoming_l=v ? (uint8_t)v : pre[60];
            incoming_r=v ? (uint8_t)v : pre[4];
        }
        step(t==1);
        p10_pack_payload(row);
        memcpy(row+148,p10_input,16);
        memcpy(row+164,p10_uptake,16);
        if (!v || t<CUT) assert(!memcmp(row,states[0][t],148));
        if (t<CUT) continue;
        if (replay) assert(!memcmp(row,branch[t],WIDTH));
        else memcpy(branch[t],row,WIDTH);
    }
}

static void emit_hex(const uint8_t *p,int length) {
    for (int i=0;i<length;i++) printf("%02x",(unsigned)p[i]);
}

int main(void) {
    unsigned long seed;
    if (scanf("%lu",&seed)!=1 || seed!=764001UL) return 2;
    prepare((uint32_t)seed,'P',4);
    int natural=reference(0,1);
    printf("%d ",natural);
    emit_hex(states[0][CUT-1],148);
    const int arms[]={0,203,204};
    for (int i=0;i<3;i++) {
        run(arms[i],0);
        run(arms[i],1);
        for (int t=CUT;t<=HORIZON;t++) emit_hex(branch[t],WIDTH);
    }
    putchar('\n');
    return ferror(stdout)!=0;
}
