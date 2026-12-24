/* Host only. Restore both original histories for each reciprocal exchange. */
#include "frozen_predictors.h"

enum { CUT=150, N=HORIZON-CUT, CASES=36 };
static uint8_t initial[CASES][148], paths[CASES][2][N][148];

static void alter_input(int omit) {
    unsigned bit=(xorshift32(&p10_rng_endo)>>24)&1u;
    unsigned base=bit ? 64u+(p10_pred.omega>>2) : 0u;
    assert(!p10_pred.prev_y && base==64 && P10_EM_THRESH==84);
    memset(p10_input,0,sizeof p10_input);
    p10_input[8]=omit ? 0u : (uint8_t)(base+64u);
    e2_step(&p10_organism,p10_input,p10_pool,p10_uptake);
    e2_env_apply(p10_pool,p10_uptake,6u);
    e5_closed_loop_step(&p10_pred,p10_organism.cells[8].signal>=P10_EM_THRESH,0);
}

static void emit_bytes(const uint8_t *p,int n) {
    for (int j=0;j<n;j++) printf("%02x",(unsigned)p[j]);
}

static void run_exchange(int id) {
    int same=0;
    while (same<id && memcmp(initial[same],initial[id],148)) same++;
    emit_bytes(initial[id],148);
    for (int probe=0;probe<2;probe++) {
        restore(initial[id]);
        for (int i=0;i<N;i++) {
            if (!i && probe) alter_input(0);
            else step(0);
            if (!i) assert(p10_input[8]==64+64*probe);
            uint8_t *row=paths[id][probe][i];
            p10_pack_payload(row);
            assert(!memcmp(row+144,paths[0][0][i]+144,4));
            if (same<id) assert(!memcmp(row,paths[same][probe][i],148));
            printf("%02x%02x",(unsigned)row[32],(unsigned)p10_input[8]);
        }
    }
}

int main(void) {
    unsigned d;
    while (scanf("%u",&d)==1) {
        uint8_t src[2][148];
        assert(d>=1 && d<=32);
        for (int h=0;h<2;h++) {
            prepare(779041,'P',4);
            for (int t=1;t<=CUT;t++) {
                if (h && t==86) alter_input(1);
                else advance(t,(int)d,NULL);
            }
            p10_pack_payload(src[h]);
        }
        assert(!memcmp(src[0]+32,src[1]+32,4) && src[0][72]==src[1][72]);
        for (int pools=0;pools<=1;pools++) {
            for (int r=0;r<=8;r++) {
                for (int h=0;h<2;h++) {
                    int id=18*pools+2*r+h;
                    uint8_t *p=initial[id];
                    memcpy(p,src[h],148);
                    for (int j=8-r;j<=8+r;j++) {
                        if (j==8 || j==16) continue;
                        memcpy(p+4*j,src[1-h]+4*j,4);
                        if (pools) p[64+j]=src[1-h][64+j];
                    }
                    run_exchange(id);
                }
            }
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
