# Journal de recherche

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
