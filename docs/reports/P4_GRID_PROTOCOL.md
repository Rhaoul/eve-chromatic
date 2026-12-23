# Frontière 53 → 54 sur P4 sans sélection · préenregistrement

Branche `exp/extinction-cellulaire`, base `03f2d5d`. Quelle fréquence de bascule retrouve-t-on hors des [360 observations sélectionnées](ABC22_FIXED.md) ?

## Population

16 lots de 64 graines neuves, 762001 à 763024 inclus. Une préparation P4 par graine et chacun des 32 délais d de l'impulsion, soit 32 768 essais appariés. Aucun filtre de survie, de réponse, de clé ou d'ambiguïté. Garder les répétitions. Critère principal sur toute la grille. Séparer aussi les 21 504 essais compatibles avec l'ancienne grille t = d + s = 22 (d de 1 à 21, s positif) des 11 264 autres (d de 22 à 32). L'entrée de la cellule arrive à d + 1. Pour d ≥ 22 les états avant intervention se répètent par graine, les impulsions ultérieures restent programmées.

## Contraste fixé

Trajectoire intacte N, puis deux reprises du même état complet après 256 + 4 + 21 mises à jour. Remplacer les seules lectures voisines de la cellule 0 à la mise à jour relative 22 par (53,53) ou (54,54). Reprise naturelle dès 23. Suivre jusqu'à 512 inclus, même si extinction antérieure. Première extinction dès que signal et énergie sont nuls ensemble. Zéro comme date signifie aucune extinction observée.

Succès individuel si extinction avec 53 et aucune avec 54. Toute autre issue réfute la généralisation stricte à tous les essais. Compter les extinctions évitées, provoquées, persistantes et les doubles survies, séparément des extinctions déjà acquises avant 22. Conserver toutes ces catégories au dénominateur. Publier dates, délais, lots, nombre de graines avec au moins une bascule et contraste avec N pour distinguer l'effet du remplacement d'une récupération par rapport au témoin.

Décrire les exceptions par état initial (signal, charge, énergie, ressource, entrée au tick 22). Relever signal, énergie et absorption aux ticks 22 et 23. Compter sans en faire un filtre les états de même profil que précédemment (signal 0, charge 105 à 107, énergie 4, ressource 64, poids gauche 32, entrée 0), leurs succès et les succès hors profil. Distinguer une bascule immédiate du signal 0 → 1 d'une différence durable d'issue.

## Vérification

Deux exécutions natives C99. Vérifier la substitution des propres lectures de N et chaque bras contre un rejeu depuis la fin de la préparation, état complet à chaque tick. Recalcul entier des transitions locales 22 et 23. PyBoy à phase fixe sur N et état de départ pour les délais 1, 21, 22, 32 de la première graine de chaque lot. Arrêt sur divergence des contrôles. Intervention sur banc hôte uniquement. Aucun changement de noyau, ROM, oubli ou seuil.
