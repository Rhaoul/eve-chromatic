# P4 au tick 22 · réplication sur 1 024 nouvelles graines

**Le critère strict est satisfait. Les 205 paires résiduelles ont toutes leurs deux membres en P4 au tick relatif 22.** Aucun contre-exemple parmi les 5 242 880 observations de cette grille. L'exclusion des paires de même graine conserve les 205 paires.

[Préenregistrement 2430408](ABC22_PROTOCOL.md) · [Concentration](data/abc22/concentration.json) · [Chaque paire](data/abc22/union.csv) · [Clés](data/abc22/ambiguity.csv) · [Sous-groupes](data/abc22/groups.csv) · [Contrôles](data/abc22/parity.json)

| Mesure | [ABC initial](ABC.md) | Réplication |
|---|---:|---:|
| Graines | 758001–759024 | 760001–761024 |
| Instants critiques | 8 601 | 8 735 |
| Clés mixtes de l'union | 160 | 159 |
| Positifs ambigus distincts | 192 | 190 |
| Négatifs ambigus distincts | 183 | 170 |
| Paires P4 à 22 des deux côtés | 217 | 205 |
| Toutes autres combinaisons de préparation et de tick | 0 | 0 |
| Paires de même délai | 165 | 150 |

## Ce qui se répète

Les deux campagnes sont analysées séparément. Dans la nouvelle grille, chaque positif peut rencontrer tout négatif des 16 lots, toutes préparations et positions confondues. Un positif est un [instant critique bilatéral](SUBSTITUTIONS.md) où échanger les lectures voisines pendant un tick inverse les deux issues d'extinction opposées à horizon 512. La clé de 31 octets distincts contient K7 présent et les deux signaux ordonnés de chaque rang observé dans la boucle intacte avant la mise à jour. Le rang 2 couvre neuf instants, le rang 3 deux et le rang 4 le présent. Il faut que le même opposé subsiste dans A, B et C.

Le tick relatif se calcule après comparaison, séparément pour chaque membre, en additionnant délai de l'impulsion d et position s. **55 paires ont des délais différents.** Par exemple, 760008 à d = 5, s = 17 et 760366 à d = 3, s = 19 partagent la même clé. Pour les 150 autres, d et s sont identiques. Ajouter ces deux coordonnées laisserait donc au moins ces 150 conflits.

L'union laisse 190 des 8 735 cibles ambiguës (2,18 %). Parmi les 122 omissions communes aux 32 tables gelées, une seule reste ambiguë avec l'union. En P4 à d = 8, s = 14, les graines 760531 et 760571 conduisent toutes deux à l'extinction au tick 23 dans la boucle intacte. Les issues (N, J, U, V) valent respectivement (23, 0, 0, 23) et (23, 23, 23, 23), zéro indiquant l'absence d'extinction observée à 512. La substitution au tick 22 change l'issue de la première seulement.

## Portée

Cette réplication confirme la localisation sur une seconde grille de même taille. Les paires partagent parfois des observations et les positions d'une trajectoire sont dépendantes. On ne peut en déduire une loi universelle, une cause du phénomène au tick 22 ou une performance prédictive hors échantillon. Aucune nouvelle décision n'est apprise. Les tables produisent encore 2 273 fausses alertes communes C14, toutes séparables des positifs par l'union sur cette grille.

La prochaine question serait de comparer, pour les 205 paires, les lectures de la boucle intacte et celles de la bande sans impulsion au tick 22. Mesurer si la différence apparaît dans la bande de substitution aiderait à préciser ce que la cellule peut distinguer à partir de sa seule trajectoire. Cette bande resterait un instrument du banc.

## Contrôles et reproduction

Base `a647a8f`, protocole publié avant acquisition. Windows, GCC MSYS2 16.1.0, C99 entier `-std=c99 -O2 -Wall -Wextra -pedantic -Werror`, Python 3.12.9 et PyBoy 2.9.0. Depuis la racine, avec ROM et symboles PASS 10 de référence, choisir un dossier neuf.

```sh
python -B experiments/crossed.py build/abc22 --abc22
python -B experiments/abc_pack.py build/abc22
python -B experiments/abc_summary.py build/abc22/analysis build/abc22/analysis
python -B experiments/abc22.py build/abc22/analysis 760001
```

Pour vérifier directement les [archives](data/abc22/) avec la bibliothèque standard, exécuter `python -B experiments/abc22.py docs/reports/data/abc22 760001`. Le [contrôle indépendant](../../experiments/abc22.py) extrait les 31 octets par leurs positions physiques et reconstruit les étiquettes depuis les quatre issues. Il retrouve la liste exacte des paires avec multiplicité et le nombre de clés mixtes. Dans concentration.json chaque ligne de locations donne préparation et tick du positif, préparation et tick du négatif, puis effectif. Les autres combinaisons ont un effectif nul.

Les doubles flux natifs concordent, fenêtres incluses. Contrôles Python des 32 décisions gelées, audit R12 sur la première graine de chaque lot, parité à phase fixe sur 59 trajectoires sous PyBoy, soit 38 067 ticks et 2 360 états de fenêtre vérifiés. Le rejeu des archives historiques avec le code adapté reproduit les quatre CSV initiaux à fins de lignes normalisées et les 217 paires du témoin. Aucun changement de noyau, de ROM, d'oubli ou de seuil.
