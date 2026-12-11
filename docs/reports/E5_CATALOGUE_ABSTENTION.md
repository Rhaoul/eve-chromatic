# E5 — Catalogue de 0 à 7 ticks et abstention

## Plan fixé le 11 décembre 2026

Suite de l'[épreuve de robustesse](E5_ROBUSTESSE_DELAI.md) au commit `5bbbe0a`. Utiliser les 64 graines inédites 257 à 320. Croiser les quatre lois sensibles aux émissions (copie, copie faible, inversion et XOR avec l'historique) avec les huit délais réels 0 à 7. Ajouter une condition de source autonome, sans délai réel. Conserver les générateurs, le préremplissage de sept ticks, les lois de réponse et le rejeu apparié. Tous les sélecteurs reçoivent les mêmes données dans chaque bras. Les 33 conditions forment 2 112 comparaisons appariées.

1. **Sélecteur actuel.** Tester les décalages 0, 1, 3 et 7. Calculer les erreurs quadratiques entières de prédiction avant chaque correction sur les 256 ticks d'apprentissage. Choisir le plus petit décalage d'erreur minimale.
2. **Catalogue complet.** Appliquer la même règle aux huit décalages 0 à 7.
3. **Catalogue complet avec abstention.** Reprendre le choix du catalogue complet. Le retenir uniquement si son gain Brier d'apprentissage sur le témoin est ≥ 0,02 **et** si son avance sur le deuxième candidat est ≥ 0,01. Le deuxième candidat est le meilleur des sept candidats restants, y compris un éventuel ex æquo. Diviser les différences des sommes entières par `256 × 255²`. En cas d'abstention, utiliser la table témoin à deux cases, avec l'historique seul. Les seuils sont des critères de travail fixés avant cette campagne. L'abstention n'utilise aucun score calculé sur l'évaluation.

Geler choix, décisions et tables à la coupure. Évaluer sur les 256 ticks suivants, sans remise à zéro de l'historique. Compter séparément choix exacts retenus, choix erronés retenus et abstentions. Publier le nombre de candidats retenus par décalage, les motifs d'abstention et les gains Brier sur **tous** les essais, avec un gain nul quand le témoin sert de repli. Utiliser des IC à 95 % bilatéraux de Student sur les différences appariées par graine. Les comparaisons par condition sont descriptives et les IC ne sont pas corrigés pour multiplicité.

- **Copie, inversion et XOR.** Pour chacun des huit délais et de ces trois lois, le catalogue complet sans abstention doit retrouver le délai au moins 58 fois sur 64. Avec abstention, exiger au moins 58 choix exacts retenus sur 64, un gain réactif moyen ≥ 0,03, une valeur absolue du gain signé moyen en rejeu ≤ 0,01 et une borne basse de l’IC du contraste réactif moins rejeu > 0.
- **Spécificité de l’abstention.** Attendre au plus 6 délais retenus sur 64 dans chacun des 33 bras rejeu et dans le bras réactif de la source autonome. Dans cette dernière condition, exiger en outre que l’IC du contraste inclue zéro et que la valeur absolue de sa moyenne soit ≤ 0,01.
- **Copie faible.** Publier la récupération du vrai délai, la couverture et le gain, sans seuil de réussite additionnel. Une abstention face à ce signal causal faible constitue un résultat à quantifier.

Vérifier l’égalité exacte des bandes et du témoin entre bras, le gel des choix et des tables, et l’invariance des choix et de la décision d’abstention à l’inversion des émissions et réponses d’évaluation. Vérifier les interventions de la même façon que dans l'épreuve précédente. Conserver les résultats par graine, les sommes entières, les bandes et empreintes. Publier les échecs sans ajuster ces seuils.

## Résultats

Plan enregistré au commit `e57e496c4b9261a5a1740a28427ad0d6c472c76a` avant mesure. Exécution du banc le 11 décembre 2026 avec Node.js 24.18.0. Les 64 graines 257 à 320 ont toutes été utilisées. Toutes les conditions dotées de critères prédéfinis les satisfont.

| Loi | Choix exacts, actuel | Choix exacts, 0–7 | Choix exacts retenus, 0–7 avec abstention | Gain réactif moyen, actuel / 0–7 / avec abstention |
|---|---:|---:|---:|---:|
| Copie | 256/512 | 512/512 | 512/512 | +0,032827 / +0,068685 / +0,068685 |
| Inversion | 256/512 | 512/512 | 512/512 | +0,032157 / +0,069041 / +0,069041 |
| XOR avec l’historique | 256/512 | 512/512 | 512/512 | +0,032571 / +0,068511 / +0,068511 |
| Copie faible | 153/512 | 218/512 | 2/512 | −0,000825 / −0,001837 / −0,000127 |

Chaque condition de copie, d’inversion et de XOR donne 64 choix exacts sur 64 avec le catalogue complet, avec ou sans abstention. Le sélecteur actuel atteint aussi 64 sur 64 pour chacun de ses quatre délais, et zéro sur 64 pour chacun des quatre autres. Avec abstention, le gain réactif moyen par condition va de 0,064996 à 0,072955 sur ces trois lois. Le gain en rejeu est nul par construction du repli et la plus petite borne basse d’IC du contraste vaut 0,060983.

**Abstention et signal faible.** La règle n’a retenu aucun délai dans les **2 112 rejeux** et aucun dans les **64 essais avec la source autonome** du bras réactif. Sans abstention, le sélecteur rend un choix à chaque essai. En copie faible, la règle s’abstient dans 508 essais réactifs sur 512. Elle retient deux choix exacts et deux erronés. Le gain est sous le seuil dans les 508 abstentions, et l’avance dans 487 d’entre elles. Le gain d’évaluation moyen est légèrement négatif sur l’ensemble de la copie faible.

| Délai réel en copie faible | Choix exacts, actuel | Choix exacts, 0–7 | Choix exacts retenus | Choix erronés retenus | Abstentions |
|---:|---:|---:|---:|---:|---:|
| 0 | 43 | 34 | 1 | 0 | 63 |
| 1 | 41 | 28 | 1 | 0 | 63 |
| 2 | 0 | 26 | 0 | 0 | 64 |
| 3 | 34 | 21 | 0 | 2 | 62 |
| 4 | 0 | 34 | 0 | 0 | 64 |
| 5 | 0 | 29 | 0 | 0 | 64 |
| 6 | 0 | 21 | 0 | 0 | 64 |
| 7 | 35 | 25 | 0 | 0 | 64 |

L’élargissement améliore la récupération du délai en copie faible sur l’ensemble des huit délais. Pour les quatre délais que le sélecteur actuel pouvait déjà choisir, il la réduit de 153/256 à 108/256. Le gain moyen d’évaluation se dégrade également quand on étend le catalogue sans abstention. Les résultats montrent un compromis entre couverture et précision quand le signal est faible. Avec la source autonome, le sélecteur actuel donne même un contraste descriptif de +0,004379 (IC à 95 % [0,000155 ; 0,008602]), alors que l’intervention ne change aucune réponse. Avec le catalogue complet sans abstention, le contraste de +0,001542 a un IC qui inclut zéro. Avec abstention, tous les essais reviennent au témoin et le contraste vaut zéro.

**Contrôles.** Les 2 112 paires ont la même bande et les mêmes sommes du témoin dans les deux bras. Les 4 224 bras gardent les mêmes résultats d’apprentissage et d’abstention après inversion de leurs *données* d’évaluation. Choix et tables sont gelés. À passé et tirage fixés, forcer le bit lu change 16 437 réponses sur 32 768 par condition en copie, inversion et XOR, 4 139 en copie faible et zéro avec la source autonome. Aucun rejeu ne change. Un recalcul indépendant en Python a reproduit chaque bande, empreinte, compte d’intervention, table, choix, décision et somme d’erreur. Le rejeu du précédent banc de robustesse conserve son archive octet pour octet.

Ces résultats portent sur quatre lois synthétiques à délai fixe de 0 à 7. Le faible taux de rétention sur les contrôles concerne les seuils choisis ici et les bandes de cette campagne. Les délais au-delà de sept et les transitions entre délais restent hors de l’essai.

## Reproduction et archive

```sh
node experiments/e5_catalogue_abstention.js e5-catalogue.json
cmp e5-catalogue.json docs/reports/data/e5-delay/catalogue_abstention.json
```

Le JSON conserve toutes les conditions (`summary`), les résultats individuels (`runs`) et les comparaisons appariées entre versions. `runs[].entries` suit l’ordre de `summary`. Chaque entrée contient une bande de 64 octets encodée en Base64, dans l’ordre des ticks du bit faible au bit fort, le SHA-256 de la bande décompressée de 512 octets 0 ou 1, et les deux bras dans l’ordre réactif puis rejeu. Les verdicts et raisons d’abstention sont archivés. Le statut de sortie 0 indique que le calcul s’est achevé. SHA-256 du JSON produit avec Node.js 24.18.0 `63dd6cdee2823998e48c6f05826b5283c1cecc5966126b09760c2de7bed815e2`. [Banc de comparaison](../../experiments/e5_catalogue_abstention.js) · [Données](data/e5-delay/catalogue_abstention.json)
