/* C99 host only. Reuse the frozen controls, label generator and transitions. */
#include "frozen_predictors.h"

static uint16_t alerts(Local a, Local prev, uint8_t history) {
    uint8_t frozen = predict(a, prev);
    int m = margin(a, a.q);
    int M = (frozen >> 1) & 1;
    int Z = (frozen >> 2) & 1;
    int A = (frozen >> 6) & 1;
    int active = a.x >= 1 && a.x <= 15 && a.e >= 3 && a.e <= 12 && m >= -6 && m <= 0;
    int X = active && prev.x >= 64;
    int Q = X && (int16_t)prev.q - (int16_t)a.q >= 7;
    int E = Q && !prev.e;
    int H = active && history;
    int S = (M && !history) || (active && (history & 1));
    return (uint16_t)(M | (Z<<1) | (A<<2) | ((M||active)<<3) |
                      ((M||X)<<4) | ((M||Q)<<5) | ((M||E)<<6) |
                      ((M||H)<<7) | (S<<8));
}

static void stream(uint32_t number, char history, int dose, int d) {
    int end = history == 'P' ? 255 : (history == 'R' ? 223 : 0);
    int prefix = history == 'C' ? 0 : 256;
    int offset = prefix + dose;
    uint8_t bits = 0;
    p10_cold_init();
    p10_rng_endo = (number * UINT32_C(0x9e3779b9)) ^ UINT32_C(0x11223344);
    override_reads = 0;
    Local prev = observe();
    for (int t = 1; t <= offset+d+32; t++) {
        Local a = observe();
        if (t <= offset+d) {
            /* Raw signal prefix for independent reconstruction in Python. */
            printf("%02x",(unsigned)a.x);
        } else {
            if (t == offset+d+1) putchar('\n');
            printf("%u,%u",(unsigned)alerts(a,prev,bits),(unsigned)bits);
            emit(a);
            emit(prev);
            putchar('\n');
        }
        bits = (uint8_t)((bits<<1) | (a.x >= 64));
        prev = a;
        step((t <= prefix && end && t > end-12 && t <= end) ||
             (t > prefix && t <= offset) || t == offset+d);
    }
}

int main(int argc, char **argv) {
    if (argc != 2 || (strcmp(argv[1],"predict") && strcmp(argv[1],"label"))) return 2;
    int scoring = !strcmp(argv[1],"label");
    const char history[]="RSSPC";
    const int dose[]={12,15,16,4,14};
    for (uint32_t s=736001;s<=736064;s++) {
        for (int k=0;k<5;k++) {
            if (scoring) {
                prepare(s,history[k],dose[k]);
                int base=reference(0,0);
                assert(reference(1,0)==base);
            }
            for (int d=1;d<=32;d++) {
                if (scoring) labels(d,s==736001 && k==0);
                else stream(s,history[k],dose[k],d);
            }
        }
    }
    return ferror(stdout)!=0;
}
