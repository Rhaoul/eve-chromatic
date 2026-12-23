/* C99 host only. One energy edit, then one overridden pair of reads. */
#include "frozen_predictors.h"

enum { CUT = 22 };
static uint8_t branch[HORIZON+1][148], taken[HORIZON+1];

static int simulate(int d, uint8_t energy, uint8_t signal, int replay) {
    uint8_t edited[148], row[148];
    int first=0;
    memcpy(edited,states[0][CUT-1],sizeof edited);
    edited[2]=energy;
    restore(replay ? start : edited);
    for (int t=replay ? 1 : CUT;t<=HORIZON;t++) {
        if (t==CUT) {
            if (replay) p10_organism.cells[0].energy=energy;
            p10_pack_payload(row);
            assert(!memcmp(row,edited,sizeof row));
        }
        override_reads=(t==CUT);
        if (override_reads) incoming_l=incoming_r=signal;
        step(t==d);
        assert(p10_input[0]==((t==1 || t==d+1) ? 128 : 0));
        if (first) assert(dead(0));
        if (!first && dead(0)) first=t;
        p10_pack_payload(row);
        if (t<CUT) {
            assert(!memcmp(row,states[0][t],sizeof row));
        } else if (replay) {
            assert(!memcmp(row,branch[t],sizeof row));
            assert(taken[t]==p10_uptake[0]);
        } else {
            memcpy(branch[t],row,sizeof row);
            taken[t]=p10_uptake[0];
        }
    }
    return first;
}

int main(void) {
    unsigned long seed;
    int d;
    while (scanf("%lu %d",&seed,&d)==2) {
        if (seed<762001UL || seed>763024UL || d<1 || d>32 || d==21) return 2;
        prepare((uint32_t)seed,'P',4);
        int natural=reference(0,d);
        const uint8_t *pre=states[0][CUT-1];
        assert(!pre[0] && pre[1]>=105 && pre[1]<=107 && (pre[2]==4 || pre[2]==5));
        assert(pre[3]==32 && pre[64]==64 && (!natural || natural>=CUT));
        printf("%lu %d %d ",seed,d,natural);
        for (int i=0;i<148;i++) printf("%02x",(unsigned)pre[i]);
        for (int e=4;e<=5;e++) {
            for (int v=53;v<=54;v++) {
                int outcome=simulate(d,(uint8_t)e,(uint8_t)v,0);
                assert(simulate(d,(uint8_t)e,(uint8_t)v,1)==outcome);
                int uptake=0;
                for (int t=CUT;t<=HORIZON;t++)
                    if (taken[t]) { uptake=t; break; }
                printf(" %d %d %d",outcome,branch[CUT][60],branch[CUT][4]);
                for (int t=CUT;t<=CUT+2;t++)
                    printf(" %d %d %d",branch[t][0],branch[t][2],taken[t]);
                printf(" %d %d %d",branch[HORIZON][0],branch[HORIZON][2],uptake);
                if (e==5) {
                    putchar(' ');
                    for (int i=0;i<148;i++) printf("%02x",(unsigned)branch[HORIZON][i]);
                }
            }
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
