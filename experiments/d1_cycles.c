/* D1 exploratory delayed pulse: reuse the pinned pilot entry order and fork. */
#define main d1_pilot_main
#include "d1_ecologie.c"
#undef main

int main(void) {
    uint32_t seed;
    unsigned d;
    char arm;
    int site;
    puts("seed,duration,arm,phase,k,regen,site,input,uptake,state");
    while (scanf("%" SCNu32 " %u %c %d",&seed,&d,&arm,&site)==4) {
        uint8_t start[148];
        for(unsigned j=0;j<148;j++) {
            unsigned v;
            if(scanf("%2x",&v)!=1) return 2;
            start[j]=(uint8_t)v;
        }
        if(d!=48 || (arm!='F' && arm!='M') || site<1 || site>=16 || site==8) return 2;
        p10_unpack_payload(start);
        if((mask() & 257u)!=0 || !(mask() & (1u<<site))) return 2;
        fork_run(seed,d,arm,start,'L',-1);
        fork_run(seed,d,arm,start,'P',site);
    }
    return ferror(stdin)||ferror(stdout);
}
