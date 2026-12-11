#include <stdint.h>
#include "e5_fixture.h"

#ifdef E5_GBC
#include <gb/gb.h>
#include <gb/cgb.h>
#else
#include <stdio.h>
#endif

#define TRAIN_TICKS 4096u
#define TICKS 4352u
#define LAGS 8u
#define STATE_BYTES 70u
#define SLICE_TICKS 16u

static uint8_t base[2], tables[LAGS][4], previous, lag, retained;
static uint32_t errors[1u + LAGS];

static uint8_t bit(const uint8_t *tape, uint16_t tick) {
    return (uint8_t)((tape[tick >> 3] >> (tick & 7u)) & 1u);
}

static uint16_t error(uint8_t p, uint8_t y) {
    uint16_t d = p > y ? (uint16_t)(p - y) : (uint16_t)(y - p);
    return (uint16_t)(d * d);
}

static uint8_t update(uint8_t p, uint8_t y) {
    return (uint8_t)((7u * p + y + 4u) >> 3);
}

static void clear_model(void) {
    uint8_t i, k;
    base[0] = base[1] = 128u;
    previous = 0u;
    errors[0] = 0u;
    for (i = 0; i < LAGS; ++i) {
        errors[i + 1u] = 0u;
        for (k = 0; k < 4u; ++k) tables[i][k] = 128u;
    }
}

static void learn(uint16_t t) {
    uint8_t i;
    uint8_t y = bit(responses, t) ? 255u : 0u;
    errors[0] += error(base[previous], y);
    base[previous] = update(base[previous], y);
    for (i = 0; i < LAGS; ++i) {
        uint8_t k = (uint8_t)(2u * previous + bit(emissions, t + 7u - i));
        errors[i + 1u] += error(tables[i][k], y);
        tables[i][k] = update(tables[i][k], y);
    }
    previous = (uint8_t)(y != 0u);
}

static void choose(void) {
    uint8_t i;
    uint32_t best = UINT32_MAX, second = UINT32_MAX;
    lag = 0u;
    for (i = 0; i < LAGS; ++i) {
        uint32_t score = errors[i + 1u];
        if (score < best) {
            second = best;
            best = score;
            lag = i;
        } else if (score < second) second = score;
    }
    /* Ceil of the frozen thresholds times 4096 * 255^2. */
    retained = (uint8_t)(errors[0] >= best && errors[0] - best >= UINT32_C(665856) &&
                         second - best >= UINT32_C(799028));
}

static void encode32(uint8_t *out, uint32_t value) {
    uint8_t i;
    for (i = 0; i < 4u; ++i) {
        out[i] = (uint8_t)value;
        value >>= 8;
    }
}

static void encode(uint8_t *out) {
    uint8_t i, k;
    *out++ = base[0];
    *out++ = base[1];
    for (i = 0; i < LAGS; ++i) {
        for (k = 0; k < 4u; ++k) *out++ = tables[i][k];
    }
    for (i = 0; i <= LAGS; ++i) {
        encode32(out, errors[i]);
        out += 4;
    }
}

#ifdef E5_SLICED
static uint16_t progress;

void e5_slice(void) {
    uint8_t i;
    if (progress == 0u) clear_model();
    for (i = 0u; i < SLICE_TICKS; ++i) {
        learn(progress);
        ++progress;
    }
    if (progress == TRAIN_TICKS) choose();
}
#endif

#ifdef E5_GBC
uint8_t e5_probe[STATE_BYTES + 2u];
volatile uint8_t e5_ready;

#ifdef E5_SLICED
volatile uint8_t e5_frames;

static void on_vblank(void) {
    ++e5_frames;
}

#else
void e5_decision(void) {
    uint16_t t;
    clear_model();
    for (t = 0; t < TRAIN_TICKS; ++t) learn(t);
    choose();
}
#endif

void main(void) {
#ifdef E5_SLICED
    uint8_t mark;
#endif
    cpu_slow();
    disable_interrupts();
#ifdef E5_SLICED
    add_VBL(on_vblank);
    set_interrupts(VBL_IFLAG);
    enable_interrupts();
    vsync();
    mark = e5_frames;
    while (progress < TRAIN_TICKS) {
        e5_slice();
        if (progress == TRAIN_TICKS) break;
        while ((uint8_t)(e5_frames - mark) < 6u) vsync();
        mark = (uint8_t)(mark + 6u);
    }
#else
    e5_decision();
#endif
    encode(e5_probe);
    e5_probe[STATE_BYTES] = lag;
    e5_probe[STATE_BYTES + 1u] = retained;
    e5_ready = 1u;
#ifdef E5_SLICED
    for (;;) vsync();
#else
    for (;;) {}
#endif
}
#else
int main(int argc, char **argv) {
    uint16_t t;
    uint8_t state[STATE_BYTES];
    uint32_t brier_base = 0u, brier_lag = 0u;
    FILE *output;
    if (argc != 2 || (output = fopen(argv[1], "wb")) == NULL) return 1;
#ifdef E5_SLICED
    while (progress < TRAIN_TICKS) {
        e5_slice();
        encode(state);
        if (fwrite(state, 1, STATE_BYTES, output) != STATE_BYTES) return 1;
    }
#else
    clear_model();
    for (t = 0; t < TRAIN_TICKS; ++t) {
        learn(t);
        encode(state);
        if (fwrite(state, 1, STATE_BYTES, output) != STATE_BYTES) return 1;
    }
    choose();
#endif
    if (fputc(lag, output) == EOF || fputc(retained, output) == EOF) return 1;
    for (t = TRAIN_TICKS; t < TICKS; ++t) {
        uint8_t y = bit(responses, t) ? 255u : 0u;
        uint8_t k = (uint8_t)(2u * previous + bit(emissions, t + 7u - lag));
        brier_base += error(base[previous], y);
        brier_lag += error(tables[lag][k], y);
        encode32(state, brier_base);
        encode32(state + 4, brier_lag);
        if (fwrite(state, 1, 8, output) != 8) return 1;
        previous = (uint8_t)(y != 0u);
    }
    return fclose(output) == 0 ? 0 : 1;
}
#endif
