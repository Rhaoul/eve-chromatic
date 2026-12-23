# P4 · frontière mobile de récupération · préenregistrement

Branche `exp/extinction-cellulaire`, base `ecd7a61`. Les [deux exceptions](P4_T23.md) suggèrent une baisse du signal nécessaire quand la charge diminue, jusqu'à épuisement de la réserve. Vérifier comment évolue cette frontière sur des trajectoires intactes indépendantes. Ne pas reprendre les interventions précédentes à 22.

## Grille fixée

128 nouvelles graines 764001 à 764128, huit lots de 16. Budget consacré au balayage exhaustif des octets plutôt qu'à un sous-échantillonnage des amplitudes. Préparation P4, 32 délais d, ticks relatifs t de 16 à 26 inclus autour de la zone d'extinction précédente. Garder les 45 056 observations, sans filtre. À chaque t repartir de l'état intact N après t − 1, imposer à la cellule 0 les seules lectures (v,v) pour cette mise à jour, v de 0 à 255 inclus. Aucune modification de réserve ou des voisins. Boucle naturelle ensuite jusqu'à 512, impulsion à d maintenue même si elle reste à venir. Aucun cumul d'interventions.

## Critères

D est le premier tick de N où signal et énergie sont nuls ensemble. Mesure principale sur les états menacés (D observé, t ≤ D), par temps restant D − t, zéro incluant la mise à jour fatale. Distinguer les états déjà éteints et les témoins sans extinction à 512. Conserver les répétitions par délai et rapporter séparément les états menacés après réception de l'impulsion (t > d + 1). D est rétrospectif, exclu des lectures de l'organisme.

- A, minimum de v donnant un signal strictement positif à la sortie du tick testé. R, minimum de v sans extinction jusqu'à 512. Zéro est une amplitude valide. Noter explicitement l'absence de solution. Chercher toutes les plages de survie et les retours à l'extinction quand v augmente, sans hypothèse de monotonie.
- Par tick, charge, énergie avant mise à jour et D − t, publier effectifs, absence de solution, minima et maxima de R et écarts entre A et R. Distinguer signal immédiat sans survie et survie sans signal immédiat. Mesurer aussi les extinctions induites chez les témoins survivants. Rapporter les contrastes 53 → 54 à 22 et 49 → 50 à 23 sur la grille naturelle.
- Sur deux ticks consécutifs de la même trajectoire menacée, compter les variations de R quand les deux valeurs existent, les pertes et gains de solution. Tester la baisse de quatre unités en restreignant séparément aux deux états de signal nul, sans entrée directe, avec charge ≥ 8 et énergie de 3 à 9 à chacun des deux ticks. Confronter la baisse attendue pour A au déplacement effectif de R. Publier exceptions et cas non observables.

## Contrôles

Vérifier la restitution des 148 octets, le témoin imposant les propres lectures de N, le calcul entier du signal immédiat en Python et le rejeu sans restauration pour la première graine de chaque lot aux délais 3, 10, 21, 32, ticks 22 et 23, amplitudes 0, 49, 50, 53, 54, 255. Pour un même état initial, réutiliser une suite uniquement si les 148 octets après intervention sont identiques. Contrôler sous PyBoy à phase fixe les trajectoires intactes de ces mêmes graines et délais. Arrêt sur divergence. Banc hôte uniquement, sans changement du noyau, de la ROM, de l'oubli ou des seuils.
