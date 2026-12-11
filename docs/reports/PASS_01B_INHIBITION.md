# E0 / PASS 01b — Balayage de l'inhibition et robustesse spatiale

11 décembre 2026 · Base `exp/pass-01-genesis` (`7ee1319`) · Protocole figé dans `3614229`

## Question et hypothèse

Suite directe de [PASS 01](PASS_01_GENESIS.md) : **jusqu'où la rétroaction inhibitrice `⌊k·r / 8⌋` (`k ∈ {2..8}`) permet-elle de propager une perturbation, de quitter les niveaux saturés et de retrouver la sensibilité à de nouveaux stimuli quand changent la topologie spatiale des entrées et l'état initial ?**

Le repère analytique au sommet uniforme `(255, 255)` place le seuil de sortie entre `k = 3` (`drive = 283 ≥ 255`) et `k = 4` (`drive = 251 < 255`). L'expérience vérifie ce que devient cette frontière sur des états initiaux hétérogènes, des collisions spatiales et des réexcitations décalées.

## Environnement, contrôles et reproductibilité

- **Compilateur et outils** : `gcc.exe (Rev5, Built by MSYS2 project) 16.1.0` (`-std=c99 -O2 -Wall -Wextra -Werror -pedantic`), `Python 3.12.9` sous Windows x86-64.
- **Portée des validations** : conçu, compilé en C99 natif et simulé/vérifié en Python indépendant. Non compilé ni émulé sur SM83 dans cette passe (la parité SM83 de la loi de base relève de [PASS 01 GBC](PASS_01_GBC.md)). Aucun test sur console physique.
- **Témoin inchangé** : `core/eve.c` et `core/eve.h` ne sont pas modifiés. Pour `k = 2`, [pass01b_runner.c](../../platforms/native/pass01b_runner.c) appelle directement `eve_step` et contrôle à chaque pas l'identité bit à bit avec la formule paramétrique.
- **Contrôles indépendants** ([e0_pass01b.py](../../experiments/e0_pass01b.py)) :
  1. Un recalcul Python indépendant des transitions et de `xorshift32` concorde octet pour octet avec le binaire C99 sur les **280 trajectoires** (`13 771 520` octets décompressés, SHA-256 `49cb73709c344c7331f328c2c89d21008605b9e725bc25b27668a38a9c5282b1`).
  2. Les **12 trajectoires d'ancre** (`k ∈ {2, 4, 8}` × `{init-high, topo-single, reex-same-8, reex-same-64}`) concordent octet pour octet avec les trajectoires correspondantes de l'archive PASS 01 (`high`, `pulse 128`, `pair8`, `pair64`).
  3. Les empreintes SHA-256 de l'état initial et du champ d'entrée sont identiques à travers les 7 lois pour chacun des 40 cas.

[Protocole figé](PASS_01B_PROTOCOL.md) · [Métriques CSV](data/pass01b/summary.csv) · [Traces binaires](data/pass01b/traces.bin.gz)

## Résultats

### 1. Frontière nette entre verrouillage et retour au repos

| `k` | Inhibition | `high-lock` | `rest` | `cycle` / `other-fixed` / `censored` |
|---:|---|---:|---:|---:|
| 2 | `r/4` (témoin) | **40 / 40** | 0 / 40 | 0 |
| 3 | `3r/8` | **33 / 40** | **7 / 40** | 0 |
| 4 | `r/2` | 0 / 40 | **40 / 40** | 0 |
| 5 | `5r/8` | 0 / 40 | **40 / 40** | 0 |
| 6 | `3r/4` | 0 / 40 | **40 / 40** | 0 |
| 7 | `7r/8` | 0 / 40 | **40 / 40** | 0 |
| 8 | `r` | 0 / 40 | **40 / 40** | 0 |

- **`k = 2` (témoin)** : tous les 40 cas verrouillent au sommet haut, y compris les 8 états initiaux aléatoires et tous les champs spatiaux.
- **`k = 3` (`3r/8`)** : régime mixte qui confirme que le repère au sommet ne décrit pas tout l'espace d'états. Toutes les perturbations depuis le repos (27/27 en sections B et C) et les états initiaux fortement saturés (`init-high`, `init-high-cold`, `init-half-ring`, `init-alt`) verrouillent. En revanche, **7 états initiaux hétérogènes** reviennent au repos complet : `init-grad` (repos complet au tick 54) et **6 graines sur 8** de `init-rand` (graines `101, 103, 104, 105, 106, 108`, repos en `33..69` ticks ; les graines `102` et `107` verrouillent).
- **`k ∈ {4..8}`** : les **200 trajectoires** convergent toutes au repos complet (`x = 0, r = 0`). Aucun cycle de période > 1, aucun point fixe intermédiaire et aucune censure n'apparaissent dans cette matrice, même sous `init-high-cold`, `init-half-ring`, `init-alt`, `topo-wave` ou les 8 champs aléatoires de 256 ticks (`topo-random-field`).

### 2. Sortie des états initiaux saturés ou hétérogènes (section A)

Délai jusqu'au premier signal nul / délai jusqu'au repos complet `(x = 0, r = 0)`, en ticks :

| Scénario | `k = 2` | `k = 3` | `k = 4` | `k = 5` | `k = 6` | `k = 7` | `k = 8` |
|---|---|---|---|---|---|---|---|
| `init-high` | verrou | verrou | 9 / 40 | 4 / 35 | 3 / 34 | 3 / 33 | 2 / 33 |
| `init-high-cold` | verrou | verrou | 20 / 51 | 14 / 45 | 13 / 41 | 11 / 36 | 10 / 32 |
| `init-half-ring` | verrou | verrou | 22 / 53 | 21 / 52 | 20 / 48 | 19 / 43 | 19 / 41 |
| `init-alt` | verrou | verrou | 7 / 36 | 5 / 33 | 5 / 33 | 5 / 33 | 5 / 32 |
| `init-grad` | verrou | 23 / 54 | 14 / 45 | 11 / 41 | 10 / 35 | 9 / 30 | 8 / 30 |
| `init-rand` (8 graines) | 8/8 verrou | 6 repos (`33..69`), 2 verrou | 8/8 repos (`33..45`) | 8/8 (`30..40`) | 8/8 (`29..33`) | 8/8 (`29..32`) | 8/8 (`29..32`) |

### 3. Portée spatiale et compromis propagation / saturation (section B)

Pour **toutes** les topologies de la section B et pour tout `k ∈ {2..8}`, les **16 cellules sur 16** reçoivent un signal non nul (`reached_cells = 16`). Renforcer l'inhibition jusqu'à `k = 8` n'empêche pas la propagation sur l'anneau à l'amplitude 128, mais réduit de manière monotone la saturation et la durée de retour au repos :

| Topologie | Mesure | `k = 4` | `k = 5` | `k = 6` | `k = 7` | `k = 8` |
|---|---|---:|---:|---:|---:|---:|
| `topo-single` | `peak_sum` / sat. / repos | 4 076 / 154 / 63 | 3 864 / 115 / 56 | 3 543 / 88 / 50 | 3 215 / 69 / 46 | 2 949 / 55 / 43 |
| `topo-antipodal` | `peak_sum` / sat. / repos | 4 080 / 158 / 58 | 4 080 / 122 / 52 | 4 080 / 92 / 47 | 4 080 / 72 / 43 | 4 080 / 68 / 39 |
| `topo-half` | `peak_sum` / sat. / repos | 4 080 / 150 / 56 | 4 080 / 114 / 49 | 4 000 / 90 / 43 | 3 708 / 74 / 38 | 3 478 / 60 / 35 |
| `topo-all` | `peak_sum` / sat. / repos | 4 080 / 144 / 52 | 4 080 / 112 / 45 | 4 080 / 96 / 41 | 4 080 / 80 / 36 | 4 080 / 64 / 32 |
| `topo-wave` | `peak_sum` / sat. / repos* | 4 080 / 168 / 29 | 4 075 / 119 / 22 | 4 000 / 95 / 16 | 3 804 / 79 / 12 | 3 572 / 64 / 9 |
| `topo-random-field` (8 graines) | sat. / repos* | `752..791` / `28..47` | `577..703` / `8..57` | `544..586` / `22..41` | `468..545` / `10..48` | `418..446` / `11..35` |

*\* Délai mesuré après le dernier tick d'entrée non nul (tick 32 pour `topo-wave`, ≤ 256 pour `topo-random-field`).*

### 4. Sensibilité à la réexcitation : géométrie et phase réfractaire (section C)

Distance L1 au tick de sonde (`probe_delta`) et cumul sur `[probe..1024]` (`total_delta`) contre la trajectoire contrefactuelle appariée :

| Sonde | `k = 2` | `k = 3` | `k = 4` | `k = 5` | `k = 6` | `k = 7` | `k = 8` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `reex-same-8` | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 8 / 16 | 23 / 63 | 35 / 137 |
| `reex-same-16` | 0 / 0 | 0 / 0 | 0 / 0 | 27 / 358 | 96 / 435 | 128 / 228 | 99 / 99 |
| `reex-same-32` | 0 / 0 | 0 / 0 | 20 / 20 | 26 / 26 | 32 / 32 | 46 / 46 | 65 / 65 |
| `reex-same-64` | 0 / 0 | 0 / 0 | 124 / 69 203 | 124 / 48 842 | 124 / 42 243 | 124 / 37 679 | 124 / 34 107 |
| `reex-opp-8` | 124 / 3 379 | 124 / 3 406 | 124 / 4 897 | 124 / 5 051 | 124 / 5 245 | 124 / 5 330 | 124 / 5 600 |
| `reex-opp-16` | 75 / 75 | 83 / 83 | 91 / 139 | 95 / 132 | 103 / 132 | 109 / 150 | 119 / 195 |
| `reex-opp-32` | 0 / 0 | 0 / 0 | 61 / 61 | 2 / 2 | 13 / 13 | 23 / 23 | 34 / 34 |
| `reex-opp-64` | 0 / 0 | 0 / 0 | 124 / 69 203 | 124 / 48 842 | 124 / 42 243 | 124 / 37 679 | 124 / 34 107 |
| `reex-mid-8` | 124 / 161 | 124 / 176 | 125 / 387 | 128 / 407 | 128 / 494 | 128 / 507 | 128 / 589 |
| `reex-mid-16` | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 23 / 79 | 78 / 186 |
| `reex-mid-32` | 0 / 0 | 0 / 0 | 18 / 18 | 20 / 20 | 34 / 34 | 49 / 49 | 64 / 64 |
| `reex-mid-64` | 0 / 0 | 0 / 0 | 124 / 69 203 | 124 / 48 842 | 124 / 42 243 | 124 / 37 679 | 124 / 34 107 |

Trois faits ressortent nettement :
1. **Masquage dépendant de la géométrie** : à `Δ = 8`, le site opposé (`reex-opp-8`) et le site médian (`reex-mid-8`) n'ont pas encore saturé et répondent dès `k = 2`, alors que le site initial (`reex-same-8`) reste masqué par écrêtage jusqu'à `k = 5`. À `Δ = 16`, la collision des deux fronts antipodaux au site médian (`reex-mid-16`) prolonge le masquage jusqu'à `k = 6` inclus.
2. **Phase réfractaire sans propagation à `Δ = 32`** : pour tous les `k ∈ {4..8}` et les trois géométries, `probe_delta == peak_delta == total_delta`. L'impulsion déplace localement le signal sur un seul tick puis s'éteint aussitôt, étouffée par la charge réfractaire résiduelle. Cette réponse locale n'est pas monotone en `k` (`reex-opp-32` passe de `61` à `k = 4` à `2` à `k = 5`, puis remonte à `34` à `k = 8`, selon l'instant où la charge résiduelle domine le signal résiduel).
3. **Récupération complète à `Δ = 64`** : pour tout `k ∈ {4..8}`, l'anneau est revenu au repos complet avant le tick 65 ; la seconde impulsion déclenche une vague complète identique à `topo-single`, avec un compromis net entre amplitude cumulée maximale (`k = 4`, `total_delta = 69 203`) et récupération plus précoce aux délais courts (`k = 7` ou `k = 8`).

## Limites et résultat négatif principal

- **Résultat négatif structurant** : sur l'ensemble des 280 trajectoires et des 7 coefficients `k ∈ {2..8}`, **aucun régime dynamique auto-entretenu non trivial** (cycle ou activité persistante hors verrou) n'apparaît. Dès que le verrou disparaît (`k ≥ 4`), tout retrait d'entrée conduit systématiquement au repos absolu.
- Les amplitudes d'entrée sont fixées à `128` dans cette passe ; le seuil d'allumage en amplitude n'est pas re-balayé pour `k = 3..8`.
- L'absence d'un cycle sur 40 cas par loi ne démontre pas son inexistence dans tout l'espace d'états de taille `256^32`, mais suffit à caractériser le comportement opérationnel du milieu excitable E0.

## Reproduction

```sh
gcc -std=c99 -O2 -Wall -Wextra -Werror -pedantic -Icore core/eve.c platforms/native/pass01b_runner.c -o build/eve_pass01b
python3 experiments/e0_pass01b.py --runner build/eve_pass01b --out build/pass01b
cmp build/pass01b/summary.csv docs/reports/data/pass01b/summary.csv
```

Sous Make : `make verify-pass01b`.

## Clôture d'E0 et prochaine expérience (E1 — Metabolism)

PASS 01 et PASS 01b caractérisent complètement la dynamique locale minimale d'E0 : avec un seul couplage diffusif et une charge réfractaire, la frontière `k = 3 → 4` sépare un milieu qui se verrouille (`k ≤ 3`) d'un milieu excitable transitoire qui propage sur les 16 cellules puis s'éteint toujours au repos (`k ≥ 4`).

**Prochaine question (PASS 02 / E1 — Metabolism)** : un organisme dans ce substrat 8 bits peut-il maintenir un **domaine viable actif** sous ressources limitées (comptabilité explicite des flux, récupération après perturbation, contrôle sans régulation), sans retomber au repos absolu ni se verrouiller au plafond ?
