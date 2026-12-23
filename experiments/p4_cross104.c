/* Replay the archived cut and independently reconstruct it from P4. */
#include "frozen_predictors.h"

enum { CUT=23, WIDTH=180 };
static uint8_t branch[HORIZON+1][WIDTH], donor[148];

static void prefix(int value) {
    restore(start);
    for (int t=1;t<=19;t++) {
        override_reads=(t==16);
        if (override_reads) incoming_l=incoming_r=(uint8_t)value;
        step(t==1);
    }
    override_reads=0;
}

static void reconstruct(int index) {
    prefix(index==3 ? 204 : 203);
    if (index==1) p10_organism.cells[15].w_left=donor[63];
    if (index==2) p10_organism.cells[1].w_left=donor[7];
    for (int t=20;t<CUT;t++) step(0);
}

static void run(int index, const uint8_t *pre, int left, int right, int w, int replay) {
    uint8_t row[WIDTH];
    if (replay) reconstruct(index);
    else restore(pre);
    p10_pack_payload(row);
    assert(!memcmp(row,pre,148));
    assert(pre[3]==32);
    p10_organism.cells[0].w_left=(uint8_t)w;
    p10_pack_payload(row);
    assert(row[3]==w);
    row[3]=32;
    assert(!memcmp(row,pre,148));
    for (int t=CUT;t<=HORIZON;t++) {
        override_reads=(t==CUT);
        if (override_reads) {
            incoming_l=(uint8_t)left;
            incoming_r=(uint8_t)right;
        }
        step(0);
        p10_pack_payload(row);
        memcpy(row+148,p10_input,16);
        memcpy(row+164,p10_uptake,16);
        if (replay) assert(!memcmp(row,branch[t],WIDTH));
        else memcpy(branch[t],row,WIDTH);
    }
}

int main(void) {
    const int pairs[][2]={{53,51},{51,53},{52,52}};
    prepare(764001u,'P',4);
    prefix(204);
    p10_pack_payload(donor);
    for (int index=0;index<4;index++) {
        uint8_t pre[148];
        for (int j=0;j<148;j++) {
            unsigned x;
            if (scanf("%2x",&x)!=1) return 2;
            pre[j]=(uint8_t)x;
        }
        for (int w=31;w<=33;w++) for (int k=0;k<3;k++) {
            run(index,pre,pairs[k][0],pairs[k][1],w,0);
            run(index,pre,pairs[k][0],pairs[k][1],w,1);
            for (int t=CUT;t<=HORIZON;t++)
                for (int i=0;i<WIDTH;i++) printf("%02x",(unsigned)branch[t][i]);
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
