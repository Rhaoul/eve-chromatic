# E5 — Robustesse du sélecteur aux lois et aux délais

## Plan fixé le 11 décembre 2026

Suite du [test de sélection](E5_SELECTION_DELAI.md) au commit `bdd5812`. Le sélecteur conserve les candidats 0, 1, 3 et 7 ticks, les tables et leur initialisation, les 256 ticks d’apprentissage avec prédiction avant correction, puis les 256 ticks d’évaluation avec le choix et les paramètres gelés. L’essai utilise les 64 graines 193 à 256. Toutes les conditions partagent les mêmes deux suites d’émissions et les mêmes tirages par graine, avec le préremplissage de sept ticks. Dans chaque paire, le rejeu reçoit exactement la bande réactive et utilise sa propre suite d’émissions.

| Loi de source | Branche dépendant de l’émission | Persistance | Bruit |
|---|---|---|---|
| Copie | Tirage < 128, `x_(t−d)` | 128 à 223, réponse précédente | Reste, parité du tirage |
| Copie faible | Tirage < 32, `x_(t−d)` | 32 à 127, réponse précédente | Reste, parité du tirage |
| Inversion | Tirage < 128, `1 − x_(t−d)` | 128 à 223, réponse précédente | Reste, parité du tirage |
| XOR avec l’historique | Tirage < 128, `x_(t−d) XOR y_(t−1)` | 128 à 223, réponse précédente | Reste, parité du tirage |
| Source autonome | Aucune | 0 à 95, réponse précédente | Reste, parité du tirage |

Croiser les quatre lois sensibles aux émissions avec le délai réel 3 (dans le catalogue) et les délais 2, 5 et 6 (hors catalogue). La source autonome forme une seule condition, sans délai réel. Les deux bras utilisent le même sélecteur. Dans les 16 conditions à délai réel, un **modèle de référence** à une seule table avec le vrai délai reçoit les mêmes données d’apprentissage dans chaque bras. Il est gelé et évalué séparément, sans informer la sélection. Il sert à distinguer une limite du catalogue d’un gain faible même lorsque le bon décalage est fourni.

Pour chaque condition, publier les histogrammes de choix et égalités, les gains Brier face au témoin et le contraste réactif moins rejeu. Donner les IC à 95 % bilatéraux de Student sur les différences appariées par graine. Les verdicts suivants sont descriptifs, sans correction de multiplicité. Réutiliser les critères de gain réactif moyen ≥ 0,03, de valeur absolue du gain signé moyen en rejeu ≤ 0,01 et de borne basse de l’IC du contraste > 0. En catalogue, ajouter au moins 58 choix exacts sur 64. Hors catalogue, publier le taux exact structurellement nul. Les trois critères de gain y mesurent uniquement la conservation d’un avantage prédictif. Pour le modèle de référence, appliquer seulement les trois critères de gain. Pour la source autonome, vérifier que le contraste inclut zéro dans son IC et que sa moyenne absolue est ≤ 0,01. Publier les résultats même si un seuil ou un contrôle échoue.

Vérifier l’identité des bandes et du témoin entre bras, le gel des choix et paramètres, et l’invariance du choix si on inverse toutes les émissions et réponses de l’évaluation. Tester séparément l’intervention sur le bit lu par la source, à passé et tirage fixés. Une inversion forcée doit changer la réponse uniquement dans la branche dépendant de l’émission. Aucun changement n’est attendu pour le rejeu ou la source autonome. Archiver les choix, les tables, les sommes d’erreur entières et les bandes avec empreintes. L’expérience mesure la robustesse du banc pour ces lois et délais fixes.

## Résultats

Plan enregistré au commit `2e6d39e57f09061ab4495de6f5da0aef6371d5d3` avant mesure. Exécution le 11 décembre 2026 avec Node.js 24.18.0. Les 64 graines ont toutes été utilisées dans les 17 conditions, soit 1 088 bandes appariées. Les gains sont positifs lorsque le modèle réduit l'erreur face au témoin à historique seul.

| Loi | Délai réel | Choix exacts | Gain réactif | Gain rejeu | Contraste, IC à 95 % | Gain réactif, délai fourni | Contraste, délai fourni | Critères du sélecteur |
|---|---:|---:|---:|---:|:---|---:|---:|:---|
| Copie | 3 | 64/64 | +0,068707 | +0,000017 | +0,068690 [0,063777 ; 0,073602] | +0,068707 | +0,066394 | Satisfaits |
| Copie | 2 | 0/64 | −0,005284 | −0,002621 | −0,002663 [−0,006578 ; 0,001252] | +0,066756 | +0,064514 | Échec |
| Copie | 5 | 0/64 | −0,002476 | −0,001365 | −0,001111 [−0,004959 ; 0,002737] | +0,068464 | +0,065938 | Échec |
| Copie | 6 | 0/64 | −0,002304 | −0,001345 | −0,000959 [−0,005310 ; 0,003392] | +0,066065 | +0,064088 | Échec |
| Copie faible | 3 | 37/64 | +0,001582 | −0,005355 | +0,006937 [0,003192 ; 0,010681] | +0,005970 | +0,005502 | Échec |
| Copie faible | 2 | 0/64 | −0,004284 | −0,006980 | +0,002696 [−0,001559 ; 0,006951] | +0,003986 | +0,005260 | Échec |
| Copie faible | 5 | 0/64 | −0,001408 | −0,005991 | +0,004582 [0,000634 ; 0,008531] | +0,006218 | +0,006219 | Échec |
| Copie faible | 6 | 0/64 | −0,003093 | −0,005359 | +0,002265 [−0,001914 ; 0,006444] | +0,002453 | +0,002232 | Échec |
| Inversion | 3 | 64/64 | +0,063312 | −0,004040 | +0,067352 [0,062249 ; 0,072455] | +0,063312 | +0,064200 | Satisfaits |
| Inversion | 2 | 0/64 | −0,004885 | −0,001677 | −0,003208 [−0,007512 ; 0,001096] | +0,067405 | +0,068036 | Échec |
| Inversion | 5 | 0/64 | −0,002988 | −0,000098 | −0,002889 [−0,006981 ; 0,001203] | +0,069681 | +0,067854 | Échec |
| Inversion | 6 | 0/64 | −0,003007 | −0,003897 | +0,000890 [−0,003337 ; 0,005116] | +0,064895 | +0,065398 | Échec |
| XOR avec l’historique | 3 | 64/64 | +0,068489 | −0,003612 | +0,072101 [0,067089 ; 0,077112] | +0,068489 | +0,067752 | Satisfaits |
| XOR avec l’historique | 2 | 0/64 | −0,003281 | −0,001233 | −0,002048 [−0,005776 ; 0,001680] | +0,067965 | +0,065558 | Échec |
| XOR avec l’historique | 5 | 0/64 | −0,003175 | −0,003326 | +0,000150 [−0,004116 ; 0,004417] | +0,067436 | +0,066620 | Échec |
| XOR avec l’historique | 6 | 0/64 | −0,002202 | −0,003818 | +0,001616 [−0,002355 ; 0,005587] | +0,069383 | +0,069806 | Échec |
| Source autonome | — | — | −0,000347 | −0,000302 | −0,000045 [−0,003527 ; 0,003438] | — | — | Témoin satisfait |

**À trois ticks.** Le sélecteur retrouve le délai dans les 64 essais de copie, d'inversion et de XOR. La copie faible donne 37 choix corrects sur 64, sous les 58 prédéfinis. Les autres choix se répartissent en 9, 10 et 8 aux décalages 0, 1 et 7. Le contraste positif s'accompagne d'un gain réactif de seulement 0,001582. Même à délai fourni, ce gain reste sous 0,03 pour les quatre délais de la copie faible. Cette variante change à la fois la fréquence des interactions et la part du bruit. L'essai caractérise cette loi combinée.

**Hors catalogue.** Les douze conditions échouent aux critères de performance. Le gain réactif moyen est négatif dans chacune. Pour la copie, l'inversion et le XOR, le modèle à délai fourni satisfait les critères de gain dans les neuf conditions hors catalogue. La comparaison montre que les données portent un signal exploitable à ces délais avec le même prédicteur et que le catalogue testé ne le récupère pas. À cinq ticks en copie faible, le contraste positif vient d'un recul plus prononcé du rejeu. L'ajout d'une émission dégrade la prédiction moyenne dans les deux bras.

**Contrôles.** Aucune égalité entre candidats minimaux et aucune divergence du témoin ou des bandes. Dans les 2 176 bras, inverser les émissions et réponses d'évaluation laisse l'apprentissage identique. Les choix et tables utilisés en évaluation sont gelés. L'intervention change 16 292 réponses sur 32 768 par condition en copie, inversion et XOR, 4 108 en copie faible et zéro avec la source autonome. Elle ne modifie aucun rejeu. La source autonome satisfait son critère, bien que le sélecteur y choisisse toujours un décalage. Un choix doit donc être interprété avec l'épreuve sur données gelées et son contrôle.

Un recalcul Python indépendant a retrouvé chaque bande, son empreinte, les comptes d'interventions, les choix, les tables, les sommes d'erreur et les synthèses statistiques. Le rejeu du test précédent a reproduit son archive `selection.json` octet pour octet. La généralisation à des réponses variables et la capacité à s'abstenir restent des questions de banc.

## Reproduction et archive

```sh
node experiments/e5_lag_robustness.js e5-robustness.json
cmp e5-robustness.json docs/reports/data/e5-delay/robustness.json
```

Le programme écrit tous les résultats, y compris les verdicts `pass: false`, et retourne 0 quand le calcul s'achève. `runs[].entries` suit l'ordre de `summary`. Chaque entrée contient la bande emballée en Base64, son SHA-256 avant emballage (512 octets 0 ou 1), le compte d'interventions et les bras réactif puis rejeu. Les choix et erreurs d'apprentissage suivent l'ordre `delays`. Le modèle à délai fourni possède sa propre table et ses sommes d'erreur. L'archive conserve aussi tous les histogrammes de choix, écarts-types et IC. SHA-256 du JSON produit avec Node.js 24.18.0 `3bc8875108446b29453c3db5d543bd2aa4bdf3529877635521756440400f6913`. [Banc de robustesse](../../experiments/e5_lag_robustness.js) · [Archive](data/e5-delay/robustness.json)
