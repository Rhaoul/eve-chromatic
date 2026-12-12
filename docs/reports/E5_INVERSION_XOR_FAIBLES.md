# E5 — Transfert des seuils à l’inversion et au XOR faibles

## Plan fixé le 11 décembre 2026

Le [test élargi](E5_SANS_MARGE_LOT_ELARGI.md), au commit `b0f8310`, a testé les seuils sans marge en copie faible. Cet essai garde le gain préquentiel minimal à **0,0025** et l’avance minimale sur le deuxième candidat à **0,0030**. Il change la transformation du bit émis dans la branche causale. Aucun seuil ni modèle n’est recalibré.

1. Utiliser les 128 graines inédites 897 à 1 024. Pour chaque graine, croiser les délais réels 0 à 7 avec trois lois : copie faible `x_(t−d)`, inversion faible `1 − x_(t−d)` et XOR faible `x_(t−d) XOR y_(t−1)`. Dans chaque loi, la branche causale s’applique si le tirage est inférieur à 32, la persistance de la réponse précédente de 32 à 127, et la parité du tirage ensuite. Ajouter la même source autonome qu’au banc précédent, sans délai réel. Conserver les flux pseudo-aléatoires communs par graine et le rejeu exact de chaque bande.
2. Garder les sept ticks de préremplissage, le catalogue 0 à 7, les tables et leur mise à jour, les 4 096 ticks d’apprentissage et les 256 ticks d’évaluation. Choisir et appliquer l’abstention sur l’apprentissage seul, puis geler choix, décisions et tables. Une abstention utilise la table témoin gelée à historique seul.
3. Pour chaque loi, publier sur 1 024 essais réactifs la récupération brute, les délais exacts et erronés retenus et les abstentions, globalement et par délai. Publier le gain Brier avec repli, les faux positifs en rejeu et le contraste entre bras. Comparer les lois à la copie faible du même lot avec des IC à 95 % bilatéraux de Student sur les différences appariées par graine, agrégées sur ses huit délais. Pour chaque loi, donner aussi le nombre de graines avec au moins un rejeu retenu et son IC de Wilson à 95 %. Distinguer les 128 contrôles autonomes réactifs et leur rejeu.
4. Appliquer par loi les repères opérationnels du test élargi : au moins 512 délais exacts retenus sur 1 024, gain Brier réactif moyen positif et zéro rejeu retenu. Rapporter tout échec, ainsi que tout contrôle autonome retenu. Les estimations comparatives sont descriptives. Les seuils restent gelés après mesure.

Vérifier l’identité des bandes et du témoin entre bras, les interventions sur le bit lu et le gel des choix et des décisions après apprentissage. Vérifier l’invariance du choix et de la décision à l’inversion des données d’évaluation. Archiver les choix, décisions, scores entiers, bandes et empreintes. L’estimation de la fréquence des faux positifs concerne les lois et le banc testés.

## Résultats

Plan enregistré au commit `fd9e37f85af4183e13a1fb7ef2bc2d07dce94784` avant mesure. Exécution du banc le 11 décembre 2026 avec Node.js 24.18.0. Les 128 graines 897 à 1 024 ont toutes été utilisées. L’empreinte des seuils sans marge est vérifiée avant le calcul. Les trois lois satisfont les repères opérationnels prédéfinis.

| Loi | Délais exacts avant abstention | Délais exacts retenus | Choix erronés retenus | Rejeux retenus | Gain Brier réactif, repli inclus |
|---|---:|---:|---:|---:|---:|
| Copie faible | 1 023/1 024 | 574/1 024 | 0 | 0/1 024 | +0,002691 |
| Inversion faible | 1 016/1 024 | 541/1 024 | 0 | 0/1 024 | +0,002644 |
| XOR faible | 1 019/1 024 | 567/1 024 | 0 | 0/1 024 | +0,002664 |

Le taux de délais exacts retenus vaut **52,83 %** en inversion faible (IC à 95 % par graine [49,09 ; 56,58] %) et **55,37 %** en XOR faible ([52,03 ; 58,72] %). Le critère de récupération porte sur le compte observé. L’intervalle de l’inversion recouvre la moitié. Face à la copie faible du même lot, la différence appariée de récupération est de **−3,22 points** pour l’inversion (IC à 95 % [−7,70 ; 1,25] points) et de **−0,68 point** pour le XOR ([−4,11 ; 2,75] points). Pour le gain Brier, les différences appariées valent respectivement −0,000047 (IC [−0,001196 ; 0,001102]) et −0,000027 (IC [−0,000714 ; 0,000660]). Le gain en rejeu est nul pour les trois lois, donc les contrastes réactif moins rejeu ont les valeurs des gains du tableau.

| Délai réel | Copie faible, exacts retenus / bruts | Inversion faible, exacts retenus / bruts | XOR faible, exacts retenus / bruts |
|---:|---:|---:|---:|
| 0 | 66 / 128 | 72 / 126 | 58 / 128 |
| 1 | 75 / 128 | 63 / 128 | 75 / 128 |
| 2 | 78 / 128 | 64 / 127 | 78 / 128 |
| 3 | 71 / 128 | 71 / 128 | 71 / 128 |
| 4 | 71 / 128 | 64 / 125 | 65 / 126 |
| 5 | 74 / 127 | 62 / 127 | 72 / 128 |
| 6 | 68 / 128 | 72 / 127 | 72 / 126 |
| 7 | 71 / 128 | 73 / 128 | 76 / 127 |

**Faux positifs.** Aucun des 3 072 rejeux des lois faibles n’est retenu. La source autonome donne aussi zéro rétention dans ses 128 essais réactifs et ses 128 rejeux. Pour chaque loi et pour l’ensemble des 25 rejeux par graine, 0 graine sur 128 a un rejeu retenu. L’IC de Wilson à 95 % sur cette proportion par graine est [0 ; 2,91] %. Les trois lois partagent le même lot et leurs bandes partagent les mêmes flux au sein d’une graine. Le nombre de bandes ne sert pas de nombre d’observations indépendantes pour cet intervalle.

**Échecs et limites.** Le sélecteur brut propose 1, 8 et 5 délais erronés respectivement en copie, inversion et XOR faibles. L’abstention écarte ces 14 erreurs, ainsi que 449, 475 et 452 délais exacts. Parmi les choix exacts retenus, 185, 190 et 186 dégradent le score sur la fenêtre d’évaluation face au témoin. Les seuils restent utiles en moyenne pour ces lois et cette fréquence d’interaction. Les intervalles appariés recouvrent zéro pour les différences de récupération retenue et de gain entre chaque nouvelle loi et la copie.

**Contrôles.** Dans les 3 200 paires, bandes et sommes du témoin sont identiques entre bras. Inverser les réponses et émissions d’évaluation laisse l’apprentissage et la décision identiques dans les 6 400 bras. Les tables et choix restent gelés. À passé et tirage fixés, forcer le bit lu change 69 452 réponses par condition causale sur 557 056, avec le même compte pour les trois lois et leurs délais. Aucun changement dans le rejeu ou la source autonome. Un recalcul indépendant en Python a reproduit chaque bande, empreinte, table, choix, décision et somme d’erreur. Le banc de copie faible du test élargi reproduit son archive octet pour octet avec les fonctions communes réutilisées.

## Reproduction et archive

```sh
node experiments/e5_weak_law_transfer.js docs/reports/data/e5-delay/safety_frozen.json e5-lois-faibles.json
cmp e5-lois-faibles.json docs/reports/data/e5-delay/weak_law_transfer.json
```

`runs[].entries` suit `bands` et le format du [banc précédent](E5_SANS_MARGE_LOT_ELARGI.md#reproduction-et-archive). Les intervalles par graine, les comptes par délai, les différences appariées et les verdicts sont conservés dans le JSON. SHA-256 de l’archive Node.js 24.18.0 `9ed053ef9a84a30e669f2ae3ca223b92541fee9c33731b07002cebae52e5eb64`. [Banc de transfert](../../experiments/e5_weak_law_transfer.js) · [Données](data/e5-delay/weak_law_transfer.json)
