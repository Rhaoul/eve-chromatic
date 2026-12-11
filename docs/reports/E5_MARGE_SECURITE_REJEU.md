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
