# E5 / PASS 06 — Symbiosis : organisme E2/E4 couplé à la Chambre d'écho et coexistence SM83

Proposition de protocole à geler avant la première exécution de la campagne. Branche `exp/pass-06-symbiosis` issue de `main` unifié (`ed7e217`, E0–E4 + banc E5). Le témoin `core/eve.c`, la ROM PASS 01 et les archives précédentes restent inchangés.

## Question expérimentale

Issue de [EXPERIMENTS.md](../EXPERIMENTS.md) et [E5_CHAMBRE_ECHO.md](../../missions/E5_CHAMBRE_ECHO.md) : **l'organisme E2/E4 de 64 octets, doté d'un canal d'émission observable dérivé de son activité interne et d'un prédicteur de contingence en ligne sans étiquette de source, peut-il distinguer une source réactive de son rejeu exact (et de trois autres contrôles appariés), et l'ensemble (organisme + environnement + prédicteur E5 temps réel + rendu 64 tuiles) coexiste-t-il dans le budget de 6 trames sur SM83 en vitesse normale ?**

## Architecture de la boucle relationnelle (sans étiquette de source)

- **Organisme (`64` octets)** : substrat E2/E4 validé (`regulated-inhibit` + plasticité `w_L + w_R = 64`, `regen = 6`, état initial `x = 64, r = 0, e = 128, w_L = 32, pool = 32`).
- **Canal d'émission observable (`em_t ∈ {0, 1}`)** : à chaque tick logique, une micro-sonde endogène propre à l'organisme (`u_endo[8] = 64` si le bit pseudo-aléatoire interne vaut `1`, `0` sinon) excite la cellule motrice `8`. Après la transition `e2_step`, l'environnement observe **uniquement** le bit moteur externe `em_t = (x[8] >= 84) ? 1 : 0` (la source ne voit jamais le générateur interne ni les variables internes).
- **Canal sensoriel unique (`y_t ∈ {0, 1}`)** : identique pour les cinq sources. Le bit de réponse `y_t` de l'environnement est injecté en `u[0] = 128` si `y_t == 1`, sinon `0`.
- **Prédicteur de contingence en ligne (`72` octets)** : reçoit uniquement `(em_t, y_t)` (aucun identifiant de source, aucun drapeau de mode) :
  - historique glissant des 8 dernières émissions sur `1` octet (`uint8_t em_hist`) ;
  - témoin `base[2]` (`P(y_t = 1 | y_{t-1})`) et 8 tables candidates `tables[8][4]` (`P(y_t = 1 | y_{t-1}, em_{t-ℓ})`, `ℓ ∈ {0..7}`), initialisées à `128`, mise à jour `p ← (7*p + 255*y + 4) >> 3` ;
  - 9 accumulateurs entiers 32 bits `errors[0..8]` sur la fenêtre d'apprentissage (`256` ticks), sélection du meilleur délai `ℓ* = argmin errors[1..8]` sur l'apprentissage seul, puis évaluation gelée sur `256` ticks (`ticks 257..512`) pour mesurer le gain Brier `G = (e_base - e_lag) / (256 * 255²)`.

## Volet A — Campagne relationnelle appariée (64 graines inédites `701..764` × 5 sources = 320 essais)

Chaque graine exécute les **5 sources** exigées par [EXPERIMENTS.md](../EXPERIMENTS.md) sur `512` ticks (`256` apprentissage + `256` évaluation gelée, après `7` ticks de préremplissage silencieux pour initialiser `em_hist`) :

| Source | Règle de réponse `y_t` (strictement dans l'environnement) |
|---|---|
| `reactive-d3` | Tirage `roll ∈ 0..255` (`xorshift32` de source) : `em_{t-3}` si `roll < 128`, `y_{t-1}` si `128 ≤ roll < 224`, `roll & 1` sinon. |
| `replay-exact` | **Rejeu exact** tick par tick de la bande `y_t` de `reactive-d3` (empreinte SHA-256 vérifiée identique), face à un organisme jumeau muni d'une suite endogène indépendante. |
| `shifted` | Même bande `y_t` que `reactive-d3`, **décalée circulairement de 17 ticks** (statistiques marginales identiques, contingence détruite). |
| `periodic` | Source périodique autonome : `y_t = 1` si `(t mod 4) == 0`, sinon `0`. |
| `noise` | Bruit autonome : `y_t = roll & 1` (indépendant de `em_t`). |

### Critères de confirmation pré-enregistrés (Volet A)

1. **Intégrité et parité** : conservation métabolique exacte `320 / 320` ; viabilité `V = 512 / 512` sur tous les essais ; égalité bit à bit de la bande `y_t` entre `reactive-d3` et `replay-exact` sur `64 / 64` graines ; parité C99 / Python indépendant sur les `320` essais.
2. **Contraste de contingence (`reactive-d3` vs `replay-exact`, 64 graines)** :
   - gain Brier moyen en `reactive-d3` (délai sélectionné `ℓ*` gelé) **≥ 0,03** ;
   - valeur absolue du gain moyen signé en `replay-exact` **≤ 0,01** ;
   - borne basse de l'IC bilatéral de Student à 95 % (63 ddl) du contraste apparié `C = G_reactive - G_replay` **> 0** ;
   - taux de sélection exacte `ℓ* == 3` en `reactive-d3` **≥ 56 / 64** (87,5 %).
3. **Contrôles additionnels** : publier sans sélection les gains moyens, IC et distributions de `ℓ*` sur `shifted`, `periodic` et `noise`, ainsi que la divergence structurale `D_W` entre `reactive-d3` et `replay-exact`.

## Volet B — Coexistence budgétaire SM83 en vitesse normale (PyBoy 2.9.0)

Un binaire SM83 unifié (`platforms/gbc/e5_main.c` ou `experiments/e5_symbiosis_gbc.c`) réunit dans la même boucle à **6 trames VBlank** (planificateur par compteur d'interruption `on_vblank` corrigeant la dérive à 7 trames observée en PASS 03 GBC) :
- `e2_step` (organisme 64 octets) ;
- `e2_env_apply` (environnement fini) ;
- `e5_online_step` (mise à jour en ligne 1 tick des 9 tables + accumulateurs) ;
- `e2_render` (64 tuiles VRAM, 4 palettes CGB).

**Mesures et critères Volet B** :
- Parité 3 voies (GCC 16.1.0 / Python 3.12.9 / PyBoy 2.9.0) sur une suite canonique combinant l'organisme et le prédicteur E5.
- Coût cumulé `e2_step + e2_env_apply + e5_online_step + e2_render` strictement inférieur au budget de **6 trames (`421 344` T-cycles)**, cadence exacte `[6, 6]` trames (`~9,955` ticks/s), WRAM totale + pile (double sentinelle `0x55`/`0xAA`) **< 4 Kio**, et `64 / 64` contrôles VRAM conformes.
