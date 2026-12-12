# E5 / PASS 06 — Symbiosis : sensibilité à la contingence et coexistence SM83

12 décembre 2026 · Branche `exp/pass-06-symbiosis` issue de `main` (`ed7e217`) · Protocole figé dans `e9c1091`

## Question et verdict

Suite de la clôture d'E4 ([PASS 05](PASS_05_INDIVIDUATION.md)) et de la fusion de la branche `docs/e5-chambre-echo` : **l'organisme E2/E4 de 64 octets, couplé à un canal d'émission moteur réel `em_t = (x[8] >= 84)` et à un prédicteur en ligne sans étiquette de source, distingue-t-il une source réactive (`reactive-d3`) de son rejeu exact et de trois contrôles appariés (`shifted`, `periodic`, `noise`), et l'ensemble complet coexiste-t-il sur SM83 en vitesse normale dans le budget de 6 trames ?**

**Verdict : tous les critères pré-enregistrés des Volets A et B sont satisfaits.**
- **Volet A (320 essais, 64 graines inédites `701..764`)** : sélection exacte du délai `ℓ* = 3` sur **64 / 64 graines (100 %)** en `reactive-d3`, gain Brier moyen **`+0,063325`**, contraste apparié `reactive - replay` **`+0,067199`** (IC 95 % `[0,062565 ; 0,071834]`), gains légèrement négatifs sur les 4 contrôles sans contingence (`−0,0039` à `−0,0079`), conservation exacte `320/320` et viabilité `512/512`.
- **Volet B (ROM unifiée SM83 `eve_e5.gbc` dans PyBoy 2.9.0)** : parité 3 voies exacte (`158` octets), coût cumulé **`e2_step + e2_env_apply + e5_online_step + e2_render` ≤ `164 008` T-cycles** (**38,92 %** du budget de 6 trames), cadence **`9,95455` ticks/s** (`421 324..421 404` T-cycles/intervalle), **367 o WRAM basse + 132 o pile** (total `499` o, 12 % du budget de 4 Kio), et **64 / 64 contrôles VRAM** conformes.

## Volet A — Campagne relationnelle appariée (320 essais)

- **Environnement et parité** : GCC 16.1.0 (`-std=c99 -O2 -Wall -Wextra -Werror -pedantic`), Python 3.12.9. Parité bit à bit sur `30 720` octets (SHA-256 `14c4daeac808763fa93495d098be2f3475e444defd586dee51ce0d8ae37a9a7a`). Bande `y_t` identique octet pour octet entre `reactive-d3` et `replay-exact` sur `64 / 64` graines.

| Source (64 graines `701..764`) | Gain Brier moyen | Écart-type | IC à 95 % | Sélections `ℓ* = 3` | Émissions `em_t = 1` (`/512`) |
|---|---:|---:|---|---:|---|
| **`reactive-d3`** | **+0,063325** | 0,019446 | `[+0,058468 ; +0,068183]` | **64 / 64** | `204..233` |
| `replay-exact` | −0,003874 | 0,014566 | `[−0,007512 ; −0,000236]` | 6 / 64 | `204..234` |
| `shifted` (décalé 17 ticks) | −0,004826 | 0,014515 | `[−0,008452 ; −0,001200]` | 6 / 64 | `205..233` |
| `periodic` (période 4) | −0,007937 | 0,010664 | `[−0,010601 ; −0,005274]` | 8 / 64 | `203..235` |
| `noise` (autonome) | −0,006702 | 0,017681 | `[−0,011118 ; −0,002285]` | 9 / 64 | `203..234` |

| Critère pré-enregistré (`e9c1091`) | Mesure | Verdict |
|---|---:|---|
| Gain moyen `reactive-d3 ≥ 0,03` | +0,063325 | **Satisfait** |
| `|Gain moyen replay-exact| ≤ 0,01` | 0,003874 | **Satisfait** |
| Borne basse IC 95 % de `C = G_reactive - G_replay > 0` | **+0,062565** (`moy. +0,067199`) | **Satisfait** |
| Sélection exacte `ℓ* == 3` en `reactive-d3 ≥ 56 / 64` | **64 / 64 (100 %)** | **Satisfait** |

- **Divergence structurale dans l'anneau (`dw_reactive_vs_replay`)** : bien que `reactive-d3` et `replay-exact` reçoivent exactement la même bande sensorielle `y_t` sur `u[0]`, la corrélation causale entre l'émission motrice en cellule `8` et la réponse en cellule `0` induit une divergence moyenne de poids `w_L` de **`35,81`** (`min 4`, `max 108`).

## Volet B — Coexistence budgétaire SM83 en vitesse normale (PyBoy 2.9.0)

ROM unifiée 32 Kio ([e5_main.c](../../platforms/gbc/e5_main.c), cible `make gbc-e5`), compilée avec GBDK-2020 4.6.0 / SDCC 4.6.2 #16705, mesurée sous PyBoy 2.9.0 en mode CGB vitesse normale (4,194304 MHz) :

- **Parité 3 voies (GCC 16.1.0 / Python 3.12.9 / PyBoy 2.9.0)** : **158 / 158 octets identiques** (organisme 64 o + `pool` 16 o + tables E5 34 o + erreurs 36 o + état E5 4 o + `tick` 4 o, SHA-256 `15c0aee1bfe540132834e124dbcefb6c53c6e6e05ef3a8ded78de93f5c08823a`).
- **ROM `eve_e5.gbc`** : SHA-256 `d14bcb8839f2ed287ea319de2775f6afd435f8f50c2ae145da378155b32a9551`.

| Ressource / Mesure SM83 | Mesure Volet B (`eve_e5.gbc`) | Budget / Repère |
|---|---:|---:|
| ROM banque 0 (`romusage`) | **4 757 o** (29 % de 16 Kio) | 16 384 o (banque 0) |
| WRAM basse (`WRAM_LO`, fin `0xC20F`) | **367 o** (9 % de 4 Kio) | ≤ 4 096 o |
| Pile écrite (sentinelles `0x55`/`0xAA`) | **132 o** | (total WRAM+pile = **499 o**) |
| `e2_step` (64 appels, T-cycles) | **85 992 à 91 984** (moy. 88 364,9) | — |
| `e2_env_apply` (64 appels) | **6 732** (fixe) | — |
| **`e5_online_step`** (1 tick en ligne, 8 délais) | **22 496 à 22 956** (moy. 22 624,4) | — |
| `e2_render` (64 tuiles VRAM, 4 palettes CGB) | **41 424 à 42 732** (moy. 42 114,8) | — |
| **Total par tick** | **157 160 à 164 008** (moy. 159 836,1) | **38,92 %** de `421 344` (6 trames) |
| Intervalles réels (63 intervalles) | **`421 324..421 404` T-cycles** | `421 344` nominal (6 trames) |
| Cadence effective | **9,95455 ticks/s** | 9,955 ticks/s nominal |
| Contrôles VRAM (64 tuiles/tick) | **64 / 64 exacts** (`VBK_REG & 1 == 0`) | 64 / 64 |

Le passage au prédicteur en ligne `e5_online_step` (`~22,6k` T-cycles/tick) et au planificateur par interruption VBlank (`on_vblank`) lève simultanément les deux limites précédentes : la coexistence complète **E2/E4 + Environnement + Prédicteur E5 + Rendu 64 tuiles** tient en **38,92 %** de 6 trames à **9,95455 ticks/s** (note : le compteur entier `gb.frame_count` de PyBoy rapporte `[6, 7]` en raison de la phase VBlank, tandis que les intervalles exacts en T-cycles restent serrés dans `421 324..421 404`, soit `±40` T-cycles autour de 6 trames).

## Limites et portée

- Conformément à [EXPERIMENTS.md](../EXPERIMENTS.md), ce protocole établit une **sensibilité opérationnelle reproductible à la contingence causale** face à une source synthétique, non la reconnaissance d'une personne ni une conscience de l'autre.
- L'émission motrice `em_t` repose encore sur une micro-sonde endogène pseudo-aléatoire (pas encore une politique apprise), et le prédicteur en ligne `e5_online_step` n'inclut pas encore de fenêtre glissante d'oubli ni d'abstention calibrée sur SM83.
- Aucun test sur console Chromatic physique ni sauvegarde cartouche non volatile n'a été effectué dans cette passe (objet d'**E6 — Embodiment**).

## Reproduction

```sh
# Volet A (natif)
gcc -std=c99 -O2 -Wall -Wextra -Werror -pedantic -Icore platforms/native/pass06_runner.c -o build/eve_pass06
python3 experiments/e5_pass06.py --runner build/eve_pass06 --out build/pass06
cmp build/pass06/summary.csv docs/reports/data/pass06/summary.csv
cmp build/pass06/analysis.json docs/reports/data/pass06/analysis.json

# Volet B (SM83 / PyBoy)
gcc -std=c99 -O2 -Wall -Wextra -Werror -pedantic platforms/gbc/e5_main.c -o build/e5-gbc/native
./build/e5-gbc/native build/e5-gbc/native.bin
./build/gbc-sdk/gbdk/bin/lcc -msm83:gb -debug -Wl-m -Wm-yS -Wm-yC -Wm-yo2 -Wm-yt0 -Wf--std-c99 -DE5_GBC -o build/e5-gbc/eve_e5.gbc platforms/gbc/e5_main.c
python experiments/e5_symbiosis_probe.py build/e5-gbc/eve_e5.gbc build/e5-gbc/native.bin build/e5-gbc/sm83_probe.json
cmp build/e5-gbc/sm83_probe.json docs/reports/data/pass06/sm83_probe.json
```

[Protocole](PASS_06_PROTOCOL.md) · [Volet A CSV](data/pass06/summary.csv) · [Volet A JSON](data/pass06/analysis.json) · [Volet B JSON](data/pass06/sm83_probe.json) · [Runner C99](../../platforms/native/pass06_runner.c) · [ROM unifiée E2+E5](../../platforms/gbc/e5_main.c) · [Sonde PyBoy](../../experiments/e5_symbiosis_probe.py)

## Prochaine étape (E6 — Embodiment)

Les cinq étapes scientifiques **E0 → E5** sont désormais validées en C99 natif et en émulation SM83. La dernière étape de la feuille de route est **PASS 07 / E6 — Embodiment** : préparer la ROM candidate unifiée avec format de sauvegarde cartouche versionné (CRC + double slot + compteur, validé en émulation SRAM/MBC5 avant tout test matériel sur cartouche de développement).
