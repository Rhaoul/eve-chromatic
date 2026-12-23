/* Host only. Read the two donors before update 22, after 21 updates. */
#include "frozen_predictors.h"

int main(void) {
    unsigned long seed;
    int d;
    const int offsets[] = {0,1,2,64,3,60,4,56,8,52,12,48,16};
    while (scanf("%lu %d", &seed, &d)==2) {
        if (seed<760001UL || seed>761024UL || d<1 || d>=22) return 2;
        prepare((uint32_t)seed,'P',4);
        int base=reference(0,0);
        assert(reference(1,0)==base);
        death[0]=reference(0,d);
        death[1]=reference(1,d);
        int u=audit(0,d,22-d,1);
        int v=audit(1,d,22-d,1);
        assert(u==splice(0,d,22,1) && v==splice(1,d,22,1));
        printf("%lu %d %d %d %d %d %d %u %u ",seed,d,base,death[0],death[1],u,v,
               (unsigned)tape[21][60],(unsigned)tape[21][4]);
        /* Same layout as abc22.key. */
        for (int i=0;i<13;i++) printf("%02x",(unsigned)states[0][21][offsets[i]]);
        printf("%02x%02x",(unsigned)states[0][20][52],(unsigned)states[0][20][12]);
        for (int side=7;side<=8;side++)
            for (int t=13;t<=20;t++)
                printf("%02x",(unsigned)states[0][t][offsets[side]]);
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
