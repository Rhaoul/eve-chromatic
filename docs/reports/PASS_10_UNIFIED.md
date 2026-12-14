# PASS 10 — ROM unifiée candidate MBC5+SRAM (`"EVE1"` v2), projection APU harmonique et latch joypad

14 décembre 2026 · Branche `exp/pass-10-unified-chromatic` issue de `main` (`a270fa3`) · Protocole figé dans `93e1845`

## Question et verdict

**Une ROM unifiée candidate MBC5 + 8 Kio SRAM (`make gbc-p10`, `eve_p10.gbc`) réunissant la boucle fermée PASS 08, l'expression Chromatic PASS 09 affinée en projection harmonique pentatonique (4 canaux APU + repère moteur `em_t` + latch `joypad()` matériel en interruption VBlank) et la persistance ping-pong CRC-16 `"EVE1"` v2 (`148` o de payload) passe-t-elle l'ensemble des vérifications de coupure, de reprise `.sav`, de capture d'appuis courts, de signatures expressives et de budgets SM83 ?**

**Verdict : tous les critères pré-enregistrés (8 / 8) sont satisfaits.**
- **Stockage natif `"EVE1"` v2 (`tests/test_storage_v2.c`)** : CRC-16 `0x29B1`, round-trip `148` o, ping-pong, **`162 / 162` coupures d'alimentation simulées**, double corruption et rejet croisé v1/v2 validés (`tests/test_storage.c` v1 `176/176` intact).
- **Persistance SM83 3 sessions PyBoy (`eve_p10.gbc`, MBC5+RAM+BATTERY `0x1B`, 32 Kio ROM, 8 Kio SRAM)** : boot à froid + double sauvegarde `START` (`seq = 1` tick `32`, `seq = 2` tick `48`) → reprise à chaud exacte bit à bit au boot et après `+16` ticks avec l'exécution continue → corruption volontaire du Slot B → repli exact sur Slot A (`seq = 1`, tick `32`).
- **Latch joypad matériel VBlank (`on_vblank`)** : appui court `A` de **2 trames (~33 ms)** au milieu d'un intervalle de 6 trames capturé à 100 % (`prev_y == 1` au tick suivant) ; bascule `SELECT` et mute `B` (`NR51 = 0x00`, `RMS = 0,0`) validés.
- **Budgets SM83 (`eve_p10.gbc`, PyBoy 2.9.0 `sound_emulated=True`)** : ROM banque 0 **`8 705` o** (53 %), WRAM basse **`376` o** + pile **`131` o** en boucle normale / **`244` o** pendant `START` save (`620` o max = 15,1 % de 4 Kio), coût normal **`≤ 212 820` T-cycles** (**50,51 %** ≤ `55 %` de 6 trames), cadence exacte **`[6, 6]` trames** (**`9,95467` ticks/s**), et **`64 / 64` contrôles VRAM** conformes.

## 1. Validation stockage natif (`"EVE1"` v2) et 3 sessions `.sav` PyBoy

- **En-tête ROM `eve_p10.gbc`** : `32 768` o, CGB seul (`0xC0`), MBC5+RAM+BATTERY (`0x1B`), ROM `32 Kio` (`0x00`), SRAM `8 Kio` (`0x02`).
- **SHA-256 ROM `eve_p10.gbc`** : `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133`.
- **SHA-256 SRAM `.sav` (8 192 o)** : `8c2fa456432e508919699e22b4a3cfce06d37856b1b1f3d48d67174e06ae2061`.

| Session PyBoy | Scénario | Résultat vérifié |
|---|---|---|
| **Session 1** | Boot à froid (`0xFF`) → 32 ticks (`DROITE+A`) → `START` (Slot A, `seq = 1`) → 16 ticks → `START` (Slot B, `seq = 2`) → export `.sav` + 16 ticks continus | `COLD_INIT`, `save1` tick `32`, `save2` tick `48`, `.sav` identique sous double sentinelle `0x55`/`0xAA` |
| **Session 2** | Reprise à chaud depuis `.sav` → `+16` ticks sans appui | `LOADED_LATEST`, `seq = 2`, `tick = 48`, parité exacte des `148` o au boot et après `+16` ticks avec l'exécution continue |
| **Session 3** | Corruption volontaire d'1 bit dans Slot B (`offset 256 + 40`) | `LOADED_FALLBACK`, `seq = 1`, `tick = 32`, récupération bit à bit exacte de la première sauvegarde |

## 2. Signatures expressives harmoniques (Do mineur pentatonique `C3..C6`)

| Régime live (`eve_p10.gbc`) | `active_lag` | `omega` moy. | Halo VRAM | Repère `em_t` actif | CH1 `NR10` sweep | CH1 `NR11` duty | CH2 `NR22` vol. | `mean(e)` fin | Audio PCM `RMS` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`reactive-d3`** (`220` ticks `A`) | **3** | **79,09** | **2,97** | 28,1 % | **100 %** | **1,0** (`25 %`) | 5,00 | 174,56 | 4,887 |
| `replay-exact` (même bande `A`) | **255** | 0,00 | 0,00 | 34,4 % | 0 % | **0,0** (`12,5 %`) | 5,00 | 177,75 | 5,868 |
| `famine` (`32` ticks `BAS`) | 255 | 0,00 | 0,00 | 46,9 % | 0 % | 0,0 (`12,5 %`) | **1,91** | **21,69** | **3,027** |
| `mute` (`B` / touche `S` PyBoy) | — | — | — | — | — | — | — | — | **0,000** (`NR51=0`) |

## 3. Budgets SM83 unifiés (GBDK-2020 4.6.0 / SDCC 4.6.2, vitesse normale)

| Ressource / Mesure SM83 | Mesure `eve_p10.gbc` | Critère / Repère |
|---|---:|---:|
| ROM banque 0 (`romusage`) | **8 705 o** (53 % de 16 Kio) | ≤ 16 384 o |
| WRAM basse (`WRAM_LO`, fin `0xC218`) | **376 o** (9 % de 4 Kio) | ≤ 4 096 o |
| Pile écrite (sentinelles `0x55`/`0xAA`) | **131 o** (normal) / **244 o** (`START` save) | max WRAM+pile = **620 o** (15,1 %) |
| `e2_step` + `e2_env_apply` + `e5_closed_loop_step` | `≤ 92 252 + 6 732 + 40 444` T-cycles | — |
| `p10_render` (anneau + `w_L` + `em_t` + halo) | **46 324 à 49 204** (moy. 47 404,8) | — |
| `p10_audio_step` (4 canaux harmoniques + cache Wave RAM) | **19 128 à 27 808** (moy. 25 404,5) | — |
| **Total boucle normale par tick** | **198 932 à 212 820** (moy. 207 968,0) | **50,51 %** ≤ `55 %` de 6 trames |
| Intervalles réels (63 intervalles) | **`[6, 6]` trames** (`421 124..421 396` T-cycles) | `9,95467` ticks/s |
| Contrôles VRAM + latch 2 trames (`~33 ms`) | **64 / 64** + **`true`** | 100 % |

## 4. Niveaux de preuve et suite matérielle

- **Conçu, compilé, simulé et émulé** : C99 natif (`test_storage_v2`, 162/162 coupures) + PyBoy 2.9.0 (`sound_emulated=True`, 3 sessions `.sav` + latch + signatures + budgets).
- **En attente de matériel physique** : validation sur cartouche de développement MBC5+SRAM/FRAM et console ModRetro Chromatic réelle (retard de livraison). Les ROMs de référence précédentes (`eve_e6.gbc` v1, `eve_p08.gbc`, `eve_p09.gbc`) restent intactes.

## Reproduction et essai interactif

```sh
# Tests natifs stockage v1 et v2 (176/176 + 162/162 coupures)
make test-storage test-storage-v2

# Compilation MBC5+SRAM et validation automatisée PyBoy
make gbc-p10
python experiments/e6_pass10_probe.py build/gbc/eve_p10.gbc build/p10-gbc build/p10-gbc/sm83_probe.json
cmp build/p10-gbc/sm83_probe.json docs/reports/data/pass10/sm83_probe.json

# Essai interactif en direct avec sauvegarde .sav persistante (A=stimuler, S=mute, Flèches=anneau/famine, Backspace=vue, Entrée=sauvegarder)
python experiments/play_p10.py build/gbc/eve_p10.gbc
```

[Protocole](PASS_10_PROTOCOL.md) · [ROM unifiée MBC5+SRAM](../../platforms/gbc/p10_main.c) · [Module stockage](../../platforms/gbc/storage.c) · [Tests v2](../../tests/test_storage_v2.c) · [Sonde PyBoy](../../experiments/e6_pass10_probe.py) · [Lanceur interactif](../../experiments/play_p10.py) · [Mesure JSON](data/pass10/sm83_probe.json)
