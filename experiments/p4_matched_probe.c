/* Four arms, order I, I+64, O, O+64. */
#include "frozen_predictors.h"

static void change_input(int omit) {
    unsigned bit=(xorshift32(&p10_rng_endo)>>24)&1u;
    unsigned base=bit ? 64u+(p10_pred.omega>>2) : 0u;
    assert(!p10_pred.prev_y && base+64u<=255u && P10_EM_THRESH==84);
    memset(p10_input,0,sizeof p10_input);
    p10_input[8]=omit ? 0u : (uint8_t)(base+64u);
    e2_step(&p10_organism,p10_input,p10_pool,p10_uptake);
    e2_env_apply(p10_pool,p10_uptake,6u);
    e5_closed_loop_step(&p10_pred,p10_organism.cells[8].signal>=P10_EM_THRESH,0);
}

int main(void) {
    int t;
    while (scanf("%d",&t)==1) {
        uint8_t rows[4][148],u[4];
        for (int j=0;j<148;j++) {
            unsigned v;
            if (scanf("%2x",&v)!=1) return 2;
            rows[0][j]=(uint8_t)v;
        }
        memcpy(rows[2],rows[0],148);
        for (int i=t;i<=HORIZON;i++) {
            if (i==t+65) {
                memcpy(rows[1],rows[0],148);
                memcpy(rows[3],rows[2],148);
            }
            for (int j=0;j<4;j+=(i<=t+64 ? 2 : 1)) {
                restore(rows[j]);
                if (i==t && j==2) change_input(1);
                else if (i==t+65 && j%2) change_input(0);
                else step(0);
                p10_pack_payload(rows[j]);
                assert(!memcmp(rows[0]+144,rows[j]+144,4));
                u[j]=p10_input[8];
            }
            const uint8_t *a=rows[0],*b=rows[2];
            int mask=(memcmp(a+32,b+32,4)!=0)+2*(memcmp(a,b,64)!=0)+4*(memcmp(a,b,148)!=0);
            printf("%02x%02x%02x%02x",(unsigned)a[32],(unsigned)b[32],(unsigned)b[34],(unsigned)mask);
            if (i==t+64) {
                assert(!(mask&1));
                printf("%02x%02x",(unsigned)a[72],(unsigned)b[72]);
            }
            if (i>t+64) {
                if (i==t+65) assert(u[1]==u[0]+64 && u[3]==u[2]+64);
                printf("%02x%02x%02x%02x",(unsigned)u[0],(unsigned)u[2],
                    (unsigned)rows[1][32],(unsigned)rows[3][32]);
            }
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
