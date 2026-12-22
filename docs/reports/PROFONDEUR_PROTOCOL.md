# Profondeur du passé local · préenregistrement

Branche `exp/extinction-cellulaire`, base `35ca9c6`. Pour deux observations de même état local mais d'étiquettes opposées, combien de pas supplémentaires faut-il remonter pour trouver la première différence ? Mesure descriptive, sans nouveau prédicteur, sans apprentissage et sans sélection de profondeur sur les résultats.

## Grille et observation

16 lots disjoints de 64 nouvelles graines, 756001–757024 dans cet ordre. Reprendre le [croisement](CROISEMENT_PROTOCOL.md) et les 32 tables gelées comme témoins. Cinq préparations, 32 délais et 32 positions, boucle intacte N. La conséquence étudiée est l'étiquette critique bilatérale au tick t=d+s (issues à 512 opposées entre N et J, inversées dans les deux sens par la substitution d'un seul tick). Un négatif est une position sans cette propriété. Aucun filtrage par F, par réponse ou par graine dans la comparaison principale.

Poser L0 = (x,q,e,r,w,g,h) avant la mise à jour t, Lk le même vecteur k ticks plus tôt. Clé principale K9 = L0 plus T1 (intensité pondérée précédente) et V1 (moyenne spatiale courante à deux liaisons), comme dans le [rapport précédent](CROISEMENT.md). Témoin K7 = L0. Pour les deux clés, ajouter successivement L1, L2, … sans autre variable. La profondeur compte les vecteurs supplémentaires, T1 est déjà inclus au niveau zéro de K9. Aucun accès au temps absolu, au stimulus, à la préparation ou au générateur dans les clés.

## Mesure fixée

Sur la grille entière, former pour chaque clé toutes les paires positif–négatif de même clé, avec multiplicité. La profondeur d'une paire est le premier k ≥ 1 tel que Lk diffère. Chercher tick par tick jusqu'au début du plus court historique commun, y compris l'état initial. Si aucun écart n'apparaît, censurer à cette limite. Aucun remplissage ni utilisation d'une différence de longueur pour départager. Distinguer les paires encore égales des paires non observables aux horizons 0, 1, 2, 4, 8, 16, 32. Publier histogramme exact, médiane et 90e centile au rang supérieur des paires résolues, maximum observé et censure. Refaire le décompte en excluant les paires de même graine.

Pour chaque observation en conflit, la profondeur suffisante contre tous ses opposés est le maximum des premières différences, indéterminée si une paire reste censurée. Rapporter séparément les positifs, les négatifs, les FP C14 communs aux 32 tables et les cibles S16 manquées par toutes, en gardant les observations sans conflit à profondeur zéro dans les dénominateurs. Comparer les sous-groupes aux opposés de toute la grille. Distinguer résultats sur paires et sur observations. Pas d'indépendance présumée des préfixes, aucun seuil d'adoption en jeu.

## Contrôles

Vérifier l'empreinte des tables avant et après. Doubler les flux natifs, reconstruire en Python les décisions, vérifier le raccord du préfixe et les lectures précédentes. Audit R12 sur la première graine de chaque lot. Contrôle PyBoy à phase fixe sur les 44 trajectoires du premier lot (756001) selon le plan précédent et S16 au délai 13 sur la première graine de chaque lot suivant. Vérifier également l'historique local des trajectoires contrôlées. Noyau, ROM, oubli et seuils inchangés.
