/* Host only. One archived state per input line, ascending charge and energy. */
#include "frozen_predictors.h"

static void scan_reserve(unsigned seed,int base,const uint8_t *pre) {
    uint8_t row[148];
    override_reads=0;
    prepare(seed,'P',4);
    for (int t=1;t<=16;t++) advance(t,16,NULL);
    p10_organism.cells[0].energy=(uint8_t)base;
    for (int t=17;t<=20;t++) advance(t,16,NULL);
    p10_pack_payload(row);
    assert(!memcmp(row,pre,148) && !pre[0]);
    int w=pre[3], k=4*((pre[60]*w+pre[4]*(64-w))/128);
    E2Cell *c=p10_organism.cells;
    for (int q=k;q<=255;q++) {
        for (int e=0;e<=255;e++) {
            restore(pre);
            c->charge=(uint8_t)q;
            c->energy=(uint8_t)e;
            p10_pack_payload(row);
            for (int j=0;j<148;j++)
                assert(row[j]==(j==1 ? q : j==2 ? e : pre[j]));
            int first=0,take=0,stop=dead(0) ? 20 : 0,revival=0;
            for (int t=21;t<=HORIZON;t++) {
                if (q==k && e==0) {
                    assert(dead(0));
                    printf("%02x%02x",(unsigned)c[15].signal,(unsigned)c[1].signal);
                }
                advance(t,16,NULL);
                if (!first && c->signal) first=t;
                if (!take && p10_uptake[0]) take=t;
                if (!stop && dead(0)) stop=t;
                if (stop && !revival && !dead(0)) revival=t;
            }
            printf("%04x%04x%04x%04x%02x%02x",(unsigned)first,(unsigned)take,
                   (unsigned)stop,(unsigned)revival,(unsigned)c->signal,(unsigned)c->energy);
        }
    }
    putchar('\n');
}

int main(void) {
    unsigned seed;
    int base;
    while (scanf("%u%d",&seed,&base)==2) {
        uint8_t pre[148];
        for (int j=0;j<148;j++) {
            unsigned v;
            if (scanf("%2x",&v)!=1) return 2;
            pre[j]=(uint8_t)v;
        }
        scan_reserve(seed,base,pre);
    }
    return ferror(stdin) || ferror(stdout);
}
