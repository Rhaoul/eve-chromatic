# E5 — Fenêtre glissante et récupération après changement

## Plan fixé le 11 décembre 2026

Le [banc à délai variable](E5_DELAI_VARIABLE.md), au commit `4bb3f98`, conserve des choix devenus périmés une fois le sélecteur gelé. Cet essai garde le catalogue 0 à 7 et les seuils sans marge **0,0025** et **0,0030**. Il teste la mise à jour sur une fenêtre d’observations passées.

1. Utiliser les 64 graines inédites 1 153 à 1 216. Pour chaque graine, générer en copie faible les délais fixes 1 et 6, les transitions 1 → 6 et 6 → 1 au tick 4 096 et une source autonome sans délai. Conserver les flux pseudo-aléatoires communs par graine, le préremplissage de sept ticks, le rejeu apparié et la continuité de la réponse précédente. Avant le changement, vérifier l’égalité avec la bande du délai initial fixe.
2. À chaque décision aux ticks 4 096, 4 352, …, 12 288 (33 décisions), la **fenêtre glissante** réinitialise les tables à 128, apprend sur les 4 096 ticks précédents, puis choisit ou s’abstient avec les seuils gelés. L’apprentissage est préquentiel, avec la réponse précédente observée juste avant le début de la fenêtre (ou zéro au tick 0) et la même règle de départage. Le choix, la décision et les tables restent figés pour les 256 ticks qui suivent chaque décision. Le **sélecteur gelé** conserve les tables, le délai et la décision appris sur les ticks 0 à 4 095 pendant les 33 blocs. Les deux méthodes coïncident au premier bloc. Les bandes comportent 12 544 réponses, dernier bloc d’évaluation compris.
3. Mesurer la récupération après changement sur chaque bande réactive. L’événement est le **deuxième** choix exact et retenu de deux décisions consécutives, compté en ticks depuis le changement. Sans événement à 8 192 ticks, coder la censure à 8 192. Publier le nombre récupéré, les temps parmi les récupérés, la moyenne de `min(temps, 8192)` sur toutes les bandes et un IC à 95 % apparié de Student sur sa différence glissante moins gelée par graine, dans chaque sens. Donner aussi la récupération parmi les essais dont le délai initial avait été retenu. Rapporter choix erronés, abstentions et gain réactif moyen sur tous les blocs, repli inclus.
4. Compter les décisions erronées en rejeu à la fois sur les 33 occasions, par bande ayant au moins un choix retenu et par graine ayant au moins une telle bande. Donner un IC de Wilson à 95 % pour la proportion de graines, pour respecter la dépendance des fenêtres et des bandes. Mesurer séparément la source autonome réactive et les contrôles à délai fixe. Pour la fenêtre glissante, exiger dans chaque sens au moins 32 récupérations sur 64, une borne haute d’IC négative de la différence de temps plafonné et aucune nouvelle bande de rejeu retenue par rapport au gel. Rapporter tous les échecs. Aucun seuil, pas de fenêtre ni critère de récupération ne sera ajusté après observation.

Vérifier l’égalité des réponses et des sommes du témoin entre bras, les interventions sur le bit lu, la continuité et la causalité des fenêtres. L’apprentissage et l’abstention ne reçoivent aucun tick du bloc qu’ils prédisent. Archiver les choix, décisions, scores entiers par bloc, bandes et empreintes. Cette fenêtre réapprise par lots est un essai de banc JavaScript.

## Résultats

Plan enregistré au commit `d886a76d0a856a5ce73a0a76d72ff19243d26b86` avant mesure. Exécution du banc le 11 décembre 2026 avec Node.js 24.18.0. Les 64 graines 1 153 à 1 216 ont toutes été utilisées. L’empreinte des seuils gelés a été vérifiée avant calcul. Les deux sens satisfont les trois critères prédéfinis.

| Changement | Récupérés, gelé | Récupérés, fenêtre | Délai médian parmi les récupérés, fenêtre | Temps moyen plafonné, gelé / fenêtre | Différence appariée, fenêtre moins gelé (IC à 95 %) |
|---|---:|---:|---:|---:|---:|
| 1 → 6 | 0/64 | 56/64 | 3 840 ticks | 8 192 / 4 836 ticks | −3 356 [−3 807 ; −2 905] ticks |
| 6 → 1 | 0/64 | 50/64 | 4 352 ticks | 8 192 / 5 460 ticks | −2 732 [−3 227 ; −2 237] ticks |

Le délai de récupération compte jusqu’à la deuxième décision exacte consécutive. Parmi les essais qui avaient retenu le délai initial au premier bloc, la fenêtre récupère 28/33 (1 → 6) et 32/39 (6 → 1). Les temps observés chez les récupérés vont de 1 536 à 8 192 ticks et de 2 048 à 8 192 ticks respectivement. La moyenne plafonnée attribue 8 192 ticks aux essais censurés. Pour le gel, tous les essais sont censurés.

| Condition | Méthode | Décisions exactes sur 2 112 | Décisions erronées retenues | Abstentions | Gain réactif moyen, repli inclus |
|---|---|---:|---:|---:|---:|
| 1 fixe | Gel | 1 089 | 0 | 1 023 | +0,001238 |
| 1 fixe | Fenêtre | 1 076 | 0 | 1 036 | +0,002738 |
| 6 fixe | Gel | 1 287 | 0 | 825 | +0,001276 |
| 6 fixe | Fenêtre | 1 240 | 0 | 872 | +0,002955 |
| 1 → 6 | Gel | 0 | 1 089 | 1 023 | −0,002912 |
| 1 → 6 | Fenêtre | 758 | 104 | 1 250 | +0,001993 |
| 6 → 1 | Gel | 0 | 1 287 | 825 | −0,004777 |
| 6 → 1 | Fenêtre | 622 | 141 | 1 349 | +0,001520 |

**Faux positifs.** Chaque méthode retient 0 délai sur 10 560 décisions en rejeu, dans 0 bande sur 320 et 0 graine sur 64. L’IC de Wilson à 95 % sur la proportion de graines avec au moins une bande rejouée retenue est [0 ; 5,66] %. La source autonome réactive donne aussi 0 rétention sur 2 112 décisions pour les deux méthodes.

**Échecs et limites.** Huit bandes (1 → 6) et quatorze bandes (6 → 1) restent censurées. Certaines récupérations sont temporaires. Parmi les essais qui récupèrent, 17 sur 56 et 22 sur 50 n’ont plus de choix exact retenu à la dernière décision. Au dernier bloc, les comptes de choix exacts de la fenêtre sont 39/64 et 31/64. Dans le sens 6 → 1, trois essais ont un choix exact au dernier bloc mais restent censurés faute de deux décisions exactes consécutives. La fenêtre conserve 104 et 141 décisions erronées sur les bandes qui changent. Sur les délais fixes, elle n’ajoute aucun choix erroné et donne un gain moyen plus élevé, avec légèrement moins de décisions retenues. Ces résultats portent sur une seule taille de fenêtre, deux sens de changement et une source synthétique en copie faible.

**Contrôles.** Les 128 préfixes avant changement égalent leurs contrôles fixes au délai initial. Bandes et sommes du témoin identiques entre bras, puis premier bloc identique entre méthodes. Chaque ajustement reçoit uniquement le segment qui précède le bloc et un état précédent connu. L’intervention change 100 118 réponses sur 802 816 par condition causale et zéro dans le rejeu ou la source autonome. Un calcul Python indépendant reproduit les 320 bandes et leurs empreintes, toutes les récupérations et tous les comptes de faux positifs en rejeu. Sur quatre graines réparties dans le lot (1 153, 1 174, 1 195 et 1 216), il recalcule et retrouve les 2 640 décisions et scores de bloc des deux méthodes. Le précédent test à délai variable reproduit son archive octet pour octet avec les fonctions communes réutilisées.

## Reproduction et archive

```sh
node experiments/e5_sliding_window.js docs/reports/data/e5-delay/safety_frozen.json e5-fenetre.json
cmp e5-fenetre.json docs/reports/data/e5-delay/sliding_window.json
```

`runs[].entries` suit `bands`. Les bandes contiennent 12 544 réponses, conservées sur 1 568 octets encodés en Base64, bit de poids faible en premier. Chaque bande inclut les bras réactif puis rejeu. Leurs blocs `frozen` et `window` suivent `ticks` et contiennent les décisions et sommes entières. `summary` conserve les censures et les temps de récupération individuels dans l’ordre des graines. SHA-256 de l’archive Node.js 24.18.0 `82870de6b4cc322f40e380da45f84f1eb3aa72fb2c1677839cbcbd217945b831`. [Banc de fenêtre glissante](../../experiments/e5_sliding_window.js) · [Données](data/e5-delay/sliding_window.json)
