/* Counterfactual host only. override_reads is consulted solely by cell 0. */
static int override_reads;
static unsigned char incoming_l, incoming_r;
#include "instrument.h"

enum { HORIZON = 512 };
static uint8_t tape[HORIZON+1][148], start[148], natural[33][148];

static void prepare(uint32_t number, char history, int dose) {
    int end = history == 'P' ? 255 : (history == 'R' ? 223 : 0);
    override_reads = 0;
    p10_cold_init();
    p10_rng_endo = (number * UINT32_C(0x9e3779b9)) ^ UINT32_C(0x11223344);
    assert(p10_rng_endo);
    for (int t = 1; history != 'C' && t <= 256; t++)
        step(end && t > end-12 && t <= end);
    for (int t = 0; t < dose; t++) step(1);
    assert(!dead(0));
    p10_pack_payload(start);
    memcpy(tape[0],start,sizeof start);
}

static int trial(char arm, int d, int pulse) {
    uint8_t row[148];
    E2Cell *c = p10_organism.cells;
    int death = 0, cost = 0, uptake = 0, drive = 0, basal = 0, initial = 0;
    p10_unpack_payload(start);
    for (int t = 1; t <= HORIZON; ++t) {
        int band = t > d && t <= d+16;
        int clamp = arm == 'K' || (arm == 'T' && band);
        int e = c->energy, w = c->w_left;
        incoming_l = c[15].signal;
        incoming_r = c[1].signal;
        if (arm == 'G' || arm == 'J') incoming_l = tape[t-1][60];
        if (arm == 'D' || arm == 'J') incoming_r = tape[t-1][4];
        if (clamp || arm == 'Z') incoming_l = incoming_r = clamp ? 64 : 0;
        override_reads = arm != 'N';
        int weighted = w * incoming_l + (64-w) * incoming_r;
        if (pulse && t == d+1) {
            initial = e;
            printf(",%d,%d,%d,%d,%d,%d,%d,%d",c->signal,c->charge,e,p10_pool[0],
                   w,incoming_l,incoming_r,weighted);
        }
        step(pulse && t == d);
        assert(p10_input[0] == ((t == 1 || (pulse && t == d+1)) ? 128 : 0));
        int b = min_u8((uint8_t)(e + p10_uptake[0]), P10_BASAL_COST);
        assert(c->energy == e + p10_uptake[0] - b - (c->signal >> 4));
        if (death) assert(dead(0));
        if (!death && dead(0)) death = t;
        if (pulse && band) {
            drive += weighted;
            cost += c->signal >> 4;
            uptake += p10_uptake[0];
            basal += b;
            if (t == d+16) {
                assert(c->energy == initial + uptake - cost - basal);
                printf(",%d,%d,%d,%d,%d",drive,uptake,cost,basal,c->energy);
            }
        }
        if (!pulse && arm == 'N') p10_pack_payload(tape[t]);
        if (!pulse && (arm=='J' || arm=='G' || arm=='D' || (arm=='T' && t<=d))) {
            p10_pack_payload(row);
            assert(!memcmp(row,tape[t],sizeof row));
        }
        if (pulse && t==d) {
            p10_pack_payload(row);
            if (arm=='N') memcpy(natural[d],row,sizeof row);
            if (arm!='Z' && arm!='K') assert(!memcmp(natural[d],row,sizeof row));
        }
    }
    if (pulse) printf(",%d,%d,%d\n",death,c->signal,c->energy);
    return death;
}

int main(void) {
    const char history[] = "RSSPC";
    const int dose[] = {12,15,16,4,14};
    puts("seed,h,dose,arm,d,ref,x,q,e,pool,w,left,right,weighted,sum16,uptake16,cost16,basal16,e16,death,final_x,final_e");
    for (uint32_t s=733001; s<=733064; ++s) {
        for (int j=0; j<5; ++j) {
            prepare(s,history[j],dose[j]);
            for (const char *a="NJGDKZT"; *a; ++a) {
                int ref = *a=='T' ? 0 : trial(*a,0,0);
                for (int d=1; d<=32; ++d) {
                    if (*a=='T') ref=trial(*a,d,0);
                    printf("%lu,%c,%d,%c,%d,%d",(unsigned long)s,history[j],dose[j],*a,d,ref);
                    trial(*a,d,1);
                }
            }
        }
    }
    return ferror(stdout)!=0;
}
