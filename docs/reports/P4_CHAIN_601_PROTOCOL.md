# P4 · Remonter de 601 à 576, préenregistrement

Base `4f0fd28`. Analyse mécaniste après observation du contraste à 601
dans [P4_FIRST_FIELDS_576](P4_FIRST_FIELDS_576.md). SHA-256 du flux
décompressé `e6952e2dfea47181f842d386ce4210e583e3fe4594df6ff7d3da60be36540348`.
Graine 779041, délais 1 et 3, masques historiques 7 et 11. Uniquement
A → B. Comparer les trois charges (21), plus X7 (23) ou X9 (29),
au transfert des cinq champs (31), sur le même fond B.

## Chronologie et interventions

Distinguer à partir de 576 la différence imposée, la première différence
calculée, les premiers écarts des entrées de 8 (voisins, stimulus),
de la diffusion entière, du signal brut, de la charge, de l’énergie,
du poids et de la réserve, séparément en libre et avec +1 en 8 à 577.
Dater le premier écart de réponse (signal sondé moins libre) et remonter
les termes entiers de 601. Conserver les égalités, y compris à 580 et 592.

Après chaque tick 576 à 600 inclus, depuis une copie fraîche de chaque
branche, remplacer par la valeur de 31 chaque octet différent des
16 cellules et de leurs réserves, un à la fois. Tester aussi ensemble
les deux signaux voisins de 8, la cellule 8 avec sa réserve et les
80 octets. Faire les substitutions inverses comme contrôle de causalité
sur le même fond B. Même sélection de champs en libre et sondé,
même condition chez la source. Une intervention par trajectoire,
puis boucle intacte jusqu’à 601. Inclure les témoins sans substitution.

Succès principal si la réponse à 601 égale celle de la source dans
les deux orientations pour chaque paire. Distinguer les succès dans
un seul sens, les réponses tierces et l’égalité des deux niveaux bruts.
Hypothèse, un même octet de 8 suffit à transporter réciproquement
l’écart à au moins une coupe strictement après 576 pour les trois
comparaisons et les quatre paires. Publier toutes les coupes, échecs
compris. Un échange efficace ne prouve ni l’unicité ni la nécessité
du chemin. Aucune extrapolation à de nouvelles graines.

Deux exécutions natives identiques, état restauré et substitutions
vérifiés, tirages identiques, témoins sans échange conformes aux archives,
recalcul entier des transitions. Arrêt des conclusions si échec technique.
Banc seul, seuils, noyau, ROM et oubli inchangés.
