/* Replay the same P4 cut with three central energy levels. */
#include "frozen_predictors.h"

enum { WIDTH=180 };
static uint8_t branch[HORIZON+1][WIDTH];

static void run(unsigned seed,int energy,int replay) {
    uint8_t row[WIDTH];
    const uint8_t *pre=states[0][16];
    if (replay) {
        prepare(seed,'P',4);
        for (int t=1;t<=16;t++) advance(t,16,NULL);
    } else restore(pre);
    p10_pack_payload(row);
    assert(!memcmp(row,pre,148));
    p10_organism.cells[0].energy=(uint8_t)energy;
    p10_pack_payload(row);
    for (int j=0;j<148;j++) assert(row[j]==(j==2 ? energy : pre[j]));
    for (int t=17;t<=HORIZON;t++) {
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
        prepare(seed,'P',4);
        reference(0,16);
        for (int t=0;t<=HORIZON;t++)
            for (int j=0;j<148;j++) printf("%02x",(unsigned)states[0][t][j]);
        for (int e=3;e<=5;e++) {
            run(seed,e,0);
            run(seed,e,1);
            for (int t=17;t<=HORIZON;t++)
                for (int j=0;j<WIDTH;j++) printf("%02x",(unsigned)branch[t][j]);
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
