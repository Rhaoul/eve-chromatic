# E2 / PASS 03 — Protocole de validation cible SM83 et ROM interactive en tuiles

Figé le 12 décembre 2026 avant la première compilation ou mesure SM83 d'E2 (Mycelium). Branche `exp/pass-03-mycelium` après `97b80f3`. Le témoin `core/eve.c` et la ROM PASS 01 (`platforms/gbc/main.c`) restent inchangés.

## Objectif

1. Vérifier la parité bit à bit entre C99 natif (x86-64), recalcul Python indépendant et SM83 émulé (PyBoy 2.9.0, mode CGB vitesse normale) pour la loi E2 (`regulated-inhibit` + plasticité locale `w_L + w_R = 64`) de [PASS 03](PASS_03_MYCELIUM.md).
2. Livrer une première **ROM interactive E2 en tuiles** (`platforms/gbc/e2_main.c`) affichant les quatre variables internes réelles (`signal`, `charge`, `energy`, `w_L`) sans script narratif, pilotée par des stimuli bruts du joypad.
3. Mesurer séparément sur cible SM83 : **ROM**, **WRAM statique**, **pile** (double sentinelle `0x55`/`0xAA`), **T-cycles** de `e2_step`, `e2_env_apply` et `e2_render`, cadence effective à 6 trames/tick, et concordance VRAM des 64 tuiles affichées à chaque tick interactif.

## Suite de parité canonique (1 008 octets)

Chaque capture canonique encode `84` octets : les `16` quadruplets `(signal, charge, energy, w_L)` (`64` octets), les `16` octets `pool`, puis `tick` sur `4` octets petit-boutistes. Trois séquences de 4 captures chacune (`12 × 84 = 1 008` octets), initialisées à `(x = 64, r = 0, e = 128, w_L = 32, pool = 32)` :

1. **`steady`** (`tick_init = 0`, `regen = 6`, `u = 0`, plasticité active) : captures aux pas `1, 8, 32, 64` (vérifie l'absence de dérive de `w_L`).
2. **`wave-cw-plastic`** (`tick_init = 0`, `regen = 6`, onde horaire `u[((t - 1) / 2) mod 16] = 128` aux pas impairs, plasticité active) : captures aux pas `16, 32, 64, 128` (différenciation directionnelle de `w_L`).
3. **`source0-famine-wrap`** (`tick_init = 4 294 967 294`, `u[0] = 128` aux pas `1, 17, 33, 49`, `regen = 0` sur pas `17..32` puis `6`, plasticité active) : captures aux pas `1, 2, 32, 64` (motif biphasique autour de 0, famine transitoire, écrêtage et rebouclage `tick` modulo `2³²`).

## ROM interactive en tuiles et scénario de vérification PyBoy

Après le passage de la suite de parité (`e2_ready = 1`), la ROM réinitialise l'organisme à `(64, 0, 128, 32, pool = 32)`, active l'affichage CGB (4 palettes matérielles, 18 motifs de tuiles : `0` vide, `1..8` barres de hauteur `0..7` pour `x, r, e`, `9..17` indicateurs directionnels `(w_L - 8) / 6` pour la polarisation du mycélium) et exécute la boucle interactive à **6 trames par tick** (`9,955` ticks/s) :

- **A** (front montant) : `u[0] = 128` ; **B** (front montant) : `u[8] = 128` ;
- **DROITE** (maintenu) : onde horaire `u[cursor] = 128`, `cursor = (cursor + 1) & 15` ;
- **GAUCHE** (maintenu) : onde anti-horaire `u[cursor] = 128`, `cursor = (cursor - 1) & 15` ;
- **BAS** (maintenu) : coupe la régénération (`regen = 0`, famine interactive) au lieu de `regen = 6`.

Dans PyBoy 2.9.0, la sonde vérifie automatiquement **64 ticks interactifs** :
- ticks `1..16` : silence (`regen = 6`) ;
- ticks `17..32` : maintien de **DROITE** (vérifie la polarisation horaire `Σ(w_L - 32) > 0`) ;
- ticks `33..48` : maintien de **BAS** (famine interactive, vérifie la baisse de `Σ e`) ;
- ticks `49..64` : relâchement + front montant de **A** (récupération énergétique + impulsion locale).

À chaque tick interactif, la sonde vérifie que les **64 entrées de la carte de tuiles VRAM** (`4` lignes × `16` cellules) concordent exactement avec l'état quantifié de l'organisme, et que le banc d'attributs VRAM (`VBK_REG & 1`) est bien remis à `0`.
