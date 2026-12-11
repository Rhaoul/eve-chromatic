# Journal de recherche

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
