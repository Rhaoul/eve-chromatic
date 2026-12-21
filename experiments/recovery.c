/* C99 host only. The driver extracts step(), dead() from extinction.c. */
#include "extinction_step.h"

static const int boundary[] = {14, 15, 4, 12};
static const char histories[] = "CSPR";

static void trial(uint32_t number, char h, int dose, int delay) {
    E2Cell *c = p10_organism.cells;
    uint8_t fork_state[148];
    int end = h == 'P' ? 255 : (h == 'R' ? 223 : 0);
    int t, i, death = 0, others = 0, active = 0, uptake = 0;
    int x = -1, q = -1, e = -1, pool = -1, response = -1;
    int received = 0, probe, final_x, final_e;
    p10_cold_init();
    p10_rng_endo = (number * UINT32_C(0x9e3779b9)) ^ UINT32_C(0x11223344);
    assert(p10_rng_endo);
    for (t = 1; h != 'C' && t <= 256; t++)
        step(end && t > end - 12 && t <= end);
    assert(!p10_pred.prev_y && !dead(0));
    for (t = 1; t <= dose; t++) {
        step(1);
        assert(!dead(0) && p10_pred.prev_y);
    }
    printf("%lu,%c,%d,%d,",(unsigned long)number,h,dose,delay);
    for (t = 1; t <= 512; t++) {
        step(t == delay);
        assert(p10_input[0] == ((t == 1 || t == delay + 1) ? 128 : 0));
        received += p10_pred.prev_y;
        if (death) assert(dead(0));
        if (!death && dead(0)) death = t;
        for (i = 1; i < 16; ++i) if (dead(i)) others |= 1 << (i-1);
        if (t <= 32 && !delay)
            printf("%02x%02x%02x%02x",c->signal,c->charge,c->energy,p10_pool[0]);
        if (t == delay) {
            x = c->signal;
            q = c->charge;
            e = c->energy;
            pool = p10_pool[0];
        }
        if (delay && t == delay + 1) response = c->signal;
        if (delay && t >= delay + 2 && !uptake && p10_uptake[0]) uptake = t;
        if (t > 448 && c->signal) active++;
    }
    assert(received == (delay != 0));
    final_x = c->signal;
    final_e = c->energy;
    p10_pack_payload(fork_state);
    step(1);
    step(0);
    probe = c->signal;
    if (death) assert(dead(0));
    FILE *saved = trace;
    trace = NULL;
    p10_unpack_payload(fork_state);
    step(0);
    step(0);
    trace = saved;
    if (death) assert(dead(0));
    printf(",%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",
           x,q,e,pool,response,uptake,death,active,final_x,final_e,others,probe,c->signal);
}

int main(int argc, char **argv) {
    if (argc == 6) {
        unsigned long number = strtoul(argv[5], NULL, 10);
        if (number < 732001 || number > 732064) return 2;
        int dose = atoi(argv[2]), delay = atoi(argv[3]);
        if (!argv[1][0] || !strchr(histories,argv[1][0]) || dose < 1 ||
            dose > 56 || delay < 0 || delay > 32) return 2;
        trace = fopen(argv[4],"wb");
        if (!trace) return 1;
        trial((uint32_t)number,argv[1][0],dose,delay);
        return fclose(trace) != 0;
    }
    if (argc != 1) return 2;
    puts("seed,h,dose,delay,baseline_hex,x,q,e,pool,response,uptake,death,active64,final_x,final_e,others,probe,control");
    for (uint32_t s = 732001; s <= 732064; s++)
        for (int i = 0; i < 4; i++)
            for (int j = -1; j <= 2; j++)
                for (int d = 0; d <= 32; d++)
                    trial(s,histories[i],j == 2 ? 56 : boundary[i] + j,d);
    return ferror(stdout) != 0;
}
