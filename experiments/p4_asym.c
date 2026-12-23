/* C99 host only. The generated instrument redirects reads only at receiver. */
static unsigned receiver;
#include "frozen_predictors.h"

enum { CUT=23, WIDTH=148 };
static uint8_t runs[3][HORIZON+1][WIDTH];
static const int pairs[3][2]={{53,51},{51,53},{52,52}};

static void emit_hex(const uint8_t *p) {
    for (int i=0;i<WIDTH;i++) printf("%02x",(unsigned)p[i]);
}

static int extinct(const uint8_t *p,int i) {
    return p[4*i]==0 && p[4*i+2]==0;
}

static int first_death(int i,int end) {
    for (int t=1;t<=end;t++) if (extinct(states[0][t],i)) return t;
    return 0;
}

static void simulate(int d,int arm,int replay) {
    uint8_t row[WIDTH];
    int death_i=first_death(receiver,CUT-1), death_0=first_death(0,CUT-1);
    restore(replay ? start : states[0][CUT-1]);
    for (int t=replay ? 1 : CUT;t<=HORIZON;t++) {
        override_reads=(t==CUT);
        if (override_reads) {
            incoming_l=(uint8_t)pairs[arm][0];
            incoming_r=(uint8_t)pairs[arm][1];
        }
        step(t==d);
        p10_pack_payload(row);
        if (replay) {
            assert(!memcmp(row,t<CUT ? states[0][t] : runs[arm][t],WIDTH));
            continue;
        }
        memcpy(runs[arm][t],row,WIDTH);
        if (death_i) assert(dead(receiver));
        if (death_0) assert(dead(0));
        if (!death_i && dead(receiver)) death_i=t;
        if (!death_0 && dead(0)) death_0=t;
        if (t==CUT) {
            printf(" %d %d ",p10_input[receiver],p10_uptake[receiver]);
            emit_hex(row);
        }
    }
    if (!replay) {
        printf(" %d %d ",death_i,death_0);
        emit_hex(row);
    }
}

int main(int argc,char **argv) {
    unsigned lot;
    if (argc!=2 || sscanf(argv[1],"%u",&lot)!=1 || lot>=8u) return 2;
    uint32_t first=766001u+8u*lot;
    for (uint32_t n=first;n<first+8u;n++) {
        prepare(n,'P',4);
        for (int d=1;d<=32;d++) {
            int natural=reference(0,d);
            int audit_case=n==766001u && (d==1 || d==10 || d==22 || d==32);
            for (receiver=0;receiver<16;receiver++) {
                printf("%lu %d %u %d %d ",(unsigned long)n,d,receiver,
                       first_death(receiver,HORIZON),natural);
                emit_hex(states[0][CUT-1]);
                for (int arm=0;arm<3;arm++) {
                    simulate(d,arm,0);
                    if (audit_case) simulate(d,arm,1);
                }
                for (int a=0;a<3;a++) for (int b=a+1;b<3;b++) {
                    int diff=0;
                    for (int t=CUT;t<=HORIZON;t++) {
                        if (memcmp(runs[a][t],runs[b][t],WIDTH)) { diff=t; break; }
                    }
                    printf(" %d",diff);
                }
                putchar('\n');
            }
        }
    }
    return ferror(stdout)!=0;
}
