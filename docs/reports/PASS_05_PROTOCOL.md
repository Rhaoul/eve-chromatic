# E4 / PASS 05 — Individuation : protocole avant campagne

Proposition de protocole à geler avant la première exécution de la campagne. Branche `exp/pass-05-individuation` issue de `main` (`bdbe47e`, E0–E3 validés). Le témoin `core/eve.c` et les archives de PASS 01 à PASS 04 restent inchangés.

## Question expérimentale

Issue de la [feuille de route](../EXPERIMENTS.md) : **à partir d'un même état initial, des histoires d'expérience distinctes font-elles émerger des trajectoires individuelles persistantes sur un test commun, et l'effet de l'histoire dépasse-t-il la variance due au hasard (intra-histoire) par rapport à un contrôle à poids gelés ?**

PASS 05 capitalise directement sur l'enseignement de [PASS 04](PASS_04_MEMORY.md) : il mesure à la fois la réponse brute et la **réponse relative à la ligne de base pré-sonde** (`Δx`), afin de distinguer la signature structurale (`w_L`) de la mémoire métabolique lente (`e_i`).

## Protocole en trois phases (64 trajectoires continues de 896 ticks)

Substrat E2 identique à PASS 03 / PASS 04 (`regulated-inhibit` + plasticité `w_L + w_R = 64`, `regen = 6`). Tous les individus partent du **même état initial exact** `(x = 64, r = 0, e = 128, w_L = 32, pool = 32)`.

### Deux bras comparés

- **`plastic`** : plasticité locale active en Phase 1 et Phase 2, gelée en Phase 3 (`32` individus = `4` histoires × `8` répliques).
- **`frozen`** : poids gelés à `w_L = 32` dès le tick 1, sans remise à zéro de `(x, r, e, pool)` (`32` individus appariés sur les mêmes graines et champs d'entrée).

### Phase 1 — Quatre histoires stochastiques appariées en budget (ticks `1..512`)

8 répliques indépendantes par histoire (graines inédites `601..608` pour `xorshift32`). Chaque individu reçoit **exactement 128 impulsions d'amplitude 128** (une tous les 4 ticks, `(t - 1) mod 4 == 0`), garantissant des statistiques marginales de fréquence et d'amplitude strictement identiques :

| Histoire | Règle de tirage de la cellule excitée (à chaque événement `1..128`) |
|---|---|
| `env-cw` | Curseur initial `pos = rng & 15`. À chaque événement : tirer `r = xorshift32`. Avec prob. `3/4` (`(r & 3) != 0`), `pos = (pos + 1) & 15` ; sinon saut aléatoire `pos = (r >> 4) & 15`. |
| `env-ccw` | Miroir exact : avec prob. `3/4`, `pos = (pos + 15) & 15` ; sinon saut aléatoire `pos = (r >> 4) & 15`. |
| `env-hotspot0` | Tirer `r = xorshift32`. Avec prob. `3/4` (`(r & 3) != 0`), choisir dans `{0, 0, 15, 1}` selon `(r >> 2) & 3` ; sinon uniforme `(r >> 4) & 15`. |
| `env-hotspot8` | Même loi décalée de 8 cellules : avec prob. `3/4`, choisir dans `{8, 8, 7, 9}` ; sinon uniforme `(r >> 4) & 15`. |

Les tirages aléatoires propres à chaque graine (`601..608`) créent une vraie **variance intra-histoire (hasard)** au sein de chaque environnement.

### Phase 2 — Latence commune (ticks `513..768`, 256 ticks de silence)

Silence complet (`u = 0`, `regen = 6`) pour tous les 64 individus, sans aucune étiquette.

### Phase 3 — Test commun standardisé (ticks `769..896`, poids gelés)

Tous les individus reçoivent exactement la même batterie de **4 impulsions sondes** d'amplitude `128` :
- tick `769` : cellule `0` ;
- tick `801` : cellule `4` ;
- tick `833` : cellule `8` ;
- tick `865` : cellule `12`.

## Mesures d'individuation (séparation hasard vs histoire)

Sur les 4 fenêtres de 16 ticks suivant chaque sonde (`[769..784]`, `[801..816]`, `[833..848]`, `[865..880]`, soit `4 × 16 × 16 = 1 024` valeurs observables par individu, **sans accès aux poids `w_L`**) :

1. **Distances comportementales entre paires d'individus `(a, b)`** :
   - `D_raw(a, b)` : distance L1 sur les signaux bruts `x_i(t)` ;
   - `D_rel(a, b)` : distance L1 sur les **réponses relatives à la ligne de base pré-sonde** `Δx_i(t) = x_i(t) - x_i(t_sonde - 1)` ;
   - `D_W(a, b)` : distance L1 structurale sur les poids `w_L(768)` (diagnostic interne séparé de la classification comportementale).
2. **Séparation inter-histoires vs intra-histoire (hasard)** :
   - Sur les `32` individus d'un bras (`496` paires : `112` paires **intra-histoire** et `384` paires **inter-histoires**), calculer les moyennes `mean_inter`, `mean_intra` et le ratio **`sep_ratio = mean_inter / mean_intra`** (pour `D_rel`, `D_raw` et `D_W`).
   - Test de permutation déterministe (`1 000` permutations des étiquettes d'histoire sur les 32 individus, graine fixe `700`) : calculer la p-valeur empirique `p_perm` pour `sep_ratio(D_rel)`.
3. **Classification comportementale aveugle (LOO-1NN sur `D_rel`)** :
   - Pour chacun des 32 individus, prédire son histoire par l'étiquette de son plus proche voisin selon `D_rel` seul (chance = `25 %`, soit `8 / 32`). Publier la matrice de confusion `4 × 4` pour `plastic` et `frozen`.

## Vérifications et critères avant conclusion

1. **Intégrité et parité** : `conservation_ok == 1` sur `64 / 64` trajectoires ; budget exact de `128` impulsions par individu en Phase 1 ; parité bit à bit C99 / Python sur les `64` trajectoires.
2. **Critères d'individuation structurale (figés avant mesure)** :
   - En `plastic`, exiger `sep_ratio(D_rel) > 1,5`, `p_perm < 0,01`, exactitude LOO-1NN sur `D_rel` **≥ 24 / 32 (75 %)**, et `sep_ratio(D_rel)` strictement supérieur à celui de `frozen`.
   - Tout résultat négatif ou confusion entre paires d'histoires (ex. `env-hotspot0` vs `env-hotspot8` ou résidu métabolique dans `frozen`) sera consigné sans modifier les lois ni les seuils.
