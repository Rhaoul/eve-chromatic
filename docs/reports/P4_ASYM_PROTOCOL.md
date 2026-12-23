# P4 · somme 104 et poids naturellement asymétriques · préenregistrement

Branche `exp/extinction-cellulaire`, base `0349f4c`. L'[égalité des trois trajectoires à poids équilibré](P4_SUM104.md) persiste-t-elle lorsque la cellule réceptrice a acquis des poids différents à gauche et à droite ?

## Grille et population

64 nouvelles graines 766001 à 766064, préparation P4, 32 délais d, 16 cellules à tour de rôle. Les entrées en 0 et 8 et l'initialisation symétrique motivent le balayage de l'anneau entier. Aucune intervention préalable. À la fin du tick relatif 22, relever sur la trajectoire intacte N les 148 octets. Pour chaque cellule i, w est son poids gauche, le droit vaut 64 − w. Groupe principal w ≠ 32, témoin w = 32. Conserver les 32 768 couples état et position, même en cas d'extinction antérieure. Compter aussi les états complets distincts et les graines représentées. Indiquer explicitement les positions ou profils absents.

Chaque bras repart du même état intact. Au tick 23 seulement, substituer les lectures gauche et droite de i par (53,51), (51,53) ou (52,52). Toutes les autres cellules lisent normalement. Reprise naturelle dès 24 jusqu'à 512 inclus, même après extinction. Aucune modification du poids, des signaux émis ou de la réserve. Conserver N sans substitution comme référence, impulsion à d maintenue.

## Mesures et échecs

- Critère principal, effectif dont les trois états complets après mise à jour sont identiques à chaque tick de 23 à 512. Pour chaque paire de lectures, première divergence éventuelle et égalité à 512. Distinguer une divergence initiale résorbée d'une différence finale.
- Par position, poids exact, déséquilibre |w − 32| et parité du signal initial, compter les différences de diffusion entière, de signal produit et de survie de la cellule réceptrice. Comparer 53 du côté le plus pondéré ou le moins pondéré à (52,52). Rapporter le plus faible déséquilibre observé avec différence et les égalités malgré l'asymétrie. Distinguer la diffusion calculée sur le papier de son application si l'énergie est épuisée.
- Relever les dates d'extinction (premier tick où signal et énergie sont nuls ensemble, zéro si absent à 512), les extinctions provoquées et évitées face à N, ainsi que l'issue de la cellule 0. Décrire séparément le profil de référence de la cellule réceptrice avant 23 (signal nul, charge 103, énergie 4, ressource 64, entrée directe nulle). Une absence de ce profil empêche de conclure sur sa récupération sous asymétrie.

## Vérification

Deux flux C99 concordants. Vérifier la restauration, le calcul entier de la transition au tick 23 pour toutes les cellules, les comparaisons complètes et le rejeu sans reprise sur la première graine aux délais 1, 10, 22 et 32. Contrôle PyBoy à phase fixe des trajectoires intactes pour ces délais sur la première graine de chaque bloc de 16. Arrêt sur divergence des contrôles. Banc hôte uniquement, sans changement du noyau, de la ROM, de l'oubli ou des seuils.
