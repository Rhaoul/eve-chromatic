/* Host only. Restore or reconstruct the P4 background for each energy. */
#include "frozen_predictors.h"

enum { WIDTH=180 };
static uint8_t trace_rows[HORIZON+1][WIDTH];

static void energy_trial(unsigned n,int base,const uint8_t *fixed,int e,int replay,uint8_t old_q) {
    uint8_t row[WIDTH];
    override_reads=0;
    if (replay) {
        prepare(n,'P',4);
        for (int t=1;t<=16;t++) advance(t,16,NULL);
        p10_organism.cells[0].energy=(uint8_t)base;
        for (int t=17;t<=20;t++) advance(t,16,NULL);
        assert(p10_organism.cells[0].charge==old_q);
        p10_organism.cells[0].charge=fixed[1];
    } else restore(fixed);
    p10_pack_payload(row);
    assert(!memcmp(row,fixed,148));
    p10_organism.cells[0].energy=(uint8_t)e;
    p10_pack_payload(row);
    for (int j=0;j<148;j++) assert(row[j]==(j==2 ? e : fixed[j]));
    int first=0,take=0,stop=dead(0) ? 20 : 0,revival=0;
    for (int t=21;t<=HORIZON;t++) {
        advance(t,16,NULL);
        p10_pack_payload(row);
        memcpy(row+148,p10_input,16);
        memcpy(row+164,p10_uptake,16);
        if (replay) assert(!memcmp(row,trace_rows[t],WIDTH));
        else memcpy(trace_rows[t],row,WIDTH);
        if (!first && row[0]) first=t;
        if (!take && row[164]) take=t;
        if (!stop && dead(0)) stop=t;
        if (stop && !revival && !dead(0)) revival=t;
    }
    if (!replay) {
        for (int t=21;t<=22;t++)
            for (int j=0;j<WIDTH;j++) printf("%02x",(unsigned)trace_rows[t][j]);
        printf("%02x%04x%04x%04x%04x%02x%02x",(unsigned)e,(unsigned)first,
               (unsigned)take,(unsigned)stop,(unsigned)revival,(unsigned)row[0],(unsigned)row[2]);
    }
}

int main(void) {
    unsigned n;
    int base;
    while (scanf("%u%d",&n,&base)==2) {
        uint8_t fixed[148];
        for (int j=0;j<148;j++) {
            unsigned v;
            if (scanf("%2x",&v)!=1) return 2;
            fixed[j]=(uint8_t)v;
        }
        assert(!fixed[0]);
        int d=(fixed[60]*fixed[3]+fixed[4]*(64-fixed[3]))/128;
        assert(4*d<=255);
        uint8_t old_q=fixed[1];
        fixed[1]=(uint8_t)(4*d);
        for (int e=0;e<=255;e++) {
            energy_trial(n,base,fixed,e,0,old_q);
            energy_trial(n,base,fixed,e,1,old_q);
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
