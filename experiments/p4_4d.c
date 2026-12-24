/* Host-only exhaustive charge grid. */
#include "frozen_predictors.h"

enum { FIRST_SEED=777001 };
static uint8_t original[HORIZON+1][148];

static void grid(unsigned n,int d,int e) {
    uint8_t pre[148], row[148];
    int prior=0;
    restore(start);
    for (int t=1;t<=HORIZON;t++) {
        advance(t,d,NULL);
        if (!prior && t<=d+4 && dead(0)) prior=t;
        if (t==d) {
            p10_pack_payload(row);
            assert(!memcmp(row,states[0][d],148));
            p10_organism.cells[0].energy=(uint8_t)e;
            p10_pack_payload(row);
            for (int j=0;j<148;j++) assert(row[j]==(j==2 ? e : states[0][d][j]));
        }
        if (t==d+4) p10_pack_payload(pre);
        if (t>d+4) p10_pack_payload(original[t]);
    }
    printf("S,%u,%d,%d,%d,",n,d,e,prior);
    for (int j=0;j<148;j++) printf("%02x",(unsigned)pre[j]);
    putchar('\n');
    for (int q=0;q<256;q++) {
        int death=0,revival=0,take=0,first=0,input=0;
        restore(pre);
        p10_organism.cells[0].charge=(uint8_t)q;
        p10_pack_payload(row);
        for (int j=0;j<148;j++) assert(row[j]==(j==1 ? q : pre[j]));
        for (int t=d+5;t<=HORIZON;t++) {
            advance(t,d,NULL);
            assert(!override_reads);
            if (t==d+5) {
                first=p10_organism.cells[0].signal;
                input=p10_input[0];
            }
            if (!take && p10_uptake[0]) take=t;
            if (!death && dead(0)) death=t;
            if (death && !revival && !dead(0)) revival=t;
            if (q==pre[1]) {
                p10_pack_payload(row);
                assert(!memcmp(row,original[t],148));
            }
        }
        printf("Q,%d,%d,%d,%d,%d,%d,%d,%d\n",q,input,first,take,death,revival,
               p10_organism.cells[0].signal,p10_organism.cells[0].energy);
    }
}

int main(int argc,char **argv) {
    unsigned lot;
    if (argc!=2 || sscanf(argv[1],"%u",&lot)!=1 || lot>=8) return 2;
    unsigned begin=FIRST_SEED+lot*8;
    for (unsigned n=begin;n<begin+8;n++) {
        prepare(n,'P',4);
        for (int d=12;d<=20;d+=2) {
            int stop=reference(0,d);
            if ((n-FIRST_SEED)%16==0) {
                printf("T,%u,%d,%d,",n,d,stop);
                for (int t=0;t<=HORIZON;t++)
                    for (int j=0;j<148;j++) printf("%02x",(unsigned)states[0][t][j]);
                putchar('\n');
            }
            for (int e=3;e<=4;e++) grid(n,d,e);
        }
    }
    return ferror(stdout)!=0;
}
