/* Host-only probes after the last scheduled reception. */
#include "frozen_predictors.h"

static void field_input(int omit) {
    unsigned bit=(xorshift32(&p10_rng_endo)>>24)&1u;
    unsigned base=bit ? 64u+(p10_pred.omega>>2) : 0u;
    assert(!p10_pred.prev_y && base+64<=255 && P10_EM_THRESH==84);
    memset(p10_input,0,sizeof p10_input);
    p10_input[8]=omit ? 0u : (uint8_t)(base+64u);
    e2_step(&p10_organism,p10_input,p10_pool,p10_uptake);
    e2_env_apply(p10_pool,p10_uptake,6u);
    e5_closed_loop_step(&p10_pred,p10_organism.cells[8].signal>=P10_EM_THRESH,0);
}

static void field_dump(const uint8_t *p,int n) {
    for (int i=0;i<n;i++) printf("%02x",(unsigned)p[i]);
}
