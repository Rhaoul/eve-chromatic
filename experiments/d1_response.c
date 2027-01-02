/* Exploratory response-fidelity replay; original transition and ordering. */
#define main d1_pilot_main
#include "d1_ecologie.c"
#undef main

#define LAST 576u
static uint8_t hist[3][LAST+1][148];
static uint16_t masks[LAST+1];

static void response_row(uint32_t seed,unsigned d,char arm,char phase,unsigned wait,unsigned k,
                         unsigned regen,int site) {
    uint8_t b[148]; p10_pack_payload(b);
    printf("%" PRIu32 ",%u,%c,%c,%u,%u,%u,%d,",seed,d,arm,phase,wait,k,regen,site);
    hex(p10_input,16); putchar(','); hex(p10_uptake,16); putchar(','); hex(b,148); putchar('\n');
}
static void init(uint32_t seed){
    p10_cold_init(); p10_rng_endo=seed;
    memset(p10_input,0,16); memset(p10_uptake,0,16);
}
int main(void){
    puts("seed,duration,arm,phase,wait,k,regen,site,input,uptake,state");
    for(uint32_t seed=UINT32_C(0xD07E0001);seed<=UINT32_C(0xD07E0008);seed++)
        for(unsigned d=32;d<=48;d+=16){
            unsigned release=256+d,end=release+272;
            const char arms[]="FNJ";
            for(unsigned a=0;a<3;a++){
                init(seed);
                p10_pack_payload(hist[a][0]); if(a==0)masks[0]=mask();
                response_row(seed,d,arms[a],'H',0,0,6,-1);
                for(unsigned k=1;k<=end;k++){
                    unsigned regen=a==0&&k>256&&k<=release?0:6;
                    advance((uint8_t)regen,-1);
                    if(a==0)masks[k]=mask();
                    if(a==2){
                        for(unsigned i=0;i<16;i++)
                            if(!(masks[k]&(1u<<i))) {
                                p10_organism.cells[i].signal=0;
                                p10_organism.cells[i].energy=0;
                            }
                        assert(mask()==masks[k]);
                    }
                    p10_pack_payload(hist[a][k]);
                    response_row(seed,d,arms[a],'H',0,k,regen,-1);
                }
            }
            for(unsigned wait=0;wait<=256;wait+=32)
                for(unsigned a=0;a<3;a++)
                    for(unsigned shift=0;shift<=(a==1?1u:0u);shift++){
                        unsigned age=release+wait+shift;
                        const uint8_t *start=hist[a][age];
                        unsigned tag=wait+shift;
                        for(int site=-1;site<=7;site=site<0?5:site+1){
                            p10_unpack_payload(start);
                            if(site>=0&&!(mask()&(1u<<site)))continue;
                            memset(p10_input,0,16);memset(p10_uptake,0,16);
                            char phase=site<0?'L':(char)('0'+site);
                            response_row(seed,d,arms[a],phase,tag,0,6,-1);
                            for(unsigned k=1;k<=16;k++){
                                int applied=k==1?site:-1;
                                advance(6,applied);
                                response_row(seed,d,arms[a],phase,tag,k,6,applied);
                            }
                        }
                    }
        }
    return ferror(stdout)!=0;
}
