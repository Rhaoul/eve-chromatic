/* Host only. Commands 0: intact state history, 1: one pulse, then free. */
#include "frozen_predictors.h"

static void pulse(unsigned site,unsigned amplitude) {
    unsigned bit=(xorshift32(&p10_rng_endo)>>24)&1u;
    assert(!p10_pred.prev_y && P10_EM_THRESH==84);
    memset(p10_input,0,sizeof p10_input);
    if (bit) p10_input[8]=(uint8_t)(64u+(p10_pred.omega>>2));
    assert(site<16 && amplitude<=64 && p10_input[site]+amplitude<=255);
    p10_input[site]=(uint8_t)(p10_input[site]+amplitude);
    e2_step(&p10_organism,p10_input,p10_pool,p10_uptake);
    e2_env_apply(p10_pool,p10_uptake,6u);
    e5_closed_loop_step(&p10_pred,p10_organism.cells[8].signal>=P10_EM_THRESH,0);
}

int main(void) {
    unsigned mode,site,amp;
    while (scanf("%u%u%u",&mode,&site,&amp)==3) {
        uint8_t pre[148],row[148],control[148];
        for (int j=0;j<148;j++) {
            unsigned v;
            if (scanf("%2x",&v)!=1) return 2;
            pre[j]=(uint8_t)v;
        }
        restore(pre);
        uint32_t rng=p10_rng_endo;
        step(0);
        p10_pack_payload(control);
        restore(pre);
        pulse(site,0);
        p10_pack_payload(row);
        assert(!memcmp(row,control,148));
        restore(pre);
        for (int t=0;t<(mode ? 512 : 1024);t++) {
            if (mode && !t) pulse(site,amp);
            else step(0);
            xorshift32(&rng);
            assert(p10_rng_endo==rng);
            if (mode) printf("%02x",(unsigned)p10_organism.cells[8].signal);
            else {
                p10_pack_payload(row);
                for (int j=0;j<148;j++) printf("%02x",(unsigned)row[j]);
            }
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
