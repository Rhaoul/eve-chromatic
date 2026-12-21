/* C99 host experiment. Retain the previous unmodified reference in this TU. */
#define main previous_main
#include "neighbours.c"
#undef main

/* Snapshots immediately after step t. tape is the unpulsed N reference. */
static uint8_t states[2][HORIZON+1][148];
static int death[2];

static void restore(const uint8_t *row) {
    uint8_t packed[148];
    p10_unpack_payload(row);
    p10_pack_payload(packed);
    assert(!memcmp(row,packed,sizeof packed));
}

static void advance(int t, int d, const uint8_t *source) {
    override_reads = source != NULL;
    if (source) {
        incoming_l = source[60];
        incoming_r = source[4];
    }
    step(t == d);
    assert(p10_input[0] == ((t == 1 || (d && t == d+1)) ? 128 : 0));
}

static int reference(int j, int d) {
    uint8_t (*rows)[148] = d ? states[j] : tape;
    int first = 0;
    restore(start);
    memcpy(rows[0],start,sizeof start);
    for (int t=1; t<=HORIZON; ++t) {
        advance(t,d,j ? tape[t-1] : NULL);
        if (first) assert(dead(0));
        if (!first && dead(0)) first=t;
        if (!d && j) {
            uint8_t packed[148];
            p10_pack_payload(packed);
            assert(!memcmp(packed,tape[t],sizeof packed));
        } else {
            p10_pack_payload(rows[t]);
        }
        if (d && j && t <= d+1) assert(!memcmp(rows[t],states[0][t],148));
    }
    return first;
}

/* j=0: live then taped then live. j=1: taped except for the N donor block. */
static int splice(int j, int d, int begin, int length) {
    if (death[j] && death[j]<begin) return death[j];
    int end = begin+length;
    int t = begin;
    while (t<end && tape[t-1][60]==states[0][t-1][60]
                 && tape[t-1][4]==states[0][t-1][4]) ++t;
    if (t==end || (death[j] && death[j]<t)) return death[j];
    restore(states[j][t-1]);
    for (; t<=HORIZON; ++t) {
        const uint8_t *source = NULL;
        if (t<end) source = j ? states[0][t-1] : tape[t-1];
        else if (j) source = tape[t-1];
        advance(t,d,source);
        if (dead(0)) return t;
    }
    return 0;
}

/* Audit without prefix reuse or early termination. */
static int audit(int j, int d, int s, int length) {
    int first = 0;
    restore(start);
    for (int t=1; t<=HORIZON; ++t) {
        int relative=t-d-s;
        int swap=relative>=0 && relative<length;
        override_reads = j || swap;
        if (override_reads) {
            const uint8_t *row = j && swap ? states[0][t-1] : tape[t-1];
            incoming_l=row[60];
            incoming_r=row[4];
        }
        step(t==d);
        if (first) assert(dead(0));
        if (!first && dead(0)) first=t;
    }
    return first;
}

int main(int argc, char **argv) {
    if (argc!=2) return 2;
    unsigned long number=strtoul(argv[1],NULL,10);
    if (number<734001 || number>734064) return 2;
    const char history[]="RSSPC";
    const int dose[]={12,15,16,4,14};
    for (int k=0;k<5;k++) {
        prepare((uint32_t)number,history[k],dose[k]);
        int base=reference(0,0);
        int replay=reference(1,0);
        assert(base==replay);
        for (int d=1;d<=32;d++) {
            death[0]=reference(0,d);
            death[1]=reference(1,d);
            for (int length=1;length<=8;length*=2) {
                for (int s=1;s<=32;s++) {
                    int result[2];
                    for (int j=0;j<2;j++) {
                        result[j]=splice(j,d,d+s,length);
                        if (number==734001 && !k && (s==1 || s==8 || s==32)) {
                            int full=audit(j,d,s,length);
                            assert(full==result[j]);
                        }
                    }
                    printf("%lu,%c%d,%d,%d,%d,%d,%d,%d,%d,%d\n",number,
                           history[k],dose[k],d,length,s,base,death[0],death[1],
                           result[0],result[1]);
                }
            }
        }
    }
    return ferror(stdout)!=0;
}
