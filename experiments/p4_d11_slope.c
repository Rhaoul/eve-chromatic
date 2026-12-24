/* Host-only passive reference and independent energy edits after each cut. */
#include "frozen_predictors.h"

enum { WIDTH=180 };
static uint8_t ref[23][148];

static void reference_cuts(uint32_t seed,int base,FILE *controls) {
    prepare(seed,'P',4);
    for (int t=1;t<=22;t++) {
        override_reads=(t==13);
        incoming_l=incoming_r=(uint8_t)base;
        step(t==11);
        if (t>=14) {
            uint8_t expected[148];
            p10_pack_payload(ref[t]);
            assert(fread(expected,1,148,controls)==148);
            assert(!memcmp(expected,ref[t],148));
            assert(!ref[t][0] && ref[t][2]>0);
        }
    }
}

static void slope_trial(unsigned seed,int base,int cut,int e,FILE *controls) {
    uint8_t row[WIDTH],edge[10][WIDTH];
    int death_tick=0,revival=0,first_take=0,first_signal=0,aligned=-1;
    int basal=0,activity=0,uptake=0,prev=e,x23=0,e23=0;
    int near=e==2*(23-cut) || e==2*(23-cut)+1;
    restore(ref[cut]);
    p10_organism.cells[0].energy=(uint8_t)e;
    p10_pack_payload(row);
    for (int j=0;j<148;j++) assert(row[j]==(j==2 ? e : ref[cut][j]));
    assert(!override_reads);
    for (int t=cut+1;t<=HORIZON;t++) {
        step(0);
        p10_pack_payload(row);
        memcpy(row+148,p10_input,16);
        memcpy(row+164,p10_uptake,16);
        if (cut==14 && e>=18) {
            uint8_t expected[WIDTH];
            assert(fread(expected,1,WIDTH,controls)==WIDTH);
            assert(!memcmp(expected,row,WIDTH));
        }
        if (cut<22 && t==cut+1 && e>=3) {
            aligned=(row[2]==e-2 && !memcmp(row,ref[t],2)
                     && !memcmp(row+3,ref[t]+3,145));
        }
        if (near && t<=24) memcpy(edge[t-cut-1],row,WIDTH);
        if (!death_tick && dead(0)) death_tick=t;
        if (death_tick && !revival && !dead(0)) revival=t;
        if (!first_take && row[164]) first_take=t;
        if (!first_signal && row[0]) first_signal=t;
        int b=prev+row[164]<2 ? prev+row[164] : 2;
        assert(prev+row[164]-b-row[0]/16==row[2]);
        if (t<=23) {
            basal+=b;
            activity+=row[0]/16;
            uptake+=row[164];
        }
        if (t==23) {x23=row[0]; e23=row[2];}
        prev=row[2];
    }
    printf("%u,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,",
           seed,base,cut,e,death_tick,revival,first_take,first_signal,
           aligned,basal,activity,uptake,x23,e23,row[0],row[2]);
    if (near) for (int i=0;i<24-cut;i++)
        for (int j=0;j<WIDTH;j++) printf("%02x",(unsigned)edge[i][j]);
    putchar('\n');
}

int main(int argc,char **argv) {
    unsigned seed;
    if (argc!=2) return 2;
    FILE *controls=fopen(argv[1],"rb");
    if (!controls) return 3;
    while (scanf("%u",&seed)==1) {
        for (int base=33;base<=34;base++) {
            reference_cuts(seed,base,controls);
            for (int cut=14;cut<=22;cut++)
                for (int e=1;e<=22;e++) slope_trial(seed,base,cut,e,controls);
        }
    }
    assert(fgetc(controls)==EOF && !ferror(controls));
    fclose(controls);
    return ferror(stdin) || ferror(stdout);
}
