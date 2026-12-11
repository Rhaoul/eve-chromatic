# Journal de recherche

## 2026-12-11 — PASS 01b / Balayage de l'inhibition et clôture E0

- Campagne pré-enregistrée (`3614229`) de 280 trajectoires (7 valeurs `k ∈ {2..8}` pour `⌊k·r / 8⌋` × 40 cas couvrant états initiaux hétérogènes, topologies spatiales et réexcitations à `Δ ∈ {8, 16, 32, 64}`). Parité bit à bit entre C99 (GCC 16.1.0) et recalcul Python indépendant sur `13 771 520` octets, plus concordance exacte avec les 12 ancres PASS 01. Voir [rapport PASS 01b](reports/PASS_01B_INHIBITION.md).
- La frontière entre verrouillage et extinction se situe entre `k = 3` (33/40 verrouillés, 7/40 retours au repos depuis des états initiaux hétérogènes) et `k = 4` (40/40 retours au repos). Pour `k ∈ {4..8}`, toutes les 200 trajectoires reviennent au repos complet sans aucun cycle ni point fixe intermédiaire, tout en propageant sur les 16 cellules à l'amplitude 128.
- La réexcitation montre un masquage dépendant de la géométrie à `Δ = 8` et `16`, une phase réfractaire sans propagation à `Δ = 32` (`probe_delta == total_delta`), et une récupération complète à `Δ = 64` pour tout `k ≥ 4`.
- **Clôture E0 :** cette famille à un paramètre ne produit que verrouillage (`k ≤ 3`) ou milieu excitable transitoire (`k ≥ 4`). Prochaine étape : ouvrir **PASS 02 / E1 (Metabolism)** avec comptabilité explicite des ressources et domaine viable.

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
