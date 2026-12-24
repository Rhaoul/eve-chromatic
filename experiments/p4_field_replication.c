/* Every return is classified once, even if several cuts qualify. */
#include "p4_field_tools.h"

static int diffusion8(const uint8_t *p) {
    return (p[28]*p[35]+p[36]*(64-p[35]))/128;
}

static void replication(int d,int s,int t) {
    uint8_t (*ref)[148]=states[0];
    int cut=t+64;
    printf("%02x%04x%04x",(unsigned)d,(unsigned)s,(unsigned)t);
    if (cut>HORIZON) { puts("00"); return; }
    uint8_t src[2][148],row[148];
    memcpy(src[0],ref[cut],148);
    restore(ref[t-1]);
    field_input(1);
    for (int i=t+1;i<=cut;i++) step(0);
    p10_pack_payload(src[1]);
    assert(!memcmp(src[0]+144,src[1]+144,4));
    int status=memcmp(src[0]+32,src[1]+32,4) ? 1 :
               memcmp(src[0],src[1],64) ? 2 :
               memcmp(src[0],src[1],148) ? 3 : 4;
    printf("%02x",(unsigned)status);
    if (status==1 || status==3 || cut+64>HORIZON) { putchar('\n'); return; }
    for (int a=0;a<5;a++) for (int h=0;h<2;h++) {
        uint8_t p[148];
        memcpy(p,src[h],148);
        const uint8_t *q=src[1-h];
        for (int side=-1;side<=1;side+=2) {
            int j=4*(8+2*side);
            if (a) memcpy(p+4*(8+side),q+4*(8+side),4);
            if (a>=2) p[j+1]=q[j+1];
            if (a>=3) p[j+2]=q[j+2];
            if (a==4) memcpy(p+j,q+j,4);
        }
        field_dump(p,148);
        for (int probe=0;probe<=1;probe++) {
            restore(p);
            for (int i=cut+1;i<=HORIZON;i++) {
                if (probe && i==cut+1) field_input(0);
                else step(0);
                p10_pack_payload(row);
                assert(!memcmp(row+144,ref[i]+144,4));
                if (!a && !h && !probe) assert(!memcmp(row,ref[i],148));
                printf("%02x%02x",(unsigned)row[32],(unsigned)p10_input[8]);
            }
        }
    }
    putchar('\n');
}

int main(void) {
    unsigned n;
    if (scanf("%u",&n)!=1) return 2;
    prepare(n,'P',4);
    for (int d=1;d<=32;d++) {
        reference(0,d);
        int start_tick=-1,peak=-1;
        for (int t=0;t<=HORIZON;t++) {
            const uint8_t *p=states[0][t];
            if (!p[32] && p[34]) {
                if (start_tick<0) start_tick=t;
                if (t>d && diffusion8(p)>peak) peak=diffusion8(p);
            } else {
                if (start_tick>=0 && p[32] && peak>diffusion8(states[0][t-1]))
                    replication(d,start_tick,t);
                start_tick=-1;
                peak=-1;
            }
        }
    }
    return ferror(stdout)!=0;
}
