/* C99 host probe. Reuse the generated reference and expose its cold payload. */
#define main reference_main
#include "reference.c"
#undef main

int main(void) {
    unsigned long number;
    while (scanf("%lu", &number)==1) {
        uint8_t bytes[148];
        p10_cold_init();
        p10_rng_endo = ((uint32_t)number * UINT32_C(0x9e3779b9)) ^ UINT32_C(0x11223344);
        p10_pack_payload(bytes);
        for (int i=0; i<148; ++i) printf("%02x",(unsigned)bytes[i]);
        putchar('\n');
    }
    return ferror(stdin) || ferror(stdout);
}
