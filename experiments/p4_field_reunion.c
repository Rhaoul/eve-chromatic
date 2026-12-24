/* Reconstruct both complete trajectories for each archived mask. */
#include "p4_field_tools.h"

int main(void) {
    unsigned v;
    while (scanf("%2x",&v)==1) {
        uint8_t pre[148],row[148];
        pre[0]=(uint8_t)v;
        for (int j=1;j<148;j++) {
            if (scanf("%2x",&v)!=1) return 2;
            pre[j]=(uint8_t)v;
        }
        for (int probe=0;probe<=1;probe++) {
            restore(pre);
            for (int t=151;t<=HORIZON;t++) {
                if (probe && t==151) field_input(0);
                else step(0);
                p10_pack_payload(row);
                field_dump(row,148);
                field_dump(p10_input,16);
                field_dump(p10_uptake,16);
            }
        }
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
