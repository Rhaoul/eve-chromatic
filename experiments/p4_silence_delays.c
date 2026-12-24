/* Host only. One seed and delay per process. */
#include "frozen_predictors.h"

static void dump_bytes(const uint8_t *p,int size) {
    for (int i=0;i<size;i++) printf("%02x",(unsigned)p[i]);
}

static void sweep_cut(int d,int cut,const uint8_t *pre) {
    E2Cell *c=p10_organism.cells;
    int w=pre[3], k=4*((pre[60]*w+pre[4]*(64-w))/128);
    uint8_t row[148];
    if (k>255) return;
    for (int q=k;;q=q==252 ? 255 : q+4) {
        for (int e=0;e<=255;e++) {
            restore(pre);
            c->signal=0;
            c->charge=(uint8_t)q;
            c->energy=(uint8_t)e;
            p10_pack_payload(row);
            assert(!row[0] && row[1]==q && row[2]==e && !memcmp(row+3,pre+3,145));
            int first=0,take=0,stop=dead(0) ? cut : 0,revival=0;
            for (int t=cut+1;t<=HORIZON;t++) {
                if (q==k && !e) {
                    assert(dead(0));
                    printf("%02x%02x",(unsigned)c[15].signal,(unsigned)c[1].signal);
                }
                advance(t,d,NULL);
                if (!first && c->signal) first=t;
                if (!take && p10_uptake[0]) take=t;
                if (!stop && dead(0)) stop=t;
                if (stop && !revival && !dead(0)) revival=t;
            }
            printf("%04x%04x%04x%04x%02x%02x",(unsigned)first,(unsigned)take,
                   (unsigned)stop,(unsigned)revival,(unsigned)c->signal,(unsigned)c->energy);
        }
        if (q==255) break;
    }
}

int main(void) {
    unsigned n;
    int d;
    if (scanf("%u%d",&n,&d)!=2 || d<1 || d>32) return 2;
    prepare(n,'P',4);
    int stop=reference(0,d);
    printf("%04x",(unsigned)stop);
    if (n==778001)
        for (int t=0;t<=HORIZON;t++) dump_bytes(states[0][t],148);
    int prior=0;
    for (int t=0;t<=d;t++) {
        uint8_t *p=states[0][t];
        if (!p[0] && !p[2]) prior=1;
    }
    printf("%02x",(unsigned)prior);
    for (int b=3;b<=4;b++) {
        uint8_t cuts[5][148];
        restore(states[0][d]);
        p10_organism.cells[0].energy=(uint8_t)b;
        int last=0,expired=prior;
        for (int i=1;i<=4;i++) {
            advance(d+i,d,NULL);
            p10_pack_payload(cuts[i]);
            dump_bytes(cuts[i],148);
            if (dead(0)) expired=1;
            if (!expired && !cuts[i][0]) last=i;
        }
        sweep_cut(d,d+4,cuts[4]);
        if (last && last<4) sweep_cut(d,d+last,cuts[last]);
    }
    putchar('\n');
    return ferror(stdout)!=0;
}
