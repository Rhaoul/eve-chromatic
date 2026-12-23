/* C99 host experiment. The only intervention is one symmetric read. */
#include "frozen_predictors.h"

static uint8_t audit_rows[HORIZON+1][148];

static void force_read(int t, int d, int v) {
    override_reads=1;
    incoming_l=incoming_r=(uint8_t)v;
    step(t==d);
}

static void replay(int d, int cut, int v, int expected) {
    uint8_t row[148];
    int first=0;
    restore(start);
    for (int t=1;t<=HORIZON;t++) {
        override_reads=(t==cut);
        if (override_reads) incoming_l=incoming_r=(uint8_t)v;
        step(t==d);
        p10_pack_payload(row);
        assert(!memcmp(row,t<cut ? states[0][t] : audit_rows[t],148));
        if (!first && dead(0)) first=t;
    }
    assert(first==expected);
}

static void scan(uint32_t seed,int d,int cut,int natural,int sample) {
    const uint8_t *pre=states[0][cut-1];
    uint8_t prev[148],row[148];
    int outcome=0;
    restore(pre);
    advance(cut,d,pre);
    p10_pack_payload(row);
    assert(!memcmp(row,states[0][cut],148));
    printf("%lu %d %d %d ",(unsigned long)seed,d,cut,natural);
    for (int i=0;i<148;i++) printf("%02x",(unsigned)pre[i]);
    putchar(' ');
    for (int v=0;v<=255;v++) {
        int audit_case=sample && (cut==22 || cut==23) &&
            (v==0 || v==49 || v==50 || v==53 || v==54 || v==255);
        restore(pre);
        force_read(cut,d,v);
        p10_pack_payload(row);
        if (!v || audit_case || memcmp(prev,row,148)) {
            memcpy(prev,row,148);
            outcome=natural<cut ? natural : 0;
            if (!outcome && dead(0)) outcome=cut;
            if (audit_case) memcpy(audit_rows[cut],row,148);
            override_reads=0;
            for (int t=cut+1;t<=HORIZON;t++) {
                step(t==d);
                if (outcome) assert(dead(0));
                if (!outcome && dead(0)) outcome=t;
                if (audit_case) p10_pack_payload(audit_rows[t]);
            }
            if (audit_case) replay(d,cut,v,outcome);
        }
        printf("%02x%03x",(unsigned)row[0],(unsigned)outcome);
    }
    putchar('\n');
}

int main(int argc,char **argv) {
    unsigned lot;
    if (argc!=2 || sscanf(argv[1],"%u",&lot)!=1 || lot>=8u) return 2;
    uint32_t first=764001u+lot*16u;
    for (uint32_t n=first;n<first+16u;n++) {
        prepare(n,'P',4);
        for (int d=1;d<=32;d++) {
            int natural=reference(0,d);
            int sample=n==first && (d==3 || d==10 || d==21 || d==32);
            for (int t=16;t<=26;t++) scan(n,d,t,natural,sample);
        }
    }
    return ferror(stdout)!=0;
}
