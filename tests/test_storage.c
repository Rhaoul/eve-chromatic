#include "storage.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void expect(int cond, const char *msg) {
    if (!cond) {
        fprintf(stderr, "FAIL: %s\n", msg);
        exit(EXIT_FAILURE);
    }
}

static void fill_payload(uint8_t p[EVE_STORAGE_PAYLOAD_LEN], uint8_t seed) {
    uint16_t i;
    for (i = 0u; i < EVE_STORAGE_PAYLOAD_LEN; ++i) {
        p[i] = (uint8_t)((i * 37u + seed * 13u) & 255u);
    }
}

int main(void) {
    uint8_t sram[EVE_STORAGE_TOTAL_SIZE];
    uint8_t p1[EVE_STORAGE_PAYLOAD_LEN];
    uint8_t p2[EVE_STORAGE_PAYLOAD_LEN];
    uint8_t p3[EVE_STORAGE_PAYLOAD_LEN];
    uint8_t out[EVE_STORAGE_PAYLOAD_LEN];
    EveStorageMeta meta, loaded;
    uint16_t cut;

    /* 1. Standard CRC-16/CCITT-FALSE check vector: "123456789" -> 0x29B1 */
    {
        const uint8_t vec[9] = {'1','2','3','4','5','6','7','8','9'};
        expect(eve_crc16(vec, 9u) == 0x29B1u, "CRC-16/CCITT-FALSE vector 0x29B1");
    }

    /* 2. Blank / cold SRAM -> COLD_INIT */
    memset(sram, 0xFF, sizeof sram);
    expect(eve_storage_load(sram, out, &meta) == EVE_BOOT_COLD_INIT, "cold init on 0xFF");
    expect(meta.last_seq == 0u && meta.last_slot == 0xFFu, "cold meta");

    /* 3. Round-trip + ping-pong Slot A (seq 1) -> Slot B (seq 2) -> Slot A (seq 3) */
    fill_payload(p1, 1u);
    fill_payload(p2, 2u);
    fill_payload(p3, 3u);

    expect(eve_storage_save(sram, p1, &meta) == 1u, "save seq 1");
    expect(meta.last_seq == 1u && meta.last_slot == 0u, "slot A seq 1");
    expect(eve_storage_load(sram, out, &loaded) == EVE_BOOT_LOADED_FALLBACK, "single valid slot");
    expect(loaded.last_seq == 1u && loaded.last_slot == 0u, "loaded seq 1");
    expect(memcmp(out, p1, EVE_STORAGE_PAYLOAD_LEN) == 0, "payload 1 match");

    expect(eve_storage_save(sram, p2, &meta) == 1u, "save seq 2");
    expect(meta.last_seq == 2u && meta.last_slot == 1u, "slot B seq 2");
    expect(eve_storage_load(sram, out, &loaded) == EVE_BOOT_LOADED_LATEST, "both valid, pick B");
    expect(loaded.last_seq == 2u && loaded.last_slot == 1u, "loaded seq 2");
    expect(memcmp(out, p2, EVE_STORAGE_PAYLOAD_LEN) == 0, "payload 2 match");

    expect(eve_storage_save(sram, p3, &meta) == 1u, "save seq 3");
    expect(meta.last_seq == 3u && meta.last_slot == 0u, "slot A seq 3");
    expect(eve_storage_load(sram, out, &loaded) == EVE_BOOT_LOADED_LATEST, "both valid, pick A");
    expect(loaded.last_seq == 3u && loaded.last_slot == 0u, "loaded seq 3");
    expect(memcmp(out, p3, EVE_STORAGE_PAYLOAD_LEN) == 0, "payload 3 match");

    /* 4. 1-bit corruption in latest slot (Slot A seq 3) -> fallback to Slot B (seq 2) */
    sram[42] ^= 0x04u;
    expect(eve_storage_load(sram, out, &loaded) == EVE_BOOT_LOADED_FALLBACK, "1-bit corrupt fallback");
    expect(loaded.last_seq == 2u && loaded.last_slot == 1u, "fallback to seq 2");
    expect(memcmp(out, p2, EVE_STORAGE_PAYLOAD_LEN) == 0, "fallback payload 2 match");

    /* 5. Power-loss simulation at EVERY single write offset (0..175) into Slot B */
    {
        uint8_t base_sram[EVE_STORAGE_TOTAL_SIZE];
        uint8_t enc_b[EVE_STORAGE_USED_LEN];
        memset(base_sram, 0, sizeof base_sram);
        expect(eve_storage_load(base_sram, out, &meta) == EVE_BOOT_COLD_INIT, "fresh sram");
        expect(eve_storage_save(base_sram, p1, &meta) == 1u, "seed slot A");
        eve_storage_encode_slot(enc_b, 2u, p2);

        for (cut = 0u; cut < EVE_STORAGE_USED_LEN; ++cut) {
            uint8_t sim[EVE_STORAGE_TOTAL_SIZE];
            uint16_t j;
            memcpy(sim, base_sram, sizeof sim);
            /* Simulate atomic write interrupted before final byte-0 commit */
            sim[EVE_STORAGE_SLOT_SIZE + 0u] = 0u;
            for (j = 1u; j <= cut; ++j) {
                sim[EVE_STORAGE_SLOT_SIZE + j] = enc_b[j];
            }
            expect(eve_storage_load(sim, out, &loaded) == EVE_BOOT_LOADED_FALLBACK,
                   "power-loss cut must fall back to slot A");
            expect(loaded.last_seq == 1u && loaded.last_slot == 0u, "power-loss seq 1");
            expect(memcmp(out, p1, EVE_STORAGE_PAYLOAD_LEN) == 0, "power-loss payload 1");
        }
        /* Once byte 0 is committed, Slot B (seq 2) becomes active */
        {
            uint8_t sim[EVE_STORAGE_TOTAL_SIZE];
            memcpy(sim, base_sram, sizeof sim);
            memcpy(sim + EVE_STORAGE_SLOT_SIZE, enc_b, EVE_STORAGE_USED_LEN);
            expect(eve_storage_load(sim, out, &loaded) == EVE_BOOT_LOADED_LATEST,
                   "committed slot B becomes latest");
            expect(loaded.last_seq == 2u && loaded.last_slot == 1u, "committed seq 2");
            expect(memcmp(out, p2, EVE_STORAGE_PAYLOAD_LEN) == 0, "committed payload 2");
        }
    }

    /* 6. Double corruption -> COLD_INIT without crash */
    sram[EVE_STORAGE_SLOT_SIZE + 100u] ^= 0x01u;
    expect(eve_storage_load(sram, out, &loaded) == EVE_BOOT_COLD_INIT, "double corrupt cold init");
    expect(loaded.last_seq == 0u && loaded.last_slot == 0xFFu, "double corrupt meta");

    /* 7. Unknown version rejected even with valid CRC */
    {
        uint8_t bad[EVE_STORAGE_TOTAL_SIZE];
        uint16_t crc;
        memset(bad, 0, sizeof bad);
        eve_storage_encode_slot(bad, 1u, p1);
        bad[4] = 2u; /* unknown version */
        crc = eve_crc16(bad, 174u);
        bad[174] = (uint8_t)crc;
        bad[175] = (uint8_t)(crc >> 8);
        expect(eve_storage_load(bad, out, &loaded) == EVE_BOOT_COLD_INIT, "unknown version rejected");
    }

    puts("E6 storage tests OK (CRC-16 0x29B1, ping-pong, 176/176 power-loss cuts, double corruption, version check)");
    return EXIT_SUCCESS;
}
