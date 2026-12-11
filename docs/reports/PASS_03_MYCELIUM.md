# E2 / PASS 03 — Mycelium : différenciation structurale et conséquences fonctionnelles

11 décembre 2026 · Branche `exp/pass-03-mycelium` · Protocole figé dans `9f9c51e`

## Question et hypothèse

Suite de la validation SM83 d'E1b ([PASS 02b GBC](PASS_02B_GBC.md)) : **des relations plastiques locales entre cellules (`w_L[i] ∈ [8..56]`, `w_R[i] = 64 - w_L[i]`) se différencient-elles selon l'histoire spatiale des stimuli, et cette structure produit-elle une conséquence fonctionnelle mesurable en Phase 2 (poids gelés, état dynamique réinitialisé) par rapport à une topologie fixe et à des coefficients mélangés ?**

## Environnement, contrôles et reproductibilité

- **Compilateur et outils** : `gcc.exe (Rev5, Built by MSYS2 project) 16.1.0` (`-std=c99 -O2 -Wall -Wextra -Werror -pedantic`), `Python 3.12.9` sous Windows x86-64.
- **Portée des validations** : conçu, compilé en C99 natif et vérifié par recalcul Python indépendant. Non compilé ni émulé sur SM83 dans cette passe. Le témoin `core/eve.c` (E0) reste inchangé.
- **Contrôles validés** :
  1. **Intégrité comptable** : `conservation_ok == 1` sur **117 / 117 essais** (Phase 1 et Phase 2).
  2. **Parité C99 / Python** : concordance octet pour octet sur **1 920 672 octets** (SHA-256 `e83e9a8034ad6cc48646f3768307e00ec8ac16effcb49e78b49ebb70494f8a72`).
  3. **Contrôles négatifs** : sous `steady`, `mean_abs_dev == 0,00` (aucune dérive spontanée) ; sous `fixed`, `pulse_asym == 0` et `wave_selectivity == 0` sur tous les cas.

[Protocole figé](PASS_03_PROTOCOL.md) · [Métriques CSV](data/pass03/summary.csv) · [Traces binaires](data/pass03/traces.bin.gz) · [Runner C99](../../platforms/native/pass03_runner.c) · [Banc Python](../../experiments/e2_pass03.py)

![Polarisation structurale des poids w_L - 32 sur l'anneau après 512 ticks](data/pass03/mycelium_differentiation.svg)

## Résultats

### 1. Différenciation structurale (fin de Phase 1, tick 512)

| Histoire (Phase 1) | `mean_bias` (`w_L - 32`) | `mean_abs_dev` | Profil final `w_L[0..15]` (`plastic`) |
|---|---:|---:|---|
| `steady` | 0,00 | 0,00 | `32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32` |
| `wave-cw` | **+23,94** | 23,94 | `56 56 56 56 56 56 56 56 56 56 56 56 55 56 56 56` |
| `wave-ccw` | **−23,94** | 23,94 | `8 8 8 8 9 8 8 8 8 8 8 8 8 8 8 8` |
| `source-0` | 0,00 | 5,62 | `32 13 56 34 32 32 32 32 32 32 32 32 32 30 8 51` |
| `source-0-8` | 0,00 | 11,62 | `32 15 56 37 32 28 8 51 32 13 56 36 32 27 8 49` |
| `iso-random` (8 graines `401..408`) | `−2,75..+5,44` (moy. +1,81) | `5,75..9,50` | hétérogène sans polarisation globale cohérente |

- Les ondes directionnelles (`wave-cw`, `wave-ccw`) produisent une polarisation globale quasi maximale et exactement symétrique (`±23,94` sur `±24`).
- Les sources localisées (`source-0`, `source-0-8`) font apparaître un **motif biphasique symétrique** autour de chaque source (ex. autour de `0` : `w[1] = 13, w[15] = 51` puis `w[2] = 56, w[14] = 8`), issu de l'interaction entre le front montant initial et le rebond réfractaire de la cellule stimulée.

### 2. Conséquences fonctionnelles en Phase 2 (poids gelés, état dynamique réinitialisé)

| Histoire | Condition | `pulse_asym` (`S_cw - S_ccw`) | `pulse_out` (`S_cw + S_ccw`) | `wave_selectivity` (`cw - ccw`) |
|---|---|---:|---:|---:|
| `wave-cw` | `plastic` | **+87** | 31 203 | **+82** (`71 923` vs `71 841`) |
| | `fixed` | 0 | 31 490 | 0 (`71 999` vs `71 999`) |
| | `shuffled` | +87 | 31 203 | +8 |
| `wave-ccw` | `plastic` | **−87** | 31 203 | **−82** (`71 841` vs `71 923`) |
| | `fixed` | 0 | 31 490 | 0 (`71 999` vs `71 999`) |
| | `shuffled` | −86 | 31 202 | +34 |
| `source-0` | `plastic` | **0** | **31 542** | 0 (`72 006` vs `72 006`) |
| | `fixed` | 0 | 31 490 | 0 (`71 999` vs `71 999`) |
| | `shuffled` | +111 | 31 373 | +14 |
| `source-0-8` | `plastic` | **0** | **31 506** | 0 (`71 910` vs `71 910`) |
| | `fixed` | 0 | 31 490 | 0 (`71 999` vs `71 999`) |
| | `shuffled` | +108 | 31 348 | −115 |
| `iso-random` (8 graines) | `plastic` | `−129..+38` | — | `−373..+656` (moy. +82,5) |
| | `shuffled` | `−65..+45` | — | `−257..+275` (moy. +15,1) |

- **Propagation directionnelle (`probe-pulse0`)** : `wave-cw` et `wave-ccw` induisent une asymétrie exacte en miroir (`+87` vs `−87`, contre `0` en `fixed`).
- **Avantage spatial de l'alignement (`source-0` et `source-0-8`)** : `plastic` préserve la symétrie (`pulse_asym = 0`) et augmente la portée `pulse_out` (`31 542` et `31 506`) au-dessus de `fixed` (`31 490`) **et** au-dessus de `shuffled` (`31 373` et `31 348`, où la permutation détruit la symétrie avec `asym = +111` et `+108`).
- **Sélectivité d'onde (`probe-wave-cw` vs `probe-wave-ccw`)** : signe exact et symétrique (`+82` après `wave-cw`, `−82` après `wave-ccw`, `0` en `fixed`).

## Limites et résultats négatifs consignés

1. **Amplitude fonctionnelle modeste et sensibilité au site de départ** : la sélectivité `±82` représente ~`0,11 %` du cumul total (~`71 900`), et sous `iso-random` l'hétérogénéité locale autour de la cellule `0` produit des écarts `wave_selectivity` plus larges (`−373..+656`). Par ailleurs, la réponse absolue `71 923` de `plastic` sur `wave-cw` reste légèrement inférieure à `fixed` (`71 999`) à cause du freinage réfractaire `r`.
2. **Pouvoir discriminant du contrôle `shuffled`** : sur un vecteur de poids quasi uniforme (`wave-cw`, quinze fois `56` et une fois `55`), une permutation conserve le même biais global (`+23,94`) et la même `pulse_asym` (`+87`). Le contrôle `shuffled` n'est réellement discriminant que sur les structures spatialement hétérogènes (`source-0`, `source-0-8`).

## Reproduction

```sh
gcc -std=c99 -O2 -Wall -Wextra -Werror -pedantic -Icore platforms/native/pass03_runner.c -o build/eve_pass03
python3 experiments/e2_pass03.py --runner build/eve_pass03 --out build/pass03
python3 experiments/plot_pass03_svg.py docs/reports/data/pass03/summary.csv build/mycelium_differentiation.svg
cmp build/pass03/summary.csv docs/reports/data/pass03/summary.csv
```

Sous Make : `make verify-pass03`.

## Prochaine expérience (E3 — Memory)

PASS 03 établit une différenciation structurale reproductible et une conséquence fonctionnelle mesurable (bien que modeste sur la sélectivité d'onde) tout en préservant intégralement la conservation métabolique E1b. La suite sur la feuille de route est **PASS 04 / E3 (Memory)** : tester si deux histoires distinctes modifient durablement la réponse à une **même épreuve finale** (avec contrôle par remise à zéro et poids gelés, et rappel sans fuite de vérité).
