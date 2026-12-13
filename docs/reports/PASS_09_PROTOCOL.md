# PASS 09 — Expression Chromatic : rendu en tuiles topologiques et synthèse APU 8-bit GBC

Protocole pré-enregistré et gelé avant toute implémentation ou mesure. Branche `exp/pass-09-expression` issue de `main` (`19c4191`). Le témoin `core/eve.c`, les ROMs `eve.gbc` / `eve_e2.gbc` / `eve_e5.gbc` / `eve_e6.gbc` / `eve_p08.gbc`, le module `platforms/gbc/storage.c` (`"EVE1"` v1) et les archives PASS 01–08 restent intacts.

## Question expérimentale

Conformément à l'Axiome 2 ([MANIFESTE.md](../MANIFESTE.md)) : **une couche d'expression Chromatic purement projective (rendu en tuiles en anneau + synthèse sonore matérielle 4 canaux sur l'APU 8-bit GBC, dérivée exclusivement des variables actives `x, r, e, w_L, omega` sans aucun script narratif ni badge « joueur ») peut-elle :**
1. **préserver l'invariance bit à bit complète** du noyau E2/E4 et du prédicteur en boucle fermée PASS 08 (`0` rétroaction de l'expression vers le noyau) ;
2. **produire des signatures visuelles (VRAM) et acoustiques (registres APU + flux audio PCM PyBoy)** distinctes et reproductibles entre `reactive-d3` (`omega > 0`), `replay-exact` (`omega == 0`, même bande `y_t`) et `famine` (`J_DOWN`), ainsi qu'un silence exact sous `B` (mute) ;
3. **coexister sur SM83 en vitesse normale** dans le budget de 6 trames (`≤ 55 %` de `421 344` T-cycles à `9,955` ticks/s, WRAM + pile `≤ 4 Kio`, ROM banque 0 `≤ 16 Kio`, `100 %` des contrôles VRAM conformes) ?

## Architecture projective (lecture seule, zéro flottant)

- **Noyau et prédicteur (`144` octets de parité)** : strictement identiques bit à bit à [PASS 08](PASS_08_CLOSED_LOOP.md) (`e2_step`, `e2_env_apply`, `e5_closed_loop_step`, rétroaction motrice `u[8] = 64 + (omega >> 2)`).
- **Synthèse APU 8-bit matérielle (`p09_audio_step`, 4 canaux `0xFF10..0xFF3F`)** :
  - **CH1 — Pulse 1 (`NR10..NR14`, moteur & `omega`)** : période 11 bits dérivée de `x[8]` (`period1 = 1024 + (x[8] << 2)` bornée dans `[1024..1980]`), rapport cyclique `12,5 %` si `omega == 0`, `25 %` si `1..127`, `50 %` si `≥ 128`, sweep matériel `NR10 = 0x00` si `omega == 0`, sinon `0x10 | (1 + (omega >> 6))` (montée douce proportionnelle à `omega`), volume proportionnel à `em_t ? 10 : 4` (re-trigger sur transition/impulsion `em_t`).
  - **CH2 — Pulse 2 (`NR21..NR24`, mycélium `w_L` & énergie `e`)** : biais structural moyen `bias = mean(w_L) - 32 ∈ [-24..+24]`, période `period2 = 1408 + bias * 12` (neutre à `w_L = 32`, décalage symétrique selon la polarisation), volume `vol2 = mean(e) >> 4` (s'atténue progressivement jusqu'à `0` en famine).
  - **CH3 — Wave (`NR30..NR34` + Wave RAM `0xFF30..0xFF3F`, anneau vivant `x[0..15]`)** : les `16` cellules `x[i] >> 4` (4 bits) sont projetées directement en `32` échantillons 4 bits dans la Wave RAM (octet `i` = `(nibble << 4) | nibble`, DAC coupé proprement `NR30 = 0x00` pendant l'écriture puis réactivé `0x80`), niveau `NR32` piloté par `mean(e)` (`0 %` si `< 32`, `25 %` si `< 96`, `50 %` si `≥ 96`), période dérivée de `mean(x)`.
  - **CH4 — Noise (`NR41..NR44`, charge réfractaire `r`)** : volume `vol4 = (mean(r) >= 16) ? min(12, mean(r) >> 3) : 0`, horloge LFSR `NR43` modulée par `max(r)` (silencieux au repos, grain court lors des décharges réfractaires).
  - **Mute matériel (`B`)** : bascule `NR51` entre `0xFF` (4 canaux stéréo actifs) et `0x00` (silence total) sans modifier l'état interne ni le calcul.
- **Rendu en tuiles CGB (`p09_render`, 20×18, zéro framebuffer)** :
  - **Vue organique (par défaut)** : les `16` cellules disposées en anneau fermé (rectangle arrondi `5×5` centré sur la grille `20×18`), chaque cellule utilisant une tuile de densité `1..8` (`x[i] >> 5`) et une palette CGB dynamique selon `(e[i], r[i])` (palette famine si `e < 48`, palette réfractaire si `r ≥ 96`, sinon palette métabolique normale), entourée de repères de flux `w_L[i]` et d'un halo géométrique discret autour des cellules `0` et `8` dont le niveau de tuile suit `omega >> 5` (éteint si `omega == 0`).
  - **Vue diagnostic (`SELECT`)** : bascule instantanée vers les 4 rangées canoniques (`x, r, e, w_L`) identiques à PASS 08.
  - **Contrôles joueur** : `A` (stimulus cellule `0`), `GAUCHE`/`DROITE` (onde sur l'anneau), `BAS` (famine `regen = 0`), `SELECT` (vue anneau ↔ diagnostic), `B` (mute audio).

## Plan de vérification (`make gbc-p09`, PyBoy 2.9.0 `sound_emulated=True`)

- **Cible isolée** : `platforms/gbc/p09_main.c` (`build/gbc/eve_p09.gbc`, 32 Kio ROM-only) + sonde automatisée `experiments/e5_pass09_probe.py` + lanceur interactif `experiments/play_p09.py`.
- **Volet A — Invariance & signatures visuelles/acoustiques** :
  1. **Parité 3 voies exacte (`144 / 144` octets)** entre GCC 16.1.0, Python 3.12.9 et PyBoy 2.9.0 sur la séquence canonique PASS 08 (`7 + 160` ticks, `boot_active_lag == 3`, `boot_omega == 140`).
  2. **Signatures expressives sur 3 régimes contrôlés en émulateur** (`reactive-d3` avec `omega > 0` verrouillé, `replay-exact` à `omega == 0` sur la même bande `y_t`, et `famine` sous `J_DOWN` prolongé), plus contrôle **`mute` (`B`)** :
     - vérifier la divergence mesurable sur CH1 (`NR10` sweep et `NR11` duty non nuls en `reactive-d3` vs neutres en `replay-exact`), CH2 (chute de volume en `famine`), CH3 (Wave RAM reflétant exactement `x[0..15] >> 4`), et énergie audio PCM (`RMS > 0` actif vs `RMS == 0` exact sous `B` mute).
     - vérifier la divergence VRAM sur les tuiles du halo `omega` entre `reactive-d3` et `replay-exact`, ainsi que la conformité des deux vues (`anneau` et `diagnostic` après bascule `SELECT`).
- **Volet B — Budgets SM83 (vitesse normale 4,194304 MHz)** :
  - ROM banque 0 **`≤ 16 384` octets**, WRAM basse + pile (double sentinelle `0x55`/`0xAA`) **`≤ 4 096` octets**.
  - Coût cumulé `e2_step + e2_env_apply + e5_closed_loop_step + p09_render + p09_audio_step` **`≤ 55 %`** de `421 344` T-cycles (`≤ 231 739` T-cycles), cadence nominale **`~9,955` ticks/s**, et **`100 %` des contrôles VRAM** (`VBK_REG & 1 == 0`) conformes.
