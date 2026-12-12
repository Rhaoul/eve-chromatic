# E3 / PASS 04 — Memory : protocole avant campagne

Proposition de protocole à geler avant la première exécution de la campagne. Branche `exp/pass-04-memory` issue de `main` (`d2d378e`, E0–E2 validés). Le témoin `core/eve.c` et les archives de PASS 01 à PASS 03 restent inchangés.

## Question expérimentale

Issue de la [feuille de route](../EXPERIMENTS.md) : **le passé modifie-t-il durablement une réponse future sur une même épreuve finale, après une période de latence (silence, famine ou bruit interférent), et cet effet disparaît-il sous les deux contrôles exigés (remise à zéro et poids gelés) ?**

Contrairement à PASS 03 (où la dynamique était réinitialisée juste avant une épreuve immédiate), PASS 04 exécute des **trajectoires continues de 896 ticks** sur le substrat E2 (`regulated-inhibit` + plasticité `w_L + w_R = 64`, 64 octets) :

```text
Phase 1 : Histoire (ticks 1..512)  →  Phase 2 : Latence / Rétention (ticks 513..768)  →  Phase 3 : Épreuve finale commune (ticks 769..896)
```

## Trois bras expérimentaux (contrôles exigés)

Pour chaque histoire, chaque latence et chaque épreuve finale, trois bras reçoivent exactement les mêmes champs d'entrée :

| Bras | Plasticité Phase 1 (`1..512`) | Phase 2 (`513..768`) | Phase 3 (`769..896`) | Rôle scientifique |
|---|---|---|---|---|
| `memory` | Active | Active (organisme vivant continu) | Gelée (mesure pure) | Hypothèse principale : rétention structurale à travers la latence |
| `reset` | Active | **Remise à zéro complète** de `(x, r, e, w_L, pool)` à `(64, 0, 128, 32, 32)` au tick 512, puis latence active | Gelée | Contrôle de remise à zéro : doit annuler exactement tout effet de Phase 1 (`D_L1 == 0`) |
| `frozen` | **Gelée** (`w_L = 32` fixe) | **Gelée** (sans remise à zéro de `x, r, e, pool`) | Gelée | Contrôle poids gelés : sépare une mémoire structurale (`w_L`) d'un simple résidu dynamique transitoire de `(x, r, e, pool)` |

## Plan expérimental (5 histoires × 10 latences × 3 bras × 2 sondes = 300 trajectoires)

Toutes les trajectoires démarrent à `(x = 64, r = 0, e = 128, w_L = 32, pool = 32)` avec `regen = 6` (sauf coupure en `lat-famine`).

### Phase 1 — Cinq histoires (ticks `1..512`) formant trois paires contrastées

| Histoire | Champ d'entrée `u` pendant `1..512` | Paires évaluées |
|---|---|---|
| `steady` | Silence (`u = 0`) | `src0-vs-steady` |
| `wave-cw` | Onde horaire (`u[((t - 1) / 2) mod 16] = 128` aux ticks impairs) | `cw-vs-ccw` |
| `wave-ccw` | Onde anti-horaire (`u[(16 - (((t - 1) / 2) mod 16)) mod 16] = 128` aux ticks impairs) | `cw-vs-ccw` |
| `source-0` | Impulsion `u[0] = 128` tous les 16 ticks (`(t - 1) mod 16 == 0`) | `src0-vs-src4`, `src0-vs-steady` |
| `source-4` | Impulsion `u[4] = 128` tous les 16 ticks (`(t - 1) mod 16 == 0`) | `src0-vs-src4` |

### Phase 2 — Trois régimes de latence / rétention (ticks `513..768`, 256 ticks)

| Latence | Graine | Conditions pendant `513..768` | Propriété testée |
|---|---:|---|---|
| `lat-silence` | 1 | Silence (`u = 0`, `regen = 6`) | Persistance au repos |
| `lat-famine` | 1 | Coupure `regen = 0` sur `513..544` (32 ticks), puis `regen = 6` sur `545..768` (`u = 0`) | Persistance à travers une crise métabolique |
| `lat-noise` | `501..508` | 8 graines inédites (`xorshift32`) : tous les 8 ticks (`(t - 513) mod 8 == 0`), `u[rng & 15] = 128`, `regen = 6` | Résistance à l'oubli / interférence rétroactive (plasticité active) |

### Phase 3 — Deux épreuves finales communes (ticks `769..896`, poids gelés)

Aucun label d'histoire n'est transmis au noyau ni à l'environnement de Phase 3 :
- **`final-pulse0`** : impulsion unique `u[0] = 128` au tick `769`.
- **`final-pulse4`** : impulsion unique `u[4] = 128` au tick `769`.

## Métriques de mémoire et rappel sans fuite de vérité

Sur chaque paire `(H_A, H_B)` (même latence, même graine, même bras, même sonde finale) :

1. **Divergence directe de réponse future (`D_L1`)** : distance L1 cumulée sur les 16 signaux pendant les 32 premiers ticks de l'épreuve finale (`769..800`) :
   ```text
   D_L1(H_A, H_B) = Σ_{t=769..800} Σ_{i=0..15} |x_i^A(t) - x_i^B(t)|
   ```
   Consigner aussi la persistance structurale `D_W(768) = Σ_i |w_L^A[i](768) - w_L^B[i](768)|` (et sa rétention par rapport à `D_W(512)`).
2. **Contraste de signature observable (rappel sans fuite de vérité)** :
   - Sur `cw-vs-ccw` (`final-pulse0`) : asymétrie de propagation `A_0 = Σ_{i=1..7} x_i - Σ_{i=9..15} x_i` sur `769..800`. Règle de rappel aveugle figée avant mesure : classer `wave-cw` si `A_0 > 0`, `wave-ccw` si `A_0 < 0` (exactitude sur les 8 graines de `lat-noise`).
   - Sur `src0-vs-src4` : comparer la portée locale autour de 0 (`S_0` sur `final-pulse0`, cellules `1..3` et `13..15`) vs autour de 4 (`S_4` sur `final-pulse4`, cellules `1..3` et `5..7`) ; vérifier si la réponse à `final-pulse0` vs `final-pulse4` distingue `source-0` de `source-4` après `lat-silence`, `lat-famine` et `lat-noise`.
3. **Vérifications exigées** :
   - `conservation_ok == 1` sur `300 / 300` trajectoires (Phases 1, 2 et 3).
   - Parité bit à bit entre C99 natif (GCC strict) et recalcul Python indépendant sur les `300` trajectoires.
   - Dans `reset`, `D_L1 == 0` exactement sur toutes les paires et latences.
   - Dans `frozen`, vérifier si `D_L1` tombe à `0` (ou reste négligeable) après 256 ticks de latence, isolant ainsi l'effet propre de la mémoire structurale `w_L`.

Tout effacement par `lat-noise`, toute perte de rappel ou toute divergence résiduelle dans `frozen` sera consigné tel quel sans modifier les constantes ni les règles après observation.
