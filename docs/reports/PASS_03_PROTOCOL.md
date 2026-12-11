# E2 / PASS 03 — Mycelium : plasticité locale et différenciation structurale

Figé le 11 décembre 2026 avant la première exécution de cette campagne. Branche `exp/pass-03-mycelium` issue de `exp/pass-02-metabolism` (`972ab33`). Le témoin `core/eve.c` (E0) et les archives de PASS 01, PASS 01b, PASS 02 et PASS 02b restent inchangés.

## Question expérimentale

Issue de la [feuille de route](../EXPERIMENTS.md) : **des relations plastiques locales entre cellules se différencient-elles selon l'histoire spatiale des stimuli, et cette structure a-t-elle une conséquence fonctionnelle mesurable par rapport à une topologie fixe et à des coefficients mélangés ?**

## Modèle E2 sur substrat E1b (`regulated-inhibit`)

Chaque cellule `i ∈ 0..15` porte quatre octets `(x_i, r_i, e_i, w_L[i])` (`64` octets pour l'anneau + `uint32_t tick`), où `w_L[i] ∈ [8..56]` (initialisé à `32`) est le poids d'écoute vers le voisin gauche `(i - 1) mod 16`, et le poids droit est fixé par conservation synaptique locale `w_R[i] = 64 - w_L[i]`.

- **Diffusion pondérée neutre** :
  ```text
  diffuse_i = floor((w_L[i] * x_gauche + (64 - w_L[i]) * x_droite + 64 * x_i) / 128)
  ```
  Pour `w_L[i] = 32` partout, cette formule est strictement identique bit à bit à `floor((x_gauche + x_droite + 2 * x_i) / 4)` de [PASS 02b](PASS_02B_PROTOCOL.md). L'invariant `w_L[i] + w_R[i] = 64` préserve le principe du maximum (`diffuse_i ≤ max(x_gauche, x_droite, x_i)`) et empêche tout emballement.
- **Dynamique métabolique et réfractaire** : identique à `regulated-inhibit` de PASS 02b (`demand = min(12, ⌊x/16⌋ + 4)` si `x > 0`, `c_basal = min(e_mid, 2)`, `drive = diffuse - ⌊x/4⌋ + u - 4 - ⌊r/4⌋ + ⌊e_avail/8⌋ + 4`, plafond énergétique `x' ≤ 16·e_avail + 15`, `c_act = ⌊x'/16⌋`, `e' = e_avail - c_act`, `r' = clip8(r - 8 + ⌊x'/8⌋)`, environnement `POOL_MAX = 64`, `regen = 6`).
- **Règle de plasticité locale (sans étiquette ni horloge de source)** : lorsque la plasticité est active, à la fin du pas de la cellule `i`, si la réserve est suffisante (`e_avail ≥ 32`) et que la cellule est sur un front montant d'activité (`x'_i > x_i`) :
  - si `x_gauche ≥ x_droite + 8` et `w_L[i] < 56` : `w'_L[i] = w_L[i] + 1` ;
  - sinon si `x_droite ≥ x_gauche + 8` et `w_L[i] > 8` : `w'_L[i] = w_L[i] - 1` ;
  - sinon `w'_L[i] = w_L[i]`.

## Protocole en deux phases et trois conditions

### Phase 1 — Différenciation (ticks `1..512`, `regen = 6`, état initial `x = 64, r = 0, e = 128, w_L = 32, pool = 32`)

13 histoires (5 déterministes + 8 graines `iso-random` `401..408` via `xorshift32`) :

| Histoire | Champ d'entrée `u` pendant les ticks `1..512` |
|---|---|
| `steady` | Silence (`u = 0`, contrôle négatif de différenciation) |
| `wave-cw` | Onde horaire : tous les 2 ticks (`t` impair), `u[((t - 1) / 2) mod 16] = 128` |
| `wave-ccw` | Onde anti-horaire : tous les 2 ticks (`t` impair), `u[(16 - (((t - 1) / 2) mod 16)) mod 16] = 128` |
| `source-0` | Source localisée : tous les 16 ticks (`(t - 1) mod 16 == 0`), `u[0] = 128` |
| `source-0-8` | Deux sources alternées : `u[0] = 128` si `(t - 1) mod 16 == 0`, `u[8] = 128` si `(t - 1) mod 16 == 8` |
| `iso-random` (`401..408`) | Contrôle stochastique isotrope : tous les 4 ticks (`(t - 1) mod 4 == 0`), avancer `xorshift32`, `u[rng & 15] = 128` |

### Trois conditions comparées en Phase 2 (poids gelés, ticks `513..768`)

Avant la Phase 2, l'état dynamique `(x, r, e, pool)` est réinitialisé au repos nominal `(64, 0, 128, 32)` afin d'isoler strictement l'effet des poids `w_L[0..15]` de tout résidu transitoire de Phase 1 :
1. **`plastic`** : conserve exactement le vecteur `w_L[0..15]` obtenu au tick 512.
2. **`fixed`** : impose `w_L[i] = 32` partout (topologie fixe symétrique).
3. **`shuffled`** : applique la permutation déterministe `w_shuf[i] = w_plastic[(i * 5 + 3) mod 16]` (même multi-ensemble exact de poids, alignement spatial détruit).

### Phase 2 — Trois épreuves fonctionnelles standardisées (256 ticks, `regen = 6`, poids gelés)

1. **`probe-pulse0`** : impulsion unique `u[0] = 128` au tick 1 de Phase 2. Mesure sur les 32 premiers ticks de la somme des signaux sur l'arc horaire `S_cw = Σ_{i=1..7} x_i`, sur l'arc anti-horaire `S_ccw = Σ_{i=9..15} x_i`, de leur asymétrie `S_cw - S_ccw`, et de leur somme `S_out = S_cw + S_ccw`.
2. **`probe-wave-cw`** : onde horaire de test (`u[((t - 1) / 2) mod 16] = 96` aux ticks impairs `1..64`). Mesure du cumul `resp_cw = Σ x_i` sur les 64 ticks.
3. **`probe-wave-ccw`** : onde anti-horaire de test (`u[(16 - (((t - 1) / 2) mod 16)) mod 16] = 96` aux ticks impairs `1..64`). Mesure du cumul `resp_ccw = Σ x_i` sur les 64 ticks.

Soit `13 histoires × 3 conditions × 3 sondes = 117 essais`.

## Métriques de structure, contrôles et vérifications

- **Structure (fin de Phase 1, tick 512)** :
  - polarisation directionnelle moyenne `mean_bias = (1/16) Σ (w_L[i] - 32)` (`-24..+24`) ;
  - polarisation radiale depuis la cellule 0 : `radial_bias = (1/14) [Σ_{i=1..7} (w_L[i] - 32) - Σ_{i=9..15} (w_L[i] - 32)]` ;
  - dispersion structurale `mean_abs_dev = (1/16) Σ |w_L[i] - 32|`.
- **Conséquence fonctionnelle (Phase 2)** :
  - asymétrie de propagation `pulse_asym = S_cw - S_ccw` et portée `S_out = S_cw + S_ccw` ;
  - sélectivité directionnelle d'onde `wave_selectivity = resp_cw - resp_ccw`.
- **Vérifications exigées** :
  1. Conservation interne et externe exacte (`conservation_ok == 1`) sur `117 / 117` essais.
  2. Parité bit à bit entre C99 natif (GCC strict) et recalcul Python indépendant sur les `117` essais.
  3. Contrôles négatifs : sous `steady`, `mean_abs_dev == 0` ; sous `fixed`, `pulse_asym == 0` et `wave_selectivity == 0` ; sous `iso-random` (8 graines), publier la distribution de `mean_bias` et `wave_selectivity` sans sélection.
