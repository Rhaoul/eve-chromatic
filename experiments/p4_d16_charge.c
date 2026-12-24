/* Host only. Read both donor charges before intervening on either state. */
#include "frozen_predictors.h"

enum { WIDTH=180 };
static uint8_t branch[HORIZON+1][WIDTH];

static void run(unsigned seed,int energy,const uint8_t *pre,uint8_t charge,int replay) {
    uint8_t row[WIDTH];
    override_reads=0;
    if (replay) {
        prepare(seed,'P',4);
        for (int t=1;t<=16;t++) advance(t,16,NULL);
        p10_organism.cells[0].energy=(uint8_t)energy;
        for (int t=17;t<=20;t++) advance(t,16,NULL);
    } else restore(pre);
    p10_pack_payload(row);
    assert(!memcmp(row,pre,148));
    p10_organism.cells[0].charge=charge;
    p10_pack_payload(row);
    for (int j=0;j<148;j++) assert(row[j]==(j==1 ? charge : pre[j]));
    for (int t=21;t<=HORIZON;t++) {
        advance(t,16,NULL);
        p10_pack_payload(row);
        memcpy(row+148,p10_input,16);
        memcpy(row+164,p10_uptake,16);
        if (replay) assert(!memcmp(row,branch[t],WIDTH));
        else memcpy(branch[t],row,WIDTH);
    }
}

int main(void) {
    unsigned seed;
    while (scanf("%u",&seed)==1) {
        uint8_t pre[2][148];
        for (int i=0;i<2;i++) for (int j=0;j<148;j++) {
            unsigned x;
            if (scanf("%2x",&x)!=1) return 2;
            pre[i][j]=(uint8_t)x;
        }
        for (int i=0;i<2;i++) for (int donor=0;donor<2;donor++) {
            run(seed,i+3,pre[i],pre[donor][1],0);
            run(seed,i+3,pre[i],pre[donor][1],1);
            for (int t=21;t<=HORIZON;t++)
                for (int j=0;j<WIDTH;j++) printf("%02x",(unsigned)branch[t][j]);
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
