# PASS 11 — Préenregistrement de l'ordre des intervalles

Base `e13f2f7`. Le [contrôle à âge moyen égal](PASS_11_PROXIMITE.md) changeait aussi les longueurs des intervalles. **Inverser une même suite d'intervalles avant le silence modifie-t-il le maintien du délai 3, à nombre d'émissions et âge moyen identiques ?**

## Plan fixé avant acquisition

24 graines nouvelles 81 001–81 024, six bras appariés par graine, 144 sessions de 1 200 ticks. Unité de comparaison : une graine. Même préfixe naturel de 176 ticks, initialisation directe, [intervention sur le canal effectif](PASS_11_RAREFACTION_PROTOCOL.md), partenaire copiant exactement le bit effectif trois ticks plus tard. PyBoy 2.9.0, CGB accéléré, son émulé, ROM PASS 10 SHA-256 `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133`. Émission à 84, catalogue 0–7, seuils 1 536 et 768, confirmation à 16, oubli 1/128. Aucun ajustement.

Première impulsion imposée au tick 192. Numéroter les 15 intervalles entre les 16 impulsions précédant la coupure de 1 à 15. Trois durent 48 ticks, les douze autres 8 ticks. La table fixe les rangs des trois intervalles longs. Le choix repose uniquement sur les calendriers, vérifiés arithmétiquement avant publication.

| Bras | Rangs des intervalles de 48 ticks | Somme des carrés des écarts au tick 312 | Rôle |
|---|---|---:|---|
| A | 2, 10, 12 | 90 880 | ordre de référence |
| B | 4, 6, 14 | 90 880 | inversion exacte de A |
| C | 3, 10, 11 | 103 040 | second ordre |
| D | 5, 6, 13 | 103 040 | inversion exacte de C |
| E | 2, 8, 14 | 79 360 | symétrique, intervalles longs répartis |
| F | 7, 8, 9 | 133 760 | symétrique, intervalles longs groupés |

Les trois rangs ont toujours pour somme 24. Les 16 dates ont pour somme 4 992, donc un âge moyen de 120 ticks à 432. Les dates 192, 200, 424 et 432 sont communes. Les deux inversions conservent aussi la variance et toutes les distances entre paires d'impulsions. Le contraste F/E permet à la dispersion de varier.

Silence aux ticks 433–943 inclus, reprise au tick 944 et 16 impulsions espacées de 16 ticks jusqu'à 1 184. Les 32 impulsions sont isolées, avec 32 fronts de chaque sens. Les 32 copies sont toutes reçues. Les trois réponses initiales issues du préfixe doivent être identiques entre bras au sein de chaque graine.

## Mesures et décision

1. Vérifier les conditions ci-dessus, l'égalité des états initiaux et des 148 octets par tick jusqu'à la première divergence programmée de chaque paire, la restauration du signal, la [phase fixe](PASS_11_PHASE_PROTOCOL.md), la parité avec la fin audio, les erreurs de Brier entières et le gain ≤ 768 à chaque perte. Compter séparément les échecs historiques de cadence audio. Un défaut technique rend la confirmation incomplète. Conserver les échecs, poursuivre les cas indépendants, aucune substitution.
2. **Contraste principal B moins A**, sur les graines au délai 3 à 176 et 432 dans les deux bras. Moins de 20 paires éligibles donne un résultat indécis. Une perte est le passage d'un délai actif à 255. Le maintien compte les ticks initiaux du silence restés verrouillés avant la première perte (0 si perte à 433, 511 avec censure si maintien complet).
3. Publier minimum, médiane, maximum et effectifs négatifs, nuls et positifs de la différence appariée. Retenir un effet directionnel reproductible sur le lot si au moins 80 % des paires éligibles ont une différence strictement de même signe, égalités au dénominateur. Sinon critère non satisfait. Aucune hypothèse de signe. Un écart d'un tick compte pour le signe mais sa taille sera explicitée.
4. Secondaires descriptifs D moins C et F moins E avec les mêmes indicateurs, sans remplacement du contraste principal. Publier tous les gains à 432, 435 et 943, pertes antérieures et pendant le silence, retours pendant le silence, changements de délai, état final. Si délai 3 à 432 et abstention à 943, mesurer la première récupération du délai 3 de 944 à 1 039 (96 occasions, première = 1). Signaler les censures et comparer les temps sur les paires revenues des deux côtés.
5. Les conclusions portent sur ces permutations, sous copie synthétique et seuils fixés. Une inversion change la place des intervalles par rapport à la coupure. Un résultat nul sur une paire ne prouve pas l'invariance générale à l'ordre.
