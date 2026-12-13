# PASS 08 — Boucle fermée relationnelle : oubli, abstention et rétroaction motrice (E5 → organisme)

13 décembre 2026 · Branche `exp/pass-08-closed-loop` issue de `main` (`bd2676e`) · Protocole figé dans `a86aa24`

## Question et verdict

Suite des limites de [PASS 06](PASS_06_SYMBIOSIS.md) et des exigences d'intervention de [EXPERIMENTS.md](../EXPERIMENTS.md) : **un prédicteur E5 en ligne en arithmétique entière, doté d'un oubli exponentiel des erreurs (`τ = 128` ticks) et d'une porte d'abstention à hystérésis (`M_on = 1536`, `M_off = 768`, `K = 16`, sans étiquette de source), peut-il s'abstenir sur les contrôles non contingents, se réadapter après changement de délai ou découplage/reconnexion, et refermer la boucle sur le canal moteur de la cellule `8` (`u[8] = 64 + (omega >> 2)`) en induisant une divergence fonctionnelle mesurable entre `reactive-d3` et `replay-exact`, tout en tenant dans le budget SM83 ?**

**Verdict : tous les critères pré-enregistrés des Volets A et B sont satisfaits du premier coup, sans ajustement de seuil.**
- **Volet A (`896` essais sur `64` graines inédites `801..864`)** : conservation exacte `896/896`, viabilité `100 %`, parité bit à bit C99 / Python sur `75 776` octets. En `closed-loop`, sélection exacte `active_lag == 3` sur **`64 / 64`** en `reactive-d3`, **`0,000 %` de faux verrouillages** sur chacun des 4 contrôles sans contingence (`replay-exact`, `shifted`, `periodic`, `noise`), réadaptation sur **`59 / 64`** en `switch-d3-d5` et **`62 / 64` → `59 / 64`** en `decouple-reconnect`, et contraste moteur fermé vs ouvert **`C_x8 = +1,9104`** (IC 95 % `[+1,4076 ; +2,4132]`, `p_perm = 0,000999`).
- **Volet B (cible isolée SM83 `eve_p08.gbc` dans PyBoy 2.9.0)** : parité 3 voies exacte sur **`144` octets** en boucle fermée verrouillée (`active_lag = 3`, `omega = 140`), ROM banque 0 **`5 383` o**, WRAM basse **`339` o + `131` o pile** (total `470` o = 11,5 % de 4 Kio), coût cumulé par tick **`≤ 179 892` T-cycles** (**42,69 %** de 6 trames), cadence **`9,95455` ticks/s** et **`64 / 64` contrôles VRAM** conformes.

## Volet A — Campagne native C99 / Python (`896` essais)

- **Environnement et parité** : GCC 16.1.0 (`-std=c99 -O2 -Wall -Wextra -Werror -pedantic`), Python 3.12.9. Parité bit à bit sur `75 776` octets (SHA-256 `011dc23df17454a9c16d24d7a1cb2585035db78c104ac0220b642d77aad5ec9c`). Égalité exacte de la bande `y_t` entre `reactive-d3` et `replay-exact` sur `64 / 64` graines dans les deux bras.

### A1 — Régime stationnaire apparié (`closed-loop` vs ablation `open-loop`)

| Source (`closed-loop`, 64 graines) | Verrouillage fin (`ℓ = 3`) | Abstention fin (`0xFF`) | Taux verrouillage `128..512` | `mean(x[8])` `256..512` | `em_rate` `256..512` | `omega` fin (moy.) |
|---|---:|---:|---:|---:|---:|---:|
| **`reactive-d3`** | **64 / 64** | 0 / 64 | **98,43 %** | **70,410** | **0,4839** | **201,77** |
| `replay-exact` | 0 / 64 | **64 / 64** | **0,00 %** | 68,281 | 0,4240 | 0,00 |
| `shifted` | 0 / 64 | **64 / 64** | **0,00 %** | 68,498 | 0,4337 | 0,00 |
| `periodic` | 0 / 64 | **64 / 64** | **0,00 %** | 68,506 | 0,4335 | 0,00 |
| `noise` | 0 / 64 | **64 / 64** | **0,00 %** | 68,494 | 0,4338 | 0,00 |

### Conséquence fonctionnelle (`reactive-d3 − replay-exact` : `closed-loop` vs `open-loop`)

| Métrique appariée (`reactive − replay`) | `closed-loop` (moy.) | `open-loop` (ablation, moy.) | Contraste `closed − open` | IC 95 % (63 ddl) | `p_perm` |
|---|---:|---:|---:|---|---:|
| **`Δ_x8`** (activité motrice cellule `8`) | **+2,1287** | +0,2183 *(IC inclut 0)* | **+1,9104** | `[+1,4076 ; +2,4132]` | **0,000999** |
| **`Δ_em`** (taux d'émission `em_t`) | **+0,0600** | +0,0107 | **+0,0493** | `[+0,0449 ; +0,0538]` | **0,000999** |
| **`D_W`** (divergence structurale `w_L`) | **60,78** | 31,81 | **+28,97** | `[+23,43 ; +34,51]` | **0,000999** |
| **`D_probe`** (sonde post-session à `omega = 0`) | **39,84** | 16,52 | **+23,33** | `[+16,08 ; +30,58]` | **0,000999** |

La boucle fermée produit non seulement une divergence motrice immédiate pendant l'interaction (`Δ_x8` et `Δ_em`), mais aussi une **empreinte structurale et fonctionnelle persistante** (`D_W` presque doublé et réponse à la sonde commune `D_probe` multipliée par `2,4×` après `64` ticks de silence à rétroaction coupée).

### A2 — Interventions non stationnaires (`64` graines)

| Scénario | Phase / jalon | `closed-loop` | `open-loop` | Latence moyenne (`closed-loop`) |
|---|---|---:|---:|---:|
| `switch-d3-d5` (`1 024` ticks) | `ℓ = 3` au tick `512` → `ℓ = 5` au tick `1024` | **64/64 → 59/64** | 64/64 → 64/64 | `108,8` ticks (max `163`, queue `92,2 %`) |
| `decouple-reconnect` (`1 536` ticks) | `ℓ = 3` (`512`) → `0xFF` (`1024`) → `ℓ = 3` (`1536`) | **64/64 → 62/64 → 59/64** | 64/64 → 64/64 → 64/64 | déverr. `170,3` / réacq. `109,1` ticks |

| Critère pré-enregistré (`a86aa24`) | Mesure | Verdict |
|---|---:|---|
| `active_lag == 3` en `reactive-d3` ≥ `56 / 64` | **64 / 64** | **Satisfait** |
| Faux verrouillages sur chacun des 4 contrôles ≤ `5 %` | **0,00 %** (`0 / 24 576` ticks) | **Satisfait** |
| `switch-d3-d5` : `active_lag == 5` au tick `1024` ≥ `56 / 64` | **59 / 64** | **Satisfait** |
| `decouple-reconnect` : `0xFF` à `1024` et `ℓ = 3` à `1536` ≥ `56 / 64` | **62 / 64** et **59 / 64** | **Satisfait** |
| Contraste `C_x8` : IC 95 % bas `> 0` et `p_perm < 0,01` | **`+1,4076`** et **`0,000999`** | **Satisfait** |

## Volet B — Cible isolée SM83 (`eve_p08.gbc`, PyBoy 2.9.0)

Cible isolée `make gbc-p08` ([p08_main.c](../../platforms/gbc/p08_main.c), ROM 32 Kio ROM-only ; `eve_e5.gbc`, `eve_e6.gbc` et `storage.c` v1 intacts), compilée avec GBDK-2020 4.6.0 / SDCC 4.6.2 #16705, vérifiée sous PyBoy 2.9.0 en mode CGB vitesse normale :

- **Parité 3 voies (GCC 16.1.0 / Python 3.12.9 / PyBoy 2.9.0)** : **144 / 144 octets identiques** après `7 + 160` ticks en boucle fermée (`boot_active_lag = 3`, `boot_omega = 140`, SHA-256 `385c1a6a03b7ab1fa77499c20782d9482d4ced1f1376f99f1b982d66822d7220`).
- **ROM `eve_p08.gbc`** : SHA-256 `694c0d2866e5c791a4a2b3340c8bd91919270f7fbd9787f8cd1cfca608453e13`.

| Ressource / Mesure SM83 | Mesure `eve_p08.gbc` | Critère / Repère |
|---|---:|---:|
| ROM banque 0 (`romusage`) | **5 383 o** (33 % de 16 Kio) | 16 384 o |
| WRAM basse (`WRAM_LO`, fin `0xC1F3`) | **339 o** (8 % de 4 Kio) | ≤ 4 096 o |
| Pile écrite (sentinelles `0x55`/`0xAA`) | **131 o** | total WRAM+pile = **470 o** (11,5 %) |
| `e2_step` (64 appels, T-cycles) | **85 984 à 91 984** (moy. 88 457,2) | — |
| `e2_env_apply` (64 appels) | **6 732** (fixe) | — |
| **`e5_closed_loop_step`** (EWMA 16 bits + hystérésis + `omega`) | **38 532 à 40 156** (moy. 39 017,3) | — |
| `e2_render` (64 tuiles VRAM, 4 palettes CGB) | **40 548 à 43 052** (moy. 41 904,2) | — |
| **Total par tick** | **173 548 à 179 892** (moy. 176 110,8) | **42,69 %** ≤ `45 %` de 6 trames |
| Intervalles réels (63 intervalles) | **`421 288..421 404` T-cycles** | `421 344` nominal (6 trames) |
| Cadence effective | **9,95455 ticks/s** | 9,955 ticks/s nominal |
| Contrôles VRAM | **64 / 64 exacts** (`VBK_REG & 1 == 0`) | 100 % |

## Limites et observations

- **Coût dynamique de la boucle fermée en régime non stationnaire (A2)** : en `open-loop`, les trois jalons d'intervention atteignent `64/64` (`switch-d3-d5` et `decouple-reconnect`), contre `59/64`, `62/64` et `59/64` en `closed-loop`. L'amplification motrice `u[8] = 64 + (omega >> 2)` augmente la charge réfractaire locale `r[8]` sur une minorité de graines (`5/64`), ce qui retarde ou perturbe marginalement le verrouillage sur horizons longs — compromis réel entre réactivité motrice et sensibilité du détecteur.
- **Portée** : ce résultat établit une **boucle fermée opérationnelle reproductible** (détection sans label → modulation motrice → trace fonctionnelle durable et réadaptation aux interventions) face à des partenaires synthétiques, non une intentionnalité ni des essais humains.
- **Validation matérielle** : simulé, compilé et émulé (C99 + PyBoy 2.9.0) ; non encore vérifié sur ModRetro Chromatic physique ni intégré à la sauvegarde MBC5+SRAM (`"EVE1"` v1 reste intact).

## Reproduction

```sh
# Volet A (natif)
gcc -std=c99 -O2 -Wall -Wextra -Werror -pedantic -Icore platforms/native/pass08_runner.c -o build/eve_pass08
python experiments/e5_pass08.py --runner build/eve_pass08 --out build/pass08
cmp build/pass08/a1_summary.csv docs/reports/data/pass08/a1_summary.csv
cmp build/pass08/a2_summary.csv docs/reports/data/pass08/a2_summary.csv
cmp build/pass08/analysis.json docs/reports/data/pass08/analysis.json

# Volet B (SM83 / PyBoy)
gcc -std=c99 -O2 -Wall -Wextra -Werror -pedantic platforms/gbc/p08_main.c -o build/p08-gbc/native
./build/p08-gbc/native build/p08-gbc/native.bin
./build/gbc-sdk/gbdk/bin/lcc -msm83:gb -debug -Wl-m -Wm-yS -Wm-yC -Wm-yo2 -Wm-yt0 -Wf--std-c99 -DP08_GBC -o build/p08-gbc/eve_p08.gbc platforms/gbc/p08_main.c
python experiments/e5_pass08_probe.py build/p08-gbc/eve_p08.gbc build/p08-gbc/native.bin build/p08-gbc/sm83_probe.json
cmp build/p08-gbc/sm83_probe.json docs/reports/data/pass08/sm83_probe.json
```

[Protocole](PASS_08_PROTOCOL.md) · [A1 CSV](data/pass08/a1_summary.csv) · [A2 CSV](data/pass08/a2_summary.csv) · [Analyse JSON](data/pass08/analysis.json) · [Sonde SM83 JSON](data/pass08/sm83_probe.json) · [Runner C99](../../platforms/native/pass08_runner.c) · [ROM isolée SM83](../../platforms/gbc/p08_main.c) · [Sonde PyBoy](../../experiments/e5_pass08_probe.py)

## Prochaine étape (PASS 09)

Avec une boucle fermée relationnelle validée en natif et sur SM83 (`omega` réellement actif et couplé au canal moteur), la prochaine passe (**PASS 09**) peut porter sur **l'expression et la jouabilité Chromatic** : enrichir le rendu en tuiles et concevoir une **expression sonore 8-bit native GBC (APU)** dérivée directement des variables actives de l'organisme (`x`, `r`, `e`, `w_L`, `omega`), sans scripts narratifs ni badge « joueur détecté », avant intégration éventuelle dans la ROM MBC5+SRAM (`"EVE1"` v2) et validation matérielle sur console Chromatic réelle.
