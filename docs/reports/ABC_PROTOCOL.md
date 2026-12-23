# A, B et C sur toute la grille · préenregistrement

Branche `exp/extinction-cellulaire`, base `325d48e`. La séparation des [22 paires P4](DISTANCE.md) se retrouve-t-elle face à tous les opposés de la grille ? Étude descriptive des représentations, sans compression, sans apprentissage et sans règle de classement supplémentaire.

## Lectures fixées

Dans N avant la mise à jour t, K7 est le vecteur local (signal, charge, énergie, ressource, poids gauche, signaux des voisins immédiats). Rr est le couple ordonné des signaux aux cellules 16−r et r. Conserver K7 présent pour tous. Un rang désigne les deux cellules à cette distance, un rayon inclut les rangs intermédiaires.

- A ajoute R2 au présent et aux huit ticks précédents.
- B ajoute R3 au présent et au tick précédent.
- C ajoute R2, R3 et R4 au présent uniquement.

Témoins K7 et K9 (K7, intensité pondérée précédente, moyenne tronquée actuelle de R2). Pour préciser la portée du choix des lectures, mesurer séparément les variantes cumulatives A+ et B+ qui ajoutent tout K7 et tous les rangs jusqu'au rayon indiqué à chaque instant de la fenêtre. C est déjà cumulatif. Ne pas substituer ces témoins à A ou B. Aucune entrée, étiquette, graine, préparation ou heure dans les clés.

## Grille et critères

16 lots neufs disjoints de 64 graines de 758001 à 759024 inclus. Même [cible bilatérale exacte](PROFONDEUR_PROTOCOL.md), cinq préparations, 32 délais et 32 positions, horizon 512. Comparer les observations de tous les lots réunis, sans filtre. Pour chaque représentation, compter les clés mixtes, observations positives et négatives ambiguës, paires de signes opposés avec multiplicité et somme des effectifs minoritaires par clé. Critère descriptif principal, nombre de positifs ayant au moins un négatif de même clé. Publier les arbitrages entre mesures et les résultats par préparation face à toute la grille. Vérifier la sensibilité à l'exclusion des opposés de même graine.

Conserver les [32 tables gelées](CROISEMENT_PROTOCOL.md) pour identifier les cibles manquées par toutes et les fausses alertes C14 communes au même tick. Compter les conflits résiduels pour ces sous-groupes, dont les omissions S16, et pour tous les négatifs C14. Distinguer une observation ambiguë dans A, B et C (opposés éventuellement différents) d'une même paire inséparable dans les trois. Rapporter les paires non séparées par leur union. Aucune ambiguïté ne constitue en soi une alerte.

## Vérifications

Même contrôle de gel, flux natifs doublés, reconstruction Python, audit R12 sur la première graine de chaque lot. Contrôle PyBoy à phase fixe selon le croisement sur 758001 et S16 au délai 13 sur la première graine des 15 lots suivants, fenêtres incluses. Vérifier les comptages par une seconde méthode. Aucun changement de noyau, ROM, oubli ou seuil. Les volumes de lecture diffèrent, aucune égalité de coût matériel supposée.
