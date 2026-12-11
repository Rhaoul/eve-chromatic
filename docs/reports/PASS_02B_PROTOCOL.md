# E1 / PASS 02b — Homéostasie métabolique à gain neutre : protocole avant campagne

Proposition de protocole à geler avant la première exécution de la campagne. Branche `exp/pass-02-metabolism` (après le résultat négatif de [PASS 02](PASS_02_METABOLISM.md), commit `8e15c3e`). Le témoin `core/eve.c` (E0) et les archives de PASS 01, PASS 01b et PASS 02 restent inchangés.

## Question expérimentale

[PASS 02](PASS_02_METABOLISM.md) a montré que le couplage sur-critique `1,5x` d'E0 provoque un emballement énergétique qui détruit la réserve avant toute stabilisation. PASS 02b pose la question suivante :

**Sur un substrat diffusif à gain sous-critique (sans emballement intrinsèque) muni de la même comptabilité exacte des flux, une rétroaction métabolique couplée à la réserve permet-elle de maintenir un domaine viable actif avec réserve tampon (`e > 0`), d'élargir la survie sous pénurie et famine, et de récupérer après choc, comparée à un contrôle sans régulation ?**

## Substrat et comptabilité explicite des flux

Même architecture que PASS 02 : 16 cellules `(x_i, r_i, e_i) ∈ {0..255}³` (48 octets + `uint32_t tick`), environnement externe à réservoir local fini `pool[i] ∈ 0..POOL_MAX` (`POOL_MAX = 64`), aucune étiquette de source dans le noyau.

À chaque tick (mise à jour synchrone depuis l'état précédent) :

1. **Prélèvement actif (`uptake`)** :
   - Si `x_i == 0`, `demand_i = 0` (une cellule éteinte ne prélève rien).
   - Sinon `demand_i = min(12, ⌊x_i / 16⌋ + 4)` : une cellule active peut prélever jusqu'à `+2` unités au-dessus de sa propre consommation (`2 + ⌊x_i / 16⌋`), ce qui rend possible la reconstitution d'une réserve après famine lorsque `pool[i]` est disponible.
   - `uptake_i = min(demand_i, pool[i], 255 - e_i)`, `e_mid = e_i + uptake_i`.
2. **Coût basal** :
   - `c_basal = min(e_mid, 2)`, `e_avail = e_mid - c_basal`.
3. **Signal `x'_i` à gain sous-critique et plafond énergétique** :
   - Si `e_avail == 0`, `x'_i = 0` et `c_act = 0`.
   - Sinon :
     ```text
     diffuse = floor((x_gauche + x_droite + 2 * x_i) / 4)
     drive   = diffuse - floor(x_i / 4) + u_i - 4 - inhib_i + meta_i
     raw_x   = clip8(drive)
     ```
   - Plafond énergétique identique à PASS 02 : si `⌊raw_x / 16⌋ > e_avail`, `x'_i = 16 * e_avail + 15`, sinon `x'_i = raw_x`.
   - `c_act = ⌊x'_i / 16⌋` (`≤ e_avail`).
4. **Mise à jour finale et environnement** :
   - `e'_i = e_avail - c_act` (conservation interne exacte : `e'_i - e_i == uptake_i - c_basal - c_act`).
   - `r'_i = clip8(r_i - 8 + ⌊x'_i / 8⌋)` dans `regulated-inhibit`, sinon `0`.
   - `pool_after = pool[i] - uptake_i`, `regen_applied_i = min(regen_i, POOL_MAX - pool_after)`, `pool'[i] = pool_after + regen_applied_i`.

## Quatre lois comparées (à un facteur)

| Loi | `inhib_i` | `meta_i` | Rôle expérimental |
|---|---|---|---|
| `regulated` | `0` (`r' = 0`) | `⌊e_avail / 8⌋ + 4` | Hypothèse principale : régulation métabolique proportionnelle à `e_avail` |
| `regulated-inhibit` | `⌊r_i / 4⌋` | `⌊e_avail / 8⌋ + 4` | Variante avec charge réfractaire E0 (`k = 2`) comme frein au-dessus de `x ≈ 71` |
| `unregulated` | `0` (`r' = 0`) | `20` (constant) | Contrôle sans régulation : même drive que `regulated` à `e_avail = 128`, mais aveugle à la baisse de réserve |
| `no-metabolic-drive` | `0` (`r' = 0`) | `0` | Contrôle d'extinction passive : vérifie que le substrat seul s'éteint malgré les ressources |

### Repère analytique

En silence uniforme (`u = 0`, `inhib = 0`), `x' = clip8(x - ⌊x / 4⌋ + meta - 4)`. Le point fixe stable vérifie `⌊x* / 4⌋ ≈ meta - 4`, soit pour `regulated` : **`x* ≈ 4 · ⌊e_avail / 8⌋`** (gain de boucle `3/4`, sans emballement) :

- À `e = 192` : `x* ≈ 96`, `cost = 8` (équilibre `steady-rich`).
- À `e = 128` : `x* ≈ 64`, `cost = 6` (équilibre `steady-tight`).
- À `e = 64` : `x* ≈ 32`, `cost = 4` (équilibre `steady-scarce`).
- À `e = 32` : `x* ≈ 16`, `cost = 3` (équilibre `steady-minimal`).
- À `e ∈ 8..31` : `x* ∈ 4..12`, `c_act = 0`, `cost = 2` (mode basal minimal).

## Plan expérimental (20 cas × 4 lois = 80 trajectoires)

Durée fixée à **1 024 ticks**. Sauf mention contraire, état initial uniforme `(x = 64, r = 0, e = 128)` et `pool[i] = 32`.

| Groupe | Scénario | Graine | Régénération `regen` et perturbations `u` |
|---|---|---:|---|
| Contrôle négatif | `starved` | 1 | `pool_init = 0`, `regen = 0`, `u = 0` |
| Régimes stationnaires | `steady-rich` | 1 | `regen = 8`, `u = 0` |
| | `steady-tight` | 1 | `regen = 6`, `u = 0` |
| | `steady-scarce` | 1 | `regen = 4`, `u = 0` |
| | `steady-minimal` | 1 | `regen = 3`, `u = 0` |
| Enveloppe de famines | `famine-32` | 1 | `regen = 6`, coupé à `0` sur `257..288` (32 ticks), puis `6` |
| | `famine-64` | 1 | `regen = 6`, coupé à `0` sur `257..320` (64 ticks), puis `6` |
| | `famine-128` | 1 | `regen = 6`, coupé à `0` sur `257..384` (128 ticks), puis `6` |
| | `famine-half-64` | 1 | `regen = 6`, coupé à `0` sur cellules `0..7` uniquement sur `257..320` |
| Chocs sous contrainte (`regen = 6`) | `shock-single` | 1 | `u[0] = 128` au tick 257 |
| | `shock-all` | 1 | `u[0..15] = 128` au tick 257 |
| | `periodic-shock` | 1 | `u[0] = 128` tous les 32 ticks sur `257..737`, puis silence |
| | `random-shock` | `301..308` | Sur `257..768`, par cellule `i = 0..15`, avancer `xorshift32`, si `(rng & 31) == 0` poser `u[i] = 128`, puis récupération `769..1024` |
| Démarrage bas | `cold-start` | 1 | État initial `(x = 16, r = 0, e = 64)`, `regen = 6`, `u = 0` |

## Domaine viable, métriques et critères de vérification

Mêmes définitions que PASS 02 (`V` : `Σ x > 0`, `count(x == 255) < 16`, `Σ e > 0` ; `V_strict` : `max(x) < 255` et `min(e) > 0`), mêmes métriques (`viable_ticks`, `strict_viable_ticks`, `alive_at_end`, `extinct_tick`, `min_energy`, écarts de récupération sur `897..1024` contre `steady-tight`, comptabilité complète des flux).

1. **Intégrité et parité** : `conservation_ok == 1` sur `80 / 80` essais ; parité bit à bit C99 / Python sur les `80` trajectoires (`11 801 600` octets décompressés) ; extinction de `starved` sur `4 / 4` lois et de `no-metabolic-drive` sur tous les régimes sans forçage permanent.
2. **Contrastes prévus (falsifiables)** :
   - Sur `steady-rich`, `steady-tight`, `steady-scarce` et `steady-minimal` : `regulated` maintient-il `V_strict` sur `1 024 / 1 024` ticks avec réserve tampon `min_energy > 0`, alors que `unregulated` épuise `e` en pénurie (`steady-scarce`, `steady-minimal`) ?
   - Sur l'enveloppe de famines (`famine-32`, `famine-64`, `famine-128`, `famine-half-64`) : `regulated` survit-il et reconstitue-t-il sa réserve (`delta_tail_sum_e` proche de `0`) là où `unregulated` sort de `V` ou s'éteint ?
   - Sur les chocs (`shock-all`, `periodic-shock`, `random-shock`) : quel est l'effet propre de `regulated-inhibit` par rapport à `regulated` (freinage des pics de dépense vs perte éventuelle en régime riche) ?

Tout échec ou comportement inattendu sera consigné sans modifier les constantes sur ces essais.
