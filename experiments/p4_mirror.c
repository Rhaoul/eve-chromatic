/* Passive audit of the P4 reflection, including the preparation. */
#include "frozen_predictors.h"

enum { FIRST=768001, SEEDS=128, WIDTH=148, FIELDS=7 };
static unsigned long errors[FIELDS];
static unsigned long checked;

static unsigned mismatch(const uint8_t *p,const uint8_t *u,const uint8_t *a,int i) {
    int j=(16-i)%16;
    unsigned mask=0;
    for (int k=0;k<3;k++)
        if (p[4*i+k]!=p[4*j+k]) mask|=1u<<k;
    if (p[4*i+3]+p[4*j+3]!=64) mask|=8;
    if (p[64+i]!=p[64+j]) mask|=16;
    if (u && u[i]!=u[j]) mask|=32;
    if (a && a[i]!=a[j]) mask|=64;
    return mask;
}

static void sensitivity(const uint8_t *initial) {
    uint8_t row[WIDTH]={0},u[16]={0},a[16]={0};
    uint8_t *field[]={row+4,row+5,row+6,row+7,row+65,u+1,a+1};
    memcpy(row,initial,WIDTH);
    assert(!mismatch(row,u,a,1));
    for (int k=0;k<FIELDS;k++) {
        *field[k]^=1;
        assert(mismatch(row,u,a,1)==(1u<<k));
        *field[k]^=1;
    }
    row[3]^=1;
    assert(mismatch(row,u,a,0)==8);
}

static void audit_row(uint32_t n,int d,int t,const uint8_t *p) {
    checked++;
    for (int i=0;i<=8;i++) {
        unsigned mask=mismatch(p,t ? p10_input : NULL,t ? p10_uptake : NULL,i);
        if (!mask) continue;
        for (int k=0;k<FIELDS;k++) if (mask & (1u<<k)) {
            if (!errors[k]++) printf("E,%lu,%d,%d,%d,%d\n",(unsigned long)n,d,t,i,k);
        }
    }
}

static void census(uint32_t n,int d) {
    for (int i=0;i<16;i++) {
        int count[2][5]={{0,0,0,256,256},{0,0,0,256,256}};
        for (int t=1;t<=HORIZON;t++) {
            const uint8_t *c=states[0][t-1]+4*i;
            int e=c[2],low=e==3 || e==4,asym=c[3]!=32;
            for (int k=0;k<1+(t==23);k++) {
                int *v=count[k];
                v[0]+=low;
                v[1]+=asym;
                v[2]+=low && asym;
                if (e<v[3]) v[3]=e;
                if (asym && e<v[4]) v[4]=e;
            }
        }
        for (int k=0;k<2;k++) {
            printf("C,%lu,%d,%d,%d",(unsigned long)n,d,i,k);
            for (int j=0;j<5;j++) printf(",%d",count[k][j]);
            putchar('\n');
        }
    }
}

int main(void) {
    uint8_t row[WIDTH];
    for (uint32_t n=FIRST;n<FIRST+SEEDS;n++) {
        prepare(n,'P',4);
        p10_cold_init();
        p10_rng_endo=(n*UINT32_C(0x9e3779b9))^UINT32_C(0x11223344);
        p10_pack_payload(row);
        if (n==FIRST) sensitivity(row);
        audit_row(n,0,0,row);
        for (int t=1;t<=260;t++) {
            step((t>=244 && t<=255) || t>256);
            p10_pack_payload(row);
            audit_row(n,0,t,row);
        }
        assert(!memcmp(row,start,WIDTH));
        for (int d=1;d<=32;d++) {
            int death_tick=reference(0,d);
            restore(start);
            for (int t=1;t<=HORIZON;t++) {
                step(t==d);
                assert(!override_reads);
                p10_pack_payload(row);
                assert(!memcmp(row,states[0][t],WIDTH));
                audit_row(n,d,t,row);
            }
            if ((n-FIRST)%32==0 && (d==1 || d==10 || d==22 || d==32)) {
                printf("T,%lu,%d,%d,",(unsigned long)n,d,death_tick);
                for (int t=0;t<=HORIZON;t++)
                    for (int j=0;j<WIDTH;j++)
                        printf("%02x",(unsigned)states[0][t][j]);
                putchar('\n');
            }
            census(n,d);
        }
    }
    printf("M,%lu",checked);
    for (int k=0;k<FIELDS;k++) printf(",%lu",errors[k]);
    putchar('\n');
    return ferror(stdout)!=0;
}
