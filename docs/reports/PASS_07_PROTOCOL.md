# E6 / PASS 07 — Embodiment : persistance cartouche MBC5+SRAM et validation émulateur

Proposition de protocole à geler avant la première implémentation ou mesure de sauvegarde. Branche `exp/pass-07-embodiment` issue de `main` (`284b7b5`, E0–E5 validés). Le témoin `core/eve.c`, la ROM PASS 01 et les archives précédentes restent inchangés. Aucune écriture sur cartouche physique ni modification de firmware dans cette passe.

## Question expérimentale et technique

Issue de [EXPERIMENTS.md](../EXPERIMENTS.md) et [ARCHITECTURE.md](../ARCHITECTURE.md) : **l'organisme complet E2/E4 + prédicteur E5 + rendu 64 tuiles s'exécute-t-il en ROM CGB standard MBC5+SRAM avec une sauvegarde explicite versionnée (CRC-16, double slot ping-pong, compteur monotone), résiste-t-il à une coupure d'alimentation à n'importe quel octet d'écriture, et reprend-il exactement au même tick sans simuler le temps hors tension ?**

## Spécification matérielle et format binaire explicite

- **En-tête cartouche GBC standard** : `CGB only` (`-Wm-yC`), ROM `32 Kio` (`-Wm-yo2`), type `0x1B` (**MBC5 + RAM + BATTERY**, `-Wm-yt0x1B`), SRAM `8 Kio` (`1` banque `0xA000..0xBFFF`, `-Wm-ya1`).
- **Discipline d'accès SRAM** : `ENABLE_RAM` immédiatement avant lecture/écriture, `DISABLE_RAM` immédiatement après. Jamais d'écriture à chaque frame : sauvegarde déclenchée uniquement sur front montant de **START** (sauvegarde manuelle explicite, avec retour visuel discret en tuiles).
- **Double slot ping-pong** : deux slots indépendants de `256` octets en SRAM — **Slot A** (`0xA000..0xA0FF`) et **Slot B** (`0xA100..0xA1FF`). Jamais de sérialisation de `struct` brute : encodage/décodage champ par champ en ordre **petit-boutiste**.

| Offset | Taille | Champ | Description |
|---:|---:|---|---|
| `0..3` | 4 | `magic` | ASCII `"EVE1"` (`0x45, 0x56, 0x45, 0x31`) |
| `4` | 1 | `version` | `1` (rejet propre de toute version inconnue) |
| `5` | 1 | `payload_len` | `162` |
| `6..7` | 2 | `flags` | `0x0000` (réservé) |
| `8..11` | 4 | `save_seq` | Compteur monotone strictement croissant (`1, 2, 3, ...`) |
| `12..75` | 64 | `cells` | `16` quadruplets `(signal, charge, energy, w_L)` |
| `76..91` | 16 | `pool` | `16` octets du réservoir environnemental |
| `92..125` | 34 | `e5_tables` | `base[2]` puis `tables[8][4]` |
| `126..161` | 36 | `e5_errors` | `9 × uint32_t` LE (`errors[0..8]`) |
| `162..165` | 4 | `e5_meta` | `em_hist`, `prev_y`, `best_lag`, `0` |
| `166..169` | 4 | `tick` | `uint32_t` LE (reprise exacte au même tick, sans simuler l'absence) |
| `170..173` | 4 | `rng_endo` | `uint32_t` LE (état du générateur interne pour reprise déterministe) |
| `174..175` | 2 | `crc16` | **CRC-16/CCITT-FALSE** (polynôme `0x1021`, init `0xFFFF`) sur octets `0..173` |
| `176..255` | 80 | `pad` | Remplissage `0x00` |

### Procédure de commit robuste aux coupures

1. **Lecture au démarrage (`eve_storage_load`)** : valide indépendamment Slot A et Slot B (magic, version, `payload_len`, `save_seq > 0`, `crc16`).
   - 0 slot valide → initialisation à froid (`boot_status = COLD_INIT`, `save_seq = 0`).
   - 1 slot valide → charge ce slot (`boot_status = LOADED_FALLBACK`).
   - 2 slots valides → charge le slot de plus grand `save_seq` (`boot_status = LOADED_LATEST`).
2. **Écriture (`eve_storage_save`)** : cible toujours le slot **inactif** avec `next_seq = last_seq + 1` :
   - écrit d'abord `0x00` à l'offset `0` du slot cible ;
   - écrit les octets `1..175` (en-tête, payload, `crc16`) ;
   - écrit `'E'` (`0x45`) à l'offset `0` en dernier (validation atomique logique).

## Suite de vérifications exigées

### 1. Tests unitaires C99 natifs (`tests/test_storage.c`, `-std=c99 -O2 -Wall -Wextra -Werror -pedantic`)

1. Round-trip bit à bit encodage/décodage + concordance du CRC-16 sur un vecteur connu (`"123456789"` → `0x29B1`).
2. Alternance ping-pong Slot A ↔ Slot B et incrément strict de `save_seq`.
3. Corruption d'un bit dans le slot le plus récent → repli exact sur l'ancien slot.
4. **Coupure simulée à chaque offset d'écriture (`0..175`)** lors d'une sauvegarde vers Slot B → récupération exacte et sans perte sur Slot A dans `176 / 176` cas.
5. Double corruption (A et B corrompus) → repli propre sur initialisation à froid.
6. Rejet d'une version inconnue (`version = 2`).

### 2. Validation complète en émulation SM83 / SRAM (PyBoy 2.9.0, `platforms/gbc/e6_main.c`)

1. **Session 1 (boot à froid + 2 sauvegardes)** : démarrage sur SRAM vide (`COLD_INIT`) → `32` ticks avec stimuli (`DROITE` + `A`) → appui **START** (sauvegarde Slot A, `seq = 1`) → `16` ticks supplémentaires → appui **START** (sauvegarde Slot B, `seq = 2`) → export de la SRAM (`.sav`) et arrêt complet de PyBoy.
2. **Session 2 (reprise exacte à chaud depuis `.sav`)** : nouvelle instance PyBoy chargée avec `.sav` → vérifie `LOADED_LATEST`, `save_seq == 2`, reprise exacte au même `tick` et parité bit à bit des `162` octets de payload + poursuite sur `16` ticks identique octet pour octet à une exécution continue sans arrêt !
3. **Session 3 (tolérance aux coupures sur `.sav` réelle)** : corruption volontaire d'un octet du Slot B (`seq = 2`) dans `.sav` → nouvelle instance PyBoy → vérifie `LOADED_FALLBACK`, `save_seq == 1` et récupération exacte de l'état de la première sauvegarde !
4. **Budgets SM83** : `romusage` (ROM banque 0, WRAM basse), profondeur de pile (double sentinelle `0x55`/`0xAA`), T-cycles de `eve_storage_load` et `eve_storage_save`, cadence `[6]` trames (`9,955` ticks/s), et `VRAM` conforme.

## Séparation des niveaux de preuve

Cette passe valide la persistance et la reprise **en C99 natif et en émulation SM83 (PyBoy 2.9.0)**. La validation physique sur cartouche de développement MBC5+SRAM et console ModRetro Chromatic fera l'objet d'une check-list matérielle explicite à exécuter uniquement avec autorisation et matériel dédié.
