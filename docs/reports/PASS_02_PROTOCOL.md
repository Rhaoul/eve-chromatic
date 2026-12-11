# E1 / PASS 02 — Metabolism : protocole avant campagne

Proposition de protocole à geler avant la première exécution de la campagne. Branche `exp/pass-02-metabolism` issue de `main` (`92d39cc`, clôture E0). Le témoin `core/eve.c` (E0) et les archives de PASS 01 / PASS 01b restent inchangés.

## Question expérimentale

Issue de la [feuille de route](../EXPERIMENTS.md) : **le système maintient-il un domaine viable actif sous ressources limitées, et récupère-t-il après perturbation ou privation, par rapport à un contrôle sans régulation métabolique ?**

PASS 01 et PASS 01b ont montré que le substrat E0 (`signal`, `charge`) ne produit que le verrouillage (`k ≤ 3`) ou l'extinction systématique au repos (`k ≥ 4`). PASS 02 introduit une réserve interne comptabilisée (`energy`) couplée à un réservoir externe fini dans l'environnement, afin de tester une homéostasie minimale en arithmétique entière 8/16 bits.

## Architecture et séparation des frontières

- **Noyau expérimental E1** (en banc natif d'abord, C99 strict sans heap ni flottants, pas encore dans `core/eve.c`) : chaque cellule `i ∈ 0..15` porte trois octets `(x_i, r_i, e_i) ∈ {0..255}³` :
  - `x_i` : signal (activité) ;
  - `r_i` : charge réfractaire (héritée d'E0, ancre `k = 4`, soit `-⌊r_i / 2⌋`) ;
  - `e_i` : réserve métabolique interne.
  L'état cellulaire occupe `48` octets (`52` octets avec le compteur `uint32_t tick`).
- **Environnement** (strictement hors du noyau) : maintient un réservoir local fini `pool[i] ∈ 0..POOL_MAX` (`POOL_MAX = 64`). À chaque tick, l'environnement fournit au noyau deux champs numériques bornés : le stimulus `u[i]` et la ressource disponible `f[i] = pool[i]`. Le noyau retourne le prélèvement effectif `uptake[i]` (`0 ≤ uptake[i] ≤ f[i]`), que l'environnement déduit immédiatement avant régénération. Aucune étiquette de source, de régime ou de récompense n'entre dans le noyau.
- **Portée métabolique** : conformément à [ARCHITECTURE.md](../ARCHITECTURE.md), `energy` est un coût logique simulé, non une mesure de consommation matérielle SM83.

## Comptabilité explicite des flux (égo comptable)

Toutes les transitions sont synchrones depuis l'état `(x, r, e)` du tick précédent, avec entiers bornés :

1. **Prélèvement actif (`uptake`)** :
   - Si `x_i == 0`, la cellule inactive ne prélève rien : `demand_i = 0`.
   - Sinon `demand_i = min(12, ⌊x_i / 16⌋ + 2)` (entre `2` et `12` unités/tick).
   - `uptake_i = min(demand_i, f_i, 255 - e_i)`.
   - `e_mid = e_i + uptake_i` (garanti dans `0..255`).
2. **Coût basal** :
   - `c_basal = min(e_mid, 2)`.
   - `e_avail = e_mid - c_basal`.
3. **Signal `x'_i` et plafond énergétique** :
   - Si `e_avail == 0`, `x'_i = 0` et `c_act = 0`.
   - Sinon, on calcule le drive selon la loi testée :
     ```text
     drive = floor((x_gauche + x_droite) / 2) + floor(x_i / 2) + u_i - 4 - inhib_i + meta_i
     raw_x = clip8(drive)
     ```
   - Le coût d'activité est `⌊x'_i / 16⌋` (`0..15`). Si `⌊raw_x / 16⌋ > e_avail`, le signal est plafonné au maximum payable : `x'_i = 16 * e_avail + 15`. Sinon `x'_i = raw_x`.
   - `c_act = ⌊x'_i / 16⌋`, garanti `≤ e_avail`.
4. **Mise à jour finale** :
   - `e'_i = e_avail - c_act`.
   - `r'_i = clip8(r_i - 8 + ⌊x'_i / 8⌋)` (sauf dans l'ablation `no-inhibit` où `r'_i = 0`).
5. **Environnement après transition** :
   - `pool_after = pool[i] - uptake_i`.
   - `regen_applied_i = min(regen_i, POOL_MAX - pool_after)`.
   - `pool'[i] = pool_after + regen_applied_i`.

### Identités de conservation exigées à chaque tick

Le banc vérifie à chaque tick et sur la trajectoire complète :
- **Conservation interne** : `Σ e_i(T) - Σ e_i(0) == Σ_t Σ_i uptake_i(t) - Σ_t Σ_i c_basal_i(t) - Σ_t Σ_i c_act_i(t)` (exacte, zéro perte par écrêtage).
- **Conservation externe** : `Σ pool_i(T) - Σ pool_i(0) == Σ_t Σ_i regen_applied_i(t) - Σ_t Σ_i uptake_i(t)`.

## Quatre lois comparées (à un facteur)

Toutes les lois partagent la même comptabilité exacte, le même plafond énergétique, les mêmes entrées et le même environnement :

| Loi | `inhib_i` | `meta_i` | Rôle expérimental |
|---|---|---|---|
| `regulated` | `⌊r_i / 2⌋` | `⌊e_avail / 8⌋` | Hypothèse principale : rétroaction métabolique proportionnelle à la réserve + inhibition réfractaire (`k = 4`) |
| `unregulated` | `⌊r_i / 2⌋` | `16` (constant) | Contrôle sans régulation métabolique : même drive tonique que `regulated` à `e = 128`, mais aveugle à la baisse de réserve |
| `no-metabolic-drive` | `⌊r_i / 2⌋` | `0` | Ablation E0 + comptabilité : vérifie que la loi PASS 01b `k = 4` seule s'éteint malgré les ressources |
| `no-inhibit` | `0` (`r' = 0`) | `⌊e_avail / 8⌋` | Ablation sans inhibition réfractaire : teste si la seule contrainte énergétique empêche l'emballement |

### Repère analytique

Dans la loi `r' = clip8(r - 8 + ⌊x' / 8⌋)`, la charge est à l'équilibre pour `x ∈ 64..71`. À `x = 64`, le coût total vaut `c_basal + c_act = 2 + 4 = 6` unités/tick et la demande vaut `min(12, 4 + 2) = 6` unités/tick. Un apport `regen = 6` correspond donc au point d'équilibre nominal ; `regen = 4` place le système sous contrainte de pénurie chronique ; `regen = 8` laisse une marge.

## Plan expérimental (19 cas × 4 lois = 76 trajectoires)

Durée fixée à **1 024 ticks** par trajectoire. Sauf mention contraire, état initial uniforme `(x = 64, r = 64, e = 128)` et `pool[i] = 32` (`POOL_MAX = 64`). Tirages pseudo-aléatoires via `xorshift32` sur graines inédites `301..308`.

| Groupe | Scénario | Graine | Régénération `regen` et perturbations `u` |
|---|---|---:|---|
| Contrôle négatif | `starved` | 1 | `pool_init = 0`, `regen = 0`, `u = 0` (toutes les lois doivent s'éteindre) |
| Régimes stationnaires | `steady-rich` | 1 | `regen = 8`, `u = 0` |
| | `steady-tight` | 1 | `regen = 6`, `u = 0` |
| | `steady-scarce` | 1 | `regen = 4`, `u = 0` |
| Famines transitoires | `famine-short` | 1 | `regen = 6`, coupé à `0` sur `257..320` (64 ticks), puis `6` |
| | `famine-long` | 1 | `regen = 6`, coupé à `0` sur `257..384` (128 ticks), puis `6` |
| | `famine-half` | 1 | `regen = 6`, coupé à `0` sur les cellules `0..7` uniquement sur `257..384` |
| Chocs sous contrainte (`regen = 6`) | `shock-single` | 1 | `u[0] = 128` au tick 257 |
| | `shock-all` | 1 | `u[0..15] = 128` au tick 257 |
| | `periodic-shock` | 1 | `u[0] = 128` tous les 32 ticks sur `257..737`, puis silence |
| | `random-shock` | `301..308` | Sur `257..768`, par cellule `i = 0..15`, avancer `xorshift32`, si `(rng & 31) == 0` poser `u[i] = 128`, puis récupération `769..1024` |
| Démarrage bas | `cold-start` | 1 | État initial `(x = 16, r = 0, e = 64)`, `regen = 6`, `u = 0` |

## Domaine viable opérationnel et métriques

Définition opérationnelle du **domaine viable `V`** au tick `t` (critère d'instrument E1, non une définition de la « vie ») :
- Activité non nulle : `Σ x_i(t) > 0` ;
- Non-verrouillage au plafond : `count(x_i(t) == 255) < 16` ;
- Réserve non épuisée : `Σ e_i(t) > 0`.

On consigne également un domaine strict `V_strict` (`0 < Σ x_i(t) < 4080`, `max_i x_i(t) < 255` et `min_i e_i(t) > 0`).

Mesures publiées par trajectoire :
- **Temps viable** : `viable_ticks` (ticks dans `V` sur `1..1024`), `strict_viable_ticks`, `first_exit_viable` (premier tick hors de `V`, vide si jamais sorti), `alive_at_end` (dans `V` au tick 1024), `extinct_tick` (premier tick à `Σ x_i == 0`).
- **Récupération après perturbation / famine** : sur `famine-*`, `shock-*`, `periodic-shock` et `random-shock`, mesurer si le système reste dans `V` pendant la fenêtre de récupération finale (`769..1024` ou après retour de `regen`), ainsi que l'écart moyen de `Σ x_i` et `Σ e_i` sur les 128 derniers ticks (`897..1024`) par rapport à `steady-tight`.
- **Comptabilité des flux** : `total_uptake`, `total_basal`, `total_act`, `total_regen`, `e_start`, `e_end`, `pool_start`, `pool_end`, `conservation_ok` (booléen d'identité exacte interne et externe).
- **Dynamique** : `mean_signal`, `mean_energy`, `min_energy`, `saturated_cell_ticks`, `distinct_states`, `trace_sha256`.

## Critères de vérification avant toute conclusion

1. **Intégrité comptable** : `conservation_ok == True` sur 76/76 trajectoires ; dans `starved`, les 4 lois doivent atteindre `Σ x_i == 0` avant le tick 1024.
2. **Parité indépendante** : un recalcul Python indépendant reproduit octet pour octet le binaire C99 sur les 76 trajectoires.
3. **Contraste principal attendu (falsifiable)** :
   - `no-metabolic-drive` s'éteint dans tous les régimes sans forçage permanent ;
   - comparer explicitement `regulated` vs `unregulated` sur `steady-scarce`, `famine-short`, `famine-long`, `famine-half` et `random-shock` (temps viable, survie en fin d'essai, réserve minimale). Si `regulated` ne surpasse pas `unregulated` ou s'éteint aussi en pénurie/famine, le résultat négatif sera consigné tel quel sans modifier les constantes sur ces graines.
