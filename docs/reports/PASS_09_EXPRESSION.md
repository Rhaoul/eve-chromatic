# PASS 09 — Expression Chromatic : rendu en tuiles topologiques et synthèse APU 8-bit GBC

14 décembre 2026 · Branche `exp/pass-09-expression` issue de `main` (`19c4191`) · Protocole figé dans `c547ab1`

## Question et verdict

Conformément à l'Axiome 2 ([MANIFESTE.md](../MANIFESTE.md)) : **une couche d'expression Chromatic purement projective (rendu en tuiles en anneau + synthèse sonore matérielle sur les 4 canaux de l'APU 8-bit GBC, dérivée strictement de `x, r, e, w_L, omega` sans aucun script narratif ni badge « joueur ») préserve-t-elle l'invariance bit à bit du noyau PASS 08, produit-elle des signatures visuelles (VRAM) et acoustiques (registres APU + PCM PyBoy) distinctes entre `reactive-d3`, `replay-exact` et `famine`, et coexiste-t-elle sur SM83 en vitesse normale dans le budget de 6 trames ?**

**Verdict : tous les critères pré-enregistrés (7 / 7) sont satisfaits avec les 4 canaux APU actifs.**
- **Invariance du noyau (`144 / 144` octets)** : parité 3 voies exacte (GCC 16.1.0 / Python 3.12.9 / PyBoy 2.9.0) avec SHA-256 strictement identique à PASS 08 (`385c1a6a03b7ab1fa77499c20782d9482d4ced1f1376f99f1b982d66822d7220`, `boot_active_lag = 3`, `boot_omega = 140`).
- **Signatures visuelles et acoustiques** : face à un partenaire `reactive-d3` sur le bouton `A`, le halo VRAM (`6,84`), le sweep matériel CH1 (`100 %`) et le duty CH1 (`50 %`) s'activent sans changer le niveau sonore global (`RMS 10,362` vs `10,348`), tandis qu'en `replay-exact` (même bande `A` de 220 ticks) le halo reste éteint (`0,0`), le sweep nul (`0 %`) et le duty fin (`12,5 %`) ; en `famine` (`BAS`), `mean(e)` tombe à `21,69`, le volume CH2 passe de `10,53` à `4,28` et le `RMS` audio chute à `4,262` ; sous `B` (mute), `NR51 = 0x00` et `RMS = 0,0` exact.
- **Budgets SM83 (4 canaux APU + anneau organique en tuiles)** : ROM banque 0 **`7 093` o** (43 %), WRAM basse **`341` o + `139` o pile** (`480` o total = 11,7 % de 4 Kio), coût cumulé par tick **`≤ 219 932` T-cycles** (**52,20 %** ≤ `55 %` de 6 trames), cadence exacte **`[6, 6]` trames** (**`9,95466` ticks/s**), **`64 / 64` contrôles VRAM** conformes et bascule `SELECT` (anneau ↔ diagnostic) validée.

## 1. Signatures expressives (PyBoy 2.9.0, `sound_emulated=True`)

Cible isolée `make gbc-p09` ([p09_main.c](../../platforms/gbc/p09_main.c), ROM 32 Kio ROM-only, SHA-256 `b484d62a19e1e449e4024a8a7cfe905b6378e38ddab7995eee61adf9c60914b0` ; `eve_e6.gbc`, `eve_p08.gbc` et `storage.c` v1 intacts).

| Régime (essai live en émulateur) | `active_lag` fin | `omega` moy. | Halo VRAM (tuile moy.) | CH1 `NR10` sweep actif | CH1 `NR11` duty moy. | CH2 `NR22` vol. moy. | `mean(e)` fin | Audio PCM `RMS` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`reactive-d3`** (`220` ticks `A`) | **3** | **201,28** | **6,84** | **100 %** | **2,0** (`50 %`) | 10,00 | 173,94 | 10,362 |
| `replay-exact` (même bande `A`, décalée) | **255** | 0,00 | 0,00 | 0 % | **0,0** (`12,5 %`) | 10,53 | 180,50 | 10,348 |
| `famine` (`32` ticks `BAS`) | 255 | 0,00 | 0,00 | 0 % | 0,0 (`12,5 %`) | **4,28** | **21,69** | **4,262** |
| `mute` (`B` pressé) | — | — | — | — | — | — | — | **0,000** (`NR51=0`) |

- **Vérification des 7 critères pré-enregistrés (`c547ab1`)** : `parity_3way_144B`, `reactive_sweep_and_halo_active`, `replay_sweep_and_halo_silent`, `famine_ch2_vol_drops`, `mute_exact_zero_pcm`, `cpu_le_55pct` (`52,20 %`) et `vram_64_of_64` sont tous `true`.

## 2. Budgets SM83 (GBDK-2020 4.6.0 / SDCC 4.6.2, vitesse normale 4,194304 MHz)

| Ressource / Mesure SM83 | Mesure `eve_p09.gbc` | Critère / Repère |
|---|---:|---:|
| ROM banque 0 (`romusage`) | **7 093 o** (43 % de 16 Kio) | ≤ 16 384 o |
| WRAM basse (`WRAM_LO`, fin `0xC1F5`) | **341 o** (8 % de 4 Kio) | ≤ 4 096 o |
| Pile écrite (double sentinelle `0x55`/`0xAA`) | **139 o** | total WRAM+pile = **480 o** (11,7 %) |
| `e2_step` (64 appels, T-cycles) | **85 984 à 91 984** (moy. 88 633,4) | — |
| `e2_env_apply` (64 appels) | **6 732** (fixe) | — |
| `e5_closed_loop_step` (64 appels) | **38 532 à 40 160** (moy. 39 055,6) | — |
| **`p09_render`** (anneau 16 cellules + arêtes `w_L` + palettes + halo) | **53 324 à 55 932** (moy. 54 924,1) | — |
| **`p09_audio_step`** (4 canaux APU + Wave RAM `0xFF30..0xFF3F`) | **26 672 à 26 872** (moy. 26 797,4) | — |
| **Total par tick** | **213 268 à 219 932** (moy. 216 142,5) | **52,20 %** ≤ `55 %` de 6 trames |
| Intervalles réels (63 intervalles) | **`[6, 6]` trames** (`421 144..421 440` T-cycles) | `421 344` nominal |
| Cadence effective | **9,95466 ticks/s** | 9,955 ticks/s nominal |
| Contrôles VRAM (`VBK_REG & 1 == 0`) | **64 / 64** (anneau) + bascule `SELECT` (diagnostic) | 100 % |

## 3. Limites et niveaux de preuve

- **Conçu, compilé et émulé** : C99 natif + SM83 PyBoy 2.9.0 (`sound_emulated=True`). La lecture directe de Wave RAM (`0xFF30..0xFF3F`) pendant la lecture active de CH3 suit le comportement matériel GBC (lecture masquée une fois `NR30 = 0x80` réactivé, d'où `wave_ram_checks = 1` à l'initialisation et vérification acoustique globale via `pyboy.sound.ndarray`).
- **Acoustique physique réelle** : la qualité sonore perçue (et d'éventuels clics DAC lors de la réécriture de la Wave RAM CH3 à 10 Hz) reste à écouter en direct via [play_p09.py](../../experiments/play_p09.py), puis sur haut-parleur/casque de la ModRetro Chromatic réelle.
- **Portée** : conformément à [EXPERIMENTS.md](../EXPERIMENTS.md), l'expression traduit une sensibilité opérationnelle à la contingence (`omega`) et l'état métabolique/structural interne, sans étiquette « joueur » ni interprétation anthropomorphique.

## Reproduction et essai interactif

```sh
# Compilation et vérification automatisée (parité 3 voies, signatures VRAM/APU/PCM, budgets SM83)
gcc -std=c99 -O2 -Wall -Wextra -Werror -pedantic platforms/gbc/p09_main.c -o build/p09-gbc/native
./build/p09-gbc/native build/p09-gbc/native.bin
./build/gbc-sdk/gbdk/bin/lcc -msm83:gb -debug -Wl-m -Wm-yS -Wm-yC -Wm-yo2 -Wm-yt0 -Wf--std-c99 -DP09_GBC -o build/p09-gbc/eve_p09.gbc platforms/gbc/p09_main.c
python experiments/e5_pass09_probe.py build/p09-gbc/eve_p09.gbc build/p09-gbc/native.bin build/p09-gbc/sm83_probe.json
cmp build/p09-gbc/sm83_probe.json docs/reports/data/pass09/sm83_probe.json

# Essai interactif en direct (fenêtre SDL2 + audio APU 8-bit)
python experiments/play_p09.py build/p09-gbc/eve_p09.gbc
```

[Protocole](PASS_09_PROTOCOL.md) · [ROM isolée SM83](../../platforms/gbc/p09_main.c) · [Sonde PyBoy](../../experiments/e5_pass09_probe.py) · [Lanceur interactif](../../experiments/play_p09.py) · [Mesure JSON](data/pass09/sm83_probe.json)

## Prochaine étape (PASS 10)

Après écoute interactive de `eve_p09.gbc` (et ajustement éventuel de la mise à jour CH3 Wave RAM si un clic DAC se faisait entendre), la prochaine étape naturelle est la **ROM unifiée candidate MBC5 + 8 Kio SRAM (`"EVE1"` v2)** réunissant le noyau PASS 08 (boucle fermée + oubli/abstention), l'expression Chromatic PASS 09 (tuiles en anneau + APU 4 canaux) et la persistance ping-pong CRC-16 PASS 07 — prête pour les essais physiques sur cartouche de développement et ModRetro Chromatic réelle.
