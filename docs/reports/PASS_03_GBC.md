# E2 / PASS 03 — Validation SM83 et première ROM interactive en tuiles

12 décembre 2026 · Branche `exp/pass-03-mycelium` · Protocole figé dans `8eda5dc`

La première ROM interactive E2 en tuiles ([e2_main.c](../../platforms/gbc/e2_main.c), 32 Kio CGB vitesse normale, GBDK-2020 4.6.0 / SDCC 4.6.2 #16705) reproduit **octet pour octet les 1 008 octets de référence** (GCC 16.1.0 natif et Python 3.12.9) dans PyBoy 2.9.0. Sur 64 ticks interactifs, les **64 tuiles VRAM** (`signal`, `charge`, `energy`, polarisation `w_L`) concordent exactement avec l'état interne de l'organisme à chaque tick, pour un coût CPU total d'environ **126 300 T-cycles** (~`30,0 %` d'un budget de 6 trames) et **129 octets de pile**.

## Parité canonique (natif / Python / SM83)

La suite de parité exerce trois régimes (`steady`, `wave-cw-plastic`, `source0-famine-wrap` avec rebouclage de `tick` modulo `2³²`), soit 12 captures de 84 octets (`64` octets `(x, r, e, w_L)` + `16` octets `pool` + `4` octets `tick`) = **1 008 octets**.

- Empreinte SHA-256 commune (GCC 16.1.0, Python 3.12.9, PyBoy 2.9.0 SM83) : `402257f847fa3ab83227950e38464fb6330efeae79992ff303bf3a7c481d7515`.
- Empreinte SHA-256 de la ROM `eve_e2.gbc` : `6a22dc1851ffd779d9dfbb6cd0060c88cded1360911b8fcd429164cf5dc1028b`.

## Mesures SM83 et comparaison E0 / E1b / E2

| Ressource / Mesure | E0 ([PASS 01 GBC](PASS_01_GBC.md)) | E1b ([PASS 02b GBC](PASS_02B_GBC.md)) | **E2 ROM interactive** |
|---|---:|---:|---:|
| ROM banque 0 (`romusage`) | 2 240 o | 2 256 o | **3 783 o** (23 % de 16 Kio) |
| WRAM basse (`WRAM_LO`) | 663 o | 936 o | **1 143 o** (dont 1 008 o de snapshots) |
| Fin statique (`s__HEAP_END`) | `0xC297` | `0xC448` | **`0xC517`** |
| Pile écrite (sentinelles `0x55`/`0xAA`) | 94 o | 95 o | **129 o** (`0xDF7F`) |
| Pas noyau (`*_step`, T-cycles) | 40 728–42 008 | 66 204–68 108 | **76 292–80 880** (moy. 78 262,7) |
| Environnement (`env_apply`, T-cycles) | — | 6 732–7 996 | **6 732** (fixe) |
| Rendu tuiles (`render`, T-cycles) | 16 064–16 448 (32 tuiles) | — | **40 988–41 596** (64 tuiles, 4 palettes) |
| Intervalles réels / cadence | 6 trames / 9,955 ticks/s | 6 trames / 9,955 ticks/s | **7 trames / 8,5325 ticks/s** (voir note) |

## Vérification interactive (64 ticks, 64/64 contrôles VRAM)

À chaque tick, `e2_render` met à jour quatre lignes de 16 tuiles en palettes matérielles CGB distinctes (`y = 5` signal ambre, `y = 7` charge violette, `y = 9` énergie émeraude, `y = 11` polarisation mycélium cyan/rouge) et laisse `VBK_REG & 1 == 0`.

| Phase interactive (PyBoy) | `Σ e` en fin de phase | `Σ (w_L - 32)` | Comportement vérifié |
|---|---:|---:|---|
| Ticks `1..16` : silence (`regen = 6`) | 2 464 | **0** | Équilibre stable, zéro dérive des poids |
| Ticks `17..32` : **DROITE** maintenu (onde horaire) | 2 285 | **+3** | Polarisation horaire du mycélium en direct |
| Ticks `33..48` : **BAS** maintenu (famine `regen = 0`) | **1 299** | +6 | Déplétion énergétique visible sous famine |
| Ticks `49..64` : relâchement + front montant **A** | **1 653** | +6 | Reconstitution de la réserve + impulsion locale |

## Observation de cadence et limites

- **Cadence à 7 trames (`8,5325 ticks/s`)** : le coût CPU cumulé (`e2_step` + `e2_env_apply` + `e2_render` ≈ `126 300` T-cycles) reste largement sous le budget de 6 trames (`421 344` T-cycles, soit `30,0 %`), mais `e2_step` seul (`~78 263` T-cycles) dépasse une trame (`70 224` T-cycles). La boucle principale fondée sur `vsync(); ++frames` manque donc l'interruption VBlank qui survient pendant `e2_step` (`vblank_during_call.e2_step = 64/64`) et produit exactement 7 trames par tick au lieu de 6. Remplacer le compteur de boucle par un compteur incrémenté dans l'interruption VBlank (comme dans [e1b_gbc_bench.c](../../experiments/e1b_gbc_bench.c)) rétablira la cadence exacte à 6 trames sans changer le noyau.
- **Limites** : validation en émulation PyBoy 2.9.0 uniquement ; aucun flashage ni test sur console Chromatic physique dans cette passe.

## Reproduction

```sh
gcc -std=c99 -O2 -Wall -Wextra -Werror -pedantic platforms/gbc/e2_main.c -o build/e2-gbc/native
./build/e2-gbc/native build/e2-gbc/native.bin
./build/gbc-sdk/gbdk/bin/lcc -msm83:gb -debug -Wl-m -Wm-yS -Wm-yC -Wm-yo2 -Wm-yt0 -Wf--std-c99 -DE2_GBC -o build/e2-gbc/eve_e2.gbc platforms/gbc/e2_main.c
./build/gbc-sdk/gbdk/bin/romusage build/e2-gbc/eve_e2.noi -g
python experiments/e2_gbc_probe.py build/e2-gbc/eve_e2.gbc build/e2-gbc/native.bin build/e2-gbc/sm83_probe.json
cmp build/e2-gbc/sm83_probe.json docs/reports/data/pass03/sm83_probe.json
```

Sous Make : `make gbc-e2`.

[Source ROM E2](../../platforms/gbc/e2_main.c) · [Sonde PyBoy](../../experiments/e2_gbc_probe.py) · [Mesure JSON](data/pass03/sm83_probe.json)
