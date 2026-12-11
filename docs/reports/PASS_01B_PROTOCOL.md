# E0 / PASS 01b — protocole avant campagne

Figé le 11 décembre 2026 avant la première exécution de cette campagne. Branche `exp/pass-01b-inhibition` issue de `exp/pass-01-genesis` (`7ee1319`). Le témoin `core/eve.c` et les archives de PASS 01 restent inchangés.

Cette campagne répond à la question laissée ouverte par le [rapport PASS 01](PASS_01_GENESIS.md) : **jusqu'où la rétroaction inhibitrice permet-elle de propager une perturbation, de quitter les niveaux saturés et de retrouver la sensibilité à de nouveaux stimuli quand changent la topologie spatiale des entrées et l'état initial ?**

## Famille de lois à un seul paramètre

Toutes les transitions sont synchrones et entières sur l'anneau de 16 cellules, avec les mêmes clips `0..255`, le même couplage de voisinage `⌊(x_gauche + x_droite)/2⌋`, le même maintien propre `⌊x/2⌋`, la même fuite `-4`, la même dissipation `-8` et la même alimentation de la charge `+⌊x'/8⌋` que le témoin.

Un seul coefficient varie, l'inhibition `k ∈ {2, 3, 4, 5, 6, 7, 8}` exprimée en huitièmes de la charge :

```text
x' = clip8(floor((x_gauche + x_droite) / 2) + floor(x / 2) + u - floor((k * r) / 8) - 4)
r' = clip8(r - 8 + floor(x' / 8))
```

Le calcul `k * r` est effectué sur entier non signé 16 bits (`0..2040`) avant division entière par 8. Les valeurs `k = 2`, `k = 4` et `k = 8` coïncident exactement avec les lois `control`, `inhibit-half` et `inhibit-full` de PASS 01 et servent d'ancres de contrôle. Pour `k = 2`, le banc appelle directement `eve_step` et vérifie la concordance avec la formule paramétrique.

### Repère analytique au sommet uniforme

Au sommet uniforme chargé `(x = 255, r = 255)` en silence (`u = 0`), le terme excitateur net vaut `255 + 127 - 4 = 378`. Le drive après inhibition vaut :

| `k` | Terme `⌊255k/8⌋` | Drive au sommet `(255, 255)` | Prédiction locale au 1er pas |
|---:|---:|---:|---|
| 2 | 63 | 315 | Reste à `x' = 255` (verrou uniforme) |
| 3 | 95 | 283 | Reste à `x' = 255` (verrou uniforme) |
| 4 | 127 | 251 | Quitte `x' = 255` dès le pas 1 |
| 5 | 159 | 219 | Quitte `x' = 255` dès le pas 1 |
| 6 | 191 | 187 | Quitte `x' = 255` dès le pas 1 |
| 7 | 223 | 155 | Quitte `x' = 255` dès le pas 1 |
| 8 | 255 | 123 | Quitte `x' = 255` dès le pas 1 |

Ce repère est strictement local. Il ne prédit ni l'attracteur depuis un état non uniforme, ni la présence éventuelle de cycles ou de points fixes intermédiaires, ni l'étendue de la propagation, ni le délai de récupération de sensibilité.

## Plan expérimental (40 cas × 7 lois = 280 trajectoires)

Durée fixée à **1 024 ticks** par trajectoire (ticks `1..1024`). Chaque loi reçoit exactement les mêmes états initiaux et les mêmes champs d'entrée, dans le même ordre. Les tirages pseudo-aléatoires utilisent le même `xorshift32` non nul que PASS 01 (`x ^= x << 13; x ^= x >> 17; x ^= x << 5;`), sur des graines inédites (`101..108` et `201..208`).

### A. États initiaux au silence (13 cas, `u = 0` sur 1 024 ticks)

| Scénario | Graine | État initial `(signal[i], charge[i])` pour `i = 0..15` |
|---|---:|---|
| `init-high` | 1 | `(255, 255)` partout (ancre PASS 01 `high`) |
| `init-high-cold` | 1 | `(255, 0)` partout (saturation sans charge initiale) |
| `init-half-ring` | 1 | `(255, 255)` sur `0..7`, `(0, 0)` sur `8..15` |
| `init-alt` | 1 | `(255, 0)` sur `i` pair, `(0, 255)` sur `i` impair |
| `init-grad` | 1 | `signal[i] = 16 * i`, `charge[i] = 16 * (15 - i)` |
| `init-rand` | `101..108` | Pour `i = 0..15` : avancer `xorshift32`, `signal[i] = rng & 255` ; avancer `xorshift32`, `charge[i] = rng & 255` |

### B. Topologies spatiales d'entrées depuis le repos (15 cas, amplitude `128`)

État initial nul partout.

| Scénario | Graine | Champ d'entrée `u` |
|---|---:|---|
| `topo-single` | 1 | Tick 1 : cellule `0` à `128` (ancre PASS 01 `pulse 128`) |
| `topo-pair-adj` | 1 | Tick 1 : cellules `0, 1` à `128` |
| `topo-antipodal` | 1 | Tick 1 : cellules `0, 8` à `128` |
| `topo-quad` | 1 | Tick 1 : cellules `0, 4, 8, 12` à `128` |
| `topo-half` | 1 | Tick 1 : cellules `0..7` à `128` |
| `topo-all` | 1 | Tick 1 : cellules `0..15` à `128` |
| `topo-wave` | 1 | Ticks `t = 1..32` : cellule `(t - 1) mod 16` à `128`, silence ensuite |
| `topo-random-field` | `201..208` | Ticks `1..256` : pour `i = 0..15`, avancer `xorshift32`, si `(rng & 31) == 0` poser `input[i] = 128`. Silence sur `257..1024`. |

### C. Réexcitation sur délais et sites réservés (12 cas, amplitude `128`)

État initial nul partout. Chaque cas est comparé à sa trajectoire contrefactuelle appariée (même loi `k`, même première perturbation, sans la seconde impulsion). Quatre délais `Δ ∈ {8, 16, 32, 64}`, soit seconde impulsion aux ticks `9, 17, 33, 65`.

| Scénarios | Perturbation initiale (tick 1) | Seconde impulsion (`128`) | Contrefactuel apparié |
|---|---|---|---|
| `reex-same-8`, `16`, `32`, `64` | Cellule `0` à `128` | Cellule `0` au tick `1 + Δ` | `topo-single` |
| `reex-opp-8`, `16`, `32`, `64` | Cellule `0` à `128` | Cellule `8` au tick `1 + Δ` | `topo-single` |
| `reex-mid-8`, `16`, `32`, `64` | Cellules `0, 8` à `128` | Cellule `4` au tick `1 + Δ` | `topo-antipodal` |

## Mesures et contrôles

Pour chaque trajectoire (mêmes définitions de base que PASS 01, enrichies de la portée spatiale) :

- **Propagation et saturation** : `peak_sum` (maximum de `Σ x_i`), `peak_cell`, `signal_sum`, `charge_sum`, `saturated_cell_ticks` (nombre de cellules-ticks à `x_i = 255` sur `16 384`), `reached_cells` (nombre de cellules ayant atteint `x_i > 0` au moins une fois sur les ticks `1..1024`, indicateur de portée spatiale pour les entrées localisées).
- **Sortie et attracteur au silence** : `delay_to_zero_signal` (délai depuis le dernier tick d'entrée non nul, ou depuis le tick 0 pour la section A, jusqu'au premier état où tous les signaux sont nuls), `delay_to_full_rest` (délai jusqu'au premier état entièrement nul `x = 0` et `r = 0`), `silent_outcome` (`rest`, `high-lock`, `other-fixed`, `cycle`, `censored`), `orbit_start`, `orbit_period`, `distinct_states`, `spatial_num`, `spatial_den`.
- **Sensibilité à la réexcitation (section C)** : vérifier l'identité exacte de l'historique avant le tick de sonde (`states[:probe] == foil[:probe]`), puis mesurer la distance L1 sur les 16 signaux entre la trajectoire sondée et le contrefactuel apparié au tick de sonde (`probe_delta`), son maximum (`peak_delta`) et son cumul sur `[probe..1024]` (`total_delta`). Une distance nulle indique un masquage complet du signal à ce délai et ce site.
- **Vérifications indépendantes** :
  1. Un recalcul Python indépendant des transitions et des générateurs doit reproduire octet pour octet les 280 trajectoires du binaire C99 (`280 × (32 + 1024 × 48) = 13 771 520` octets décompressés).
  2. Pour `k ∈ {2, 4, 8}`, les trajectoires `init-high` et `topo-single` (et `reex-same-8`, `reex-same-64`) doivent concorder octet pour octet avec les trajectoires correspondantes `high`, `pulse 128`, `pair8`, `pair64` de l'archive PASS 01.
  3. Pour chaque scénario et graine, l'empreinte SHA-256 des entrées (et de l'état initial) doit être identique à travers les 7 lois.

Aucun coefficient, aucune graine et aucune métrique ne seront modifiés après observation. Les résultats négatifs (verrouillage, masquage, extinction rapide ou absence de cycle) seront consignés sans seuil ad hoc de « viabilité » ou « d'émergence ».

## Format de conservation

- `docs/reports/data/pass01b/summary.csv` : 280 lignes dans l'ordre de l'archive.
- `docs/reports/data/pass01b/traces.bin.gz` : flux concaténé de 280 trajectoires, chacune composée de 32 octets d'état initial suivis de 1 024 enregistrements de 48 octets (`16` entrées + `16` paires `(signal, charge)`), soit `49 184` octets par trajectoire (`13 771 520` octets au total).
