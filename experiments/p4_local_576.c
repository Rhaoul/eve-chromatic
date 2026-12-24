/* Host only. Restore after tick 576 and add one unit at 577. */
#include "frozen_predictors.h"

static void plus_one(void) {
    unsigned bit=(xorshift32(&p10_rng_endo)>>24)&1u;
    assert(!p10_pred.prev_y && P10_EM_THRESH==84);
    memset(p10_input,0,sizeof p10_input);
    p10_input[8]=(uint8_t)(1u+(bit ? 64u+(p10_pred.omega>>2) : 0u));
    e2_step(&p10_organism,p10_input,p10_pool,p10_uptake);
    e2_env_apply(p10_pool,p10_uptake,6u);
    e5_closed_loop_step(&p10_pred,p10_organism.cells[8].signal>=P10_EM_THRESH,0);
}

int main(void) {
    unsigned value;
    while (scanf("%2x",&value)==1) {
        uint8_t pre[148],row[180];
        pre[0]=(uint8_t)value;
        for (int j=1;j<148;j++) {
            if (scanf("%2x",&value)!=1) return 2;
            pre[j]=(uint8_t)value;
        }
        for (int pulse=0;pulse<2;pulse++) {
            restore(pre);
            uint32_t rng=p10_rng_endo;
            for (int t=577;t<=1088;t++) {
                if (pulse && t==577) plus_one();
                else step(0);
                xorshift32(&rng);
                assert(rng==p10_rng_endo);
                p10_pack_payload(row);
                memcpy(row+148,p10_input,16);
                memcpy(row+164,p10_uptake,16);
                for (int j=0;j<180;j++) printf("%02x",(unsigned)row[j]);
            }
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
