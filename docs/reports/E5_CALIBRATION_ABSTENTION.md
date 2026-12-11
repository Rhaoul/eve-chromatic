# E5 — Calibration de l’abstention en copie faible

## Plan fixé le 11 décembre 2026

Le [banc précédent](E5_DUREE_COPIE_FAIBLE.md), au commit `5c844ad`, retrouve 511 délais sur 512 avant abstention à 4 096 ticks, mais les seuils fixes les écartent tous. Ce plan isole les seuils de décision. Le catalogue reste de 0 à 7, les tables et leur mise à jour restent celles du banc, et les prédictions d’apprentissage précèdent toujours la correction.

1. **Données.** Utiliser les graines 385 à 448 pour la calibration, puis les graines 449 à 512 pour le test. Dans chaque lot, exécuter les huit délais réels 0 à 7 en copie faible et une condition de source autonome, avec préremplissage de sept ticks, rejeu apparié et flux pseudo-aléatoires communs par graine. Le sélecteur apprend sur 4 096 ticks. Pour le test seulement, réserver les 256 ticks suivants à l’évaluation des tables gelées.
2. **Grille de calibration.** Pour chacun des deux seuils (gain préquentiel sur le témoin et avance sur le deuxième candidat), essayer indépendamment les points `0, 2, 4, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50, 60, 80, 100, 200`, exprimés en unités de `1/10 000` Brier. Employer des comparaisons entières aux bornes inclusives. Écarter toute paire qui retient un délai sur l’un des 576 rejeux ou des 64 essais réactifs de la source autonome de calibration. Parmi les autres paires, maximiser les choix exacts retenus en copie faible. Départager par le moins de choix erronés retenus, puis par le seuil d’avance le plus élevé, puis par le seuil de gain le plus élevé. Si aucune paire n’est admissible, s’abstenir toujours. L’étiquette du délai sert à calculer la réussite de calibration, en dehors du sélecteur. Aucun score d’évaluation n’entre dans la calibration.
3. **Gel.** Consigner dans un commit les deux seuils choisis, le résultat de la grille et l’empreinte des données de calibration avant de générer les graines de test. Comparer ensuite, dans chaque bras de chaque bande de test, la règle fixe (gain 0,02 et avance 0,01) et la règle calibrée. Les deux utilisent les mêmes choix et tables issus de l’apprentissage. En cas d’abstention, évaluer la table témoin gelée. Publier aussi la récupération brute avant abstention.
4. **Décision sur le test.** Exiger au moins 256 choix exacts retenus sur 512, une borne basse d’IC à 95 % positive pour la hausse des choix exacts retenus par rapport à la règle fixe et un gain Brier réactif moyen positif avec repli. Exiger zéro nouveau rejeu retenu par rapport à la règle fixe sur les 576 paires de test et zéro nouveau choix sur la source autonome du bras réactif. Publier les nombres absolus pour les deux règles, y compris les choix erronés retenus et les paires qui changent. Les IC bilatéraux de Student portent sur les 64 différences appariées par graine, agrégées sur les huit délais faibles.

Vérifier l’identité des bandes et du témoin entre bras, le gel après apprentissage et l’invariance des choix et décisions à l’inversion des données d’évaluation. Vérifier les interventions et archiver les seuils, la grille, les décisions, les bandes, les empreintes et les sommes entières. Rapporter tous les échecs sans retoucher les seuils en fonction des graines de test. L’absence de faux positifs observés décrit uniquement le lot concerné.

## Seuils gelés avant le test

Plan enregistré au commit `fc893b73efb6d40d172da42e774d316eb78ea57c`. Calibration avec Node.js 24.18.0 sur les graines 385 à 448. Parmi les 289 paires de seuils, 209 satisfont les contraintes de négatifs en calibration. Le classement prescrit choisit un gain minimal de **0,0015** et une avance minimale de **0,0020**. Cette paire retient 420 délais exacts sur 512, zéro choix erroné, zéro rejeu et zéro essai réactif de source autonome. La règle fixe ne retient aucun essai de calibration. Ces observations servent au choix des seuils. [Grille et données de calibration](data/e5-delay/calibration_train.json) · [Seuils gelés](data/e5-delay/calibration_frozen.json)

## Test indépendant

Seuils, grille et données gelés dans `cee59d866e4363739ac7b43710ac06bc846e48dd` avant la première génération des graines 449 à 512. Test le 11 décembre 2026 avec Node.js 24.18.0. Les deux règles utilisent le même sélecteur et les mêmes tables à 4 096 ticks, puis les mêmes 256 ticks d’évaluation.

| Mesure | Seuils fixes | Seuils calibrés |
|---|---:|---:|
| Délais exacts avant abstention | 511/512 | 511/512 |
| Délais exacts retenus en réactif | 0/512 | 430/512 |
| Délais erronés retenus en réactif | 0/512 | 0/512 |
| Rejeux retenus à tort, toutes lois | 0/576 | 1/576 |
| Source autonome, bras réactif retenu | 0/64 | 0/64 |
| Gain réactif moyen en copie faible, repli inclus | 0 | +0,004386 |
| Gain moyen en rejeu de copie faible, repli inclus | 0 | +0,000045 |

La récupération retenue progresse de **83,98 points** (IC à 95 % [80,23 ; 87,74] points). Le contraste Brier entre bras gagne 0,004341 (IC à 95 % [0,002014 ; 0,006668]). L’amélioration prédictive est une moyenne. Parmi les 430 délais exacts retenus, 144 dégradent le score d’évaluation face au témoin. Le seul délai erroné choisi avant abstention est la graine 504 au délai 4, où le sélecteur propose 0. La règle calibrée l’écarte.

**Le test échoue au critère de non-augmentation des faux positifs.** Le rejeu de la graine 498 reçoit une bande issue d’une source à délai 2. Le sélecteur y propose 5, avec un gain d’apprentissage de 0,002236 et une avance de 0,002696, tous deux au-dessus des seuils gelés. Ce rejeu présente même un gain de 0,022850 en évaluation. L’émission de ce bras n’influence pourtant aucune réponse. La règle fixe s’abstient sur cette même bande. Il n’y a aucun autre nouveau faux positif et aucun seuil n’a été modifié après le test.

| Délai réel en copie faible | Choix exacts bruts | Choix exacts retenus, règle calibrée | Rejeux retenus à tort, règle calibrée |
|---:|---:|---:|---:|
| 0 | 64 | 56 | 0 |
| 1 | 64 | 58 | 0 |
| 2 | 64 | 54 | 1 |
| 3 | 64 | 49 | 0 |
| 4 | 63 | 55 | 0 |
| 5 | 64 | 49 | 0 |
| 6 | 64 | 53 | 0 |
| 7 | 64 | 56 | 0 |

**Contrôles.** Dans les 576 paires de test, bandes et sommes du témoin sont identiques entre bras. Inverser les réponses et émissions d’évaluation laisse l’apprentissage et les deux décisions identiques dans les 1 152 bras. L’intervention modifie 34 793 réponses sur 278 528 par condition de copie faible du lot de test. Elle ne modifie aucun rejeu ni réponse de la source autonome. Un recalcul indépendant en Python a reproduit la grille, le choix des seuils, les bandes, les tables et les sommes entières d’apprentissage et d’évaluation des deux lots. Le banc de durée précédent reproduit son archive octet pour octet.

## Reproduction et archives

```sh
node experiments/e5_calibrate_abstention.js calibrate e5-train.json e5-frozen.json
cmp e5-train.json docs/reports/data/e5-delay/calibration_train.json
cmp e5-frozen.json docs/reports/data/e5-delay/calibration_frozen.json
node experiments/e5_calibrate_abstention.js test e5-frozen.json e5-test.json
cmp e5-test.json docs/reports/data/e5-delay/calibration_test.json
```

Le programme de calibration n’écrit aucun score d’évaluation. Celui de test lit les seuils gelés et conserve les verdicts, y compris `pass: false`. Le code 0 indique que le calcul s’est achevé. Les entrées par graine suivent les délais 0 à 7 puis la source autonome. Chaque entrée donne une bande Base64 (bit faible en premier), son empreinte sur les octets 0 ou 1 avant emballage, puis les bras réactif et rejeu. Les archives conservent les scores entiers, les choix et les décisions. SHA-256 du lot de test `de178134c953f1d136e642ca44b99c38edb1a7cfe413c0781afaf2a15045bb4a`. [Banc de calibration et de test](../../experiments/e5_calibrate_abstention.js) · [Données du test](data/e5-delay/calibration_test.json)
