# E1 / PASS 02b — Homéostasie métabolique à gain neutre

11 décembre 2026 · Branche `exp/pass-02-metabolism` · Protocole figé dans `8ab02bd`

## Question et hypothèse

Suite au résultat négatif de [PASS 02](PASS_02_METABOLISM.md) (emballement du gain `1,5x`), PASS 02b évalue : **sur un substrat diffusif sous-critique (`diffuse - ⌊x/4⌋`) muni de la même comptabilité exacte des flux, une rétroaction métabolique couplée à la réserve (`regulated`) maintient-elle un domaine viable actif avec réserve tampon (`e > 0`), survit-elle mieux aux pénuries, famines et chocs que le contrôle sans régulation (`unregulated`), et quel est l'effet propre de la charge réfractaire E0 (`regulated-inhibit`) ?**

## Environnement, contrôles et reproductibilité

- **Compilateur et outils** : `gcc.exe (Rev5, Built by MSYS2 project) 16.1.0` (`-std=c99 -O2 -Wall -Wextra -Werror -pedantic`), `Python 3.12.9` sous Windows x86-64.
- **Portée des validations** : conçu, compilé en C99 natif et vérifié par recalcul Python indépendant. Non compilé ni émulé sur SM83 dans cette passe. Le témoin `core/eve.c` (E0) reste inchangé.
- **Note de protocole** : le tableau du [protocole figé](PASS_02B_PROTOCOL.md) énumère exactement **21 cas** (12 déterministes + 8 graines `random-shock` + `cold-start`), soit **84 trajectoires** (`12 391 680` octets décompressés) ; la mention « 20 cas / 80 trajectoires » dans le titre de section du protocole était une erreur de somme arithmétique, tous les cas listés ont été exécutés sans ajout ni retrait.
- **Contrôles validés** :
  1. **Intégrité comptable** : `conservation_ok == 1` sur **84 / 84 trajectoires** (identités interne et externe exactes à chaque tick).
  2. **Parité C99 / Python** : concordance octet pour octet sur les **12 391 680 octets** (SHA-256 `cf6a3a5267a4cbb34157994706417d1540e38afe6ef7d3fd6ac900a9c114fb48`).
  3. **Contrôles négatifs** : dans `starved`, les 4 lois s'éteignent en temps fini ; `no-metabolic-drive` s'éteint en `3..6` ticks sur `21 / 21` cas (`0 / 21` vivants).

[Protocole figé](PASS_02B_PROTOCOL.md) · [Métriques CSV](data/pass02b/summary.csv) · [Traces binaires](data/pass02b/traces.bin.gz) · [Runner C99](../../platforms/native/pass02b_runner.c) · [Banc Python](../../experiments/e1_pass02b.py)

## Résultats

### 1. Régimes stationnaires, démarrage bas et contrôle `starved`

Temps viable `V` / strict `V_strict` (sur 1 024 ticks), réserve minimale (`min_e`), signal moyen (`mean_x`) et extinction (`ext`) :

| Scénario | `regulated` (`V` / `min_e` / `mean_x`) | `regulated-inhibit` (`V` / `min_e` / `mean_x`) | `unregulated` (`V` / `min_e` / `mean_x`) | `no-metabolic-drive` (`V` / `ext`) |
|---|---|---|---|---|
| `starved` (`regen=0`) | 37 / 0 (`ext=38`) | 37 / 0 (`ext=38`) | 21 / 0 (`ext=22`) | 5 / 6 |
| `steady-rich` (`regen=8`) | **1 024** / 128 / 99,35 | **1 024** / 128 / 71,23 | **1 024** / 128 / 64,00 | 5 / 6 |
| `steady-tight` (`regen=6`) | **1 024** / 128 / 75,92 | **1 024** / 128 / 71,00 | **1 024** / 128 / 64,00 | 5 / 6 |
| `steady-scarce` (`regen=4`) | **1 024** / **90** / 47,62 | **1 024** / **90** / 47,62 | 77 / **0** (`alive=0`) | 5 / 6 |
| `steady-minimal` (`regen=3`) | **1 024** / **59** / 32,05 | **1 024** / **59** / 32,05 | 52 / **0** (`alive=0`) | 5 / 6 |
| `cold-start` (`x=16, e=64`) | **1 024** / 64 / 71,08 | **1 024** / 64 / 70,13 | **1 024** / 64 / 63,87 | 2 / 3 |

- Sous pénurie chronique (`steady-scarce` et `steady-minimal`), `regulated` et `regulated-inhibit` abaissent automatiquement leur activité moyenne (`75,9 → 47,6 → 32,05`) et maintiennent `V_strict` sur **1 024 / 1 024 ticks** avec une réserve tampon substantielle (`min_energy = 90` et `59`). `unregulated` vide sa réserve et sort de `V` aux ticks 78 et 53 (`alive = 0`).
- Dans `starved`, la régulation prolonge la survie de **21 à 37 ticks viables** (+76 %) avant l'extinction exigée par la conservation.

### 2. Enveloppe de famines (coupure à partir du tick 257)

| Scénario | `regulated` (`V` / `alive` / `min_e` / `ext`) | `regulated-inhibit` (`V` / `alive` / `min_e` / `ext`) | `unregulated` (`V` / `alive` / `min_e` / `ext`) |
|---|---|---|---|
| `famine-32` (`257..288`) | **1 024** / **1** / **19** / — | **1 024** / **1** / **21** / — | 282 / **0** / 0 / **284** |
| `famine-64` (`257..320`) | 298 / 0 / 0 / 299 | 299 / 0 / 0 / 300 | 282 / 0 / 0 / 284 |
| `famine-128` (`257..384`) | 298 / 0 / 0 / 299 | 299 / 0 / 0 / 300 | 282 / 0 / 0 / 284 |
| `famine-half-64` (cellules `0..7`) | 1 024 (`Vs=290`) / 1 / 0 / — | 1 024 (`Vs=291`) / 1 / 0 / — | 1 024 (`Vs=282`) / 1 / 0 / — |

- Dans **`famine-32`**, `unregulated` meurt au tick **284** (5 ticks avant le retour des ressources), tandis que `regulated` et `regulated-inhibit` traversent la coupure en domaine strict (`min_energy = 19` et `21`), puis **reconstituent leur activité** (`delta_tail_sum_x = 0,0`) et quasi toute leur réserve (`delta_tail_sum_e = -48,0` soit 3 unités/cellule d'écart pour `regulated`).
- Dans **`famine-64` et `famine-128`**, les limites de la réserve sont clairement mesurées : la régulation prolonge la survie de **27 ticks** (`unregulated`, extinction au tick 284) à **42–43 ticks** (`regulated` / `regulated-inhibit`, extinction aux ticks 299–300), mais ne survit pas à une coupure globale de 64 ticks.
- Dans **`famine-half-64`**, la moitié nourrie maintient l'anneau actif (`V = 1 024`, `alive = 1`), mais la moitié privée perd sa réserve (`min_energy = 0`) et l'écart final reste important (`delta_tail_sum_x = -645` pour `regulated`), montrant une récupération spatiale incomplète sans transport latéral d'énergie.

### 3. Chocs sous contrainte (`regen = 6`) et rôle de la charge réfractaire

| Scénario | `regulated` (`V` / `Vs` / `alive` / `min_e`) | `regulated-inhibit` (`V` / `Vs` / `alive` / `min_e`) | `unregulated` (`V` / `Vs` / `alive` / `min_e`) |
|---|---|---|---|
| `shock-single` | 1 024 / 1 024 / 1 / 128 | 1 024 / 1 024 / 1 / 128 | 1 024 / 1 024 / 1 / 128 |
| `shock-all` | 1 024 / 1 024 / 1 / 123 | 1 024 / 1 024 / 1 / **128** | 1 024 / 1 024 / 1 / 128 |
| `periodic-shock` | 1 024 / **1 024** / 1 / **105** | 1 024 / **1 024** / 1 / **128** | 1 024 / 674 / 1 / **0** |
| `random-shock` (8 graines `301..308`) | **1 024** / `1 019..1 024` / **8/8** / `16..68` | **1 024** / `1 023..1 024` / **8/8** / **`120..128`** | `546..738` / `364..443` / **0/8** / **0** |

- Sur les **8 graines inédites de `random-shock`**, `unregulated` échoue **8 fois sur 8** (`alive = 0/8`, `min_energy = 0`, effondrement de la réserve de `-2 464`), alors que `regulated` et `regulated-inhibit` survivent **8 fois sur 8** (`V = 1 024`).
- L'ablation comparant `regulated-inhibit` à `regulated` révèle un **rôle fonctionnel mesurable de la charge réfractaire E0** : en freinant les excursions de signal au-dessus de `x ≈ 71`, elle réduit fortement la dépense lors des rafales de chocs (`min_energy = 120..128` contre `16..68` pour `regulated` seul, et `sat ≤ 1` cellule-tick contre `≤ 5`), au prix d'un plafonnement de l'activité moyenne en régime riche (`71,2` contre `99,4` dans `steady-rich`, stockant le surplus dans la réserve `mean_energy = 245,5`).

## Limites et interprétation

- **Ce qui est établi** : dans ce substrat entier à gain sous-critique et conservation exacte, la rétroaction métabolique maintient un domaine viable strict avec réserve tampon sous pénurie chronique (`regen = 3, 4`), survit à une famine globale de 32 ticks et à 8/8 campagnes de chocs aléatoires là où le contrôle sans régulation échoue. L'ajout de la charge réfractaire E0 protège en outre la réserve face aux chocs répétés.
- **Ce qui n'est pas établi** : cela décrit une homéostasie opérationnelle par rétroaction locale codée, non une « vie » ou une émergence autonome. Les famines globales ≥ 64 ticks restent létales ; la famine asymétrique laisse une cicatrice spatiale faute de couplage métabolique entre voisins ; la parité SM83 et le budget CPU/WRAM sur cible GBC restent à mesurer séparément.

## Reproduction

```sh
gcc -std=c99 -O2 -Wall -Wextra -Werror -pedantic -Icore platforms/native/pass02b_runner.c -o build/eve_pass02b
python3 experiments/e1_pass02b.py --runner build/eve_pass02b --out build/pass02b
cmp build/pass02b/summary.csv docs/reports/data/pass02b/summary.csv
```

Sous Make : `make verify-pass02b`.

## Clôture d'E1 et prochaine expérience

E1 (Metabolism) dispose désormais d'une caractérisation complète (résultat négatif [PASS 02](PASS_02_METABOLISM.md) + homéostasie vérifiée et bornée [PASS 02b](PASS_02B_METABOLISM.md)). Deux suites naturelles selon la feuille de route :
1. **PASS 03 / E2 — Mycelium** : introduire des couplages plastiques bornés entre cellules (comparés à une topologie fixe et à des poids mélangés) pour mesurer si une structure fonctionnelle se différencie.
2. **Parité SM83 de la loi E1b (`regulated-inhibit`)** : vérifier le coût en T-cycles, WRAM et pile sur PyBoy avant d'empiler E2.
