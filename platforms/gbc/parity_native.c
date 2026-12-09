#include "parity.h"
#include <stdio.h>

int main(int argc, char **argv) {
    EveState state;
    uint8_t input[EVE_CELLS], snapshots[PARITY_BYTES];
    FILE *output;
    if (argc != 2) {
        fputs("usage: parity_native output.bin\n", stderr);
        return 1;
    }
    parity_run(&state, input, snapshots);
    output = fopen(argv[1], "wb");
    if (output == NULL) {
        perror(argv[1]);
        return 1;
    }
    if (fwrite(snapshots, 1, sizeof snapshots, output) != sizeof snapshots) {
        perror(argv[1]);
        fclose(output);
        return 1;
    }
    if (fclose(output) != 0) {
        perror(argv[1]);
        return 1;
    }
    return 0;
}
