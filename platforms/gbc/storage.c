#include "storage.h"

static void put_u16_le(uint8_t *dst, uint16_t v) {
    dst[0] = (uint8_t)v;
    dst[1] = (uint8_t)(v >> 8);
}

static void put_u32_le(uint8_t *dst, uint32_t v) {
    dst[0] = (uint8_t)v;
    dst[1] = (uint8_t)(v >> 8);
    dst[2] = (uint8_t)(v >> 16);
    dst[3] = (uint8_t)(v >> 24);
}

static uint16_t get_u16_le(const uint8_t *src) {
    return (uint16_t)src[0] | ((uint16_t)src[1] << 8);
}

static uint32_t get_u32_le(const uint8_t *src) {
    return (uint32_t)src[0]
         | ((uint32_t)src[1] << 8)
         | ((uint32_t)src[2] << 16)
         | ((uint32_t)src[3] << 24);
}

uint16_t eve_crc16(const uint8_t *data, uint16_t len) {
    uint16_t crc = 0xFFFFu;
    uint16_t i;
    uint8_t b;
    for (i = 0u; i < len; ++i) {
        crc ^= (uint16_t)data[i] << 8;
        for (b = 0u; b < 8u; ++b) {
            if (crc & 0x8000u) crc = (uint16_t)((crc << 1) ^ 0x1021u);
            else crc = (uint16_t)(crc << 1);
        }
    }
    return crc;
}

void eve_storage_encode_slot(uint8_t slot_buf[EVE_STORAGE_USED_LEN],
                             uint32_t seq,
                             const uint8_t payload[EVE_STORAGE_PAYLOAD_LEN]) {
    uint16_t i, crc;
    slot_buf[0] = 0x45u; /* 'E' */
    slot_buf[1] = 0x56u; /* 'V' */
    slot_buf[2] = 0x45u; /* 'E' */
    slot_buf[3] = 0x31u; /* '1' */
    slot_buf[4] = EVE_STORAGE_VERSION;
    slot_buf[5] = EVE_STORAGE_PAYLOAD_LEN;
    slot_buf[6] = 0u;
    slot_buf[7] = 0u;
    put_u32_le(slot_buf + 8, seq);
    for (i = 0u; i < EVE_STORAGE_PAYLOAD_LEN; ++i) {
        slot_buf[12u + i] = payload[i];
    }
    crc = eve_crc16(slot_buf, EVE_STORAGE_CRC_OFF);
    put_u16_le(slot_buf + EVE_STORAGE_CRC_OFF, crc);
}

uint8_t eve_storage_validate_slot(const uint8_t *slot, uint32_t *seq_out) {
    uint32_t seq;
    uint16_t stored_crc, calc_crc;
    if (slot[0] != 0x45u || slot[1] != 0x56u ||
        slot[2] != 0x45u || slot[3] != 0x31u) {
        return 0u;
    }
    if (slot[4] != EVE_STORAGE_VERSION ||
        slot[5] != EVE_STORAGE_PAYLOAD_LEN) {
        return 0u;
    }
    seq = get_u32_le(slot + 8);
    if (seq == 0u) return 0u;
    stored_crc = get_u16_le(slot + EVE_STORAGE_CRC_OFF);
    calc_crc = eve_crc16(slot, EVE_STORAGE_CRC_OFF);
    if (stored_crc != calc_crc) return 0u;
    if (seq_out) *seq_out = seq;
    return 1u;
}

EveBootStatus eve_storage_load(const uint8_t *sram,
                               uint8_t payload_out[EVE_STORAGE_PAYLOAD_LEN],
                               EveStorageMeta *meta) {
    const uint8_t *slot_a = sram;
    const uint8_t *slot_b = sram + EVE_STORAGE_SLOT_SIZE;
    uint32_t seq_a = 0u, seq_b = 0u;
    uint8_t valid_a = eve_storage_validate_slot(slot_a, &seq_a);
    uint8_t valid_b = eve_storage_validate_slot(slot_b, &seq_b);
    const uint8_t *chosen = 0;
    uint16_t i;

    if (!valid_a && !valid_b) {
        meta->last_seq = 0u;
        meta->last_slot = 0xFFu;
        meta->boot_status = (uint8_t)EVE_BOOT_COLD_INIT;
        return EVE_BOOT_COLD_INIT;
    }

    if (valid_a && valid_b) {
        if (seq_b > seq_a) {
            chosen = slot_b;
            meta->last_seq = seq_b;
            meta->last_slot = 1u;
        } else {
            chosen = slot_a;
            meta->last_seq = seq_a;
            meta->last_slot = 0u;
        }
        meta->boot_status = (uint8_t)EVE_BOOT_LOADED_LATEST;
    } else if (valid_a) {
        chosen = slot_a;
        meta->last_seq = seq_a;
        meta->last_slot = 0u;
        meta->boot_status = (uint8_t)EVE_BOOT_LOADED_FALLBACK;
    } else {
        chosen = slot_b;
        meta->last_seq = seq_b;
        meta->last_slot = 1u;
        meta->boot_status = (uint8_t)EVE_BOOT_LOADED_FALLBACK;
    }

    for (i = 0u; i < EVE_STORAGE_PAYLOAD_LEN; ++i) {
        payload_out[i] = chosen[12u + i];
    }
    return (EveBootStatus)meta->boot_status;
}

uint8_t eve_storage_save(uint8_t *sram,
                         const uint8_t payload[EVE_STORAGE_PAYLOAD_LEN],
                         EveStorageMeta *meta) {
    uint8_t buf[EVE_STORAGE_USED_LEN];
    uint8_t target = (meta->last_slot == 0u) ? 1u : 0u;
    uint32_t next_seq = meta->last_seq + UINT32_C(1);
    uint8_t *dst = sram + (uint16_t)target * EVE_STORAGE_SLOT_SIZE;
    uint16_t i;

    if (next_seq == 0u) return 0u; /* Prevent wrap to 0 */
    eve_storage_encode_slot(buf, next_seq, payload);

    /* Atomic logical commit: invalidate byte 0, write 1..255, commit byte 0 last. */
    dst[0] = 0u;
    for (i = 1u; i < EVE_STORAGE_USED_LEN; ++i) {
        dst[i] = buf[i];
    }
    for (i = EVE_STORAGE_USED_LEN; i < EVE_STORAGE_SLOT_SIZE; ++i) {
        dst[i] = 0u;
    }
    dst[0] = buf[0];

    meta->last_seq = next_seq;
    meta->last_slot = target;
    return 1u;
}
