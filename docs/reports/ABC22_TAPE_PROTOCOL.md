# Signaux voisins au tick 22 · préenregistrement

Branche `exp/extinction-cellulaire`, base `f33c447`. Les lectures voisines sans impulsion distinguent-elles les membres des [205 paires ABC22](data/abc22/union.csv) que les lectures intactes confondent ? Étude descriptive conditionnelle sur les 190 positifs et 170 négatifs distincts déjà sélectionnés. Conserver les répétitions dans les paires et leur ordre, sans ajouter les 217 paires antérieures. SHA-256 du CSV en LF `415565b5393a0979433a258827108b67c3a410d7e3af37fb2fbc67a5e1d95b0f`.

## Mesures gelées

Même graine et préparation P4. Juste avant la mise à jour relative t = d + s = 22, lire les signaux ordonnés des cellules 15 et 1 reçus par la cellule 0. N est la boucle intacte avec impulsion au délai d. T est la bande obtenue sans cette impulsion, en conservant la préparation. T est la source de J, distincte de l'état propre de J. Comparer les états après 21 mises à jour relatives, sans utiliser le futur dans les lectures.

- Critère principal par paire, nombre dont les deux membres diffèrent sur le couple T. Publier chaque échec. Contrôle obligatoire, égalité du couple N dans chaque paire, imposée par K7.
- Distinguer gauche seule, droite seule, les deux et aucune. Comparer aussi les écarts signés T − N. Pour chaque observation distincte, par classe, compter les changements entre N et T et publier les écarts. Compter les positifs et négatifs ayant encore au moins un opposé de même T parmi leurs paires initiales.
- Mesure secondaire, calculer pour chaque source (g, h) la diffusion entière (w × g + (64 − w) × h + 64 × x) div 128 avec le poids gauche w et le signal x du même receveur N avant mise à jour. Compter les paires distinguées après cette opération et la direction des écarts entre positif et négatif. Ce calcul garde le receveur fixe et ne reconstruit pas J.

## Contrôles et limites

Deux exécutions natives C99. Vérifier la clé d'union et les issues N, J, U, V à 512 contre les archives, avec substitutions complètes dans les deux sens. Vérifier N et T sous PyBoy à phase fixe sur les deux premières observations distinctes de chaque lot représenté, triées par graine puis délai (ou la seule disponible). Recompter depuis les relevés. Arrêter en cas de divergence. Aucune adaptation de seuil ou apprentissage. Une séparation sur ces paires ne démontre ni causalité du seul couple ni accès de l'organisme à la bande. Aucun changement de noyau, de ROM ou d'oubli.
