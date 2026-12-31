/* D1 exploratory timing controls: no change to PASS10 source or pilot. */
#define main d1_pilot_main
#include "d1_ecologie.c"
#undef main

int main(void) {
    uint32_t seed;
    puts("seed,duration,arm,phase,k,regen,site,input,uptake,state");
    while (scanf("%" SCNu32,&seed)==1) {
        uint16_t alive[433];
        for(unsigned k=0;k<433;k++) {
            unsigned v;
            if(scanf("%u",&v)!=1 || v>65535u) return 2;
            alive[k]=(uint16_t)v;
            if(k && (alive[k]&~alive[k-1])) return 2;
        }
        int site=-1;
        for(unsigned i=1;i<16;i++)
            if(i!=8 && (alive[432]&(1u<<i))) { site=(int)i; break; }
        if(site<0 || (alive[432]&257u)) return 2;
        for(unsigned c=0;c<2;c++) {
            char arm=c?'J':'R';
            p10_cold_init(); p10_rng_endo=seed;
            memset(p10_input,0,16); memset(p10_uptake,0,16);
            row(seed,48,arm,'H',0,6,-1);
            for(unsigned k=1;k<=432;k++) {
                advance(6,-1);
                uint16_t expected=c?alive[k]:(k>=304?alive[432]:UINT16_MAX);
                for(unsigned i=0;i<16;i++)
                    if(!(expected&(1u<<i))) {
                        p10_organism.cells[i].signal=0;
                        p10_organism.cells[i].energy=0;
                    }
                assert(mask()==expected);
                row(seed,48,arm,'H',k,6,-1);
            }
            uint8_t start[148]; p10_pack_payload(start);
            fork_run(seed,48,arm,start,'L',-1);
            fork_run(seed,48,arm,start,'P',site);
        }
    }
    return ferror(stdin)||ferror(stdout);
}
