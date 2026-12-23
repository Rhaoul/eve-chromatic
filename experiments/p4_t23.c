/* Host only. Restore the complete post-22 state before each intervention. */
#include "frozen_predictors.h"

enum { CUT=23, DELAY=10, WIDTH=149 };
static uint8_t history[HORIZON+1][WIDTH], branch[HORIZON+1][WIDTH];

static void run(int v, int replay) {
    uint8_t row[WIDTH];
    restore(replay ? start : history[CUT-1]);
    for (int t=replay ? 1 : CUT;t<=HORIZON;t++) {
        if (t==22) p10_organism.cells[0].energy=5;
        override_reads=(t==22 || (t==CUT && v!=0));
        if (override_reads) incoming_l=incoming_r=(uint8_t)(t==22 ? 53 : v);
        step(t==DELAY);
        assert(p10_input[0]==((t==1 || t==DELAY+1) ? 128 : 0));
        p10_pack_payload(row);
        row[148]=p10_uptake[0];
        if (t<22) {
            assert(!memcmp(row,states[0][t],148));
        } else if (!v) {
            memcpy(history[t],row,WIDTH);
        } else if (t==22) {
            assert(!memcmp(history[t],row,WIDTH));
        } else if (replay) {
            assert(!memcmp(branch[t],row,WIDTH));
        } else {
            if (v==49) assert(!memcmp(history[t],row,WIDTH));
            memcpy(branch[t],row,WIDTH);
        }
    }
}

static void emit_hex(const uint8_t *p, int length) {
    for (int i=0;i<length;i++) printf("%02x",(unsigned)p[i]);
}

int main(void) {
    unsigned long seed;
    while (scanf("%lu",&seed)==1) {
        if (seed!=762104UL && seed!=762873UL) return 2;
        prepare((uint32_t)seed,'P',4);
        int natural=reference(0,DELAY);
        run(0,1);
        assert(history[22][60]==49 && history[22][4]==49);
        printf("%lu %d ",seed,natural);
        emit_hex(states[0][21],148);
        emit_hex(history[22],WIDTH);
        for (int v=49;v<=50;v++) {
            run(v,0);
            run(v,1);
            for (int t=CUT;t<=HORIZON;t++) emit_hex(branch[t],WIDTH);
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
