# P4 · délai 11, premières divergences, préenregistrement

Base `70f201a`. Réanalyse des cas de [P4_RECEIVED](P4_RECEIVED.md),
sans nouvelle sélection par trajectoire. Archive test décompressée SHA-256
`a4ed91eec1e9aab68d55f4d935814dc4762f7bc878121693f4ceed9f9199084f`.
Garder tous les délais 11 dont la cellule 0 présente après réception
au tick relatif 12 énergie 12, charge 179 et signal 102. Attendus
774052 et 774117 vivantes à 512, 76 extinctions à 23. Croiser chaque
survivante avec chacun des 76 témoins, soit 152 paires dépendantes.

## Chronologie et critères

Rejouer les 260 ticks de préparation depuis le départ à froid et les
512 ticks relatifs de la boucle intacte. Aucune intervention. Comparer
chaque tick, même après extinction. Le départ à froid est l’instant
absolu 0, la réception l’instant absolu 272.

- Situer depuis le départ les premières différences du générateur,
  de l’entrée en 8, de l’anneau physique (cellules et réserves), des
  signaux voisins lus par 0 et de la cellule 0. Distinguer une différence
  de graine d’une différence effectivement transmise.
- À la coupe après 12, comparer aussi poids et réserve, voisins et anneau.
  Pour les mises à jour 13–512 relever par paire la première différence
  des lectures voisines, de l’entrée directe, de la diffusion entière,
  de la commande avant écrêtage, du signal produit, de la charge, du poids,
  de l’énergie, de la réserve, de l’absorption et des coûts. Distinguer
  les écarts transitoires des écarts persistants. Donner le premier
  tick de séparation complète des groupes par champ (valeurs disjointes)
  ou son absence et les distributions jusqu’à l’extinction.
- Prévision stricte, à état central complet égal après 12, la première
  divergence centrale ultérieure sera celle du signal, au même tick
  qu’une différence de diffusion alimentée par les voisins. Compter
  les échecs et les coïncidences avec d’autres champs. Ne pas confondre
  première différence et cause suffisante du devenir à 512.

## Contrôles

Exiger deux flux C99 identiques, conformité à l’archive centrale pour
tous les ticks disponibles, recalcul entier des 16 cellules, vérification
des issues et parité PyBoy à phase fixe sur les deux survivantes et les
première et dernière graines éteintes par ordre croissant. Suspendre
l’interprétation si un contrôle échoue. Banc seul, noyau, ROM, oubli
et seuils inchangés.
