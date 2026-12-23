/* Passive P4 energy ledger. Each tick emits U,B,A,E for 0,1,15. */
#include "frozen_predictors.h"

enum { FIRST=769001, SEEDS=128, WIDTH=148 };
static int previous[3];

static void begin(uint32_t n,int d,int death_tick) {
    printf("L,%lu,%d,%d,",(unsigned long)n,d,death_tick);
    for (int j=0;j<3;j++)
        previous[j]=p10_organism.cells[j==2 ? 15 : j].energy;
}

static void record(void) {
    for (int j=0;j<3;j++) {
        int i=j==2 ? 15 : j;
        const E2Cell *c=&p10_organism.cells[i];
        unsigned u=p10_uptake[i];
        unsigned mid=previous[j]+u;
        unsigned b=mid<P10_BASAL_COST ? mid : P10_BASAL_COST;
        unsigned a=c->signal>>4;
        assert(mid>=b+a && mid-b-a==c->energy);
        printf("%02x%02x%02x%02x",u,b,a,(unsigned)c->energy);
        previous[j]=c->energy;
    }
}

int main(void) {
    uint8_t row[WIDTH];
    for (uint32_t n=FIRST;n<FIRST+SEEDS;n++) {
        prepare(n,'P',4);
        p10_cold_init();
        p10_rng_endo=(n*UINT32_C(0x9e3779b9))^UINT32_C(0x11223344);
        p10_pack_payload(row);
        begin(n,0,0);
        for (int t=1;t<=260;t++) {
            step((t>=244 && t<=255) || t>256);
            p10_pack_payload(row);
            record();
        }
        putchar('\n');
        assert(!memcmp(row,start,WIDTH));
        for (int d=1;d<=32;d++) {
            int death_tick=reference(0,d);
            restore(start);
            begin(n,d,death_tick);
            for (int t=1;t<=HORIZON;t++) {
                step(t==d);
                assert(!override_reads);
                p10_pack_payload(row);
                assert(!memcmp(row,states[0][t],WIDTH));
                record();
            }
            putchar('\n');
            if ((n-FIRST)%32==0 && (d==1 || d==10 || d==22 || d==32)) {
                printf("T,%lu,%d,%d,",(unsigned long)n,d,death_tick);
                for (int t=0;t<=HORIZON;t++)
                    for (int j=0;j<WIDTH;j++)
                        printf("%02x",(unsigned)states[0][t][j]);
                putchar('\n');
            }
        }
    }
    return ferror(stdout)!=0;
}
