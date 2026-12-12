# Journal de recherche

## 2026-12-12 — PASS 06 / E5 Symbiosis (contingence couplée à l'organisme + coexistence SM83)

- Après fusion de `docs/e5-chambre-echo` dans `main` (`ed7e217`), campagne pré-enregistrée (`e9c1091`) en deux volets couplant le noyau E2/E4 de 64 octets (canal moteur observable `em_t = (x[8] >= 84)`, canal sensoriel unique `u[0] = 128·y_t`, sans étiquette de source) au prédicteur de contingence en ligne E5. Voir [rapport PASS 06](reports/PASS_06_SYMBIOSIS.md).
- **Volet A (320 essais, 64 graines inédites `701..764` × 5 sources `reactive-d3`, `replay-exact`, `shifted`, `periodic`, `noise`) :** conservation `320/320`, viabilité `512/512`, parité bit à bit C99 / Python sur `30 720` octets et bande `y_t` identique entre `reactive-d3` et `replay-exact` sur `64/64`. Tous les critères sont satisfaits : sélection exacte `ℓ* = 3` sur **64 / 64 graines (100 %)**, gain Brier `reactive-d3 = +0,063325`, `replay-exact = −0,003874`, contraste apparié **`+0,067199`** (IC 95 % `[0,062565 ; 0,071834]`), et gains négatifs sur les 4 contrôles sans contingence.
- **Volet B (coexistence SM83 unifiée `eve_e5.gbc`, PyBoy 2.9.0 CGB vitesse normale) :** parité 3 voies exacte (`158` octets), ROM banque 0 `4 757` o, WRAM basse `367` o + pile `132` o (`0x55`/`0xAA`, total `499` o), `e2_step + e2_env_apply + e5_online_step + e2_render` ≤ `164 008` T-cycles (**38,92 %** de 6 trames), cadence **`9,95455` ticks/s** (`421 324..421 404` T-cycles/intervalle) et `64/64` contrôles VRAM conformes.
- **Clôture E5 :** les cinq étapes E0–E5 sont validées en natif et en émulation SM83. Prochaine étape : **PASS 07 / E6 (Embodiment)** — format de sauvegarde cartouche robuste (CRC, double slot) et validation SRAM en émulateur avant tout essai matériel.

## 2026-12-12 — PASS 05 / E4 Individuation (clôture E4, levée des prérequis E5)

- Campagne pré-enregistrée (`d7f1ac3`) de 64 trajectoires continues sur 896 ticks (`4` environnements stochastiques appariés à 128 impulsions × `8` graines inédites `601..608` × `2` bras `plastic` / `frozen`, latence de 256 ticks de silence, puis batterie commune de 4 sondes). Conservation exacte `64/64`, parité bit à bit C99 (GCC 16.1.0) / Python 3.12.9 sur `526 336` octets. Voir [rapport PASS 05](reports/PASS_05_INDIVIDUATION.md).
- **Tous les critères pré-enregistrés sont satisfaits :** sur la réponse relative à la ligne de base pré-sonde `D_rel` (purement comportementale, sans accès à `w_L`), `plastic` atteint **`sep_ratio = 2,6724`** (`p_perm = 0,000999`) et **32 / 32 (100 %)** en classification aveugle LOO-1NN (zéro confusion sur la matrice 4×4), contre **`sep_ratio = 1,0313`** et **13 / 32 (40,6 %)** pour `frozen`. Sur les poids internes `w_L`, `sep_ratio = 7,0677`.
- **Clôture E4 :** la lignée principale E0 → E1 → E2 → E3 → E4 est complète. Les prérequis E3/E4 de [La Chambre d’écho](../missions/E5_CHAMBRE_ECHO.md) sont désormais satisfaits pour engager **E5 (Symbiosis)** et la jonction avec `docs/e5-chambre-echo`.

## 2026-12-12 — PASS 04 / E3 Memory (rétention structurale, mémoire métabolique et limites du rappel)

- Campagne pré-enregistrée (`fa2284d`) de 300 trajectoires continues sur 896 ticks (`5` histoires × `10` latences `lat-silence`, `lat-famine`, `8` graines `lat-noise` × `3` bras `memory` / `reset` / `frozen` × `2` sondes finales communes). Conservation exacte `300/300`, contrôle `reset` `D_L1 == 0` sur `60/60` paires, parité bit à bit C99 (GCC 16.1.0) / Python 3.12.9 sur `2 467 200` octets. Voir [rapport PASS 04](reports/PASS_04_MEMORY.md).
- **Mémoire structurale persistante :** les poids `w_L` survivent à 256 ticks de silence (`98,7–100 %`), de famine (`100–158 %`) et de bruit interférent (`88–122 %`). Sur `cw-vs-ccw` (`final-pulse0`), `memory` produit une divergence future `D_L1` **33×** supérieure à `frozen` après silence (`1 250` vs `38`) et **9,5×** supérieure après bruit (`1 302,0` vs `136,5`).
- **Deux découvertes clés (dont un résultat négatif) :** le contrôle `frozen` révèle une **mémoire métabolique lente** portée par les réserves locales `e_i` (`D_L1 = 467..703` après 256 ticks de silence sans plasticité) ; en contrepartie, le rappel aveugle par simple signe brut `A_0` échoue sous bruit (`8/16`) et s'inverse après famine parce que la ligne de base métabolique masque le signe brut de la sonde.
- **Clôture E3 :** la persistance du passé sur une réponse future est établie et décomposée entre `w_L` et `e_i`, avec sa limite de lecture brute. Prochaine étape : **PASS 05 / E4 (Individuation)**.

## 2026-12-11 — PASS 03 / E2 Mycelium (plasticité locale sur substrat E1b)

- Campagne pré-enregistrée (`9f9c51e`) de 117 essais (13 histoires de Phase 1 × 3 conditions `plastic` / `fixed` / `shuffled` × 3 sondes de Phase 2 à poids gelés et état dynamique réinitialisé), avec conservation synaptique `w_L + w_R = 64` (`w_L ∈ [8..56]`) et conservation métabolique E1b exacte sur `117/117` essais. Parité bit à bit C99 (GCC 16.1.0) / Python 3.12.9 sur `1 920 672` octets. Voir [rapport PASS 03](reports/PASS_03_MYCELIUM.md).
- **Différenciation structurale :** `steady` reste exactement à `32` (`mad = 0`) ; `wave-cw` et `wave-ccw` polarisent l'anneau en miroir (`mean_bias = ±23,94`) ; `source-0` et `source-0-8` forment des motifs biphasiques symétriques autour de chaque source ; `iso-random` (8 graines) reste centré près de zéro (`mean_bias` moyen `+1,81`).
- **Conséquences fonctionnelles et limites :** asymétrie de propagation exacte en miroir (`±87`) et sélectivité d'onde (`±82`) sur `wave-cw`/`wave-ccw`, et gain de portée symétrique sur `source-0` (`31 542` vs `31 490` en `fixed` et `31 373` en `shuffled`). Limites consignées : sélectivité d'onde modeste (~`0,11 %`), sensibilité de la sonde au site de départ en `iso-random`, et contrôle `shuffled` discriminant surtout sur les structures hétérogènes.
- **Validation cible SM83 et ROM interactive E2 en tuiles (protocole `8eda5dc`) :** parité bit à bit sur `1 008` octets entre GCC 16.1.0, Python 3.12.9 et PyBoy 2.9.0 ([e2_main.c](../platforms/gbc/e2_main.c), 3 783 o ROM banque 0, 1 143 o WRAM basse dont 1 008 o de snapshots, 129 o de pile sur sentinelles `0x55`/`0xAA`). Coûts mesurés : `e2_step` `76 292..80 880` T-cycles, `e2_env_apply` `6 732`, `e2_render` (64 tuiles, 4 palettes CGB) `40 988..41 596`, soit ~`30 %` d'un budget de 6 trames ; 64/64 vérifications VRAM conformes (polarisation live sous DROITE, famine sous BAS, récupération + impulsion A). Cadence mesurée à 7 trames (`8,5325` ticks/s) car `e2_step` franchit la frontière de la 1re trame dans une boucle `vsync()` sans compteur d'interruption VBlank. Voir [rapport SM83 E2](reports/PASS_03_GBC.md).
- **Prochaine étape :** consolider/fusionner les branches validées puis ouvrir **PASS 04 / E3 (Memory)**.

## 2026-12-11 — PASS 02b / E1b Homéostasie métabolique (clôture E1)

- Campagne pré-enregistrée (`8ab02bd`) de 84 trajectoires (4 lois × 21 cas) sur substrat diffusif sous-critique (`diffuse - ⌊x/4⌋`) avec comptabilité exacte des flux. Conservation interne/externe exacte sur `84/84`, contrôles négatifs validés (`starved` 4/4, `no-metabolic-drive` 0/21 vivants), parité bit à bit C99 (GCC 16.1.0) / Python 3.12.9 sur `12 391 680` octets. Voir [rapport PASS 02b](reports/PASS_02B_METABOLISM.md).
- **Contraste principal (`regulated` / `regulated-inhibit` vs `unregulated`) :**
  - Pénurie chronique (`regen = 4` et `3`) : `1 024 / 1 024` ticks en domaine strict `V_strict` avec réserve tampon (`min_energy = 90` et `59`) pour les deux lois régulées, contre échec (`V = 77` et `52`, `alive = 0`) pour `unregulated`.
  - Enveloppe de famines : survie et récupération complète en `famine-32` (`min_energy = 19` et `21`, `delta_tail_sum_x = 0`) là où `unregulated` meurt au tick 284 ; coupures globales de 64 et 128 ticks létales pour toutes les lois (survie prolongée de 27 à 42–43 ticks).
  - Chocs aléatoires (`random-shock`, 8 graines `301..308`) : **8/8 vivants** pour `regulated` (`min_energy = 16..68`) et `regulated-inhibit` (`min_energy = 120..128`), contre **0/8** pour `unregulated`. La charge réfractaire E0 joue un rôle mesurable d'amortisseur énergétique des chocs.
- **Clôture E1 :** la régulation métabolique à gain sous-critique établit un domaine viable actif avec réserve tampon, borné par les famines longues.
- **Validation cible SM83 d’E1b (`regulated-inhibit`, protocole `f797e10`) :** parité bit à bit sur 816 octets entre GCC 16.1.0, Python 3.12.9 et PyBoy 2.9.0 (CGB vitesse normale, GBDK-2020 4.6.0 / SDCC 4.6.2). Budgets mesurés : 2 256 o ROM banque 0, 936 o WRAM basse (dont 816 o de snapshots), 95 o de pile (double sentinelle `0x55`/`0xAA`), `e1b_step` en `66 204..68 108` T-cycles (16,16 % des 6 trames) et cadence `9,95454` ticks/s. Voir [rapport SM83 E1b](reports/PASS_02B_GBC.md). Prochaine étape : **PASS 03 / E2 (Mycelium)**.

## 2026-12-11 — PASS 02 / E1 Metabolism (résultat négatif conservé)

- Campagne pré-enregistrée (`9bc89c7`) de 76 trajectoires (4 lois × 19 cas) avec comptabilité explicite des flux (`energy`, `pool`, `uptake`, `c_basal`, `c_act`, `regen`). Conservation interne et externe exacte sur `76/76` essais, extinction du contrôle négatif `starved` sur `4/4`, et parité bit à bit C99 (GCC 16.1.0) / Python 3.12.9 sur `11 211 520` octets. Voir [rapport PASS 02](reports/PASS_02_METABOLISM.md).
- **Résultat négatif :** aucune des quatre lois ne maintient le domaine viable `V` jusqu'au tick 1 024 (`alive_at_end = 0/76`). Dans `regulated` et `unregulated`, le gain sur-critique `1.5x` hérité d'E0 combiné au drive métabolique additif déclenche un emballement vers `x = 255` qui vide la réserve `e` avant le tick 20, puis la charge réfractaire `r = 255` écrase `x` à `0` (extinction irréversible avant même les famines/chocs du tick 257).
- Dans `no-inhibit`, le plafond énergétique seul stabilise l'activité en flux tendu (`x = 47, 79, 111` selon `regen = 4, 6, 8`), mais à réserve nulle (`e = 0`, hors de `V`), entraînant la mort en 2 ticks dès le début d'une famine.
- **Prochaine question (PASS 02b / E1b) :** un substrat à gain spatial neutre (`≤ 1`) muni d'une rétroaction métabolique régulatrice peut-il éviter l'emballement initial, conserver une réserve tampon `e > 0` et survivre aux famines/chocs mieux qu'un contrôle sans régulation ?

## 2026-12-11 — PASS 01b / Balayage de l'inhibition et clôture E0

- Campagne pré-enregistrée (`3614229`) de 280 trajectoires (7 valeurs `k ∈ {2..8}` pour `⌊k·r / 8⌋` × 40 cas couvrant états initiaux hétérogènes, topologies spatiales et réexcitations à `Δ ∈ {8, 16, 32, 64}`). Parité bit à bit entre C99 (GCC 16.1.0) et recalcul Python indépendant sur `13 771 520` octets, plus concordance exacte avec les 12 ancres PASS 01. Voir [rapport PASS 01b](reports/PASS_01B_INHIBITION.md).
- La frontière entre verrouillage et extinction se situe entre `k = 3` (33/40 verrouillés, 7/40 retours au repos depuis des états initiaux hétérogènes) et `k = 4` (40/40 retours au repos). Pour `k ∈ {4..8}`, toutes les 200 trajectoires reviennent au repos complet sans aucun cycle ni point fixe intermédiaire, tout en propageant sur les 16 cellules à l'amplitude 128.
- La réexcitation montre un masquage dépendant de la géométrie à `Δ = 8` et `16`, une phase réfractaire sans propagation à `Δ = 32` (`probe_delta == total_delta`), et une récupération complète à `Δ = 64` pour tout `k ≥ 4`.
- **Clôture E0 :** cette famille à un paramètre ne produit que verrouillage (`k ≤ 3`) ou milieu excitable transitoire (`k ≥ 4`). Prochaine étape : ouvrir **PASS 02 / E1 (Metabolism)** avec comptabilité explicite des ressources et domaine viable.

## 2026-12-11 — Banc E5 / La Chambre d’écho (hors noyau)

- Sur la branche `docs/e5-chambre-echo` (jusqu’à `8d42ece`), un banc autonome d’instrumentation E5 ([La Chambre d’écho](../missions/E5_CHAMBRE_ECHO.md)) a été développé et éprouvé sans modifier `core/` ni la ROM E0 de PASS 01.
- **Confirmation et sélection de délai (JS, Node.js 24.18.0) :** sur les 64 graines inédites 65 à 128, l’épreuve principale à trois ticks satisfait tous les critères pré-enregistrés (gain réactif moyen 0,071572, gain absolu moyen en rejeu 0,003349, borne basse IC 95 % du contraste 0,064252). La sélection autonome sur un catalogue de huit délais (`0..7`) avec seuils d’abstention gelés a ensuite été testée sur la copie faible, l’inversion faible, le XOR faible, les changements de délai, plusieurs tailles de fenêtre glissante (1 024 à 4 096 ticks) et des règles de confirmation à deux ou trois choix.
- **Résultats négatifs et limites consignés :** hors catalogue, le gain prédictif disparaît ; raccourcir la fenêtre (1 024, 2 048 ou 3 072 ticks) ou confirmer sur deux choix accélère la récupération après changement de délai mais augmente les rechutes et réintroduit des faux positifs en rejeu ; les seuils sans marge écartent aussi une part importante des délais exacts en régime faible.
- **Portage C99 et budget SM83 :** l’essai fixe sur 4 096 ticks d’apprentissage (graine 1 473, copie faible au délai 6) reproduit exactement le banc JS en C99 natif (GCC 16.1.0) et en émulation CGB vitesse normale (GBDK-2020 4.6.0 / SDCC 4.6.2, PyBoy 2.9.0) sur 19 970 octets ([rapport Décision fractionnée](reports/E5_DECISION_FRACTIONNEE.md)). Réparti sur 256 tranches de 16 pas toutes les 6 trames, le calcul consomme au plus 343 824 T-cycles par tranche (81,60 % des 421 344 T-cycles de six trames), 46 octets de pile et 166 octets de WRAM fixe.
- **Limite d’intégration :** la 256e tranche ne laisse que 28 776 T-cycles jusqu’à l’échéance des six trames, ce qui ne suffit pas encore à coexister telle quelle avec `eve_step` (≤ 42 008 T-cycles) et le rendu E0 (≤ 16 448 T-cycles) en vitesse normale ; les entrées restent compilées en ROM de banc sans acquisition en direct.
- **Suite décidée :** consolider le dépôt et revenir à la lignée principale de l’organisme (clôture E0 / ouverture E1 Metabolism) avant toute intégration d’E5 au noyau ou à la ROM.

## 2026-12-10 — PASS 01 / Caractérisation E0

- Le pilote a été reproduit à l'identique. Le verrou survient au-delà d'une amplitude de 43 pour une impulsion unique depuis le repos, au même site et dans les conditions fixées.
- Supprimer la charge laisse le verrou accessible. Renforcer l'inhibition permet la propagation, le retour au repos et une réponse à une seconde impulsion après un délai suffisant dans les essais. L'effet dépend du délai et de la force de l'inhibition.
- 132 trajectoires, l'énumération des 65 536 états uniformes et les 256 amplitudes d'impulsion ont été comparées à des calculs indépendants. Les protocoles, les archives et les limites sont réunis dans le [rapport PASS 01](reports/PASS_01_GENESIS.md).
- Le [diagnostic GBC](reports/PASS_01_GBC.md) documente la construction et le niveau de validation sur cible. La prochaine question porte sur la robustesse de la récupération en E0.

## 2026-12-08 — Fondations / E0

- Manifeste et feuille de route formalisés. Axiome 3 retenu comme proposition expérimentale.
- Choix provisoire : anneau de 16 cellules, deux variables 8 bits, mise à jour synchrone, constantes témoins choisies pour simplicité. Aucune sémantique ou plasticité.
- Test natif de fumée exécuté sur une copie de travail avec cc, C99 strict, AddressSanitizer et UndefinedBehaviorSanitizer : réussite, sizeof(EveState)=36 octets sur l'hôte. Vérifier de nouveau après récupération du commit. Cela ne valide pas les comportements émergents ni la cible.
- Pas de campagne d'ablation, pas de compilation SDCC, pas de ROM ni d'émulation ou de test sur console. Pas de persistance.
- Prochaine question : quelles dynamiques subsistent lorsqu'on retire le stimulus, et quel rôle joue effectivement la charge réfractaire ? PASS 01.

### Pilote 00 — résultat négatif conservé

Validation des cinq blobs C/Makefile du commit initial et exécution de make test sanitize all réussies sur GCC 14.2.0 x86_64. Le premier essai à impulsion unique conduit au verrouillage de tous les signaux au tick 18 et des charges au tick 28. Voir [rapport et analyse du point fixe](reports/E0_PILOT_00.md). Le témoin reste inchangé ; la prochaine passe doit comparer les ablations et variantes sans maquiller le résultat.
