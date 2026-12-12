# E5 — Deux choix concordants à 2 048 ticks

## Plan fixé avant exécution

Suite du [test à trois choix](E5_CONFIRMATION_TROIS_CHOIX.md) au commit `dd8c35f`. Réutiliser le catalogue 0 à 7, le gain minimal **0,0025**, l’avance minimale **0,0030** et le pas de 256 ticks. Aucune recalibration.

- Utiliser les 64 graines inédites 1 345 à 1 408. Reprendre les cinq conditions de copie faible à délai fixe 1 ou 6, de changement 1 → 6 ou 6 → 1 au tick 4 096 et de source autonome. Conserver les flux pseudo-aléatoires communs par graine, le rejeu apparié, les préfixes et l’apprentissage sur les seules données précédant chaque décision.
- Comparer les fenêtres de 2 048 avec **deux** ou **trois** choix bruts retenus et concordants consécutifs, et la fenêtre de 4 096 sans confirmation. Conserver le 2 048 brut comme contrôle. Les décisions évaluées vont de 4 096 à 12 288 inclus, par pas de 256. Préparer les deux méthodes de confirmation avec les mêmes choix bruts aux ticks 3 584 et 3 840. La règle à deux choix utilise seulement les deux plus récents, choix courant compris. Toute rupture provoque une abstention immédiate. Pour chaque bloc, utiliser les paramètres du choix courant ou le témoin courant en cas d’abstention.
- Mesurer le premier choix exact, puis la récupération comparable au banc précédent (deux choix exacts **émis** consécutivement). Censurer à 8 192 ticks depuis le changement. Publier les comptes, les médianes parmi les événements observés, le temps moyen plafonné sur toutes les bandes et les IC de Student à 95 % appariés par graine. Pour le filtre à deux choix, la récupération exige généralement trois choix bruts exacts de suite après le changement.
- Mesurer les rechutes après récupération (abstention et choix erronés), les récupérations sans rechute et les choix exacts au dernier bloc. Isoler les confirmations sans suivi après le dernier bloc. Comparer les gains avec repli et les faux positifs en rejeu à la décision, par bande et par graine avec IC de Wilson à 95 %. Distinguer les choix de la source autonome réactive. Pour la règle à deux choix, relever les bandes acceptées à tort en plus ou en moins face aux deux comparateurs principaux.
- Archiver les bandes, empreintes et scores entiers. Vérifier les interventions sur le bit lu, l’égalité des réponses et du témoin entre bras, les préfixes fixes et la causalité des fenêtres. Vérifier aussi que tout choix confirmé à trois est confirmé à deux et que tout choix confirmé à deux est retenu par le sélecteur brut du bloc. Rapporter les échecs sans ajustement après mesure.

## Résultats

Plan fixé au commit `f7d31f62c5973d50da8a6787600bf38295fc052e`. Le banc Node.js 24.18.0 a utilisé les 64 graines prévues, soit 320 bandes appariées. L’empreinte des seuils antérieurs est vérifiée avant calcul.

| Changement | Méthode | Premier exact médian | Récupérés sur 64 | Récupération médiane | Temps moyen plafonné | Sans rechute parmi les récupérés | Exacts au dernier bloc sur 64 |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 → 6 | 2 048 brut | 2 048 | 63 | 2 560 | 3 196 | 2/63 | 34 |
| 1 → 6 | 2 048, deux choix | 2 560 | 58 | 3 200 | 4 108 | 3/58 | 28 |
| 1 → 6 | 2 048, trois choix | 3 200 | 51 | 3 328 | 4 868 | 4/51 | 24 |
| 1 → 6 | 4 096 | 3 840 | 58 | 4 096 | 4 756 | 14/58 | 31 |
| 6 → 1 | 2 048 brut | 2 304 | 62 | 3 072 | 3 572 | 4/62 | 35 |
| 6 → 1 | 2 048, deux choix | 3 072 | 59 | 3 584 | 4 192 | 5/59 | 29 |
| 6 → 1 | 2 048, trois choix | 3 584 | 55 | 4 096 | 4 864 | 7/55 | 26 |
| 6 → 1 | 4 096 | 3 840 | 57 | 4 096 | 4 988 | 16/57 | 38 |

Les temps sont exprimés en ticks depuis le changement. Les médianes excluent les essais censurés. Le temps plafonné attribue 8 192 ticks à ces essais. Le premier exact avec deux choix survient dans 63/64 et 62/64 essais.

| Deux choix comparés à | Changement | Différence de temps plafonné (IC à 95 %) | Différence de récupération sans rechute (IC à 95 %, points sur 64 bandes) |
|---|---|---|---|
| Trois choix | 1 → 6 | −760 ticks [−1 101 ; −419] | −1,56 [−7,00 ; 3,87] |
| Trois choix | 6 → 1 | −672 ticks [−961 ; −383] | −3,13 [−7,51 ; 1,26] |
| 4 096 | 1 → 6 | −648 ticks [−1 140 ; −156] | −17,19 [−29,42 ; −4,95] |
| 4 096 | 6 → 1 | −796 ticks [−1 193 ; −399] | −17,19 [−28,58 ; −5,79] |

Face à 2 048 brut, deux choix ajoutent 912 et 620 ticks au temps plafonné (IC [551 ; 1 273] et [343 ; 897]). Ils réduisent les décisions erronées retenues après changement de 68 à 57 et de 65 à 58. **Les rechutes restent fréquentes** : 55/58 et 54/59 récupérations rechutent, et une des trois récupérations sans rechute en 1 → 6 est confirmée au dernier bloc, sans suivi ultérieur. Les gains Brier réactifs, repli inclus, restent positifs avec deux choix (+0,001043 et +0,001359). Aucun choix erroné n’est retenu dans les contrôles à délai fixe.

## Faux positifs

| Méthode | Décisions en rejeu retenues sur 10 560 | Bandes rejouées retenues sur 320 | Graines avec au moins un rejeu retenu sur 64 | IC de Wilson à 95 % par graine | Source autonome réactive, décisions retenues sur 2 112 |
|---|---:|---:|---:|---|---:|
| 2 048 brut | 29 | 20 | 10 | [8,71 ; 26,43] % | 5 |
| 2 048, deux choix | 7 | 7 | 4 | [2,46 ; 15,00] % | 0 |
| 2 048, trois choix | 0 | 0 | 0 | [0 ; 5,66] % | 0 |
| 4 096 | 0 | 0 | 0 | [0 ; 5,66] % | 0 |

Deux choix éliminent 13 des 20 bandes acceptées à tort par le sélecteur brut. Ils en retiennent sept de plus que chacun des deux comparateurs principaux sur ce lot, dont trois bandes à délai variable et un rejeu de source autonome. Les cas se répartissent sur les graines 1 355, 1 362, 1 375 et 1 404. Les fenêtres successives se recouvrent, de même que les conditions d’une même graine partagent leurs flux. Les zéros observés décrivent le lot.

**Vérifications.** Bandes, préfixes avant changement et sommes du témoin concordants dans le banc. Les 320 bandes et leurs empreintes ont été recalculées en Python. Ce contrôle retrouve toutes les décisions de confirmation dérivées des choix bruts archivés, les temps de récupération, la stabilité et les faux positifs. Le banc à trois choix précédent recrée son archive à l’octet près.

## Reproduction

```sh
node experiments/e5_three_choices.js docs/reports/data/e5-delay/safety_frozen.json e5-deux-choix.json --two
cmp e5-deux-choix.json docs/reports/data/e5-delay/two_choices.json
```

Le format est celui du banc à trois choix. Le champ `two` décrit la nouvelle méthode et `twoComparisons` conserve ses comparaisons appariées. SHA-256 de l’archive `052dade99968f0b8551dc7a461e74f7ae235db5e84ca88b4d39f65909cae0e26`. [Banc](../../experiments/e5_three_choices.js) · [Données](data/e5-delay/two_choices.json)
