/* Host instrumentation only. extinction.py extracts the frozen PASS 10 routines. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "p10_host.h"

static const char *names[] = {"M","1/1","4/4","12/12","4/12"};
static const int on[] = {96,1,4,12,4}, off[] = {0,1,4,12,12};
static FILE *trace;

static void step(uint8_t a) {
    uint8_t prev = p10_pred.prev_y;
    uint8_t b = (uint8_t)((xorshift32(&p10_rng_endo) >> 24) & 1u);
    memset(p10_input, 0, sizeof p10_input);
    if (b) p10_input[8] = (uint8_t)(64u + (p10_pred.omega >> 2));
    if (prev) p10_input[0] = 128u;
    e2_step(&p10_organism, p10_input, p10_pool, p10_uptake);
    e2_env_apply(p10_pool, p10_uptake, 6u);
    e5_closed_loop_step(&p10_pred, p10_organism.cells[8].signal >= P10_EM_THRESH, a);
    if (trace) {
        uint8_t row[148];
        p10_pack_payload(row);
        if (fwrite(row, 1, sizeof row, trace) != sizeof row) abort();
    }
}

static int dead(int i) {
    const E2Cell *c = &p10_organism.cells[i];
    return !c->signal && !c->energy;
}

static void trial(uint32_t seed, char h, int k, int dose) {
    uint8_t fork_state[148];
    E2Cell *c = p10_organism.cells;
    int first_e = 0, first_x = 0, extinction = 0, other = 0, after = 0;
    int t, i, count = 0, last = 0, probe = 0, at512 = 0;
    int end = h == 'P' ? 255 : (h == 'R' ? 223 : 0);
    p10_cold_init();
    p10_rng_endo = (seed * UINT32_C(0x9e3779b9)) ^ UINT32_C(0x11223344);
    assert(p10_rng_endo);
    for (t = 1; h != 'C' && t <= 256; t++)
        step(end && t > end - 12 && t <= end);
    assert(!p10_pred.prev_y);
    printf("%lu,%c,%s,%d,%d,%d,%d,%d,%d", (unsigned long)seed,h,names[k],dose,
           c->signal,c->charge,c->energy,p10_pool[0],dead(0));
    for (t = 1; t <= 544; ++t) {
        int a = count < dose && (t-1) % (on[k]+off[k]) < on[k];
        if (a) { count++; last = t; }
        step(a || t == 513);
        if (extinction) assert(dead(0));
        if (!first_e && !c->energy) first_e = t;
        if (!first_x && !c->signal) first_x = t;
        if (!extinction && dead(0)) extinction = t;
        for (i = 1; i < 16; ++i) if (dead(i)) other |= 1 << (i-1);
        if (t == 512) {
            assert(count == dose && last <= 384);
            p10_pack_payload(fork_state);
            at512 = extinction;
        }
        if (t == 514) probe = c->signal;
    }
    after = extinction;
    FILE *saved = trace;
    trace = NULL;
    p10_unpack_payload(fork_state);
    step(0);
    step(0);
    trace = saved;
    printf(",%d,%d,%d,%d,%d,%d,%d,%d\n",last,first_e,first_x,at512,after,
           other,probe,c->signal);
}

int main(int argc, char **argv) {
    if (argc == 5) {
        int pattern = atoi(argv[2]), dose = atoi(argv[3]);
        if (!argv[1][0] || !strchr("CSPR", argv[1][0]) || pattern < 0 ||
            pattern >= 5 || dose < 0 || dose > 96) return 2;
        trace = fopen(argv[4],"wb");
        if (!trace) return 1;
        trial(731001,argv[1][0],pattern,dose);
        return fclose(trace) != 0;
    }
    if (argc != 1) return 2;
    puts("seed,h,pattern,dose,x,q,e,pool,prior,last,e0,x0,dead512,dead544,others,probe,control");
    for (uint32_t s = 731001; s <= 731064; ++s)
        for (const char *h = "CSPR"; *h; ++h)
            for (int k = 0; k < 5; ++k)
                for (int d = k ? 1 : 0; d <= 96; ++d)
                    trial(s,*h,k,d);
    return ferror(stdout) != 0;
}
