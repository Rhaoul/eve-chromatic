# E5 — Changement de délai en cours d’essai

## Plan fixé le 11 décembre 2026

Suite du [test des lois faibles](E5_INVERSION_XOR_FAIBLES.md) au commit `3897a41`. Garder les seuils sans marge gelés (gain **0,0025**, avance **0,0030**), le catalogue 0 à 7, les tables et leur mise à jour. La source conserve la loi de copie faible. Seul le délai du bit recopié varie dans les conditions d’intervention.

1. Utiliser les 128 graines inédites 1 025 à 1 152. Pour chaque graine, générer les contrôles à délai fixe 1 et 6, les transitions 1 → 6 et 6 → 1 à chacun des ticks **2 048**, **4 096** ou **4 224**, et un contrôle de source autonome. Conserver les flux pseudo-aléatoires communs par graine, les sept ticks de préremplissage et le rejeu exact de chaque bande. Le délai cible change dès le tick d’intervention (indexation depuis zéro) sans réinitialiser la réponse précédente. Avant ce tick, la bande doit égaler celle du contrôle au délai initial.
2. Apprendre sur les ticks 0 à 4 095. À la coupure, décider du délai et de l’abstention sur l’apprentissage seul. Geler choix, décisions et tables pour les ticks 4 096 à 4 351. Un changement pendant l’évaluation n’entraîne aucune nouvelle sélection. En cas d’abstention, utiliser la table témoin gelée à historique seul.
3. Pour chaque condition et chaque moitié de l’évaluation (4 096–4 223 et 4 224–4 351), publier les délais exacts retenus face au délai alors actif, les délais erronés retenus et les abstentions. Publier aussi les choix retenus du délai initial, du délai final et d’un autre délai, le gain Brier avec repli et les faux positifs en rejeu. Comparer chaque moitié à **la même moitié du contrôle fixe au délai actif**, avec IC à 95 % bilatéraux de Student sur les différences appariées par graine. Les bandes rejouées d’une même graine partagent les mêmes flux. Donner le nombre de graines ayant au moins un rejeu retenu et son IC de Wilson à 95 %.
4. Appliquer par condition causale le repère du banc précédent à la seconde moitié : au moins 64 délais exacts retenus sur 128, gain réactif moyen positif sur cette moitié et zéro rejeu retenu. Rapporter les échecs et les décisions périmées après changement, ainsi que tout contrôle autonome retenu. Les estimations comparatives sont descriptives. Les seuils restent gelés après mesure.

Vérifier l’identité des bandes et du témoin entre bras, les interventions sur le bit lu, le gel après apprentissage et l’invariance des choix et décisions à l’inversion des données d’évaluation. Vérifier que les sommes des deux moitiés reproduisent les sommes sur toute l’évaluation. Archiver les choix, décisions, scores entiers, bandes et empreintes. L’essai évalue un diagnostic à décision gelée face à une source qui change de délai.

## Résultats

Plan enregistré au commit `baa7f8af70b09f22520a2925d96375fc17028dfa` avant mesure. Exécution du banc le 11 décembre 2026 avec Node.js 24.18.0. Les 128 graines 1 025 à 1 152 ont toutes été utilisées, soit 1 152 paires. L’empreinte des seuils gelés a été vérifiée avant calcul. Les deux contrôles à délai fixe satisfont les critères. Les six conditions à délai variable échouent au minimum de 64 délais exacts retenus dans la seconde moitié.

| Délai réel | Tick du changement | Exacts / erronés, première moitié | Exacts / erronés, seconde moitié | Abstentions sur 128 | Gain réactif, première / seconde moitié |
|---|---:|:---|:---|---:|:---|
| 1 fixe | — | 72 / 0 | 72 / 0 | 56 | +0,002386 / +0,001849 |
| 6 fixe | — | 72 / 0 | 72 / 0 | 56 | +0,003715 / +0,003308 |
| 1 → 6 | 2 048 | 1 / 2 | 1 / 2 | 125 | +0,000011 / +0,000378 |
| 6 → 1 | 2 048 | 1 / 1 | 1 / 1 | 126 | +0,000379 / +0,000339 |
| 1 → 6 | 4 096 | 0 / 72 | 0 / 72 | 56 | −0,002180 / −0,003999 |
| 6 → 1 | 4 096 | 0 / 72 | 0 / 72 | 56 | −0,000718 / −0,001901 |
| 1 → 6 | 4 224 | 72 / 0 | 0 / 72 | 56 | +0,002386 / −0,003986 |
| 6 → 1 | 4 224 | 72 / 0 | 0 / 72 | 56 | +0,003715 / −0,001915 |

**Changement pendant l’apprentissage.** Le sélecteur s’abstient dans 125 essais (1 → 6) et 126 essais (6 → 1) sur 128. Chaque sens donne un seul choix du délai final. Les autres choix retenus désignent tous l’ancien délai (deux pour 1 → 6, un pour 6 → 1). Face au contrôle fixe au délai final, la perte de récupération dans la seconde moitié vaut 55,47 points dans chaque sens (IC à 95 % [−64,20 ; −46,74] points pour la différence variable moins fixe).

**Changement après le gel.** Les 72 choix retenus dans chaque condition désignent tous le délai initial. Si le changement intervient à 4 224, la récupération et le gain de la première moitié sont exactement ceux du contrôle au délai initial. À partir du changement, les 72 choix deviennent périmés et le gain est négatif dans les quatre conditions. La perte de récupération dans la seconde moitié face au contrôle au délai actif vaut 56,25 points (IC à 95 % [−64,96 ; −47,54] points pour la différence). La perte de gain Brier à 4 224 vaut −0,007294 pour 1 → 6 (IC à 95 % [−0,010575 ; −0,004013]) et −0,003765 pour 6 → 1 (IC [−0,006644 ; −0,000885]). Les contrôles à délai fixe et le rejeu seul ne révèlent pas cette persistance d’un choix devenu erroné.

**Faux positifs.** Aucun des 1 152 rejeux n’est retenu. Aucun des 128 essais réactifs de source autonome n’est retenu. Sur les 128 graines, zéro présente au moins un rejeu retenu (IC de Wilson à 95 % [0 ; 2,91] %). Ces observations portent sur le contrôle de dépendance en rejeu. Les choix périmés se produisent dans le bras réactif qui a changé de délai.

**Contrôles.** Bandes identiques et sommes du témoin égales entre bras. Les 768 préfixes avant changement égalent leurs contrôles fixes au délai initial. Sur les 2 304 bras, inverser les données d’évaluation conserve l’apprentissage et les décisions. Les tables et choix sont gelés et les sommes des deux moitiés s’additionnent exactement. Forcer le bit lu change 69 939 réponses sur 557 056 par condition causale et zéro dans le rejeu et la source autonome. Un recalcul indépendant en Python a reproduit chaque bande, empreinte, table, choix, décision et somme d’erreur par moitié. Le test antérieur des lois faibles reproduit son archive octet pour octet avec les fonctions communes réutilisées.

## Reproduction et archive

```sh
node experiments/e5_changing_delay.js docs/reports/data/e5-delay/safety_frozen.json e5-delais-variables.json
cmp e5-delais-variables.json docs/reports/data/e5-delay/changing_delay.json
```

`runs[].entries` suit `bands` et le format du [banc précédent](E5_INVERSION_XOR_FAIBLES.md#reproduction-et-archive). Les champs `halves` donnent les sommes d’erreur entières des deux moitiés, dans l’ordre chronologique. Les choix initiaux, finaux et autres, les contrastes et les comparaisons au délai fixe figurent dans `summary`. Pour un contrôle fixe, les comptes initial et final désignent les mêmes choix. SHA-256 de l’archive Node.js 24.18.0 `4041c426390e1da15acaa1ddb5c74d0edf9b7b39b8aa7813379351f75f29ae58`. [Banc de changement de délai](../../experiments/e5_changing_delay.js) · [Données](data/e5-delay/changing_delay.json)
