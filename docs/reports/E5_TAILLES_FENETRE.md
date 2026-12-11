# E5 — Vitesse et stabilité selon la taille de fenêtre

## Plan fixé le 11 décembre 2026

Suite du [test à fenêtre glissante de 4 096 ticks](E5_FENETRE_GLISSANTE.md) au commit `2a22ea7`. Comparer les tailles **1 024**, **2 048** et **4 096** avec le catalogue 0 à 7, le gain minimal **0,0025** et l’avance minimale **0,0030**. Chaque seuil porte sur une moyenne de la fenêtre considérée. Aucune recalibration.

1. Utiliser les 64 graines inédites 1 217 à 1 280. Reprendre les cinq conditions de copie faible à délai fixe 1 ou 6, de changement 1 → 6 ou 6 → 1 au tick 4 096, et de source autonome. Conserver les flux pseudo-aléatoires communs, le préremplissage, la continuité de la réponse et le rejeu exact de chaque bande. Vérifier l’égalité pré-changement avec le contrôle fixe initial.
2. Prendre les mêmes 33 décisions, de 4 096 à 12 288 par pas de 256. À chacune, réinitialiser à 128, entraîner sur les 1 024, 2 048 ou 4 096 ticks juste avant la décision en lisant la réponse antérieure à la fenêtre, puis geler choix, abstention et tables pour le bloc de 256 ticks suivant. Aucun variant ne décide avant 4 096. Les trois tailles utilisent les mêmes blocs d’évaluation. Inclure le sélecteur continuellement gelé après son apprentissage initial de 4 096 ticks comme repère.
3. Mesurer la **vitesse** à la deuxième de deux décisions exactes retenues consécutives, avec censure et plafonnement à 8 192 ticks depuis le changement. Publier récupérations, temps médian parmi les récupérés, moyenne plafonnée sur toutes les bandes et IC à 95 % bilatéral de Student des différences appariées par graine entre chaque fenêtre courte et celle de 4 096. Une borne haute négative indique un temps plafonné plus court sur ce lot.
4. Mesurer la **stabilité** par le nombre de bandes qui récupèrent et restent exactes à chaque décision du moment de confirmation au dernier bloc, par le nombre de rechutes après confirmation (abstention ou choix erroné), et par les choix exacts au dernier bloc. Donner la proportion de récupérations sans rechute sur l’ensemble des 64 bandes ainsi que sur les seules récupérations. Indiquer aussi le nombre de récupérations confirmées au dernier bloc, dont le suivi après confirmation est nul. Publier les choix erronés, abstentions et le gain Brier avec repli. Utiliser les mêmes comparaisons appariées par graine que pour la vitesse.
5. Compter les faux positifs en rejeu par décision, par bande retenue au moins une fois et par graine, avec IC de Wilson à 95 % par graine. Distinguer la source autonome réactive. Pour chaque fenêtre courte, publier aussi les bandes de rejeu nouvellement retenues face à la fenêtre de 4 096, avec leur graine et les décisions concernées. Rapporter les échecs et compromis quels que soient les résultats. Les comparaisons sont descriptives et ne sélectionnent aucune taille après observation.

Vérifier l’égalité des bandes et du témoin entre bras, les interventions sur le bit lu et la causalité des fenêtres précédant chaque bloc. Archiver les choix, décisions, scores entiers par bloc, bandes et empreintes. L’exécution reste dans le banc JavaScript.

## Résultats

Plan enregistré au commit `464045fc7c9ce96dee92bc82ccbb139894ab69f1` avant mesure. Banc exécuté le 11 décembre 2026 avec Node.js 24.18.0. Les 64 graines 1 217 à 1 280 ont toutes été utilisées. L’empreinte des seuils gelés a été vérifiée avant calcul. Le tableau distingue le premier retour confirmé, la stabilité de ce retour et l’état à la fin de l’essai.

| Changement | Fenêtre | Récupérés sur 64 | Délai médian parmi les récupérés | Temps moyen plafonné | Sans rechute parmi les récupérés | Exacts au dernier bloc sur 64 |
|---|---:|---:|---:|---:|---:|---:|
| 1 → 6 | 1 024 | 60 | 2 304 | 3 260 | 0/60 | 22 |
| 1 → 6 | 2 048 | 59 | 3 328 | 3 964 | 5/59 | 32 |
| 1 → 6 | 4 096 | 54 | 4 352 | 5 256 | 13/54 | 32 |
| 6 → 1 | 1 024 | 62 | 2 048 | 3 004 | 0/62 | 20 |
| 6 → 1 | 2 048 | 59 | 2 560 | 3 992 | 9/59 | 31 |
| 6 → 1 | 4 096 | 53 | 4 352 | 5 140 | 14/53 | 36 |

Les temps sont exprimés en ticks depuis le changement. Le sélecteur gelé ne récupère dans aucun essai. Son temps plafonné vaut 8 192 dans les deux sens. La fenêtre de 1 024 est la plus rapide dans les deux sens. Les comparaisons de temps plafonné à 4 096 utilisent toutes les bandes, récupérées ou censurées.

| Changement | Fenêtre comparée à 4 096 | Différence de temps plafonné, IC à 95 % | Différence de récupération sans rechute, IC à 95 % |
|---|---:|:---|:---|
| 1 → 6 | 1 024 | −1 996 ticks [−2 415 ; −1 577] | −20,31 points [−30,44 ; −10,18] |
| 1 → 6 | 2 048 | −1 292 ticks [−1 693 ; −891] | −12,50 points [−22,94 ; −2,06] |
| 6 → 1 | 1 024 | −2 136 ticks [−2 549 ; −1 723] | −21,88 points [−32,28 ; −11,47] |
| 6 → 1 | 2 048 | −1 148 ticks [−1 570 ; −726] | −7,81 points [−19,84 ; 4,22] |

La récupération sans rechute mesure la fraction des **64 bandes** qui gardent un choix exact à chaque décision après confirmation, jusqu’au dernier bloc. Toutes les récupérations de la fenêtre de 1 024 subissent au moins une abstention ultérieure. Des choix erronés réapparaissent aussi dans 1 récupération (1 → 6) et 4 récupérations (6 → 1). Pour la fenêtre de 2 048 en 6 → 1, une des neuf récupérations classées sans rechute est confirmée au dernier bloc et n’a donc aucun suivi après confirmation. Les gains Brier réactifs, repli inclus, sont positifs avec chacune des trois fenêtres dans les deux sens du changement. Ils sont les plus élevés à 2 048 dans ce lot (+0,001162 et +0,001247). Les contrôles fixes montrent aussi 12 choix erronés en 1 024 sur 4 224 décisions réactives, contre zéro pour les autres méthodes.

## Faux positifs

| Méthode | Décisions en rejeu retenues sur 10 560 | Bandes rejouées retenues sur 320 | Graines avec au moins un rejeu retenu sur 64 | IC de Wilson à 95 % par graine | Source autonome réactive, décisions retenues sur 2 112 |
|---|---:|---:|---:|:---|---:|
| Gel | 0 | 0 | 0 | [0 ; 5,66] % | 0 |
| 1 024 | 226 | 142 | 51 | [68,29 ; 87,73] % | 53 |
| 2 048 | 20 | 13 | 8 | [6,47 ; 22,77] % | 1 |
| 4 096 | 1 | 1 | 1 | [0,28 ; 8,33] % | 0 |

Face à 4 096, la fenêtre de 1 024 retient **141 nouvelles bandes** et celle de 2 048 en retient **13** sur l’ensemble des cinq conditions. Pour les deux conditions qui changent, les ajouts sont respectivement 27 et 30 bandes en 1 024, puis 1 et 4 en 2 048. La fenêtre de 4 096 accepte un rejeu de source autonome pour la graine 1 249 au tick 8 448. Ce faux positif n’apparaissait pas dans le lot précédent. Les taux par décision et par bande décrivent les occurrences. Les intervalles par graine tiennent compte des répétitions de décision au sein d’une même bande.

**Contrôles.** Les 128 préfixes avant changement égalent leurs contrôles fixes au délai initial. Bandes et sommes du témoin identiques entre bras, premier bloc identique entre gel et fenêtre de 4 096. Les fenêtres s’arrêtent avant le bloc qu’elles prédisent. Forcer le bit lu change 99 880 réponses sur 802 816 par condition causale et zéro dans les rejeux et la source autonome. Un recalcul indépendant en Python a reproduit les 320 bandes et leurs empreintes, toutes les récupérations, les décomptes de stabilité et de rejeu, ainsi que 5 280 décisions et scores de bloc sur les graines 1 217, 1 238, 1 259 et 1 280. L’archive du précédent test de fenêtre est reproduite octet pour octet.

## Reproduction et archive

```sh
node experiments/e5_window_sizes.js docs/reports/data/e5-delay/safety_frozen.json e5-tailles.json
cmp e5-tailles.json docs/reports/data/e5-delay/window_sizes.json
```

Le format de bande et des blocs suit le [banc précédent](E5_FENETRE_GLISSANTE.md#reproduction-et-archive). Les blocs sont conservés par méthode. `summary` détaille les comparaisons appariées, les rechutes, les bandes de rejeu nouvellement retenues, leurs graines et les ticks concernés. SHA-256 de l’archive Node.js 24.18.0 `973b389668a59535e83bc681182b8c90b408b9d8c298752d7b00db28d3d42076`. [Banc de comparaison](../../experiments/e5_window_sizes.js) · [Données](data/e5-delay/window_sizes.json)
