/* Passive P4 reference, including the first four-tick no-demand cut. */
#include "frozen_predictors.h"

static void emit_hex(const uint8_t *row,int length) {
    for (int j=0;j<length;j++) printf("%02x",(unsigned)row[j]);
}

int main(int argc,char **argv) {
    unsigned first;
    if (argc!=2 || sscanf(argv[1],"%u",&first)!=1 ||
        (first!=773001 && first!=774001)) return 2;
    for (uint32_t n=first;n<first+128;n++) {
        prepare(n,'P',4);
        for (int d=1;d<=32;d++) {
            int death_tick=reference(0,d), silence=0, cut=0;
            uint8_t row[148];
            restore(start);
            printf("L,%lu,%d,%d,",(unsigned long)n,d,death_tick);
            for (int t=1;t<=HORIZON;t++) {
                const uint8_t *p=states[0][t-1];
                silence=p[0] ? 0 : silence+1;
                if (!cut && silence==4) cut=t;
                step(t==d);
                assert(!override_reads);
                assert(p10_input[0]==((t==1 || t==d+1) ? 128 : 0));
                p10_pack_payload(row);
                assert(!memcmp(row,states[0][t],148));
                emit_hex(p,3);
                emit_hex(p+64,1);
                emit_hex(p10_uptake,1);
            }
            emit_hex(row,3);
            printf(",%d,",cut);
            if (cut) emit_hex(states[0][cut],148);
            putchar('\n');
            if ((n-first)%32==0 && (d==1 || d==10 || d==22 || d==32)) {
                printf("T,%lu,%d,%d,",(unsigned long)n,d,death_tick);
                for (int t=0;t<=HORIZON;t++) emit_hex(states[0][t],148);
                putchar('\n');
            }
        }
    }
    return ferror(stdout)!=0;
}
