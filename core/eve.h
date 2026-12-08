#ifndef EVE_H
#define EVE_H
#include <stdint.h>
#define EVE_CELLS 16u

typedef struct {
    uint8_t signal;
    uint8_t charge;
} EveCell;

typedef struct {
    EveCell cells[EVE_CELLS];
    uint32_t tick;
} EveState;

void eve_init(EveState *state);
/* Input is a spatial field, not a command. NULL means silence. */
void eve_step(EveState *state, const uint8_t input[EVE_CELLS]);
#endif
