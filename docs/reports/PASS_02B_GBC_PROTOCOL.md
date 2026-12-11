# E1b / PASS 02b — Protocole de validation cible SM83 (Game Boy Color)

Figé le 11 décembre 2026 avant la première compilation ou mesure SM83 d'E1b. Branche `exp/pass-02-metabolism` après `3e604f8`. Le témoin `core/eve.c` et la ROM PASS 01 (`platforms/gbc/main.c`) restent inchangés.

## Objectif

Vérifier la parité bit à bit entre C99 natif (x86-64) et SM83 émulé (PyBoy 2.9.0 en mode CGB vitesse normale) pour la loi `regulated-inhibit` retenue en [PASS 02b](PASS_02B_METABOLISM.md), et mesurer ses budgets réels sur cible (**ROM**, **WRAM statique**, **pic de pile** par double sentinelle `0x55`/`0xAA`, **T-cycles** par appel `e1b_step` et cadence à 6 trames/tick) avant toute conception d'E2 (Mycelium).

## Suite de parité canonique (816 octets)

Chaque capture canonique encode `68` octets : les `16` triplets `(signal, charge, energy)` par indice croissant (`48` octets), les `16` octets `pool`, puis les `4` octets du compteur `tick` en ordre petit-boutiste. Trois séquences de 4 captures chacune (`12 × 68 = 816` octets), toutes initialisées à `(x = 64, r = 0, e = 128, pool = 32)` :

1. **`steady-tight`** (`tick_init = 0`, `regen = 6`, `u = 0`) : captures aux pas `1, 8, 32, 64`.
2. **`famine-recovery`** (`tick_init = 0`, `regen = 0` sur pas `1..32`, `regen = 6` sur pas `33..64`, `u = 0`) : captures aux pas `16, 32, 48, 64` (déplétion, freinage métabolique et reconstitution).
3. **`shock-wrap`** (`tick_init = 4 294 967 294`, `regen = 6`, `u[0] = 128` au pas 1, `u[8] = 128` au pas 2, `u[0..15] = 128` au pas 16, `u[4] = 255` au pas 32) : captures aux pas `1, 2, 16, 32` (chocs asymétriques, activation de la charge réfractaire `r`, écrêtage et rebouclage de `tick` modulo `2³²`).

Un binaire natif C99 (GCC strict) et un recalcul Python indépendant doivent produire les mêmes `816` octets que la ROM SM83 dans PyBoy.

## Mesures SM83 (vitesse normale, 6 trames par tick)

Une fois `e1b_ready == 1`, la ROM exécute **64 ticks cadencés** à raison d'un tick toutes les **6 trames VBlank** (budget nominal `421 344` T-cycles, soit ~`9,955` ticks/s), avec interruptions VBlank actives :
- pas `1..16` : régime stationnaire `regen = 6`, `u = 0` ;
- pas `17..32` : chocs (`u[0] = 128` au pas 17, `u[0..15] = 128` au pas 24) ;
- pas `33..48` : famine `regen = 0` ;
- pas `49..64` : récupération `regen = 6`.

On mesure :
- le coût en T-cycles de `e1b_step` (de l'entrée jusqu'au `RET` inclus) : min, max, moyenne, et nombre d'interruptions VBlank survenues pendant l'appel ;
- le coût en T-cycles de `env_apply` séparément ;
- les intervalles réels entre ticks (trames et T-cycles) et la cadence effective ;
- l'occupation ROM (`romusage`), WRAM statique (`.map`) et la profondeur de pile écrite sous `SP = 0xE000` (sentinelles `0x55` et `0xAA` en deux exécutions séparées).

L'essai porte sur une ROM de banc isolée (sans rendu VRAM ni écriture sur cartouche physique).
