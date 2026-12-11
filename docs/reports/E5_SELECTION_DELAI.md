# E5 — Sélection du délai sur l’apprentissage seul

## Protocole fixé le 11 décembre 2026

Essai de banc après la [confirmation à délai fourni](../../missions/E5_CHAMBRE_ECHO.md#résultats-de-confirmation) au commit `398e45e`. La question est de savoir si un choix effectué au seul vu de l'apprentissage retrouve le délai de la source synthétique et conserve le gain réactif sur les réponses suivantes.

- Utiliser les 64 graines 129 à 192, jamais utilisées ici, et les quatre délais réels 0, 1, 3 et 7. Conserver les générateurs, la règle de réponse, les sept ticks de préremplissage, la bande appariée et les deux bras du banc précédent. Chaque délai réel utilise les mêmes flux pseudo-aléatoires par graine.
- Dans chaque bras et pour chaque bande, partir d’une table témoin à deux cases et de quatre tables candidates à quatre cases, une par décalage 0, 1, 3 et 7. Initialiser toutes les cases à 128. Sur les ticks 0 à 255, prédire avant d’observer la réponse, accumuler les erreurs quadratiques entières de ces prédictions, puis mettre à jour les cases actives selon la loi précédente. À la coupure, choisir **le décalage à plus faible somme d’erreur d’apprentissage**, avec le plus petit décalage en cas d’égalité. Effectuer ce choix séparément pour les deux bras. Le choix n’accède ni au délai réel, ni au type de source, ni à une réponse d’évaluation.
- Geler le décalage choisi et toutes les tables. Mesurer l’erreur sur les ticks 256 à 511 avec l’historique continu. Un témoin gelé sans émission et un modèle gelé auquel le banc fournit le délai réel servent de références. L’évaluation de ce dernier est descriptive. Elle ne modifie aucun choix. Contrôler l’intégrité des bandes, l’égalité exacte des sommes du témoin entre bras et le gel des choix et paramètres. Vérifier également que changer toute la partie d’évaluation des émissions et réponses laisse le résultat de l’apprentissage identique.
- **Épreuve principale à trois ticks.** Exiger au moins 58 choix corrects sur 64 dans le bras réactif, un gain Brier réactif moyen ≥ 0,03, une valeur absolue du gain Brier signé moyen en rejeu ≤ 0,01 et une borne basse de l’IC à 95 % du contraste réactif moins rejeu > 0. Les quatre conditions sont requises. IC bilatéral de Student sur les différences appariées par graine, 63 degrés de liberté. Le seuil du rejeu porte sur la moyenne signée. Il ne teste pas l’équivalence. Les autres délais sont descriptifs.
- Publier le nombre de choix de chaque décalage, les égalités, les erreurs de sélection, les gains et les contrastes par délai réel, ainsi que l’écart au modèle à délai fourni. Archiver les choix et les sommes entières d’apprentissage et d’évaluation par graine. Le rejeu a aussi un décalage choisi, mais aucun décalage n’y est causalement correct. La réussite est limitée au catalogue de quatre délais et à cette famille de sources.

## Résultats

Protocole enregistré au commit `24c309f72a9495aba5cec0fe81e99bc46a65ea11` avant mesure. Exécution le 11 décembre 2026 avec Node.js 24.18.0. Les 64 graines ont toutes été utilisées. Le sélecteur a retrouvé le délai réel dans **256 comparaisons réactives sur 256**, avec zéro erreur de choix et zéro égalité entre candidats minimaux dans les deux bras. En réactif, les sommes d’erreur d’évaluation du modèle sélectionné et de celui à délai fourni sont donc identiques pour chaque graine.

| Délai réel | Choix corrects en réactif | Choix en rejeu pour 0 / 1 / 3 / 7 | Gain réactif | Gain en rejeu | Contraste | IC à 95 % du contraste |
|---:|---:|:---|---:|---:|---:|:---|
| 0 | 64/64 | 13 / 12 / 25 / 14 | +0,070649 | −0,001349 | +0,071999 | [0,067231 ; 0,076766] |
| 1 | 64/64 | 14 / 16 / 20 / 14 | +0,065970 | −0,006043 | +0,072013 | [0,067188 ; 0,076838] |
| **3** | **64/64** | **16 / 14 / 16 / 18** | **+0,070253** | **−0,005923** | **+0,076176** | **[0,070387 ; 0,081966]** |
| 7 | 64/64 | 16 / 17 / 12 / 19 | +0,066977 | −0,002684 | +0,069661 | [0,064333 ; 0,074989] |

À trois ticks, les quatre critères sont satisfaits. Le nombre de choix corrects dépasse 58 sur 64, le gain réactif dépasse 0,03, la valeur absolue du gain signé en rejeu reste sous 0,01 et la borne basse du contraste est positive.

Le gain moyen du modèle sélectionné en rejeu est négatif pour chacun des quatre délais. À trois ticks, 57 rejeux sur 64 présentent pourtant un gain d’apprentissage positif et 24 sur 64 présentent un gain d’évaluation positif. Le sélecteur rend un choix même en rejeu. Un décalage choisi ou un gain positif dans un essai isolé ne suffit donc pas à établir une relation causale. Le contraste de +0,076176 cumule le gain réactif et la dégradation moyenne du rejeu. La sélection porte sur un catalogue connu, avec un délai constant et une source synthétique qui recopie l’émission dans une branche de sa loi.

Les contrôles ont réussi sur les 256 bandes appariées. Les 512 apprentissages sont identiques quand on inverse les réponses et émissions de la partie d’évaluation. Celle-ci utilise exclusivement les décalages et tables gelés à la coupure. Les sommes d’erreur du témoin sont identiques entre bras, pendant l’apprentissage comme pendant l’évaluation. Un calcul Python indépendant reproduit les bandes, leurs empreintes, les choix, les tables et toutes les sommes entières des 512 bras. Le rejeu du banc précédent conserve à l’octet près son archive `confirmation.json`.

## Reproduction

```sh
node experiments/e5_lag_selection.js e5-selection.json
cmp e5-selection.json docs/reports/data/e5-delay/selection.json
```

Le code produit un JSON compact et retourne 0 si tous les critères et contrôles sont satisfaits. L’archive suit l’ordre `delays` et, pour chaque bande, l’ordre des bras réactif puis rejeu. Elle contient les états des générateurs, la bande compressée avec le même encodage que le [banc précédent](../../missions/E5_CHAMBRE_ECHO.md#résultats-de-confirmation), les empreintes, les scores entiers, les tables gelées et les statistiques. `training.errors` donne une somme par candidat avant actualisation, dans l’ordre `delays`. `evaluation.provided` utilise le délai fourni à la référence par le banc. SHA-256 du JSON produit avec Node.js 24.18.0 `fe175b7f7047f0536b14740b44a2163c3ee2fbec7b83a0207b79aa2a642745e7`. [Script de sélection](../../experiments/e5_lag_selection.js) · [Données](data/e5-delay/selection.json)
