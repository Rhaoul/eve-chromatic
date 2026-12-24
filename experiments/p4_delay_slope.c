/* Host-only P4 sweep. The pulse has already been received at each cut. */
#include "frozen_predictors.h"

enum { FIRST_SEED=775001 };
static uint8_t audit_rows[HORIZON+1][148];

static void sweep_one(unsigned n,int d,int c,int e,int replay) {
    uint8_t row[148];
    int first=0,take=0,death_tick=0,revival=0,f=0,match=-1;
    if (replay) {
        prepare(n,'P',4);
        for (int t=1;t<=c;t++) advance(t,d,NULL);
    } else restore(states[0][c]);
    p10_pack_payload(row);
    assert(!memcmp(row,states[0][c],148));
    p10_organism.cells[0].energy=(uint8_t)e;
    p10_pack_payload(row);
    for (int j=0;j<148;j++) assert(row[j]==(j==2 ? e : states[0][c][j]));
    for (int t=c+1;t<=HORIZON;t++) {
        const E2Cell *cell=p10_organism.cells;
        int prev=cell->energy;
        if (e==1 && !f) {
            assert(!cell->signal);
            int w=cell->w_left;
            int mix=w*cell[15].signal+(64-w)*cell[1].signal;
            if (mix/128>cell->charge/4) f=t;
        }
        step(0);
        assert(!override_reads && !p10_input[0]);
        int mid=prev+p10_uptake[0];
        assert(mid-(mid<2 ? mid : 2)-cell->signal/16==cell->energy);
        if (!first && cell->signal) first=t;
        if (!take && p10_uptake[0]) take=t;
        if (!death_tick && dead(0)) death_tick=t;
        if (death_tick && !revival && !dead(0)) revival=t;
        if (t==c+1 && e>=3) {
            const uint8_t *next=states[0][t];
            p10_pack_payload(row);
            match=row[2]==e-2 && !memcmp(row,next,2) && !memcmp(row+3,next+3,145);
        }
        if ((n-FIRST_SEED)%16==0 && (e==1 || e==64)) {
            p10_pack_payload(row);
            if (replay) assert(!memcmp(row,audit_rows[t],148));
            else memcpy(audit_rows[t],row,148);
        }
    }
    if (!replay) {
        const E2Cell *p=p10_organism.cells;
        printf("L,%u,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",
               n,d,c,e,first,take,death_tick,revival,f,match,p->signal,p->charge,p->energy,p->w_left);
    }
}

int main(int argc,char **argv) {
    unsigned lot;
    if (argc!=2 || sscanf(argv[1],"%u",&lot)!=1 || lot>=8) return 2;
    unsigned start_seed=FIRST_SEED+lot*8;
    for (unsigned n=start_seed;n<start_seed+8;n++) {
        prepare(n,'P',4);
        for (int d=1;d<=32;d++) {
            int stop=reference(0,d);
            restore(start);
            for (int t=1;t<=HORIZON;t++) {
                uint8_t row[148];
                step(t==d);
                p10_pack_payload(row);
                assert(!memcmp(row,states[0][t],148));
            }
            printf("N,%u,%d,%d,",n,d,stop);
            for (int c=d+1;c<=d+32;c++)
                printf("%02x%02x",(unsigned)states[0][c][0],(unsigned)states[0][c][2]);
            putchar('\n');
            if ((n-FIRST_SEED)%16==0 && (d==1 || d==11 || d==22 || d==32)) {
                printf("T,%u,%d,%d,",n,d,stop);
                for (int t=0;t<=HORIZON;t++)
                    for (int j=0;j<148;j++) printf("%02x",(unsigned)states[0][t][j]);
                putchar('\n');
            }
            for (int c=d+1;c<=d+32;c++) {
                if (states[0][c][0] || !states[0][c][2]) continue;
                for (int e=1;e<=64;e++) {
                    sweep_one(n,d,c,e,0);
                    if ((n-FIRST_SEED)%16==0 && (e==1 || e==64)) sweep_one(n,d,c,e,1);
                }
            }
        }
    }
    return ferror(stdout)!=0;
}
