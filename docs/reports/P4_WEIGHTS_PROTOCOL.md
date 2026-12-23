# P4 · échange des poids après le tick 19 · préenregistrement

Branche `exp/extinction-cellulaire`, base `4b66df2`. Sur le cas [203 et 204](P4_203.md), un seul poids voisin suffit-il à inverser la survie de la cellule 0 dans chaque sens ? Source décompressée SHA-256 `8fb6d3aa2f31a108991b600257cfd52194b71298b47257daa97fecfa273ca28f`.

## Huit trajectoires fixées

Graine 764001, préparation P4, délai 1. Rejouer les lectures symétriques 203 ou 204 au seul tick relatif 16. Conserver les deux états complets après 19 et avant 20. Pour chaque receveur, repartir de sa copie intacte et copier depuis l'autre état les valeurs homologues de w_left selon quatre conditions :

- témoin sans échange ;
- voisin gauche G, cellule 15, octet 63 ;
- voisin droit D, cellule 1, octet 7 ;
- G et D ensemble.

Aucun échange entre positions géographiques. Le poids droit reste le complément à 64. Aucun maintien des poids et aucune lecture forcée après la copie. Suivre chaque trajectoire jusqu'à 512 inclus même après extinction.

## Critères et contrôles

Pour chaque condition, première extinction (signal et énergie nuls ensemble), survie à 512, inversion par rapport au témoin receveur et concordance avec le donneur. Publier séparément les échecs de chaque copie simple dans chaque sens. Dater le premier écart de signal, d'absorption et d'énergie de la cellule 0 par rapport au receveur. Relever les lectures voisines, la diffusion, le signal, l'énergie et l'absorption à chaque tick. Comparer les trajectoires centrales des deux copies simples et les états complets à 512.

À 19, seuls les octets 7 et 63 doivent différer. L'échange double doit donc reproduire le donneur à chaque tick. Les copies simples complémentaires entre receveurs doivent également reproduire leurs états respectifs à l'identique. Ces égalités sont des contrôles déterministes. Les huit trajectoires représentent quatre états de départ distincts.

Deux flux C99 identiques, vérification des octets modifiés et des témoins contre les archives, rejeu complet depuis la fin de la préparation, recalcul entier des transitions des 16 cellules, contrôle sous PyBoy à phase fixe de la trajectoire naturelle. Arrêter en cas de divergence des contrôles. Cas unique, sans extrapolation. Banc hôte uniquement, sans changement du noyau, de la ROM, de l'oubli ou des seuils.
