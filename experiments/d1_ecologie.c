/* D1 host-only pilot. Build with d1_firmware.h extracted from pinned PASS10 source. */
#include <stdio.h>
#include <string.h>
#include <assert.h>
#include <inttypes.h>
#include "d1_firmware.h"

static uint16_t mask(void) {
    uint16_t m=0;
    for (unsigned i=0;i<16;i++)
        if (p10_organism.cells[i].signal || p10_organism.cells[i].energy)
            m |= (uint16_t)(1u<<i);
    return m;
}
static void hex(const uint8_t *p, unsigned n) {
    for(unsigned i=0;i<n;i++) printf("%02x",(unsigned)p[i]);
}
static void row(uint32_t seed,unsigned d,char arm,char phase,unsigned k,unsigned regen,int site) {
    uint8_t b[148];
    p10_pack_payload(b);
    printf("%" PRIu32 ",%u,%c,%c,%u,%u,%d,",seed,d,arm,phase,k,regen,site);
    hex(p10_input,16); putchar(','); hex(p10_uptake,16); putchar(',');
    hex(b,148); putchar('\n');
}
static void advance(uint8_t regen,int site) {
    uint8_t b = (uint8_t)((xorshift32(&p10_rng_endo)>>24)&1u);
    memset(p10_input,0,sizeof p10_input);
    if(b) p10_input[8]=(uint8_t)(64u+(p10_pred.omega>>2));
    if(p10_pred.prev_y) p10_input[0]=128u;
    if(site>=0) p10_input[site]=128u;
    uint16_t before=mask();
    e2_step(&p10_organism,p10_input,p10_pool,p10_uptake);
    e2_env_apply(p10_pool,p10_uptake,regen);
    e5_closed_loop_step(&p10_pred,(uint8_t)(p10_organism.cells[8].signal>=P10_EM_THRESH),0u);
    assert((mask() & (uint16_t)~before)==0);
}
static uint16_t prepare(uint32_t seed,unsigned d,char arm,uint8_t out[148]) {
    p10_cold_init(); p10_rng_endo=seed;
    memset(p10_input,0,sizeof p10_input); memset(p10_uptake,0,sizeof p10_uptake);
    row(seed,d,arm,'H',0,6,-1);
    unsigned end=256+d+128;
    for(unsigned k=1;k<=end;k++) {
        uint8_t regen=(uint8_t)(arm=='F' && k>256 && k<=256+d ? 0u : 6u);
        advance(regen,-1); row(seed,d,arm,'H',k,regen,-1);
    }
    p10_pack_payload(out); return mask();
}
static void fork_run(uint32_t seed,unsigned d,char arm,const uint8_t start[148],char phase,int site) {
    p10_unpack_payload(start); memset(p10_input,0,16); memset(p10_uptake,0,16);
    uint8_t chk[148]; p10_pack_payload(chk); assert(!memcmp(chk,start,148));
    row(seed,d,arm,phase,0,6,-1);
    for(unsigned k=1;k<=256;k++) {
        int applied=k==1?site:-1;
        advance(6,applied); row(seed,d,arm,phase,k,6,applied);
    }
}
int main(void) {
    puts("seed,duration,arm,phase,k,regen,site,input,uptake,state");
    unsigned ds[]={16,32,48,96};
    for(uint32_t seed=UINT32_C(0xD07E0001);seed<=UINT32_C(0xD07E0008);seed++)
        for(unsigned j=0;j<4;j++) {
            unsigned d=ds[j]; uint8_t n[148],f[148],m[148];
            uint16_t nm=prepare(seed,d,'N',n),fm=prepare(seed,d,'F',f);
            memcpy(m,n,148);
            for(unsigned i=0;i<16;i++) if(!(fm&(1u<<i))) m[4*i]=m[4*i+2]=0;
            p10_unpack_payload(m); uint16_t mm=mask();
            assert(mm==(nm&fm)); assert(!memcmp(n+140,f+140,8));
            int site=-1;
            if(mm==fm) for(unsigned i=1;i<16;i++)
                if(i!=8 && (mm&(1u<<i))) { site=(int)i; break; }
            const uint8_t *s[]={n,f,m}; const char a[]="NFM";
            for(unsigned i=0;i<3;i++) {
                fork_run(seed,d,a[i],s[i],'L',-1);
                if(site>=0) fork_run(seed,d,a[i],s[i],'P',site);
            }
        }
    return ferror(stdout)!=0;
}
