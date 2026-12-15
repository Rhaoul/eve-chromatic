# PASS 10 — ROM unifiée candidate MBC5+SRAM (`"EVE1"` v2), projection APU harmonique et latch joypad

Protocole pré-enregistré et gelé avant toute implémentation ou mesure. Branche `exp/pass-10-unified-chromatic` issue de `main` (`a270fa3`). Le témoin `core/eve.c`, les ROMs `eve.gbc` / `eve_e2.gbc` / `eve_e5.gbc` / `eve_e6.gbc` / `eve_p08.gbc` / `eve_p09.gbc`, les tests `"EVE1"` v1 (`tests/test_storage.c`) et les archives PASS 01–09 restent intacts.

## Question expérimentale

**Une ROM unifiée candidate MBC5 + 8 Kio SRAM (`make gbc-p10`, `eve_p10.gbc`) réunissant le noyau en boucle fermée PASS 08, l'expression Chromatic PASS 09 affinée en projection harmonique pentatonique (4 canaux APU + latch joypad sur 6 trames + repère moteur `em_t`), et la persistance ping-pong CRC-16 `"EVE1"` v2 (`148` o de payload) peut-elle :**
1. **résister à `162 / 162` coupures d'alimentation simulées** en C99 natif et réussir les **3 sessions `.sav` PyBoy** (boot à froid + double sauvegarde `START` ping-pong, reprise à chaud bit à bit identique à une exécution continue, repli automatique sur Slot A après corruption du Slot B) ;
2. **capturer les appuis courts sur `A` (< 100 ms)** grâce au latch `joypad()` dans la boucle d'attente VBlank, et manifester des signatures visuelles (`em_t`, halo `omega`) et harmoniques (CH1/CH2/CH3 pentatoniques en Do mineur, `famine`, `mute B`) distinctes sans aucun label ni rétroaction vers le noyau ;
3. **coexister en vitesse normale sur SM83** dans le budget de 6 trames (`≤ 55 %` de `421 344` T-cycles à `9,955` ticks/s, WRAM + pile `≤ 4 Kio`, ROM banque 0 `≤ 16 Kio`, `100 %` des contrôles VRAM conformes) ?

## Spécifications figées

### 1. Format de persistance `"EVE1"` v2 (MBC5 + 8 Kio SRAM + Battery `0x1B`)
- Même moteur `platforms/gbc/storage.c` paramétré proprement (`EVE_STORAGE_VERSION = 2u`, `EVE_STORAGE_PAYLOAD_LEN = 148u`, `EVE_STORAGE_USED_LEN = 162u`, `EVE_STORAGE_SLOT_SIZE = 256u`, CRC-16/CCITT-FALSE sur les `160` premiers octets, commit atomique sur l'octet `0`, double slot ping-pong `0xA000`/`0xA100`).
- Le format `"EVE1"` v1 (`version = 1`, `payload = 162` o) reste inchangé pour `eve_e6.gbc` et `tests/test_storage.c` ; un slot v1 est rejeté par v2 et réciproquement.
- Contenu exact du payload v2 (`148` octets, petit-boutiste) :
  - `64` o : `cells[0..15]` (`signal, charge, energy, w_left`)
  - `16` o : `pool[0..15]`
  - `60` o : `E5ClosedLoop` (`base[2]`, `tables[8][4]`, `err_ewma[9]` en `uint16_t` LE, `em_hist`, `prev_y`, `best_lag`, `cand_lag`, `active_lag`, `lock_streak`, `omega`, `0`)
  - `4` o : `tick` (`uint32_t` LE)
  - `4` o : `rng_endo` (`uint32_t` LE)

### 2. Projection harmonique APU 8-bit (table entière 11 bits, zéro flottant)
Table de `16` périodes 11 bits GBC accordées en **pentatonique mineure de Do (`C3..C6`)** :
`{1046, 1205, 1297, 1379, 1486, 1547, 1627, 1673, 1714, 1767, 1797, 1837, 1860, 1881, 1907, 1923}`.
- **CH1 — Pulse 1 (moteur `x[8]`, `em_t`, `omega`)** : hauteur `scale_p[x[8] >> 4]` ; déclenchement discret (`NR14 = 0x80`) **uniquement lorsque `em_t == 1`** (enveloppe douce `vol = 10`, déclin `2`), duty `12,5 %` (`omega == 0`), `25 %` (`1..127`), `50 %` (`≥ 128`), sweep matériel `NR10` actif uniquement quand `omega > 0`.
- **CH2 — Pulse 2 (mycélium `mean(w_L)` & énergie `mean(e)`)** : index `clamp(5 + ((mean_w - 32) / 3), 0, 15)` (neutre sur `C4` à `w_L = 32`, intervalles consonants selon la polarisation), volume `vol2 = mean_e >> 5` (`0..7`), déclenché uniquement sur changement de hauteur ou de volume (pad continu sans clic à 10 Hz, s'éteint en famine).
- **CH3 — Wave (basse harmonique + anneau vivant `x[0..15]`)** : hauteur `scale_p[mean_x >> 4]` (naturellement une octave en dessous sur CH3 : `C2..C5`), Wave RAM `0xFF30..0xFF3F` réécrite uniquement lorsque le profil 4 bits `x[i] >> 4` change (réduction des clics DAC), niveau `NR32` piloté par `mean_e`.
- **CH4 — Noise (charge réfractaire `r`)** : grain doux uniquement lorsque `mean_r >= 24`, volume `min(8, mean_r >> 4)`, horloge LFSR modulée par `max_r`.
- **Mute matériel (`B` / touche `S` PyBoy)** : bascule `NR51` (`0xFF` ↔ `0x00`).

### 3. Rendu en tuiles CGB & latch joypad sur 6 trames
- Même vue anneau organique (`SELECT` ↔ diagnostic 4 rangées) que PASS 09, enrichie d'un **repère moteur discret `em_t`** sous la cellule `8` en `(9, 13)` (tuile `4` si `em_t == 1`, `0` sinon) et du **témoin bref de sauvegarde** en `(18, 2)` sur appui `START`.
- **Latch joypad** : dans la boucle d'attente des 6 trames VBlank, `latched |= joypad()` est accumulé à chaque trame (~16,7 ms), afin que tout appui court sur `A`, `B`, `SELECT` ou `START` soit garanti d'être pris en compte au tick logique suivant.

## Critères de confirmation pré-enregistrés

1. **Stockage natif `"EVE1"` v2 (`tests/test_storage_v2.c`)** : CRC-16 `0x29B1`, round-trip `148` o, ping-pong, rejet croisé v1/v2, et **`162 / 162` coupures d'alimentation simulées** récupérées exactement.
2. **Persistance SM83 3 sessions PyBoy (`eve_p10.gbc`, en-tête `0x1B` MBC5+RAM+BATTERY, 32 Kio ROM, 8 Kio SRAM)** :
   - Session 1 : boot à froid (`COLD_INIT`) → 32 ticks → `START` (`seq = 1`) → 16 ticks → `START` (`seq = 2`) → export `.sav` + 16 ticks continus ;
   - Session 2 : reprise à chaud (`LOADED_LATEST`, `seq = 2`, `tick = 48`), parité bit à bit des `148` o au boot et après `+16` ticks avec l'exécution continue ;
   - Session 3 : corruption volontaire du Slot B → repli exact sur Slot A (`LOADED_FALLBACK`, `seq = 1`, `tick = 32`).
3. **Latch joypad court** : un appui `A` d'une durée de **2 trames (~33 ms)** au milieu d'un intervalle de 6 trames est effectivement capturé (`prev_y == 1` au tick suivant).
4. **Signatures expressives & budgets SM83** : divergence `reactive-d3` vs `replay-exact` (halo + CH1 sweep/duty) et `famine` (chute CH2 + RMS), `mute B` à `RMS == 0,0`, boucle normale **`≤ 55 %`** de 6 trames (`≤ 231 739` T-cycles) à `~9,955` ticks/s, WRAM + pile (sentinelles `0x55`/`0xAA`) **`≤ 4 096` o**, ROM banque 0 **`≤ 16 384` o**, **`100 %`** des contrôles VRAM conformes.
