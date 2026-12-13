# PASS 08 — Boucle fermée relationnelle : oubli, abstention et rétroaction motrice (E5 → organisme)

Protocole pré-enregistré et gelé avant toute exécution de campagne. Branche `exp/pass-08-closed-loop` issue de `main` (`bd2676e`). Le témoin `core/eve.c`, la ROM PASS 01, les ROMs `eve_e2.gbc` / `eve_e5.gbc` / `eve_e6.gbc`, le module `platforms/gbc/storage.c` (`"EVE1"` v1) et les archives PASS 01–07 restent intacts.

## Question expérimentale

Suite directe des limites consignées dans [PASS_06_SYMBIOSIS.md](PASS_06_SYMBIOSIS.md) et des exigences d'intervention de [EXPERIMENTS.md](../EXPERIMENTS.md) : **un prédicteur E5 en ligne en arithmétique entière, muni d'un oubli exponentiel des erreurs et d'une porte d'abstention à hystérésis (sans étiquette de source), peut-il s'abstenir face aux contrôles non contingents, se réadapter après changement de délai ou découplage/reconnexion, et refermer la boucle sur le canal moteur de l'organisme (cellule `8`) en produisant une divergence fonctionnelle mesurable entre `reactive-d3` et `replay-exact`, tout en respectant la conservation métabolique et le budget SM83 (6 trames, ≤ 4 Kio WRAM) ?**

## Architecture du prédicteur avec oubli/abstention et rétroaction motrice

Aucune étiquette de source, aucune horloge externe ni drapeau de mode n'est visible par l'organisme ou le prédicteur.

- **Organisme (`64` octets)** : noyau E2/E4 inchangé (`regulated-inhibit`, plasticité `w_L + w_R = 64`, `w_L ∈ [8..56]`, `regen = 6`, état initial `x = 64, r = 0, e = 128, w_L = 32, pool = 32`).
- **Oubli exponentiel des erreurs (`uint16_t err_ewma[9]`)** :
  - Initialisation à `16384` (`128²`, score de Brier neutre) pour la ligne de base `err_ewma[0]` et les `8` délais candidats `err_ewma[1..8]`.
  - À chaque tick, mise à jour en virgule fixe entière (`τ = 128` ticks, constante exacte sans flottant) :
    `err_ewma[j] ← ((127 · err_ewma[j]) + brier_err(p_j, y255) + 64) >> 7`,
    où `brier_err(p, y255) = (p - y255)² ∈ [0..65025]`.
  - Tables conditionnelles inchangées (`base[2]`, `tables[8][4]`, init `128`, EWMA `(7·p + y255 + 4) >> 3`).
- **Porte d'abstention calibrée à hystérésis (`58` octets au total pour `E5ClosedLoop`)** :
  - Meilleur délai instantané `best_lag = argmin_{ℓ ∈ 0..7} err_ewma[1 + ℓ]`, écart entier `gap = (err_ewma[0] > err_ewma[1 + best_lag]) ? (err_ewma[0] - err_ewma[1 + best_lag]) : 0`.
  - Constantes gelées : **`M_on = 1536`** (`≈ 0,0236` de gain Brier), **`M_off = 768`** (`≈ 0,0118`), confirmation **`K = 16`** ticks consécutifs.
  - Transition de `active_lag ∈ {0..7, 0xFF}` (`0xFF` = abstention) :
    - Si `active_lag == 0xFF` : si `gap >= M_on`, incrémenter `lock_streak` (remis à `1` si `best_lag` change par rapport à `cand_lag`) ; dès `lock_streak >= K`, passer à `active_lag = best_lag`. Si `gap < M_on`, remettre `lock_streak = 0`.
    - Si `active_lag != 0xFF` : si `err_ewma[0] <= err_ewma[1 + active_lag] + M_off` (perte de marge sur le délai verrouillé), revenir en abstention `active_lag = 0xFF`, `lock_streak = 0` ; sinon, si `best_lag != active_lag` et `gap >= M_on`, compter `lock_streak` sur le nouveau candidat et basculer `active_lag = best_lag` à `lock_streak >= K`.
  - Signal interne de contingence borné `omega ∈ [0..255]` :
    - `omega = 0` si `active_lag == 0xFF` ;
    - sinon `omega = clip_u8((gap_active - M_off) >> 4)`, où `gap_active = (err_ewma[0] > err_ewma[1 + active_lag]) ? (err_ewma[0] - err_ewma[1 + active_lag]) : 0`.
- **Rétroaction motrice bornée sur la cellule `8` (`closed-loop` vs ablation `open-loop`)** :
  - Micro-sonde endogène `b = (xorshift32(&rng_endo) >> 24) & 1`.
  - En **`closed-loop`** : `u[8] = b ? (uint8_t)(64u + (omega >> 2)) : 0u` (amplitude bornée dans `[64..127]`, préservant l'entropie du bit `b == 0` et l'enveloppe viable E1b).
  - En **`open-loop`** (ablation) : `u[8] = b ? 64u : 0u` (prédicteur identique mais rétroaction coupée).
  - Canal moteur observé par l'environnement inchangé : `em_t = (x[8] >= 84u) ? 1u : 0u`. Canal sensoriel inchangé : `u[0] = y_t ? 128u : 0u`.

## Volet A — Campagne native C99 / Python (64 graines inédites `801..864`)

### A1 — Régime stationnaire apparié (`64` graines × `5` sources × `2` bras = `640` essais)

Chaque essai comporte `7` ticks de préremplissage silencieux, `512` ticks d'interaction (`reactive-d3`, `replay-exact`, `shifted`, `periodic`, `noise`, règles de source identiques à PASS 06), puis une **sonde post-session standardisée** (`64` ticks de silence + `1` impulsion `u[8] = 128` suivie de `63` ticks de silence, à `omega = 0` et `u_endo = 0` pour mesurer la trace fonctionnelle résiduelle de l'anneau).

Dans `replay-exact`, la bande `y_t` rejouée est exactement celle produite par `reactive-d3` dans le même bras (`closed-loop` rejoue la bande de `reactive-d3/closed-loop` ; `open-loop` rejoue celle de `reactive-d3/open-loop`), face à un organisme jumeau doté d'une suite `rng_endo` indépendante.

### A2 — Interventions non stationnaires (`64` graines × `2` scénarios × `2` bras = `256` essais)

1. **`switch-d3-d5` (`1 024` ticks)** : `reactive-d3` (`ticks 0..511`), puis changement brutal de délai vers `reactive-d5` (`ticks 512..1023`).
2. **`decouple-reconnect` (`1 536` ticks)** : `reactive-d3` (`ticks 0..511`), puis découplage sur `noise` (`ticks 512..1023`), puis reconnexion sur `reactive-d3` (`ticks 1024..1535`).

### Critères de confirmation pré-enregistrés (Volet A)

1. **Intégrité et parité** :
   - Conservation métabolique exacte `896 / 896` essais (A1 + A2) et viabilité `100 %` sur tous les ticks.
   - Parité bit à bit C99 (GCC) / recalcul Python indépendant sur les `896` essais.
   - Égalité exacte de la bande `y_t` entre `reactive-d3` et `replay-exact` sur `64 / 64` graines dans les deux bras.
2. **Sélection et abstention (A1, bras `closed-loop`)** :
   - Verrouillage exact `active_lag == 3` au tick `512` sur **`≥ 56 / 64`** graines en `reactive-d3`.
   - Taux de faux verrouillages (`active_lag != 0xFF` sur la fenêtre `ticks 128..512`) **`≤ 5 %`** sur chacun des 4 contrôles (`replay-exact`, `shifted`, `periodic`, `noise`).
3. **Réadaptation aux interventions (A2, bras `closed-loop`)** :
   - `switch-d3-d5` : `active_lag == 5` au tick `1024` sur **`≥ 56 / 64`** graines.
   - `decouple-reconnect` : retour à l'abstention `active_lag == 0xFF` au tick `1024` sur **`≥ 56 / 64`** graines, puis réacquisition `active_lag == 3` au tick `1536` sur **`≥ 56 / 64`** graines.
4. **Conséquence fonctionnelle de la boucle fermée (A1, `closed-loop` vs ablation `open-loop`)** :
   - Sur la métrique motrice `Δ_x8 = mean(x[8])_{reactive} - mean(x[8])_{replay}` (calculée sur `ticks 256..512`), le contraste apparié `C_x8 = Δ_x8(closed-loop) - Δ_x8(open-loop)` a une borne basse d'IC 95 % de Student (63 ddl) **strictement positive** (`> 0`) et `p_perm < 0,01` (1 000 permutations par signe).
   - Publier également sans sélection les contrastes sur le taux d'émission `em_rate`, la divergence structurale `dw_reactive_vs_replay` et la réponse à la sonde post-session `D_probe`.

## Volet B — Cible isolée SM83 (`make gbc-p08`, PyBoy 2.9.0 CGB vitesse normale)

Nouvelle cible isolée `platforms/gbc/p08_main.c` (`build/gbc/eve_p08.gbc`, 32 Kio ROM-only, sans modifier `eve_e5.gbc`, `eve_e6.gbc` ni `storage.c`), réunissant dans la boucle à **6 trames VBlank (`on_vblank`)** : `e2_step`, `e2_env_apply`, `e5_closed_loop_step` (oubli EWMA + abstention + rétroaction `omega` sur cellule `8`) et `e2_render`.

**Critères Volet B** :
- Parité 3 voies exacte (GCC 16.1.0 / Python 3.12.9 / PyBoy 2.9.0) sur une séquence canonique combinant l'organisme et le prédicteur en boucle fermée.
- Coût cumulé par tick **`≤ 45 %`** du budget de 6 trames (`421 344` T-cycles), cadence nominale `~9,955` ticks/s, WRAM basse + pile (sentinelles `0x55`/`0xAA`) **`≤ 4 096` octets**, et `100 %` des contrôles VRAM conformes.
