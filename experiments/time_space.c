/* C99 host instrument. Alternatives are measured side by side. */
#include "controls.h"

#ifdef STABILITY
#define SIZE_SERIES
#endif
#ifdef SIZE_SERIES
#define HYBRID
#endif
#ifdef HYBRID
#define LOW_BITS
#endif
#ifdef LOW_BITS
#define SPLIT_INDEX
enum { VARIANTS = 8 };
#else
enum { VARIANTS = 6 };
#endif
#ifdef STABILITY
enum { DECISIONS = 32 };
#else
enum { DECISIONS = VARIANTS };
#endif
static uint8_t tables[DECISIONS][64];
#ifdef ABC_GRID
static FILE *windows;
#endif

static uint8_t intensity(Local a) {
    return (uint8_t)(((uint16_t)a.w*a.g + (64u-a.w)*(uint16_t)a.h) >> 6);
}

static void record(uint32_t number, char history, int dose, int d) {
    int end = history == 'P' ? 255 : (history == 'R' ? 223 : 0);
    int prefix = history == 'C' ? 0 : 256;
    int offset = prefix + dose;
    uint8_t past = 0;
    p10_cold_init();
    p10_rng_endo = (number * UINT32_C(0x9e3779b9)) ^ UINT32_C(0x11223344);
    override_reads = 0;
    Local prev = observe();
    for (int t = 1; t <= offset+d+32; t++) {
        Local a = observe();
#ifdef ABC_GRID
        if (t > offset+d-8) {
            const E2Cell *cells = p10_organism.cells;
            uint8_t frame[] = {a.x,a.q,a.e,a.r,a.w,a.g,a.h,
                cells[14].signal,cells[2].signal,cells[13].signal,
                cells[3].signal,cells[12].signal,cells[4].signal};
            if (fwrite(frame,1,sizeof frame,windows)!=sizeof frame) exit(2);
        }
#endif
        uint8_t c = intensity(a);
        uint8_t shifted = (uint8_t)((past << 1) | (c >= 64));
        if (t <= offset+d) {
#ifdef DEPTH
            printf("%02x%02x%02x%02x%02x%02x%02x",(unsigned)a.x,(unsigned)a.q,
                   (unsigned)a.e,(unsigned)a.r,(unsigned)a.w,(unsigned)a.g,(unsigned)a.h);
#else
            printf("%02x",(unsigned)c);
#endif
        } else {
            if (t == offset+d+1) putchar('\n');
            const E2Cell *cells = p10_organism.cells;
            uint8_t l = cells[14].signal, r = cells[2].signal;
            uint8_t feature[VARIANTS] = {c, intensity(prev), (uint8_t)(c-intensity(prev)),
                (uint8_t)(past ^ shifted), (uint8_t)(((uint16_t)l+r)>>1),
                (uint8_t)(l>r ? l-r : r-l)};
#ifdef SPLIT_INDEX
            uint8_t high = (uint8_t)(((uint16_t)margin(a,a.q) & 7u) << 5);
            feature[2] = (uint8_t)(high | (feature[1] >> 3));
            feature[3] = high;
            feature[5] = (uint8_t)(high | (feature[4] >> 3));
#ifdef LOW_BITS
            feature[6] = (uint8_t)(high | (feature[1] & 31u));
            feature[7] = (uint8_t)(high | (feature[4] & 31u));
#ifdef HYBRID
            feature[2] = (uint8_t)(high | (feature[1] & 15u));
            feature[5] = (uint8_t)(feature[2] | ((feature[4] & 4u) << 2));
#ifdef SIZE_SERIES
            /* Same inputs, three independent pairs of frozen tables. */
            feature[2] = feature[4] = feature[6];
            feature[3] = feature[7] = feature[5];
#endif
#endif
#endif
#endif
            /* Only M,Z,A,F,E are retained. None uses the historical bit register. */
            uint16_t controls = alerts(a,prev,0) & 79u;
            uint32_t choices = 0;
            if (controls & 8u) {
                unsigned row = (controls & 1u) ? 0u : 32u;
                for (int k=0;k<DECISIONS;k++) {
#ifdef STABILITY
                    uint8_t index = feature[2 + (k & 1)];
#else
                    uint8_t index = feature[k];
#endif
                    if (tables[k][row + (index>>3)] & (1u<<(index&7)))
                        choices |= UINT32_C(1)<<k;
                }
            }
            printf("%u,%lu",(unsigned)controls,(unsigned long)choices);
            emit(a);
            emit(prev);
            printf(",%d,%d",l,r);
#ifdef STABILITY
            for (int k=0;k<4;k++) printf(",%d",feature[k]);
#else
            for (int k=0;k<VARIANTS;k++) printf(",%d",feature[k]);
#endif
            putchar('\n');
        }
        past=shifted;
        prev=a;
        step((t <= prefix && end && t > end-12 && t <= end) ||
             (t > prefix && t <= offset) || t == offset+d);
    }
}

int main(int argc, char **argv) {
#ifdef ABC_GRID
    if (argc!=5) return 2;
#elif defined(SIZE_SERIES)
    if (argc!=4) return 2;
#else
    if (argc!=3) return 2;
#endif
    if (strcmp(argv[1],"predict") && strcmp(argv[1],"label")) return 2;
    int scoring=!strcmp(argv[1],"label");
#ifdef ABC_GRID
    if (!scoring && !(windows=fopen(argv[4],"wb"))) return 2;
#endif
    int test=strcmp(argv[2],"calibration")!=0;
    if (test) {
        FILE *f=fopen(argv[2],"rb");
        if (!f || fread(tables,1,sizeof tables,f)!=sizeof tables || fgetc(f)!=EOF) return 2;
        fclose(f);
    }
    const char history[]="RSSPC";
    const int dose[]={12,15,16,4,14};
#ifdef SIZE_SERIES
    unsigned block;
#ifdef CROSSED
    if (!test || sscanf(argv[3],"%u",&block)!=1 || block>=16u) return 2;
#ifdef ABC_GRID
    uint32_t first=ABC_GRID+64u*block;
#elif defined(DEPTH)
    uint32_t first=756001u+64u*block;
#else
    uint32_t first=754001u+64u*block;
#endif
#elif defined(STABILITY)
    if (sscanf(argv[3],"%u",&block)!=1 || block>=64u || (test && block)) return 2;
    uint32_t first=test ? 753001u : 748001u+64u*block;
#else
    if (sscanf(argv[3],"%u",&block)!=1 || block>=16u || (test && block)) return 2;
    uint32_t first=test ? 747001u : 745001u+64u*block;
#endif
#elif defined(HYBRID)
    uint32_t first=test ? 744001u : 743001u;
#elif defined(LOW_BITS)
    uint32_t first=test ? 742001u : 741001u;
#elif defined(SPLIT_INDEX)
    uint32_t first=test ? 740001u : 739001u;
#else
    uint32_t first=test ? 738001u : 737001u;
#endif
    for (uint32_t s=first;s<first+64u;s++) {
        for (int k=0;k<5;k++) {
            if (scoring) {
                prepare(s,history[k],dose[k]);
                int base=reference(0,0);
                assert(reference(1,0)==base);
            }
            for (int d=1;d<=32;d++) {
                if (scoring) labels(d,s==first && k==0);
                else record(s,history[k],dose[k],d);
            }
        }
    }
#ifdef ABC_GRID
    if (!scoring && fclose(windows)) return 2;
#endif
    return ferror(stdout)!=0;
}
