# P4 · Combien de champs pour transférer la réponse à 601 ?

[Protocole initial](P4_CROSS_601_PROTOCOL.md) `8a3f7a7` sur `465d3dd`,
[puis complément](P4_CROSS_601_FIVE_PROTOCOL.md) `b961851` après
lecture du premier résultat. **Le minimum passe de deux à trois
octets par côté de 596 à 598**, puis revient à deux à 599. La prévision
de deux octets par côté à chaque coupe échoue donc trois fois sur six.

## Configurations minimales

Même fond B de 779041, délais 1 et 3, masques historiques 7 et 11.
Comme dans [la remontée causale](P4_CHAIN_601.md), les trois charges
Q7, Q8 et Q9 viennent de A à 576. Le bras 21 conserve les deux signaux
de B, 29 conserve X7, 23 conserve X9 et 31 reçoit les deux signaux de A.
X désigne le signal et Q la charge. Le numéro du bras décrit uniquement
la préparation à 576.

À chaque coupe après le tick indiqué, deux copies fraîches échangent une
fois les champs indiqués entre le bras incomplet et 31, libre avec libre,
sondé avec sondé (+1 en 8 à 577). Le reste demeure celui du receveur.
Succès si la réponse de 8 à 601, signal sondé moins libre, passe de 0
à −1 dans le bras incomplet et de −1 à 0 dans 31 sur les quatre paires.
Tous les succès reproduisent aussi les deux niveaux bruts de la source.

| Coupe | Côté 7, bras 29 | Côté 9, bras 23 | Deux côtés, bras 21 |
|---|---|---|---|
| 594 | X6 + Q6 | X10 + Q10 | 4 |
| 595 | Q6 + Q7 | Q10 + Q9 | 4 |
| 596 | Q6 + Q7 + (X6 ou X7) | Q10 + Q9 + (X10 ou X9) | 6 |
| 597 | X6 + Q6 + Q7 | X10 + Q10 + Q9 | 6 |
| 598 | X6 + Q6 + Q7 | X10 + Q10 + Q9 | 6 |
| 599 | X6 + Q7 | X10 + Q9 | 4 |

Pour 21, réunir les deux colonnes de champs. À 596 les deux choix
indépendants donnent quatre minima locaux. À 597 et 598, seule la
combinaison des six champs indiqués réussit parmi les 64 combinaisons
locales distinctes. Si la coupe est inconnue entre 594 et 599, cette
même liste de six champs est le plus petit ensemble local commun.
Certains octets copiés sont alors déjà égaux. Par côté, le triplet
de 597 suffit à toutes les coupes.

Le passage de 594 à 599 change aussi la nature des champs nécessaires.
À 594, signal et charge d’une même cellule suffisent par côté. À 595,
deux charges de cellules adjacentes suffisent. À 599, c’est le signal
du second rang avec la charge du premier. Les minima caractérisent
une intervention à état fixé et à échéance donnée. Ils ne mesurent
pas la capacité mémoire de l’organisme.

## Étendue de la recherche et échecs

Le premier banc énumère tous les sous-ensembles de X et Q des cellules
6, 7, 9 et 10 et tous les ensembles d’au plus quatre champs X ou Q
sur les 16 cellules. Les octets identiques dans les deux conditions
sont omis. Les quatre paires ont les mêmes champs variables. Aucun
ajout d’un champ local à un succès local ne fait perdre le transfert.

Sur 49 076 tests appariés hors 72 témoins positifs, 632 succès
réciproques, 37 896 transferts uniquement du bras incomplet vers 31
et 10 548 échecs dans les deux sens. Aucune réponse tierce.
Le complément sur 21 écarte les quintuplets à 596, 597 et 598.
Sur respectivement 8 008, 17 472 et 17 472 tests de cinq champs,
aucun succès réciproque. Au total 40 352 transferts uniquement vers
31 et 2 600 échecs dans les deux sens. Ces comptes incluent les
quintuplets locaux rejoués. Les deux campagnes se recouvrent.

Ainsi la **taille minimale** est établie sur l’anneau parmi X et Q.
La liste des sextuplets est exhaustive seulement dans le voisinage
étudié. Le complément dépend du premier résultat et ne constitue pas
une réplication. Une graine et quatre paires apparentées.

Vérification exploratoire après analyse, pour chaque paire et coupe
les ensembles locaux réussissant sur 21 sont exactement les unions
d’un succès de 23 et d’un succès de 29. En filtrant les échanges
locaux de swaps sur both = 1, comparer les ensembles eux-mêmes,
sans compter les témoins ring. On obtient pour 21 successivement
1, 16, 9, 1, 1 et 4 succès par paire. Cette décomposition observée
ne démontre pas l’indépendance dynamique des deux côtés.

Prochaine question, à 596, pourquoi X7 peut-il remplacer X6 avec
les mêmes charges, alors que cette possibilité disparaît à 597 ?
Comparer les transitions libres et sondées des deux triplets
jusqu’à 601, avec retrait de chaque champ comme témoin.

## Reproduction

Python 3.12.9, GCC MSYS2 16.1.0, C99 -O2. [Premier banc](../../experiments/p4_cross_601.py)
et [complément](../../experiments/p4_cross_five.py) réutilisent le
[pilote](../../experiments/p4_chain_601.c). Dossiers de collecte neufs.

```sh
python -B experiments/p4_cross_601.py build/cross_new
python -B experiments/p4_cross_five.py build/five_new
python -B experiments/p4_cross_601.py docs/reports/data/p4_cross_601 build/cross_check
python -B experiments/p4_cross_five.py docs/reports/data/p4_cross_five build/five_check
```

Deux exécutions identiques par collecte. Respectivement 42 952 et
43 484 reprises distinctes après déduplication, 2 704 000 et 2 627 712
transitions cellulaires recalculées. Contrôles de restauration, des
octets, des tirages et des témoins sans échange. 888 comparaisons
historiques puis 484 contrôles de recouvrement concordants. CSV
reproduits octet par octet. Banc natif, noyau, ROM, oubli et seuils
inchangés.

[Minima](data/p4_cross_601/minima.csv) et [synthèse](data/p4_cross_601/summary.csv)
du premier banc. all désigne l’intersection locale des six coupes.
[Échanges initiaux](data/p4_cross_601/swaps.csv.xz) et
[complément](data/p4_cross_five/swaps.csv.xz), fix depuis 31,
reverse vers 31. Flux natifs et empreintes décompressées dans les
mêmes dossiers, ordre de première apparition des reprises dans prepare,
180 octets par tick après la coupe jusqu’à 601.
