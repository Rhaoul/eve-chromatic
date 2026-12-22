/* Post-measurement audit of identical histories. Generated host headers only. */
#include "frozen_predictors.h"

int main(void) {
    unsigned long seed;
    char prep;
    int dose, d, s;
    while (scanf("%lu %c%d %d %d", &seed, &prep, &dose, &d, &s)==5) {
        if (seed<756001UL || seed>757024UL || prep!='P' || dose!=4 ||
            d<1 || d>32 || s<1 || s>32) return 2;
        prepare((uint32_t)seed,prep,dose);
        int base=reference(0,0);
        assert(reference(1,0)==base);
        death[0]=reference(0,d);
        death[1]=reference(1,d);
        int u=audit(0,d,s,1);
        int v=audit(1,d,s,1);
        int i=d+s-1;
        printf("%d %d %d %d %d %d %d %d\n",death[0],death[1],u,v,
            states[0][i][60],states[0][i][4],tape[i][60],tape[i][4]);
    }
    return ferror(stdin) || ferror(stdout);
}
