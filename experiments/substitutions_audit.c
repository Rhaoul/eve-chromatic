/* Post hoc full-length verification on discordant pairs, no shortcut. */
#include "audit_steps.h"

int main(void) {
    unsigned long number;
    char h;
    int dose,d;
    while (scanf("%lu %c %d %d",&number,&h,&dose,&d)==4) {
        if (number<734001 || number>734064 || !strchr("CSPR",h) ||
            dose<1 || dose>16 || d<1 || d>32) return 2;
        prepare((uint32_t)number,h,dose);
        reference(0,0);
        reference(0,d);
        reference(1,d);
        for (int length=1;length<=8;length*=2) {
            for (int s=1;s<=32;s++) {
                int u=audit(0,d,s,length);
                int v=audit(1,d,s,length);
                printf("%d,%d\n",u,v);
            }
        }
    }
    return ferror(stdout)!=0;
}
