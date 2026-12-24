# P4 · Charge de 8 et premier rang à 576, préenregistrement

Base `2ec28b3`. Reprendre les quatre paires de [P4_LOCAL_576](P4_LOCAL_576.md),
graine 779041, délais 1 et 3, masque A = 7 ou 11, B = 15. SHA-256 du
flux témoin décompressé
`e99fd0ebb0f6caa8d12ec9ffeb7e103db00eca1c954130a75898c86f01d59cdf`.

## Croisement à état fixé

Après le tick 576, reprendre chaque état original et transférer
dans les deux sens toutes les combinaisons de trois facteurs binaires.
Q désigne la charge de 8, L les quatre octets de la cellule 7, R
les quatre octets de la cellule 9. Conserver le milieu du receveur,
y compris les réserves, et tout autre champ. Témoin supplémentaire
d’échange complet. Pour chaque branche suivre deux copies, libre
et sondée (+1 en 8 à 577 seulement), sans nouvel appui jusqu’à 1088.

## Critères gelés

Réponse signée avec sonde moins sans sonde. Mesures principales,
signal de 8 au tick 580 et bit de 8 (seuil 84) à 592. Tester si
le premier rang entier suffit à transférer la première réponse et
si Q avec les deux voisins suffit pour la seconde. Un échec réfute
la prévision correspondante sur ce lot. Comparer les voisins seuls
et ensemble avec et sans Q. Compter les transferts exacts par sens,
réciproques et minimaux par inclusion. Identifier les configurations
qui transfèrent les deux mesures simultanément. Conserver aussi les
réponses tierces et les pertes de contraste.

À 580 et 592, publier les deux signaux, les contributions à la
commande entière, la différence de réponse et les interactions
factorielles. Dater le premier écart de réponse au donneur et
comparer les séries entières des deux mesures sur 512 ticks.
L’égalité à un tick ne vaut pas transfert de toute la série.
Une graine, quatre paires apparentées, deux à réflexion près.

Deux flux C99 concordants, vérification des octets transférés,
des tirages, de la sonde, reproduction intégrale des témoins sans
échange, Q seul et échange complet. Recalcul entier des 16 cellules
à chaque tick. Suspendre les conclusions en cas d’échec technique.
Banc seul, noyau, ROM, oubli et seuils inchangés.
