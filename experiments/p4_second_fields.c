/* Host only. Restore the two archived histories after tick 150. */
#include "frozen_predictors.h"

enum { CUT=150, COUNT=HORIZON-CUT };


static void probe_step(void) {
    unsigned bit=(xorshift32(&p10_rng_endo)>>24)&1u;
    unsigned base=bit ? 64u+(p10_pred.omega>>2) : 0u;
    assert(!p10_pred.prev_y && base==64 && P10_EM_THRESH==84);
    memset(p10_input,0,sizeof p10_input);
    p10_input[8]=(uint8_t)(base+64u);
    e2_step(&p10_organism,p10_input,p10_pool,p10_uptake);
    e2_env_apply(p10_pool,p10_uptake,6u);
    e5_closed_loop_step(&p10_pred,p10_organism.cells[8].signal>=P10_EM_THRESH,0);
}

static void test_case(const uint8_t *receiver,const uint8_t *donor,int arm) {
    static uint32_t draws[COUNT];
    uint8_t state[148];
    memcpy(state,receiver,148);
    memcpy(state+4*7,donor+4*7,4);
    memcpy(state+4*9,donor+4*9,4);
    /* Bits 0..5 select Q6,Q10,X6,X10,E6,E10. */
    const int fields[6]={25,41,24,40,26,42};
    for (int k=0;k<6;k++) {
        int j=fields[k];
        if (arm & (1<<k)) state[j]=donor[j];
    }
    for (int j=0;j<148;j++) printf("%02x",(unsigned)state[j]);
    for (int probe=0;probe<=1;probe++) {
        restore(state);
        for (int i=0;i<COUNT;i++) {
            if (!i && probe) probe_step();
            else step(0);
            if (!i) assert(p10_input[8]==64+64*probe);
            if (arm==0 && !probe) draws[i]=p10_rng_endo;
            assert(draws[i]==p10_rng_endo);
            printf("%02x%02x",(unsigned)p10_organism.cells[8].signal,(unsigned)p10_input[8]);
        }
    }
}

int main(void) {
    unsigned delay;
    while (scanf("%u",&delay)==1) {
        uint8_t src[2][148];
        assert(delay==1 || delay==3);
        for (int h=0;h<2;h++) for (int j=0;j<148;j++) {
            unsigned v;
            if (scanf("%2x",&v)!=1) return 2;
            src[h][j]=(uint8_t)v;
        }
        assert(!memcmp(src[0]+144,src[1]+144,4));
        for (int arm=0;arm<64;arm++)
            for (int h=0;h<2;h++) test_case(src[h],src[1-h],arm);
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
