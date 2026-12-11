# E1 / PASS 02 — Metabolism : résultat négatif et diagnostic d'emballement

11 décembre 2026 · Branche `exp/pass-02-metabolism` issue de `main` (`92d39cc`) · Protocole figé dans `9bc89c7`

## Question et hypothèse

Suite de la clôture E0 ([PASS 01b](PASS_01B_INHIBITION.md)) : **le système maintient-il un domaine viable actif `V` (`Σ x > 0`, non-verrouillage, `Σ e > 0`) sous ressources limitées, et récupère-t-il après famine ou choc, par rapport à un contrôle sans régulation métabolique ?**

**Verdict principal : résultat négatif net.** Aucune des quatre lois comparées ne maintient le domaine viable `V` jusqu'au tick 1 024 (`alive_at_end = 0 / 76`). L'expérience met au jour deux mécanismes d'échec distincts — un emballement énergétique suivi d'un étouffement réfractaire dans `regulated` et `unregulated`, et un régime actif à réserve nulle (« flux tendu ») dans `no-inhibit` — qui contraignent directement la prochaine hypothèse E1b.

## Environnement, contrôles et reproductibilité

- **Compilateur et outils** : `gcc.exe (Rev5, Built by MSYS2 project) 16.1.0` (`-std=c99 -O2 -Wall -Wextra -Werror -pedantic`), `Python 3.12.9` sous Windows x86-64.
- **Portée des validations** : conçu, compilé en C99 natif et vérifié par recalcul Python indépendant. Non compilé ni émulé sur SM83 dans cette passe. Le témoin `core/eve.c` (E0) reste inchangé.
- **Intégrité comptable** : `conservation_ok == 1` sur **76 / 76 trajectoires** (identité entière exacte à chaque tick pour `Σ e` interne et `Σ pool` externe, zéro perte par écrêtage).
- **Contrôle négatif `starved`** : les 4 lois s'éteignent toutes en temps fini (`extinct_tick ∈ {7, 10, 11}`).
- **Parité C99 / Python** : concordance octet pour octet sur les **76 trajectoires** (`11 211 520` octets décompressés, SHA-256 `fa427d6ff36901a99395e0994d4e5920f93c4297e90bea6c002d0518a46ae48b`).

[Protocole figé](PASS_02_PROTOCOL.md) · [Métriques CSV](data/pass02/summary.csv) · [Traces binaires](data/pass02/traces.bin.gz) · [Runner C99](../../platforms/native/pass02_runner.c) · [Banc Python](../../experiments/e1_pass02.py)

## Résultats

### 1. Synthèse des régimes stationnaires, famines, chocs et démarrage bas

Temps viable `V` (sur 1 024 ticks), survie en fin d'essai (`alive`), tick d'extinction (`ext`, `—` si jamais nul), signal moyen (`mean_x`) et réserve moyenne (`mean_e`) :

| Scénario | `regulated` (`V` / `ext` / `mean_x`) | `unregulated` (`V` / `ext` / `mean_x`) | `no-metabolic-drive` (`V` / `ext`) | `no-inhibit` (`V` / `ext` / `mean_x`) |
|---|---|---|---|---|
| `starved` | 6 / 11 / 1,793 | 5 / 11 / 1,809 | 6 / 7 | 2 / 10 / 1,842 |
| `steady-rich` (`regen=8`) | 8 / 24 / 4,788 | 6 / 24 / 4,808 | 6 / 7 | 2 / — / 113,371 |
| `steady-tight` (`regen=6`) | 7 / 20 / 3,843 | 6 / 21 / 3,850 | 6 / 7 | 2 / — / 81,402 |
| `steady-scarce` (`regen=4`) | 6 / 17 / 3,146 | 5 / 17 / 3,146 | 6 / 7 | 2 / — / 49,434 |
| `famine-short` (t=257..320) | 7 / 20 / 3,843 | 6 / 21 / 3,850 | 6 / 7 | 2 / 258 / 22,229 |
| `famine-long` (t=257..384) | 7 / 20 / 3,843 | 6 / 21 / 3,850 | 6 / 7 | 2 / 258 / 22,229 |
| `famine-half` (t=257..384) | 7 / 20 / 3,843 | 6 / 21 / 3,850 | 6 / 7 | 2 / — / 50,975 |
| `shock-single` / `shock-all` / `periodic-shock` | 7 / 20 / 3,843 | 6 / 21 / 3,850 | 6 / 7 | 2 / — / 81,402 |
| `random-shock` (8 graines `301..308`) | 7 / 20 (8/8) | 6 / 21 (8/8) | 6 / 7 (8/8) | 2 / — (8/8) |
| `cold-start` | 7 / 16 / 2,466 | 5 / 15 / 2,403 | 9 / 19 | 5 / — / 80,381 |

Dans tous les scénarios, `alive_at_end == 0` et `min_energy == 0` pour les quatre lois. Pour `regulated`, `unregulated` et `no-metabolic-drive`, l'extinction survient entre les ticks **7 et 24**, donc **avant le début des famines et des chocs (tick 257)** : ces perturbations frappent un anneau déjà éteint.

### 2. Diagnostic mécanique des deux modes d'échec

L'inspection pas à pas de `steady-tight` (`regen = 6`, état initial `x = 64, r = 64, e = 128, pool = 32`) explique exactement les trajectoires observées :

1. **Emballement initial puis étouffement réfractaire (`regulated` et `unregulated`)** :
   - Au tick 1, le gain spatial hérité d'E0 (`⌊(x_L+x_R)/2⌋ + ⌊x/2⌋ = 96`) ajouté au drive métabolique (`+16`) excède l'inhibition (`-32`) et la fuite (`-4`) : `x` monte à `76`, puis s'emballe jusqu'au plafond `255` en 6 ticks (`64 → 76 → 94 → 119 → 153 → 199 → 255`), plus vite que la charge `r` ne peut suivre (`r = 124` au tick 6, `255` au tick 12).
   - Par ailleurs, le terme additif `+⌊e_avail / 8⌋` dans `regulated` relève le drive au sommet uniforme `(255, 255)` de `251` (seuil PASS 01b `k = 4`) à `251 + ⌊e_avail / 8⌋ ≥ 255` tant que `e_avail ≥ 32`. **La réserve haute empêche donc temporairement l'inhibition `k = 4` de faire quitter le sommet.**
   - Pendant les 10 ticks de saturation (`x = 255`), chaque cellule consomme `c_basal + c_act = 2 + 15 = 17` unités/tick pour un apport limité à `regen = 6` (dès que le pool initial de 32 est vidé au tick 8). La réserve `e` s'effondre de `128` à `0` au tick 18.
   - Au tick 20, `e` est épuisée tandis que `r = 255` reste au plafond : l'inhibition `-127` écrase le signal résiduel (`x = 79`) directement à `x = 0`. Comme une cellule à `x = 0` ne prélève plus (`demand = 0`), l'extinction est irréversible.
   - L'écart entre `regulated` (`V = 7`, `ext = 20`) et `unregulated` (`V = 6`, `ext = 21`) reste marginal (un tick de sortie du sommet plus tôt en `regulated` quand `e` passe sous 32).

2. **Régime actif en « flux tendu » sans réserve (`no-inhibit`)** :
   - Sans charge réfractaire (`r = 0`), `no-inhibit` s'emballe encore plus vite (`x = 255` dès le tick 3) et vide `e` jusqu'à `0` au tick 16.
   - Cependant, en l'absence d'écrasement par `r`, le plafond énergétique `x' = 16·e_avail + 15` stabilise exactement le signal sur le flux entrant disponible : à chaque tick, la cellule prélève `regen`, paie `c_basal = 2` et convertit intégralement le reste `e_avail = regen - 2` en activité (`x = 47` pour `regen = 4`, `x = 79` pour `regen = 6`, `x = 111` pour `regen = 8`), laissant `e' = 0` à chaque pas.
   - Le système reste ainsi actif indéfiniment (`ext = —`), mais **hors du domaine viable `V`** (`Σ e_i = 0`). Privé de toute réserve tampon, il meurt en **2 ticks** dès le début de `famine-short` ou `famine-long` (tick 258). Dans `famine-half`, la moitié nourrie maintient un signal non nul mais toujours à réserve nulle sur la moitié privée.

## Limites et interprétation

- Ce résultat négatif réfute la formulation additive simple (`gain 1.5x` d'E0 + `+⌊e/8⌋` + inhibition `r/2`) pour E1 : **ajouter un drive métabolique positif sur un substrat déjà sur-critique déclenche une dépense explosive qui détruit la réserve avant la stabilisation**.
- Il confirme en revanche que la comptabilité exacte des flux et le plafond énergétique fonctionnent sans fuite numérique et révèlent immédiatement la différence entre activité en flux tendu (`e = 0`, vulnérable à la moindre coupure) et véritable homéostasie avec réserve tampon (`e > 0`).
- Conformément au protocole, aucune constante n'a été ajustée après observation.

## Reproduction

```sh
gcc -std=c99 -O2 -Wall -Wextra -Werror -pedantic -Icore platforms/native/pass02_runner.c -o build/eve_pass02
python3 experiments/e1_pass02.py --runner build/eve_pass02 --out build/pass02
cmp build/pass02/summary.csv docs/reports/data/pass02/summary.csv
```

Sous Make : `make verify-pass02`.

## Prochaine expérience (PASS 02b / E1b)

Pour maintenir un domaine viable avec **réserve tampon `e > 0`** capable d'absorber une famine ou un choc, la régulation métabolique ne doit pas pousser le gain au-dessus de la stabilité ni dépendre d'une charge réfractaire qui écrase le signal à zéro après épuisement. Deux pistes propres à trancher dans un protocole PASS 02b pré-enregistré :

1. **Gain sous-critique / neutre + soutien métabolique borné** : ramener le couplage spatial + maintien propre à un gain ≤ 1 (ex. `⌊(x_L + x_R)/4⌋ + ⌊x/2⌋`, somme des poids = 1) afin que l'activité ne s'emballe plus d'elle-même vers `255`, et faire dépendre la dépense/activité d'une cible ou d'une rétroaction négative sur la réserve (ou sur l'écart `e - e_cible`), toujours comparée à un contrôle sans régulation.
2. **Séparation des temps caractéristiques** : si l'inhibition `r` reste présente, dissocier son rôle de freinage transitoire du maintien basal, afin qu'un pic de `r` n'éteigne pas la cellule à `x = 0` tant que `e > 0`.
