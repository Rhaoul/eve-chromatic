/* Suppress one input after the final scheduled reception, keeping the draw. */
#include "frozen_predictors.h"

static void omit_input(void) {
    assert(!p10_pred.prev_y && P10_EM_THRESH==84);
    (void)xorshift32(&p10_rng_endo);
    memset(p10_input,0,sizeof p10_input);
    e2_step(&p10_organism,p10_input,p10_pool,p10_uptake);
    e2_env_apply(p10_pool,p10_uptake,6u);
    e5_closed_loop_step(&p10_pred,p10_organism.cells[8].signal>=P10_EM_THRESH,0);
}

int main(void) {
    int t;
    while (scanf("%d",&t)==1) {
        uint8_t pre[148],a[148],b[148];
        assert(t>=2 && t<=HORIZON);
        for (int j=0;j<148;j++) {
            unsigned v;
            if (scanf("%2x",&v)!=1) return 2;
            pre[j]=(uint8_t)v;
        }
        assert(!pre[32] && pre[34]);
        memcpy(a,pre,148);
        memcpy(b,pre,148);
        for (int i=t;i<=HORIZON;i++) {
            restore(a);
            step(0);
            if (i==t) printf("%02x",(unsigned)p10_input[8]);
            p10_pack_payload(a);
            restore(b);
            if (i==t) omit_input();
            else step(0);
            p10_pack_payload(b);
            assert(!memcmp(a+144,b+144,4));
            for (int j=0;j<148;j++) printf("%02x",(unsigned)a[j]);
            for (int j=0;j<148;j++) printf("%02x",(unsigned)b[j]);
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
