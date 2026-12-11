# E5 — Test élargi des seuils sans marge

## Plan fixé le 11 décembre 2026

Prolongement du [test de la marge de sécurité](E5_MARGE_SECURITE_REJEU.md), au commit `a83bb1a`. Garder la règle sans marge déjà gelée, avec un gain préquentiel minimal de **0,0025** et une avance sur le deuxième candidat minimale de **0,0030**. Conserver le catalogue 0 à 7, le départage, les tables et leur mise à jour. Aucun seuil ne sera recalibré.

1. Utiliser les 256 graines inédites 641 à 896. Pour chaque graine, tester les huit délais réels 0 à 7 en copie faible et une source autonome. Conserver les générateurs, les sept ticks de préremplissage, la loi de réponse, les bandes appariées, les 4 096 ticks d’apprentissage et les 256 ticks d’évaluation. Tester la règle sans marge et les seuils fixes historiques sur les mêmes tables gelées.
2. Publier, globalement et par délai, les choix exacts avant abstention, les délais exacts et erronés retenus, les gains d’évaluation avec repli et les faux positifs en rejeu. Distinguer les 2 048 rejeux de copie faible, les 256 rejeux de source autonome et les 256 essais réactifs de source autonome. Compter aussi les graines ayant au moins un rejeu retenu à tort sur leurs neuf bandes. Donner un IC de Wilson à 95 % sur cette proportion par graine afin de tenir compte des bandes qui partagent une graine. Les IC des taux de récupération et gains en copie faible utilisent les 256 moyennes par graine et un intervalle bilatéral de Student.
3. Comme dans le test précédent, exiger au moins la moitié des délais exacts retenus (1 024 sur 2 048), une borne basse d’IC positive pour la hausse face aux seuils fixes et un gain réactif moyen positif. Compter tout nouveau faux positif face à la règle fixe comme un échec du critère de non-augmentation observée. Ne modifier aucun seuil après observation.

Vérifier l’identité des bandes et du témoin entre bras, les interventions, le gel après apprentissage et l’invariance des quantités de décision si les données d’évaluation sont inversées. Archiver les choix, décisions, scores entiers, bandes et empreintes. L’estimation de la fréquence des faux positifs s’applique à cette famille de sources et à ce banc.
