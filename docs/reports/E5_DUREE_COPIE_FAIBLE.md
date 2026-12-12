# E5 — Durée d’apprentissage en copie faible

## Plan fixé le 11 décembre 2026

Le [banc précédent](E5_CATALOGUE_ABSTENTION.md), au commit `cebd417`, sur 256 ticks d’apprentissage, retient deux délais exacts sur 512 en copie faible. Cet essai isole la durée d’apprentissage. Le catalogue reste 0 à 7 et la règle d’abstention garde les seuils de gain 0,02 et d’avance 0,01.

1. Utiliser toutes les 64 graines inédites 321 à 384. Pour chaque graine, croiser la loi de copie faible avec les huit délais réels 0 à 7. Ajouter une bande de source autonome comme contrôle. Conserver les générateurs, le préremplissage de sept ticks, la loi de réponse et le rejeu apparié. Chaque bande comporte 4 352 réponses.
2. À partir de tables initialisées à 128, entraîner trois sélecteurs sur des préfixes de 256, 1 024 ou 4 096 ticks de la même bande. Garder la prédiction avant correction, la même mise à jour par tick et le départage par le plus petit délai. Geler choix, table et décision à la fin de chaque préfixe. Appliquer les seuils aux différences des sommes entières divisées par `durée × 255²`.
3. Évaluer les trois durées sur les mêmes 256 ticks, de 4 096 à 4 351 inclus. Entre la fin du préfixe et l’évaluation, garder l’histoire de la bande accessible pour lire l’émission décalée et la réponse précédente. Ne faire aucune correction et n’utiliser aucun score de cet intervalle pour décider. En cas d’abstention, utiliser la table témoin gelée à la fin du préfixe de même durée. Calculer le gain face à ce témoin sur tous les essais. Introduire les mêmes données d’évaluation dans chaque comparaison entre durées.
4. Mesurer séparément la récupération brute du délai, les choix exacts et erronés retenus après abstention, le gain Brier, le contraste réactif moins rejeu et les délais retenus à tort en rejeu ou avec la source autonome. La comparaison principale oppose 4 096 à 256 sur les huit délais en copie faible. L’unité appariée est la graine, agrégée sur ses huit délais. Pour les hausses de récupération et les différences de gain, donner un IC bilatéral de Student à 95 % sur les 64 différences par graine. Les résultats à 1 024 et par délai sont descriptifs.
5. Pour qualifier une récupération utile avec abstention, exiger au moins 256 choix exacts retenus sur 512 à 4 096, une borne basse d’IC positive pour la hausse des choix exacts retenus, un gain réactif moyen positif en évaluation et aucun nouveau délai retenu dans un rejeu apparié par rapport à 256. Compter aussi les nouveaux choix sur la source autonome. Une absence d’augmentation observée concerne cet échantillon et ces seuils.

Vérifier l’identité des bandes et du témoin entre bras, le gel après chaque préfixe et l’invariance de l’apprentissage et de la décision quand on inverse tout ce qui suit son préfixe. Vérifier les interventions comme dans le banc précédent. Archiver les choix, décisions, sommes entières, bandes et empreintes. Publier aussi les cas où le délai est bien choisi avant abstention mais écarté par la règle.

## Résultats

Plan enregistré au commit `a2e091f265f63b9496d68e5d87e8c8f68010961d` avant mesure. Banc exécuté le 11 décembre 2026 avec Node.js 24.18.0. Les 64 graines ont toutes été utilisées, soit 512 paires en copie faible et 64 paires sur la source autonome. Les gains sont des différences d’erreur de Brier face au témoin à historique seul, évaluées sur le même segment pour les trois durées.

| Ticks d’apprentissage | Délais exacts avant abstention | Délais exacts retenus | Choix erronés retenus | Rejeux retenus, toutes lois | Gain réactif avant abstention | Gain en rejeu avant abstention | Gain réactif avec abstention |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 256 | 229/512 | 3/512 | 0 | 0/576 | −0,002206 | −0,005985 | −0,000030 |
| 1 024 | 401/512 | 0/512 | 0 | 0/576 | +0,004805 | −0,001289 | 0 |
| 4 096 | 511/512 | 0/512 | 0 | 0/576 | +0,007419 | +0,002509 | 0 |

**Récupération brute.** De 256 à 4 096 ticks, la récupération augmente de **55,08 points** (IC à 95 % [50,02 ; 60,14] points). Le nombre de choix corrects à 4 096 est de 64 sur 64 à chaque délai sauf le délai 1, où la graine 366 sélectionne 5. Le gain réactif avant abstention augmente de 0,009625 (IC à 95 % [0,006163 ; 0,013087]). Le gain du rejeu augmente également. La variation du contraste réactif moins rejeu vaut +0,001132, avec un IC à 95 % [−0,002538 ; 0,004801]. La hausse de l’exactitude du délai et la hausse du contraste prédictif sont donc deux résultats distincts.

**Échec de la récupération avec abstention.** Les trois critères d’utilité échouent à 4 096. Aucun des 511 choix exacts n’est retenu, leur nombre retenu baisse par rapport à 256 (−0,59 point, IC à 95 % [−1,25 ; 0,08] point), et le gain réactif avec repli vaut zéro. Dans les 512 essais à 4 096, même les maxima de gain d’apprentissage (0,009272) et d’avance (0,008080) restent sous leurs seuils respectifs (0,02 et 0,01). À 1 024, certains essais passent le seuil d’avance, mais tous manquent le seuil de gain. À 256, les trois choix retenus sont exacts, mais leur effet cumulé sur le gain moyen d’évaluation est légèrement négatif.

**Faux positifs.** Le critère de non-augmentation observée est satisfait. Aucun rejeu n’est retenu aux trois durées et aucun choix de la source autonome n’est retenu dans le bras réactif. Ce résultat va de pair avec le refus de toutes les réponses en copie faible à 4 096. Il ne valide pas un abaissement des seuils. Un nouvel essai devrait fixer et évaluer séparément toute autre règle de décision.

**Contrôles.** Égalité des bandes et des sommes du témoin dans les 576 paires. Gel des tables et choix sur l’évaluation. Dans les 3 456 ajustements, inverser les données qui suivent le préfixe laisse l’apprentissage et l’abstention identiques. Forcer le bit lu change 34 912 réponses en copie faible sur 278 528 par délai (4 352 ticks × 64 graines), exactement quand la branche de copie est active. Aucun changement dans le rejeu ou la source autonome. Un recalcul indépendant en Python a reproduit chaque bande, empreinte, compte d’intervention, table, choix, décision et somme d’erreur. Le banc précédent, rejoué avec les fonctions communes, reproduit son archive octet pour octet.

## Reproduction et archive

```sh
node experiments/e5_weak_copy_duration.js e5-duree.json
cmp e5-duree.json docs/reports/data/e5-delay/weak_copy_duration.json
```

`runs[].entries` suit les délais 0 à 7 puis la source autonome. `lengths` suit l’ordre 256, 1 024 et 4 096, avec le bras réactif puis le rejeu pour chaque durée. Chaque bande est stockée sur 544 octets en Base64, dans l’ordre des ticks du bit faible au bit fort. Le SHA-256 de bande porte sur 4 352 octets 0 ou 1 avant emballage. Le JSON contient aussi les histogrammes par condition, les décisions individuelles et les IC appariés par graine. Le statut de sortie 0 indique que le calcul s’est achevé. SHA-256 du JSON produit avec Node.js 24.18.0 `7e009a291b04f825e617e061e714224aea299480326133706bfb0eebf6790db9`. [Banc de durée](../../experiments/e5_weak_copy_duration.js) · [Données](data/e5-delay/weak_copy_duration.json)
