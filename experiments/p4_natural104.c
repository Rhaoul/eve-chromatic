/* Passive P4 census. No write to cells or read overrides. */
#include "frozen_predictors.h"

enum { FIRST_SEED=767001, COUNT=128, WIDTH=148 };
static uint8_t input[HORIZON+1][16], uptake[HORIZON+1][16];

static void scan(uint32_t n,int d,int i,int death_tick) {
    int counts[2][6]={{0}};
    for (int t=1;t<=HORIZON;t++) {
        const uint8_t *p=states[0][t-1];
        const uint8_t *c=p+4*i;
        int g=p[4*((i+15)%16)], h=p[4*((i+1)%16)];
        int pair=(g==53 && h==51)||(g==51 && h==53)||(g==52 && h==52);
        int low=c[2]==3 || c[2]==4;
        int asym=c[3]!=32;
        for (int k=0;k<1+(t==23);k++) {
            counts[k][0]+=asym;
            counts[k][1]+=c[3]==31 || c[3]==33;
            counts[k][2]+=pair;
            counts[k][3]+=low;
            counts[k][4]+=low && asym;
            counts[k][5]+=pair && asym;
        }
        if (low)
            printf("L,%lu,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",
                   (unsigned long)n,d,i,t,c[0],c[1],c[2],p[64+i],c[3],
                   input[t][i],g,h,states[0][t][4*i],
                   t<HORIZON ? uptake[t+1][i] : -1,death_tick);
    }
    for (int k=0;k<2;k++) {
        printf("C,%lu,%d,%d,%d",(unsigned long)n,d,i,k);
        for (int j=0;j<6;j++) printf(",%d",counts[k][j]);
        putchar('\n');
    }
}

int main(void) {
    for (uint32_t n=FIRST_SEED;n<FIRST_SEED+COUNT;n++) {
        prepare(n,'P',4);
        for (int d=1;d<=32;d++) {
            int deaths[16]={0};
            restore(start);
            memcpy(states[0][0],start,WIDTH);
            for (int t=1;t<=HORIZON;t++) {
                advance(t,d,NULL);
                assert(!override_reads);
                p10_pack_payload(states[0][t]);
                memcpy(input[t],p10_input,16);
                memcpy(uptake[t],p10_uptake,16);
                for (int i=0;i<16;i++) {
                    if (deaths[i]) assert(dead(i));
                    else if (dead(i)) deaths[i]=t;
                }
            }
            if ((n-FIRST_SEED)%32==0 && (d==1 || d==10 || d==22 || d==32)) {
                printf("T,%lu,%d,%d,",(unsigned long)n,d,deaths[0]);
                for (int t=0;t<=HORIZON;t++)
                    for (int j=0;j<WIDTH;j++)
                        printf("%02x",(unsigned)states[0][t][j]);
                putchar('\n');
            }
            for (int i=0;i<16;i++) scan(n,d,i,deaths[i]);
        }
    }
    return ferror(stdout)!=0;
}
