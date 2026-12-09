#ifndef E0_VARIANTS_H
#define E0_VARIANTS_H

#include "eve.h"

typedef enum {
    E0_CONTROL, E0_NO_CHARGE, E0_ISOLATED, E0_LOW_GAIN,
    E0_INHIBIT_HALF, E0_INHIBIT_FULL, E0_VARIANT_COUNT
} E0Variant;

void e0_variant_step(E0Variant variant, EveState *state,
                     const uint8_t input[EVE_CELLS]);

#endif
