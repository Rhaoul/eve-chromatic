# E5 — Trois choix concordants à 2 048 ticks

## Plan fixé le 11 décembre 2026

Le [banc précédent](E5_TAILLES_FENETRE.md), au commit `2b9a1b5`, montre une récupération plus rapide à 2 048 ticks qu’à 4 096 et davantage de rechutes et de rejeux retenus. Cet essai garde le catalogue 0 à 7, le gain minimal **0,0025**, l’avance minimale **0,0030**, le pas de 256 ticks et le banc de copie faible.

1. Utiliser les 64 graines inédites 1 281 à 1 344. Reprendre les délais fixes 1 et 6, les transitions 1 → 6 et 6 → 1 au tick 4 096 et la source autonome. Conserver les flux pseudo-aléatoires communs par graine, les sept ticks de préremplissage, la continuité de la réponse et le rejeu apparié. Vérifier l’égalité pré-changement avec le contrôle fixe initial.
2. Comparer **2 048 sans confirmation**, **2 048 avec confirmation de trois choix** et **4 096 sans confirmation**. Les trois prennent leurs 33 décisions de 4 096 à 12 288 par pas de 256, sur les mêmes bandes et blocs d’évaluation. Chaque ajustement repart de tables à 128 et ne lit que la fenêtre précédente. Pour 2 048 avec confirmation, autoriser le choix au tick courant uniquement si les choix bruts des trois décisions les plus récentes, tick courant compris, sont tous retenus et désignent le même délai. Sinon, émettre une abstention avec la table témoin du bloc. Initialiser ce contrôle avec deux décisions brutes à 3 584 et 3 840, calculées sur leurs seules fenêtres passées, sans les compter dans l’évaluation. Un désaccord ou une abstention brute rompt la série immédiatement. Après confirmation, utiliser les paramètres du bloc courant.
3. Mesurer le temps jusqu’au **premier choix exact retenu**, puis la récupération comparable au banc précédent (deux choix exacts émis consécutifs). Pour la règle de confirmation, la récupération exige donc quatre choix bruts exacts et consécutifs après changement si la série antérieure ne portait pas déjà le nouveau délai. Censurer à 8 192 ticks. Publier les nombres récupérés, médianes parmi les récupérés, moyennes plafonnées et IC à 95 % bilatéraux de Student des différences appariées par graine.
4. Mesurer la stabilité comme précédemment : récupération sans rechute jusqu’au dernier bloc, abstentions ou choix erronés après confirmation, et choix exacts au dernier bloc. Donner la proportion sur toutes les bandes et sur les seules récupérations, et isoler les confirmations au dernier bloc. Compter les décisions erronées, abstentions et gains Brier sur tous les blocs, repli inclus.
5. Mesurer les faux positifs en rejeu à la décision, par bande et par graine avec IC de Wilson à 95 %. Distinguer la source autonome réactive. Comparer la règle des trois choix à 2 048 sans confirmation pour isoler l’effet de cette règle et à 4 096 pour évaluer son compromis. Rapporter les faux positifs supprimés et ajoutés, le temps perdu ou gagné et les rechutes, sans ajuster les seuils ni choisir un autre nombre de confirmations après observation.

Vérifier l’égalité des bandes et du témoin entre bras, les interventions, les préfixes des contrôles fixes et la causalité des fenêtres. Vérifier que la confirmation n’émet aucun choix absent du sélecteur brut du même bloc. Archiver les choix, décisions, scores entiers, bandes et empreintes. L’exécution reste dans le banc JavaScript.

## Résultats

Plan enregistré au commit `9892548c017530a7e812ca43e7d4235afd503d33` avant mesure. Banc exécuté le 11 décembre 2026 avec Node.js 24.18.0. Les 64 graines 1 281 à 1 344 sont toutes utilisées. L’empreinte des seuils gelés a été vérifiée avant calcul.

| Changement | Méthode | Premier exact médian | Récupérés sur 64 | Récupération médiane | Temps moyen plafonné | Sans rechute parmi les récupérés | Exacts au dernier bloc sur 64 |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 → 6 | 2 048 | 2 304 | 62 | 3 456 | 3 896 | 7/62 | 22 |
| 1 → 6 | 2 048, trois choix | 4 224 | 47 | 4 352 | 5 512 | 8/47 | 13 |
| 1 → 6 | 4 096 | 4 096 | 50 | 4 352 | 5 392 | 18/50 | 34 |
| 6 → 1 | 2 048 | 2 304 | 62 | 3 072 | 3 664 | 7/62 | 33 |
| 6 → 1 | 2 048, trois choix | 3 840 | 54 | 4 352 | 5 072 | 12/54 | 23 |
| 6 → 1 | 4 096 | 3 840 | 55 | 4 352 | 5 152 | 22/55 | 41 |

Les temps sont exprimés en ticks depuis le changement. Les médianes portent sur les essais ayant atteint l’événement correspondant. Le plafonnement impute 8 192 ticks aux essais censurés. Avec trois choix, le premier exact est atteint dans 54/64 et 58/64 essais, puis deux décisions exactes émises de suite dans 47/64 et 54/64.

| Comparaison de 2 048 avec trois choix | Changement | Différence de temps plafonné, IC à 95 % | Différence de récupération sans rechute, IC à 95 % |
|---|---|:---|:---|
| Face à 2 048 sans confirmation | 1 → 6 | +1 616 ticks [1 179 ; 2 053] | +1,56 point [−3,87 ; 7,00] |
| Face à 2 048 sans confirmation | 6 → 1 | +1 408 ticks [1 010 ; 1 806] | +7,81 points [−0,28 ; 15,90] |
| Face à 4 096 | 1 → 6 | +120 ticks [−260 ; 500] | −15,63 points [−28,38 ; −2,87] |
| Face à 4 096 | 6 → 1 | −80 ticks [−423 ; 263] | −15,63 points [−28,38 ; −2,87] |

**La confirmation perd l’avantage de vitesse de 2 048.** Face à 4 096, les écarts de temps plafonné sont faibles et les deux intervalles recouvrent zéro. La récupération sans rechute est moins fréquente dans les deux sens. La confirmation n’empêche pas 39 rechutes sur 47 récupérations en 1 → 6 et 42 sur 54 en 6 → 1. Toutes passent par une abstention. Dans chaque sens, une récupération est confirmée au dernier bloc, sans suivi ultérieur. Il reste 65 et 55 décisions erronées retenues après changement, contre 82 et 69 avec 2 048 sans confirmation. Le gain réactif moyen, repli inclus, passe de +0,001336 à +0,000829 (1 → 6) et de +0,001397 à +0,000869 (6 → 1). À 4 096, il vaut +0,001333 et +0,001415. Aucun délai erroné n’est retenu dans les contrôles à délai fixe par les trois méthodes.

## Faux positifs

| Méthode | Décisions en rejeu retenues sur 10 560 | Bandes rejouées retenues sur 320 | Graines avec au moins un rejeu retenu sur 64 | IC de Wilson à 95 % par graine | Source autonome réactive, décisions retenues sur 2 112 |
|---|---:|---:|---:|:---|---:|
| 2 048 | 18 | 11 | 8 | [6,47 ; 22,77] % | 4 |
| 2 048, trois choix | 2 | 2 | 1 | [0,28 ; 8,33] % | 0 |
| 4 096 | 0 | 0 | 0 | [0 ; 5,66] % | 0 |

La confirmation élimine neuf bandes acceptées à tort par 2 048 sans confirmation. Les deux restantes viennent de la même graine **1 337** au tick **7 424**, dans le contrôle de délai fixe 6 et dans le changement 1 → 6. La fenêtre de 4 096 écarte les deux sur ce lot. La règle des trois choix réduit les décisions isolées, et trois fenêtres de 2 048 espacées de 256 partagent une grande partie de leurs données. Le compte par graine évite de traiter ces décisions comme des confirmations indépendantes.

**Contrôles.** Les 128 préfixes avant changement égalent leurs contrôles fixes au délai initial. Bandes et sommes du témoin identiques entre bras. Aucun choix n’est émis par la confirmation sans que le choix brut du bloc soit lui-même retenu. Forcer le bit lu change 100 762 réponses sur 802 816 par condition causale et zéro dans le rejeu ou la source autonome. Un calcul Python indépendant reproduit les 320 bandes et leurs empreintes, toutes les confirmations, les temps de récupération et les comptes de rejeu. Sur quatre graines réparties dans le lot (1 281, 1 302, 1 323 et 1 344), il retrouve aussi les 2 640 scores de bloc des deux tailles et les 80 choix bruts d’initialisation. Le précédent test des tailles de fenêtre reproduit son archive octet pour octet.

## Reproduction et archive

```sh
node experiments/e5_three_choices.js docs/reports/data/e5-delay/safety_frozen.json e5-trois-choix.json
cmp e5-trois-choix.json docs/reports/data/e5-delay/three_choices.json
```

Le format de bande et des blocs suit le [banc précédent](E5_TAILLES_FENETRE.md#reproduction-et-archive). Les blocs `short`, `confirmed` et `long` désignent respectivement 2 048, 2 048 avec confirmation et 4 096. Les deux décisions brutes précédant l’évaluation sont conservées dans `priming`. Les temps censurés, rechutes et faux positifs restent identifiables par graine. SHA-256 de l’archive Node.js 24.18.0 `5d024f675d738620fa895b5dfd3e7b1fb672804cf075aa103b1c1bf04dbb9c3a`. [Banc de confirmation](../../experiments/e5_three_choices.js) · [Données](data/e5-delay/three_choices.json)
