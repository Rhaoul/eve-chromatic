#ifndef EVE_PARITY_H
#define EVE_PARITY_H

#include "eve.h"

#define PARITY_CASES 3u
#define PARITY_CHECKPOINTS 4u
#define PARITY_STATE_BYTES (2u * EVE_CELLS + 4u)
#define PARITY_BYTES (PARITY_CASES * PARITY_CHECKPOINTS * PARITY_STATE_BYTES)

void parity_run(EveState *state, uint8_t input[EVE_CELLS],
                uint8_t snapshots[PARITY_BYTES]);

#endif
