# P4 — Poids du récepteur et somme 104, préenregistrement

Base `5dd3fda`. Reprendre les quatre états après 22 de [P4_SUM104](P4_SUM104.md)
dans l’ordre 203, 203G, 203D, 204 (P4, graine 764001, délai 1).
Aucune sélection supplémentaire. Les quatre histoires partagent la même
cellule 0 (signal 0, charge 103, énergie 4, poids gauche 32, réserve 64).
Témoin décompressé P4_SUM104, SHA-256
`1e8c1c0a15947396c2e975fcd4ffcee222c4ccbea513dfef48d276ce437dd107`.

Pour chaque état, fixer une seule fois juste avant 23 le poids gauche w
de la cellule 0 à 31, 32 ou 33 (droite 64 − w). Croiser avec les lectures
(gauche, droite) (53,51), (51,53), (52,52) pour cette cellule au seul
tick 23, sans écrire chez les voisins. Laisser évoluer les poids et la
boucle sans autre intervention jusqu’à 512 inclus, même après extinction.
36 trajectoires appariées du banc. Noyau, ROM et oubli inchangés.

## Prédiction et réfutation

Au tick 23, diffusion entière ⌊(wG + (64 − w)D)/128⌋ et coût de charge 25.
Seuls 31 avec (53,51) et 33 avec (51,53) devraient donner 25, signal nul,
aucune absorption à 24 et extinction à 24 (signal et énergie nuls).
Pour les sept autres combinaisons par état, attendre 26, signal 1,
absorption 4 à 24 et aucune extinction jusqu’à 512. Une seule exception
réfute le profil strict. Publier les exceptions et toute reprise après zéro double.

Comparer par histoire et poids les trois paires de trajectoires complètes
(première différence, égalité, octets d’état différents à 512).
Relever première absorption, premier changement de poids après réglage,
signal et énergie finaux. Vérifier les douze trajectoires à 32 contre le
témoin, la reconstruction des quatre états, la répétabilité native, les
transitions des 16 cellules et la référence naturelle en émulation.
Un défaut de contrôle invalide l’interprétation. Les poids imposés
n’estiment ni leur fréquence naturelle ni une probabilité de survie.
