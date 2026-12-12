# E4 / PASS 05 — Individuation : séparation hasard vs histoire sur un test commun

12 décembre 2026 · Branche `exp/pass-05-individuation` issue de `main` (`bdbe47e`) · Protocole figé dans `d7f1ac3`

## Question et hypothèse

Suite de [PASS 04](PASS_04_MEMORY.md) : **à partir d'un même état initial exact (`64, 0, 128, 32, pool = 32`), quatre histoires stochastiques appariées en budget (`128` impulsions chacune, 8 répliques par histoire) font-elles émerger des trajectoires individuelles persistantes après 256 ticks de silence sur un test commun, au-delà de la variance intra-histoire (hasard) et du contrôle à poids gelés (`frozen`) ?**

**Verdict : tous les critères pré-enregistrés sont satisfaits.** Sur la réponse relative à la ligne de base pré-sonde (`D_rel`, mesurée sans accès aux poids `w_L`), le bras `plastic` atteint **`sep_ratio = 2,6724`** (`p_perm = 0,000999`) et **32 / 32 (100 %)** en classification comportementale aveugle LOO-1NN, contre **`sep_ratio = 1,0313`** et **13 / 32 (40,6 %)** pour le contrôle `frozen`.

## Environnement, contrôles et reproductibilité

- **Compilateur et outils** : `gcc.exe (Rev5, Built by MSYS2 project) 16.1.0` (`-std=c99 -O2 -Wall -Wextra -Werror -pedantic`), `Python 3.12.9` sous Windows x86-64.
- **Portée des validations** : conçu, compilé en C99 natif et vérifié par recalcul Python indépendant. Non compilé ni émulé sur SM83 dans cette passe. Le témoin `core/eve.c` (E0) reste inchangé.
- **Contrôles validés** :
  1. **Intégrité comptable** : `conservation_ok == 1` sur **64 / 64 trajectoires** (896 ticks chacune).
  2. **Budget d'impulsions apparié** : exactement `128` impulsions d'amplitude `128` par individu en Phase 1.
  3. **Parité C99 / Python** : concordance octet pour octet sur **526 336 octets** (SHA-256 `b0346e30f06d0b68bd215f9ca8b5e9e2151640fbced8fc4b32f8f1f13a0cbe07`).

[Protocole figé](PASS_05_PROTOCOL.md) · [Synthèse CSV](data/pass05/summary.csv) · [Analyse JSON](data/pass05/analysis.json) · [Traces binaires](data/pass05/traces.bin.gz) · [Runner C99](../../platforms/native/pass05_runner.c) · [Banc Python](../../experiments/e4_pass05.py)

## Résultats

### 1. Séparation inter-histoires vs intra-histoire (384 paires inter, 112 paires intra)

| Mesure | Bras | `mean_intra` (hasard) | `mean_inter` (histoire) | `sep_ratio` (`inter / intra`) | `p_perm` (1 000 perm.) | LOO-1NN (chance 8/32) |
|---|---|---:|---:|---:|---:|---:|
| **`D_rel`** (réponse relative, principal) | **`plastic`** | 738,86 | **1 974,52** | **2,6724** | **0,000999** | **32 / 32 (100 %)** |
| | `frozen` | 630,58 | 650,35 | 1,0313 | 0,004995 | 13 / 32 (40,6 %) |
| `D_raw` (signal brut) | `plastic` | 1 507,62 | 2 845,16 | 1,8872 | — | 32 / 32 (100 %) |
| | `frozen` | 1 169,60 | 1 317,06 | 1,1261 | — | 22 / 32 (68,8 %) |
| `D_W` (structure interne `w_L`, diagnostic) | `plastic` | 60,47 | **427,41** | **7,0677** | — | — |
| | `frozen` | 0,00 | 0,00 | — | — | — |

### 2. Vérification des critères pré-enregistrés

| Critère figé dans `d7f1ac3` | Mesure `plastic` | Repère `frozen` | Verdict |
|---|---:|---:|---|
| `sep_ratio(D_rel) > 1,5` | **2,6724** | 1,0313 | **Satisfait** |
| `p_perm < 0,01` | **0,000999** | 0,004995 | **Satisfait** |
| LOO-1NN sur `D_rel` ≥ 24 / 32 (75 %) | **32 / 32 (100 %)** | 13 / 32 (40,6 %) | **Satisfait** |
| `sep_ratio(D_rel)` `plastic` > `frozen` | **2,6724 > 1,0313** | — | **Satisfait** |

### 3. Matrices de confusion LOO-1NN sur `D_rel` (purement comportementale, sans accès à `w_L`)

**`plastic` (32 / 32 = 100 %) :**

| Réel \ Prédit | `env-cw` | `env-ccw` | `env-hotspot0` | `env-hotspot8` |
|---|---:|---:|---:|---:|
| `env-cw` | **8** | 0 | 0 | 0 |
| `env-ccw` | 0 | **8** | 0 | 0 |
| `env-hotspot0` | 0 | 0 | **8** | 0 |
| `env-hotspot8` | 0 | 0 | 0 | **8** |

**`frozen` (13 / 32 = 40,6 %) :**

| Réel \ Prédit | `env-cw` | `env-ccw` | `env-hotspot0` | `env-hotspot8` |
|---|---:|---:|---:|---:|
| `env-cw` | 5 | 1 | 1 | 1 |
| `env-ccw` | 3 | 1 | 3 | 1 |
| `env-hotspot0` | 1 | 2 | 3 | 2 |
| `env-hotspot8` | 2 | 1 | 1 | 4 |

### 4. Validation de la leçon de PASS 04 (`D_rel` vs `D_raw`)

- Sur `D_raw`, le contrôle `frozen` conserve encore un signal résiduel (`sep_ratio = 1,1261`, `22 / 32`) porté par la mémoire métabolique lente `e_i` (qui différencie les lignes de base locales).
- Dès que l'on soustrait la ligne de base pré-sonde (`D_rel`), cet artefact métabolique s'effondre presque entièrement dans `frozen` (`sep_ratio = 1,0313`, `13 / 32`), tandis qu'il **renforce** le signal d'individuation structurale dans `plastic` (`sep_ratio` passe de `1,8872` à **`2,6724`**, `32 / 32`).

## Limites et interprétation

- **Ce qui est établi** : à partir d'un même état initial et sous un budget d'impulsions strictement identique, des expériences distinctes différencient durablement (après 256 ticks de silence) la réponse comportementale de l'organisme à une même batterie de tests, bien au-delà de la variance stochastique intra-histoire et du contrôle à poids gelés.
- **Ce qui n'est pas établi** : cela démontre une individuation opérationnelle de trajectoires dans un anneau de 64 octets, non une « personnalité » ou une autonomie au sens fort. Les quatre environnements testés sont fortement contrastés (`3/4` de signal structuré, `1/4` de bruit) ; la frontière de signal-sur-bruit où l'individuation disparaît n'est pas encore balayée.

## Reproduction

```sh
gcc -std=c99 -O2 -Wall -Wextra -Werror -pedantic -Icore platforms/native/pass05_runner.c -o build/eve_pass05
python3 experiments/e4_pass05.py --runner build/eve_pass05 --out build/pass05
cmp build/pass05/summary.csv docs/reports/data/pass05/summary.csv
cmp build/pass05/analysis.json docs/reports/data/pass05/analysis.json
```

Sous Make : `make verify-pass05`.

## Clôture d'E4 et transition vers E5 (Symbiosis)

Avec **E0 (Genesis), E1 (Metabolism + SM83), E2 (Mycelium + ROM interactive SM83), E3 (Memory) et E4 (Individuation)** désormais tous caractérisés, vérifiés et documentés sur la lignée principale, **les prérequis E3/E4 exigés dans [E5_CHAMBRE_ECHO.md](../../missions/E5_CHAMBRE_ECHO.md#L5) sont levés** : on peut maintenant envisager l'articulation propre entre la branche `docs/e5-chambre-echo` (instrument de contingence et contrôle de rejeu exact) et le noyau E2/E4 de 64 octets pour **E5 (Symbiosis)** !
