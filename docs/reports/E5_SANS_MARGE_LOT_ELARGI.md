# E5 — Test élargi des seuils sans marge

## Plan fixé le 11 décembre 2026

Prolongement du [test de la marge de sécurité](E5_MARGE_SECURITE_REJEU.md), au commit `a83bb1a`. Garder la règle sans marge déjà gelée, avec un gain préquentiel minimal de **0,0025** et une avance sur le deuxième candidat minimale de **0,0030**. Conserver le catalogue 0 à 7, le départage, les tables et leur mise à jour. Aucun seuil ne sera recalibré.

1. Utiliser les 256 graines inédites 641 à 896. Pour chaque graine, tester les huit délais réels 0 à 7 en copie faible et une source autonome. Conserver les générateurs, les sept ticks de préremplissage, la loi de réponse, les bandes appariées, les 4 096 ticks d’apprentissage et les 256 ticks d’évaluation. Tester la règle sans marge et les seuils fixes historiques sur les mêmes tables gelées.
2. Publier, globalement et par délai, les choix exacts avant abstention, les délais exacts et erronés retenus, les gains d’évaluation avec repli et les faux positifs en rejeu. Distinguer les 2 048 rejeux de copie faible, les 256 rejeux de source autonome et les 256 essais réactifs de source autonome. Compter aussi les graines ayant au moins un rejeu retenu à tort sur leurs neuf bandes. Donner un IC de Wilson à 95 % sur cette proportion par graine afin de tenir compte des bandes qui partagent une graine. Les IC des taux de récupération et gains en copie faible utilisent les 256 moyennes par graine et un intervalle bilatéral de Student.
3. Comme dans le test précédent, exiger au moins la moitié des délais exacts retenus (1 024 sur 2 048), une borne basse d’IC positive pour la hausse face aux seuils fixes et un gain réactif moyen positif. Compter tout nouveau faux positif face à la règle fixe comme un échec du critère de non-augmentation observée. Ne modifier aucun seuil après observation.

Vérifier l’identité des bandes et du témoin entre bras, les interventions, le gel après apprentissage et l’invariance des quantités de décision si les données d’évaluation sont inversées. Archiver les choix, décisions, scores entiers, bandes et empreintes. L’estimation de la fréquence des faux positifs s’applique à cette famille de sources et à ce banc.

## Résultats

Plan enregistré au commit `adc091cccbac5f75b2c527450fcbedfac312b6d2` avant mesure. Exécution du banc le 11 décembre 2026 avec Node.js 24.18.0. Les 256 graines 641 à 896 ont toutes été utilisées. Le script vérifie l’empreinte du fichier de seuils gelé lors de la campagne précédente et refuse tout changement. Aucun score de ce lot n’a servi à sélectionner les seuils.

| Mesure à 4 096 ticks | Seuils fixes historiques | Seuils sans marge gelés |
|---|---:|---:|
| Délais exacts avant abstention | 2 042/2 048 | 2 042/2 048 |
| Délais exacts retenus en copie faible | 0/2 048 | **1 134/2 048** |
| Choix erronés retenus en copie faible | 0/2 048 | 0/2 048 |
| Rejeux de copie faible retenus à tort | 0/2 048 | 0/2 048 |
| Rejeux de source autonome retenus à tort | 0/256 | 0/256 |
| Source autonome, bras réactif retenu à tort | 0/256 | 0/256 |
| Gain Brier réactif en copie faible, repli inclus | 0 | +0,003433 |

Les quatre critères prédéfinis sont satisfaits. Les seuils sans marge retiennent un délai exact dans **55,37 %** des essais réactifs de copie faible (IC à 95 % par graine [52,72 ; 58,02] %). Le gain Brier réactif est positif (IC à 95 % [0,002719 ; 0,004147]) et le gain en rejeu vaut zéro. Aucune des 256 graines n’a de faux positif parmi ses neuf bandes rejouées. L’IC de Wilson à 95 % sur la proportion de **graines avec au moins un rejeu retenu** est [0 ; 1,48] %. Les 2 304 bandes rejouées sont dénombrées séparément pour garder visibles les échecs par bande éventuels, tout en respectant l’appariement dans le calcul d’incertitude.

| Délai réel en copie faible | Choix exacts avant abstention | Choix exacts retenus | Abstentions |
|---:|---:|---:|---:|
| 0 | 256 | 153 | 103 |
| 1 | 256 | 143 | 113 |
| 2 | 254 | 153 | 103 |
| 3 | 256 | 134 | 122 |
| 4 | 254 | 128 | 128 |
| 5 | 255 | 150 | 106 |
| 6 | 256 | 135 | 121 |
| 7 | 255 | 138 | 118 |

**Limites observées.** La règle s’abstient sur 914 essais de copie faible, dont les six sélections erronées et 908 sélections exactes. Dans 913 cas d’abstention, l’avance est sous le seuil. Dans 203 cas, le gain est sous le seuil. Parmi les 1 134 choix exacts retenus, 357 dégradent le score sur la fenêtre d’évaluation face au témoin. Les six erreurs avant abstention sont archivées par graine, délai réel et délai choisi : (741, 4, 0), (777, 2, 5), (817, 5, 7), (826, 4, 2), (851, 7, 4) et (883, 2, 6).

**Contrôles.** Les 2 304 paires ont la même bande et les mêmes sommes du témoin. Inverser les réponses et émissions d’évaluation laisse l’apprentissage et les décisions identiques dans les 4 608 bras. Les choix et tables restent gelés. À passé et tirage fixés, forcer le bit lu change 139 266 réponses sur 1 114 112 par condition de copie faible et zéro avec la source autonome ou les rejeux. Un recalcul indépendant en Python a reproduit chaque bande, empreinte, table, choix, décision et somme d’erreur.

## Reproduction et archive

```sh
node experiments/e5_large_frozen_test.js docs/reports/data/e5-delay/safety_frozen.json e5-test-elargi.json
cmp e5-test-elargi.json docs/reports/data/e5-delay/large_frozen_test.json
```

Le format de bande et des scores suit le [banc précédent](E5_MARGE_SECURITE_REJEU.md#reproduction-et-archive). Les résultats individuels, les intervalles par graine, les comptes par délai et les verdicts sont conservés dans le JSON. Les champs historiques `fixedRetained` et `calibratedRetained` désignent ici le seuil fixe et la règle sans marge gelée. SHA-256 de l’archive Node.js 24.18.0 `a6f925e152f750acec92e6a1437d0b40169538bcbf698ae672ae87228b0d7c86`. [Banc de test élargi](../../experiments/e5_large_frozen_test.js) · [Données](data/e5-delay/large_frozen_test.json)
