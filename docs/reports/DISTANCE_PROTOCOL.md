# Distance spatiale des 22 paires K9 · préenregistrement

Branche `exp/extinction-cellulaire`, base `c1b791a`. Rejouer uniquement les [22 paires publiées](data/depth/identical_K9.csv) dans leur ordre (objet Git 4fbc331719427caf60e7727ab7c2fc8f48e24834). Toutes les 44 observations P4 ont d+s=22, 281 vecteurs locaux passés égaux et le même K9 dans chaque paire. Les 16 couples de graines distincts peuvent contribuer plusieurs délais. Étude descriptive conditionnelle, aucune inférence hors de ces paires.

## Critère principal

Dans la boucle intacte N, avant la mise à jour t, examiner d'abord les deux signaux ordonnés du rang 2 (cellules 14 et 2). Comparer exactement les valeurs entières au présent et à chacun des 281 pas antérieurs jusqu'à l'initial inclus. Le rang 1 (15 et 1) doit rester identique. Étendre systématiquement aux rangs 3 à 8. Sur l'anneau de 16, le rang r comprend 16−r puis r, une seule cellule au rang 8. Distance en liaisons depuis 0.

Mesure principale par paire, plus petit rang où un signal diffère à au moins un instant. Publier le nombre de paires séparées par le seul rang 2, la distance minimale avec et sans passé, les paires non séparées, le nombre de positions différentes par rang, la première divergence chronologique et le plus proche écart en remontant le temps (retard 0 au présent, 281 à l'initial). Donner les deux lectures aux écarts extrêmes et l'écart absolu maximal. Compter aussi par rayon cumulatif et profondeur 0, 1, 2, 4, 8, 16, 32, 281. Une différence au premier rang disponible ne démontre ni influence causale ni règle prédictive.

## Témoins et limites

Comparer la moyenne entière tronquée des signaux du rang, dont V1 au rang 2. Contrôle secondaire instrumenté sur les cinq valeurs par cellule (signal, charge, énergie, poids gauche, ressource), rangs 1 à 8. Rapporter séparément ces lectures supplémentaires, qui ne sont pas toutes accessibles à la cellule 0. Ne jamais utiliser la graine, le générateur, l'entrée, la bande sans impulsion ou des valeurs après la coupure dans les distances. Aucun apprentissage ou changement du noyau, de la ROM, de l'oubli ou des seuils.

## Intégrité

Deux passages C99 déterministes et parité PyBoy à phase fixe sur les 44 trajectoires. Vérifier les vecteurs locaux et les V1 disponibles dans les archives [de profondeur](PROFONDEUR.md), l'état initial, K9, les issues N,J,U,V par rejeu complet des substitutions, et l'absence de fuite temporelle. Contrôler les rayons par une seconde lecture cumulative des historiques. Signaler toute anomalie sans retirer de paire.
