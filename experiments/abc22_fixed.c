/* C99 host only. The intervention changes reads, never donor cells. */
#include "frozen_predictors.h"

enum { CUT = 22 };
static uint8_t run[HORIZON+1][148], even[HORIZON+1][148];
static uint8_t uptake[2];

static int arm(int d, int left, int right, int replay) {
    uint8_t row[148];
    int first = 0;
    restore(replay ? start : states[0][CUT-1]);
    for (int t = replay ? 1 : CUT; t <= HORIZON; ++t) {
        override_reads = (t == CUT);
        if (override_reads) {
            incoming_l = (uint8_t)left;
            incoming_r = (uint8_t)right;
        }
        step(t == d);
        if (first) assert(dead(0));
        if (!first && dead(0)) first = t;
        p10_pack_payload(row);
        if (t < CUT) {
            assert(!memcmp(row,states[0][t],sizeof row));
        } else if (replay) {
            assert(!memcmp(row,run[t],sizeof row));
            if (t <= CUT+1) assert(uptake[t-CUT] == p10_uptake[0]);
        } else {
            memcpy(run[t],row,sizeof row);
            if (t <= CUT+1) uptake[t-CUT] = p10_uptake[0];
        }
    }
    return first;
}

static int difference(uint8_t other[][148]) {
    for (int t=CUT; t<=HORIZON; ++t)
        if (memcmp(run[t],other[t],148)) return t;
    return 0;
}

int main(void) {
    unsigned long seed;
    int d;
    while (scanf("%lu %d",&seed,&d)==2) {
        if (seed<760001UL || seed>761024UL || d<1 || d>=CUT) return 2;
        prepare((uint32_t)seed,'P',4);
        int base=reference(0,0);
        assert(reference(1,0)==base);
        death[0]=reference(0,d);
        death[1]=reference(1,d);
        int u=audit(0,d,CUT-d,1), v=audit(1,d,CUT-d,1);
        const uint8_t *pre=states[0][CUT-1], *donor=tape[CUT-1];
        assert(!death[0] || death[0]>=CUT);
        int natural=arm(d,pre[60],pre[4],0);
        assert(natural==death[0] && !difference(states[0]));
        int taped=arm(d,donor[60],donor[4],0);
        assert(taped==u);
        printf("%lu %d %d %d %d %d %d %u %u ",seed,d,base,death[0],death[1],u,v,
               (unsigned)donor[60],(unsigned)donor[4]);
        for (int i=0;i<148;i++) printf("%02x",(unsigned)pre[i]);
        for (int t=CUT-9;t<CUT;t++) {
            const int pos[]={0,1,2,64,3,60,4,56,8,52,12,48,16};
            for (int i=0;i<13;i++) printf("%02x",(unsigned)states[0][t][pos[i]]);
        }
        for (int value=52;value<=55;value++) {
            int outcome=arm(d,value,value,0);
            assert(arm(d,value,value,1)==outcome);
            if (!(value&1)) memcpy(even,run,sizeof run);
            printf(" %d %d",outcome,(value&1) ? difference(even) : 0);
            for (int t=CUT;t<=CUT+1;t++)
                printf(" %d %d %d",run[t][0],run[t][2],uptake[t-CUT]);
            printf(" %d %d",run[HORIZON][0],run[HORIZON][2]);
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
