/* Host only. Read intact P4 references without changing any cell. */
#include "frozen_predictors.h"

int main(void) {
    unsigned seed;
    if (scanf("%u",&seed)!=1) return 2;
    prepare(seed,'P',4);
    for (int d=0;d<=32;d++) {
        int stop=reference(0,d);
        uint8_t (*rows)[148]=d ? states[0] : tape;
        printf("%04x",(unsigned)stop);
        for (int t=0;t<=HORIZON;t++) {
            if (t<d) assert(!memcmp(rows[t],tape[t],148));
            unsigned mask=0;
            for (int i=0;i<16;i++) {
                const uint8_t *cell=rows[t]+4*i;
                if (!cell[0] && cell[2]) mask|=1u<<i;
                if (t && !rows[t-1][4*i] && !rows[t-1][4*i+2])
                    assert(!cell[0] && !cell[2]);
            }
            printf("%04x",mask);
            for (int j=0;j<148;j++) printf("%02x",(unsigned)rows[t][j]);
        }
        putchar('\n');
    }
    return ferror(stdout)!=0;
}
