#ifndef EVE_STORAGE_H
#define EVE_STORAGE_H

#include <stdint.h>

#ifndef EVE_STORAGE_VERSION
#define EVE_STORAGE_VERSION 1u
#endif
#ifndef EVE_STORAGE_PAYLOAD_LEN
#define EVE_STORAGE_PAYLOAD_LEN 162u
#endif
#define EVE_STORAGE_CRC_OFF (12u + EVE_STORAGE_PAYLOAD_LEN)
#define EVE_STORAGE_USED_LEN (EVE_STORAGE_CRC_OFF + 2u)
#define EVE_STORAGE_SLOT_SIZE 256u
#define EVE_STORAGE_TOTAL_SIZE (2u * EVE_STORAGE_SLOT_SIZE)

typedef enum {
    EVE_BOOT_COLD_INIT = 0,
    EVE_BOOT_LOADED_FALLBACK = 1,
    EVE_BOOT_LOADED_LATEST = 2
} EveBootStatus;

typedef struct {
    uint32_t last_seq;
    uint8_t last_slot;   /* 0 = Slot A, 1 = Slot B, 0xFF = none */
    uint8_t boot_status; /* EveBootStatus */
} EveStorageMeta;

uint16_t eve_crc16(const uint8_t *data, uint16_t len);

/* Encode a 176-byte slot image (bytes 0..175) with header, payload and CRC-16. */
void eve_storage_encode_slot(uint8_t slot_buf[EVE_STORAGE_USED_LEN],
                             uint32_t seq,
                             const uint8_t payload[EVE_STORAGE_PAYLOAD_LEN]);

/* Validate a single slot buffer. Returns 1 if valid and writes seq_out. */
uint8_t eve_storage_validate_slot(const uint8_t *slot, uint32_t *seq_out);

/* Load latest valid payload from 512-byte dual-slot SRAM buffer. */
EveBootStatus eve_storage_load(const uint8_t *sram,
                               uint8_t payload_out[EVE_STORAGE_PAYLOAD_LEN],
                               EveStorageMeta *meta);

/* Save payload into inactive slot with atomic byte-0 commit. */
uint8_t eve_storage_save(uint8_t *sram,
                         const uint8_t payload[EVE_STORAGE_PAYLOAD_LEN],
                         EveStorageMeta *meta);

#endif
