# E3 / PASS 04 — Memory : rétention structurale, mémoire métabolique lente et limites du rappel aveugle

12 décembre 2026 · Branche `exp/pass-04-memory` issue de `main` (`d2d378e`) · Protocole figé dans `fa2284d`

## Question et hypothèse

Suite de la validation SM83 d'E2 ([PASS 03 GBC](PASS_03_GBC.md)) : **le passé modifie-t-il durablement une réponse future sur une même épreuve finale après 256 ticks de latence (silence, famine ou bruit interférent), et cet effet disparaît-il sous les deux contrôles exigés (`reset` et `frozen`) ?**

## Environnement, contrôles et reproductibilité

- **Compilateur et outils** : `gcc.exe (Rev5, Built by MSYS2 project) 16.1.0` (`-std=c99 -O2 -Wall -Wextra -Werror -pedantic`), `Python 3.12.9` sous Windows x86-64.
- **Portée des validations** : conçu, compilé en C99 natif et vérifié par recalcul Python indépendant. Non compilé ni émulé sur SM83 dans cette passe. Le témoin `core/eve.c` (E0) reste inchangé.
- **Contrôles validés** :
  1. **Intégrité comptable** : `conservation_ok == 1` sur **300 / 300 trajectoires** (Phases 1, 2 et 3).
  2. **Parité C99 / Python** : concordance octet pour octet sur **2 467 200 octets** (SHA-256 `8771913f05aee8759aaf14f8ad1eadf382ff81d84758069ab5152e129a27521b`).
  3. **Contrôle `reset`** : `D_L1 == 0` exactement sur **60 / 60 comparaisons appariées** (zéro fuite d'histoire après remise à zéro).

[Protocole figé](PASS_04_PROTOCOL.md) · [Synthèse trajectoires](data/pass04/summary.csv) · [Comparaisons appariées](data/pass04/pairs.csv) · [Traces binaires](data/pass04/traces.bin.gz) · [Runner C99](../../platforms/native/pass04_runner.c) · [Banc Python](../../experiments/e3_pass04.py)

## Résultats

### 1. Rétention structurale `D_W` et divergence de réponse future `D_L1` (`final-pulse0`)

| Paire | Latence (`513..768`) | `D_W(512)` | `D_W(768)` (`memory`) | `D_L1` (`memory`) | `D_L1` (`frozen`) | `D_L1` (`reset`) |
|---|---|---:|---:|---:|---:|---:|
| `cw-vs-ccw` | `lat-silence` | 766 | **756** (98,7 %) | **1 250** (`±501`) | 38 (`±19`) | 0 |
| | `lat-famine` | 766 | **768** (100 %) | **814** (`∓55`) | 684 (`±154`) | 0 |
| | `lat-noise` (8 graines) | 766 | **749..759** (98–99 %) | **1 042..1 526** (moy. **1 302,0**) | 0..357 (moy. 136,5) | 0 |
| `src0-vs-src4` | `lat-silence` | 172 | **172** (100 %) | **536** | 467 | 0 |
| | `lat-famine` | 172 | **272** (158 %) | **1 672** | 648 | 0 |
| | `lat-noise` (8 graines) | 172 | **152..174** (88–101 %) | **491..910** (moy. **652,6**) | 275..616 (moy. 446,8) | 0 |
| `src0-vs-steady` | `lat-silence` | 90 | **90** (100 %) | **790** | 703 | 0 |
| | `lat-famine` | 90 | **136** (151 %) | **1 266** | 880 | 0 |
| | `lat-noise` (8 graines) | 90 | **97..110** (108–122 %) | **498..670** (moy. **593,9**) | 229..670 (moy. 481,9) | 0 |

Les mêmes contrastes se confirment sur `final-pulse4` (ex. `cw-vs-ccw` : `memory` `1 546` vs `frozen` `144` en `lat-silence`, et moy. `1 315,6` vs `226,0` en `lat-noise` ; `src0-vs-src4` en `lat-noise` : `arc4_diff > 0` sur **8 / 8 graines** dans `memory`, `+8..+117`, contre `−48..+186` dans `frozen`).

### 2. Deux canaux de mémoire distincts mis en évidence par `frozen`

1. **Mémoire structurale (`w_L`) très persistante** : les poids appris en Phase 1 survivent à 256 ticks de silence (`98,7–100 %`), à une famine de 32 ticks (`100–158 %`, la crise métabolique amplifiant même les asymétries spatiales) et à 256 ticks de bruit isotrope interférent (`88–122 %`). Sur `cw-vs-ccw`, cette mémoire multiplie la divergence de réponse future `D_L1` par **33×** après silence (`1 250` vs `38`) et par **9,5×** après bruit (`1 302,0` vs `136,5`) par rapport à `frozen`.
2. **Mémoire métabolique lente (`e_i`) révélée par le contrôle `frozen`** : même lorsque les poids sont gelés à `32` dès le tick 1, `frozen` conserve une divergence non nulle après 256 ticks de silence sur `src0-vs-src4` (`D_L1 = 467`) et `src0-vs-steady` (`D_L1 = 703`). En l'absence de diffusion latérale d'énergie, les écarts locaux de réserve `e_i` créés pendant Phase 1 persistent longtemps au repos. Sans le contrôle `frozen`, cette mémoire métabolique aurait été attribuée à tort aux seuls poids `w_L`.

### 3. Résultat négatif sur le rappel aveugle par signe d'asymétrie brut (`A_0`)

Sur `cw-vs-ccw` (`final-pulse0`), la règle de rappel aveugle pré-enregistrée (`A_0 > 0` pour `wave-cw`, `A_0 < 0` pour `wave-ccw`) :
- réussit exactement après `lat-silence` (`asymA = +501`, `asymB = −501`) ;
- **s'inverse** après `lat-famine` (`asymA = −55`, `asymB = +55` alors que `D_W = 768`) ;
- **échoue au niveau du hasard** après `lat-noise` : **7 / 8 CW et 1 / 8 CCW (8 / 16)**, identique à `reset` (`8 / 16`) et inférieur à `frozen` (`10 / 16`).

**Explication mécanique** : le cumul brut `A_0 = Σ_{1..7} x_i - Σ_{9..15} x_i` inclut le niveau de base métabolique de chaque demi-anneau (`x* ≈ 4·⌊e/8⌋`). Sous bruit ou famine, l'hétérogénéité résiduelle des réserves `e_i` entre les deux moitiés de l'anneau déplace la ligne de base davantage que l'asymétrie directionnelle induite par l'impulsion sonde. Un rappel robuste en environnement bruité exigerait donc une mesure **relative à la ligne de base pré-sonde** (écart au signal juste avant le tick 769), à tester dans une passe séparée sans modifier la règle pré-enregistrée de PASS 04.

## Limites et interprétation

- **Ce qui est établi** : le passé modifie durablement et reproductiblement la réponse future à une même épreuve finale après 256 ticks de latence (silence, famine, bruit) ; la remise à zéro annule exactement l'effet (`0/60`) ; et le contrôle `frozen` isole une contribution propre majeure des poids `w_L` (`9,5×` à `33×` sur `cw-vs-ccw`, `2,6×` sous famine sur `src0-vs-src4`) tout en révélant une mémoire métabolique lente portée par `e_i`.
- **Ce qui n'est pas établi** : le rappel aveugle par signe brut `A_0` échoue sous bruit (`8/16`) et famine ; la capacité (combien d'histoires distinctes coexistent) et la réécriture (apprentissage séquentiel A puis B) ne sont pas encore testées.

## Reproduction

```sh
gcc -std=c99 -O2 -Wall -Wextra -Werror -pedantic -Icore platforms/native/pass04_runner.c -o build/eve_pass04
python3 experiments/e3_pass04.py --runner build/eve_pass04 --out build/pass04
cmp build/pass04/summary.csv docs/reports/data/pass04/summary.csv
cmp build/pass04/pairs.csv docs/reports/data/pass04/pairs.csv
```

Sous Make : `make verify-pass04`.

## Prochaine expérience (E4 — Individuation)

E3 (Memory) est caractérisé avec ses deux canaux de persistance (`w_L` et `e_i`) et sa limite de rappel brut sous bruit. La suite directe sur la feuille de route ([EXPERIMENTS.md](../EXPERIMENTS.md)) est **PASS 05 / E4 — Individuation** : partir du **même état initial**, exposer des répliques à des histoires distinctes (et des graines distinctes au sein d'une même histoire), puis les soumettre à un **test commun** en séparant proprement l'effet du hasard (variance intra-histoire) de l'effet de l'histoire (variance inter-histoires).
