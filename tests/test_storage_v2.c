#define EVE_STORAGE_VERSION 2u
#define EVE_STORAGE_PAYLOAD_LEN 148u
#include "storage.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void fill_payload(uint8_t out[EVE_STORAGE_PAYLOAD_LEN], uint8_t seed) {
    uint16_t i;
    for (i = 0u; i < EVE_STORAGE_PAYLOAD_LEN; ++i) {
        out[i] = (uint8_t)((i * 37u + seed * 19u + 7u) & 0xFFu);
    }
}

static void fail(const char *msg) {
    fprintf(stderr, "FAIL: %s\n", msg);
    exit(EXIT_FAILURE);
}

int main(void) {
    static const uint8_t check_vec[9] = { '1','2','3','4','5','6','7','8','9' };
    uint8_t sram[EVE_STORAGE_TOTAL_SIZE];
    uint8_t p1[EVE_STORAGE_PAYLOAD_LEN], p2[EVE_STORAGE_PAYLOAD_LEN], p3[EVE_STORAGE_PAYLOAD_LEN];
    uint8_t got[EVE_STORAGE_PAYLOAD_LEN];
    uint8_t slot_img[EVE_STORAGE_USED_LEN];
    EveStorageMeta meta;
    EveBootStatus st;
    uint16_t cut;

    if (EVE_STORAGE_USED_LEN != 162u) fail("unexpected v2 used length");
    if (eve_crc16(check_vec, 9u) != 0x29B1u) fail("CRC-16/CCITT-FALSE vector mismatch");

    /* 1. Cold init on virgin 0xFF SRAM */
    memset(sram, 0xFF, sizeof sram);
    st = eve_storage_load(sram, got, &meta);
    if (st != EVE_BOOT_COLD_INIT || meta.last_seq != 0u || meta.last_slot != 0xFFu) {
        fail("cold init failed");
    }

    /* 2. Save seq=1 (Slot A) -> seq=2 (Slot B) -> seq=3 (Slot A) */
    fill_payload(p1, 1u);
    fill_payload(p2, 2u);
    fill_payload(p3, 3u);

    if (!eve_storage_save(sram, p1, &meta) || meta.last_seq != 1u || meta.last_slot != 0u) {
        fail("save seq=1 failed");
    }
    st = eve_storage_load(sram, got, &meta);
    if (st != EVE_BOOT_LOADED_FALLBACK || meta.last_seq != 1u || memcmp(got, p1, sizeof p1) != 0) {
        fail("load seq=1 failed");
    }

    if (!eve_storage_save(sram, p2, &meta) || meta.last_seq != 2u || meta.last_slot != 1u) {
        fail("save seq=2 failed");
    }
    st = eve_storage_load(sram, got, &meta);
    if (st != EVE_BOOT_LOADED_LATEST || meta.last_seq != 2u || meta.last_slot != 1u ||
        memcmp(got, p2, sizeof p2) != 0) {
        fail("load seq=2 failed");
    }

    /* 3. Single-bit corruption on newest slot (Slot B) -> fallback to Slot A */
    {
        uint8_t sram_corrupt[EVE_STORAGE_TOTAL_SIZE];
        memcpy(sram_corrupt, sram, sizeof sram);
        sram_corrupt[EVE_STORAGE_SLOT_SIZE + 40u] ^= 0x01u;
        st = eve_storage_load(sram_corrupt, got, &meta);
        if (st != EVE_BOOT_LOADED_FALLBACK || meta.last_seq != 1u || meta.last_slot != 0u ||
            memcmp(got, p1, sizeof p1) != 0) {
            fail("1-bit corruption fallback failed");
        }
    }

    /* 4. 162/162 simulated power-loss cuts at every write offset of Slot A (seq=3) */
    eve_storage_encode_slot(slot_img, 3u, p3);
    for (cut = 0u; cut < EVE_STORAGE_USED_LEN; ++cut) {
        uint8_t sram_cut[EVE_STORAGE_TOTAL_SIZE];
        memcpy(sram_cut, sram, sizeof sram);
        sram_cut[0] = 0u; /* invalidate byte 0 first */
        if (cut > 0u) {
            memcpy(sram_cut + 1u, slot_img + 1u, cut);
        }
        /* Power cut before committing byte 0 */
        st = eve_storage_load(sram_cut, got, &meta);
        if (st != EVE_BOOT_LOADED_FALLBACK || meta.last_seq != 2u || meta.last_slot != 1u ||
            memcmp(got, p2, sizeof p2) != 0) {
            fail("power-loss cut recovery failed");
        }
    }

    /* 5. Double corruption -> cold init */
    {
        uint8_t sram_bad[EVE_STORAGE_TOTAL_SIZE];
        memcpy(sram_bad, sram, sizeof sram);
        sram_bad[20u] ^= 0x80u;
        sram_bad[EVE_STORAGE_SLOT_SIZE + 20u] ^= 0x80u;
        st = eve_storage_load(sram_bad, got, &meta);
        if (st != EVE_BOOT_COLD_INIT) fail("double corruption did not cold-init");
    }

    /* 6. Reject EVE1 v1 slot even with valid CRC */
    {
        uint8_t sram_v1[EVE_STORAGE_TOTAL_SIZE];
        uint16_t crc;
        memset(sram_v1, 0xFF, sizeof sram_v1);
        eve_storage_encode_slot(sram_v1, 1u, p1);
        sram_v1[4] = 1u; /* version 1 */
        crc = eve_crc16(sram_v1, EVE_STORAGE_CRC_OFF);
        sram_v1[EVE_STORAGE_CRC_OFF] = (uint8_t)crc;
        sram_v1[EVE_STORAGE_CRC_OFF + 1u] = (uint8_t)(crc >> 8);
        st = eve_storage_load(sram_v1, got, &meta);
        if (st != EVE_BOOT_COLD_INIT) fail("v1 slot was not rejected by v2 loader");
    }

    puts("PASS 10 storage v2 tests OK (CRC-16 0x29B1, ping-pong, 162/162 power-loss cuts, double corruption, v1/v2 isolation)");
    return EXIT_SUCCESS;
}
