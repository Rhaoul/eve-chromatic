/* C99 host only. Swap homologous neighbour weights once, after update 19. */
#include "frozen_predictors.h"

enum { CUT=19, WIDTH=180 };
static uint8_t original[2][148], branch[HORIZON+1][WIDTH];

static void prefix(int v) {
    restore(start);
    for (int t=1;t<=CUT;t++) {
        override_reads=(t==16);
        if (override_reads) incoming_l=incoming_r=(uint8_t)v;
        step(t==1);
    }
    override_reads=0;
}

static void emit_hex(const uint8_t *p,int length) {
    for (int i=0;i<length;i++) printf("%02x",(unsigned)p[i]);
}

static void compare(int arm,int mask) {
    uint8_t edited[148],row[WIDTH];
    const uint8_t *donor=original[1-arm];
    memcpy(edited,original[arm],148);
    if (mask&1) edited[63]=donor[63];
    if (mask&2) edited[7]=donor[7];
    emit_hex(edited,148);
    for (int replay=0;replay<2;replay++) {
        if (!replay) restore(edited);
        else {
            prefix(203+arm);
            p10_pack_payload(row);
            assert(!memcmp(row,original[arm],148));
            if (mask&1) p10_organism.cells[15].w_left=donor[63];
            if (mask&2) p10_organism.cells[1].w_left=donor[7];
        }
        p10_pack_payload(row);
        assert(!memcmp(row,edited,148));
        assert(!override_reads);
        for (int t=CUT+1;t<=HORIZON;t++) {
            step(0);
            p10_pack_payload(row);
            memcpy(row+148,p10_input,16);
            memcpy(row+164,p10_uptake,16);
            if (replay) assert(!memcmp(row,branch[t],WIDTH));
            else memcpy(branch[t],row,WIDTH);
        }
    }
    for (int t=CUT+1;t<=HORIZON;t++) emit_hex(branch[t],WIDTH);
}

int main(void) {
    unsigned long seed;
    if (scanf("%lu",&seed)!=1 || seed!=764001UL) return 2;
    prepare((uint32_t)seed,'P',4);
    int natural=reference(0,1);
    printf("%d ",natural);
    emit_hex(states[0][15],148);
    for (int i=0;i<2;i++) {
        prefix(203+i);
        p10_pack_payload(original[i]);
    }
    for (int i=0;i<2;i++)
        for (int mask=0;mask<=3;mask++) compare(i,mask);
    putchar('\n');
    return ferror(stdin) || ferror(stdout);
}
