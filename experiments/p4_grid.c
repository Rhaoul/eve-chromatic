/* C99 host only. Intervene before relative update 22, even after extinction. */
#include "frozen_predictors.h"

enum { CUT = 22 };
static uint8_t branch[HORIZON+1][148], taken[2];

static int simulate(int d, int value, int replay) {
    const uint8_t *pre=states[0][CUT-1];
    int first=(!replay && death[0]<CUT) ? death[0] : 0;
    restore(replay ? start : pre);
    for (int t=replay ? 1 : CUT;t<=HORIZON;t++) {
        uint8_t row[148];
        override_reads=(t==CUT);
        if (override_reads) {
            incoming_l=value ? (uint8_t)value : pre[60];
            incoming_r=value ? (uint8_t)value : pre[4];
        }
        step(t==d);
        assert(p10_input[0]==((t==1 || t==d+1) ? 128 : 0));
        if (first) assert(dead(0));
        if (!first && dead(0)) first=t;
        p10_pack_payload(row);
        if (!value || t<CUT) {
            assert(!memcmp(row,states[0][t],sizeof row));
        } else if (replay) {
            assert(!memcmp(row,branch[t],sizeof row));
            if (t<=CUT+1) assert(p10_uptake[0]==taken[t-CUT]);
        } else {
            memcpy(branch[t],row,sizeof row);
            if (t<=CUT+1) taken[t-CUT]=p10_uptake[0];
        }
    }
    return first;
}

int main(void) {
    unsigned long seed;
    int d;
    while (scanf("%lu %d",&seed,&d)==2) {
        if (seed<762001UL || seed>763024UL || d<1 || d>32) return 2;
        prepare((uint32_t)seed,'P',4);
        death[0]=reference(0,d);
        assert(simulate(d,0,0)==death[0]);
        printf("%lu %d %d ",seed,d,death[0]);
        for (int i=0;i<148;i++) printf("%02x",(unsigned)states[0][CUT-1][i]);
        for (int v=53;v<=54;v++) {
            int outcome=simulate(d,v,0);
            assert(simulate(d,v,1)==outcome);
            printf(" %d %d %d",outcome,branch[CUT][60],branch[CUT][4]);
            for (int t=CUT;t<=CUT+1;t++)
                printf(" %d %d %d",branch[t][0],branch[t][2],taken[t-CUT]);
            printf(" %d %d",branch[HORIZON][0],branch[HORIZON][2]);
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
