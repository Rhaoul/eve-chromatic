# E5 — Marge de sécurité sur les rejeux

## Plan fixé le 11 décembre 2026

Le [test précédent](E5_CALIBRATION_ABSTENTION.md), au commit `d3d584c`, retient 430 délais exacts sur 512, avec un faux positif en rejeu sur 576. On teste une calibration qui exige une distance minimale des négatifs à la zone d’acceptation.

1. Utiliser les graines inédites 513 à 576 pour calibrer et 577 à 640 pour tester. Garder les huit délais 0 à 7 en copie faible, la source autonome, les émissions appariées, les sept ticks de préremplissage, les 4 096 ticks d’apprentissage et les 256 ticks d’évaluation sur le lot de test. Chaque règle lit les mêmes choix et tables gelés.
2. Garder la grille précédente pour le gain et l’avance (0, 2, 4, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50, 60, 80, 100, 200 en unités de `1/10 000` Brier). Pour la calibration **avec marge de sécurité**, une paire est admissible si aucun des 576 rejeux et des 64 essais réactifs de source autonome n’est retenu même quand **on baisse chacun des deux seuils de 0,0005**. Les deux comparaisons restent inclusives. Appliquer le relâchement sans tronquer les seuils à zéro. Calibrer aussi **sans marge**, avec la même grille et les mêmes graines. Ce témoin impose zéro choix négatif aux seuils nominaux. Dans chaque cas, compter les vrais et mauvais choix aux seuils nominaux. Maximiser les vrais choix retenus, puis minimiser les choix erronés, puis départager par le seuil d’avance le plus élevé et enfin le seuil de gain le plus élevé. Si aucune paire n’est admissible, s’abstenir toujours. Aucune mesure d’évaluation n’entre dans la calibration.
3. Enregistrer dans un commit les deux paires, la grille et l’empreinte des données de calibration avant de générer les graines de test. Sur le test, comparer les deux nouvelles règles, la règle de calibration précédente (gain 0,0015, avance 0,0020) et la règle fixe (0,02 et 0,01). Une abstention utilise la table témoin gelée. Le relâchement des seuils sert uniquement à la calibration.
4. Publier les choix exacts et erronés, abstentions, gains Brier sur toutes les bandes et faux positifs en rejeu et sur la source autonome. Sur les huit délais faibles, donner les différences appariées par graine et IC à 95 % bilatéraux de Student, en particulier le compromis de la règle avec marge face à la règle sans marge sur le même lot. Pour la règle avec marge, exiger au moins 256 choix exacts retenus sur 512, une borne basse positive pour leur hausse face à la règle fixe, un gain réactif moyen positif, et zéro nouveau faux positif face à la règle fixe sur les 576 rejeux et les 64 essais réactifs de source autonome. Rapporter tous les échecs. Une absence de faux positifs observés décrit ce lot de test.

Vérifier l’identité des bandes et des sommes du témoin entre bras, les interventions comme au banc précédent, et le gel des choix et des décisions après apprentissage. Vérifier qu’inverser les réponses et émissions d’évaluation préserve les quantités d’apprentissage dont dépendent les quatre règles. Archiver les choix, décisions, seuils, bandes, empreintes et scores entiers. Réserver toute autre marge à une campagne ultérieure.

## Seuils gelés avant le test

Plan enregistré au commit `3672aef673957c9a037927b8e40c8dbfc7818636`. Calibration avec Node.js 24.18.0 sur les graines 513 à 576, sans score d’évaluation.

| Calibration | Paires admissibles sur 289 | Seuil de gain | Seuil d’avance | Délais exacts retenus sur 512 | Choix erronés | Faux positifs nominaux | Faux positifs après relâchement |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sans marge | 179 | 0,0025 | 0,0030 | 295 | 0 | 0 | 1, source autonome |
| Avec marge | 160 | 0,0040 | 0,0020 | 287 | 0 | 0 | 0 |

Les seuils sont choisis conjointement. La paire avec marge demande un gain plus élevé et une avance plus faible. Ses décisions peuvent donc différer dans les deux sens de celles de la règle sans marge. [Grille et bandes de calibration](data/e5-delay/safety_train.json) · [Seuils gelés](data/e5-delay/safety_frozen.json)

## Test indépendant

Seuils, grille et données gelés au commit `9aca6194e1c23d6c6a6f5425b54c2c5e781862c8` avant la première génération des graines 577 à 640. Exécution du banc le 11 décembre 2026 avec Node.js 24.18.0. Le sélecteur brut retrouve 510 délais sur 512 en copie faible. Les quatre règles évaluent les mêmes 576 bandes avec les mêmes tables gelées.

| Règle | Gain minimal / avance minimale | Délais exacts retenus sur 512 | Délais erronés retenus | Rejeux retenus sur 576 | Source autonome retenue sur 64 | Gain Brier réactif, repli inclus |
|---|---|---:|---:|---:|---:|---:|
| Fixe | 0,0200 / 0,0100 | 0 | 0 | 0 | 0 | 0 |
| Calibration précédente | 0,0015 / 0,0020 | 413 | 0 | 3 | 0 | +0,004190 |
| Nouvelle calibration sans marge | 0,0025 / 0,0030 | 272 | 0 | 0 | 0 | +0,002611 |
| Nouvelle calibration avec marge | 0,0040 / 0,0020 | 244 | 0 | 0 | 0 | +0,001699 |

**La règle avec marge échoue au minimum de récupération.** Elle retient 244 choix exacts sur 512 (47,66 %), sous les 256 prévus. Les autres critères sont satisfaits. Le gain réactif est positif, la récupération augmente par rapport à la règle fixe de 47,66 points (IC à 95 % [42,24 ; 53,08] points) et aucun nouveau négatif n’est retenu.

Face à la calibration sans marge réalisée sur les mêmes graines, la règle avec marge retient **28 délais exacts de moins**. Elle accepte 28 cas que la règle sans marge écarte et en écarte 56 que celle-ci accepte. La différence appariée vaut −5,47 points (IC à 95 % [−10,09 ; −0,85] points) et le gain Brier réactif baisse de 0,000912 (IC à 95 % [−0,001494 ; −0,000330]). Les deux règles ont zéro faux positif observé. La marge de 0,0005 réduit donc la récupération sans réduction observable des faux positifs face à la règle sans marge sur ce lot.

| Délai réel en copie faible | Choix exacts retenus, calibration précédente | Sans marge | Avec marge |
|---:|---:|---:|---:|
| 0 | 52 | 31 | 25 |
| 1 | 48 | 30 | 27 |
| 2 | 54 | 29 | 29 |
| 3 | 49 | 36 | 31 |
| 4 | 56 | 36 | 32 |
| 5 | 55 | 42 | 37 |
| 6 | 49 | 32 | 30 |
| 7 | 50 | 36 | 33 |

La calibration précédente retient trois rejeux, sur deux graines. La graine 603 retient le délai 5 lorsque la bande provient d’une source à délai 3 ou 4. La graine 640 retient le délai 1 lorsque la bande provient d’une source à délai 1. Le gain Brier d’évaluation de ce dernier est même positif (+0,005211). Les deux nouvelles règles écartent ces trois bandes. Le résultat de zéro faux positif reste une observation sur 64 graines appariées, avec plusieurs bandes par graine.

**Contrôles.** Dans les 576 paires de test, bandes et sommes du témoin sont identiques entre bras. Inverser les réponses et émissions d’évaluation laisse toutes les quantités d’apprentissage identiques dans les 1 152 bras. L’intervention modifie 34 445 réponses sur 278 528 par condition de copie faible, zéro dans les rejeux et la source autonome. Un recalcul indépendant en Python a reproduit la grille, les seuils choisis, les bandes, les scores entiers, les tables et les décisions. Les seuils sont restés gelés après mesure.

## Reproduction et archive

```sh
node experiments/e5_replay_safety.js calibrate e5-safety-train.json e5-safety-frozen.json
cmp e5-safety-train.json docs/reports/data/e5-delay/safety_train.json
cmp e5-safety-frozen.json docs/reports/data/e5-delay/safety_frozen.json
node experiments/e5_replay_safety.js test e5-safety-frozen.json e5-safety-test.json
cmp e5-safety-test.json docs/reports/data/e5-delay/safety_test.json
```

Le format de bande et des scores suit le [banc de calibration précédent](E5_CALIBRATION_ABSTENTION.md#reproduction-et-archives). Le lot de test contient en plus les décisions des quatre règles par bras. Le statut de sortie 0 indique que le calcul s’est achevé. Le verdict expérimental se lit dans `summary.pass`. SHA-256 du lot de test `b718b4e8c6d4cc3bf034ae6e89750f9930620967bf39bcb93f075478b4b6c1a8`. [Banc de marge de sécurité](../../experiments/e5_replay_safety.js) · [Données du test](data/e5-delay/safety_test.json)
