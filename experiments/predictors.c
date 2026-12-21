/* Host only. Read local values before the update, with no reference to labels. */
#include "splices.h"

typedef struct {
    uint8_t x, q, e, r, w, g, h;
} Local;

static Local observe(void) {
    const E2Cell *c = p10_organism.cells;
    Local a = {c->signal,c->charge,c->energy,p10_pool[0],c->w_left,
               c[15].signal,c[1].signal};
    return a;
}

static int16_t margin(Local a, uint8_t q) {
    uint16_t mix = (uint16_t)a.w * a.g + (64u - a.w) * (uint16_t)a.h;
    return (int16_t)(mix >> 7) - (int16_t)(q >> 2);
}

static uint8_t predict(Local a, Local prev) {
    int16_t m = margin(a,a.q);
    int16_t p = margin(prev,prev.q > 8u ? (uint8_t)(prev.q-8u) : 0u);
    int near = m >= -2 && m <= 2;
    int low = !a.x && a.e >= 3 && a.e <= 4;
    int wide = !a.x && a.e >= 3 && a.e <= 12 && near;
    int early = !prev.x && prev.e >= 5 && prev.e <= 6 && p >= -2 && p <= 2;
    return (uint8_t)(low | ((low && near)<<1) | ((low && !m)<<2)
          | ((low && near && m<=0)<<3) | ((low && near && a.r>=4)<<4)
          | (wide<<5) | (early<<6));
}

static void emit(Local a) {
    printf(",%d,%d,%d,%d,%d,%d,%d",a.x,a.q,a.e,a.r,a.w,a.g,a.h);
}

static void forecast(int d) {
    restore(start);
    Local prev = observe();
    for (int t=1;t<=d+32;t++) {
        Local a = observe();
        if (t>d) {
            printf("%d",predict(a,prev));
            emit(a);
            emit(prev);
            putchar('\n');
        }
        prev=a;
        advance(t,d,NULL);
    }
}

static void labels(int d,int full) {
    death[0]=reference(0,d);
    death[1]=reference(1,d);
    for (int s=1;s<=32;s++) {
        int u=splice(0,d,d+s,1);
        int v=splice(1,d,d+s,1);
        if (full) {
            assert(audit(0,d,s,1)==u);
            assert(audit(1,d,s,1)==v);
        }
        const uint8_t *a=states[0][d+s-1];
        const uint8_t *b=states[0][d+s-2];
        printf("%d,%d,%d,%d",death[0],death[1],u,v);
        emit((Local){a[0],a[1],a[2],a[64],a[3],a[60],a[4]});
        emit((Local){b[0],b[1],b[2],b[64],b[3],b[60],b[4]});
        putchar('\n');
    }
}

int main(int argc,char **argv) {
    if (argc!=2 || (strcmp(argv[1],"predict") && strcmp(argv[1],"label"))) return 2;
    int scoring=!strcmp(argv[1],"label");
    const char history[]="RSSPC";
    const int dose[]={12,15,16,4,14};
    for (uint32_t s=735001;s<=735064;s++) {
        for (int k=0;k<5;k++) {
            prepare(s,history[k],dose[k]);
            if (scoring) {
                int base=reference(0,0);
                assert(reference(1,0)==base);
            }
            for (int d=1;d<=32;d++) {
                if (scoring) labels(d,s==735001 && k==0);
                else forecast(d);
            }
        }
    }
    return ferror(stdout)!=0;
}
