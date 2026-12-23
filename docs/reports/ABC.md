# A, B et C sur la grille complète

**A laisse 2 015 des 8 601 instants critiques ambigus (23,43 %), C en laisse 3 894 (45,27 %) et B 5 667 (65,89 %).** Les signaux du deuxième rang suivis pendant neuf instants donnent ici la meilleure séparation des trois. Les volumes de données diffèrent. On ne peut donc pas attribuer cet avantage au seul choix du rang ou du passé.

[Préenregistrement 4483050](ABC_PROTOCOL.md) · [Grille entière](data/abc/ambiguity.csv) · [Sous-groupes](data/abc/groups.csv) · [Observations ambiguës](data/abc/conflicts.csv) · [Paires résiduelles](data/abc/union.csv) · [Archives](data/abc/)

## Question et mesure

Sur les [22 paires sélectionnées précédemment](DISTANCE.md), le rang 3 avec un tick de passé et le rayon 4 au présent suffisaient chacun à distinguer tous les opposés de cette liste. Cette fois chaque cible peut rencontrer **tout négatif** des 16 lots réunis. Les 1 024 nouvelles graines (758001 à 759024), cinq préparations, 32 délais d et 32 positions s donnent 5 242 880 observations, dont 5 234 279 négatives. Aucun filtre de réponse ou de déclenchement.

Au tick t = d + s après la stimulation, avant la mise à jour, les lectures viennent de la boucle intacte N. Dans J, la cellule reçoit les lectures voisines d'un essai sans impulsion. Un [instant critique](SUBSTITUTIONS.md) exige des issues d'extinction opposées à 512 ticks et leur inversion dans les deux sens en échangeant ces lectures pendant le seul tick t (U et V). Une observation est ambiguë dès qu'une autre a exactement la même clé et l'étiquette opposée.

K7 comprend signal, charge, énergie, ressource, poids gauche et signaux des deux voisins immédiats. K9 ajoute l'intensité pondérée précédente et la moyenne tronquée actuelle du deuxième rang. A, B et C conservent K7 présent. Chaque rang fournit deux signaux ordonnés. A ajoute le rang 2 présent et ses huit valeurs passées par côté, B le rang 3 présent et précédent, C les rangs 2 à 4 présents. A+ et B+ conservent à chaque instant de leur fenêtre K7 et tous les rangs jusqu'à leur rayon. L'union exige l'égalité simultanée de A, B et C. Les octets indiquent la largeur brute des mesures distinctes dans la clé, hors calcul, indexation et stockage des décisions.

| Lecture | Octets | Clés mixtes | Positifs ambigus | Négatifs ambigus | Paires | Somme minoritaire |
|---|---:|---:|---:|---:|---:|---:|
| K7 | 7 | 48 | 7 376 | 8 598 | 1 503 865 | 2 227 |
| K9 | 9 | 98 | 6 003 | 6 572 | 468 896 | 1 954 |
| A | 25 | 570 | 2 015 | 1 490 | 6 789 | 1 013 |
| B | 11 | 213 | 5 667 | 5 404 | 114 993 | 1 893 |
| C | 13 | 521 | 3 894 | 2 960 | 21 011 | 1 621 |
| A+ | 81 | 449 | 1 048 | 956 | 2 774 | 651 |
| B+ | 22 | 346 | 4 264 | 2 296 | 46 698 | 1 643 |
| Union | 31 | 160 | 192 | 183 | 217 | 161 |

Une clé contenant p positifs et n négatifs contribue p × n paires et min(p,n) erreurs inévitables pour une décision binaire unique par clé sur cet échantillon. Une clé peut se subdiviser en plusieurs clés mixtes plus petites. Ainsi A en a davantage que B tout en laissant beaucoup moins de paires. Exclure les opposés de même graine conserve tous les effectifs de positifs ambigus et toutes les omissions ambiguës. B perd six paires et C deux, A et l'union aucune.

## Où les lectures échouent-elles ?

| Groupe | Effectif | K7 | K9 | A | B | C | A+ | B+ | Union |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Positifs R12 | 1 550 | 1 052 | 215 | 3 | 250 | 32 | 1 | 12 | 0 |
| Positifs S15 | 348 | 188 | 54 | 1 | 8 | 4 | 0 | 1 | 0 |
| Positifs S16 | 570 | 229 | 99 | 1 | 23 | 10 | 0 | 5 | 0 |
| Positifs P4 | 6 133 | 5 907 | 5 635 | 2 010 | 5 386 | 3 848 | 1 047 | 4 246 | 192 |
| Omissions communes | 81 | 61 | 53 | 32 | 51 | 42 | 18 | 38 | 3 |
| Dont omissions S16 | 24 | 7 | 6 | 1 | 6 | 6 | 0 | 3 | 0 |
| Négatifs C14 | 1 048 576 | 5 314 | 3 825 | 0 | 2 898 | 876 | 0 | 150 | 0 |
| Dont FP communs C14 | 2 301 | 2 301 | 2 255 | 0 | 469 | 758 | 0 | 62 | 0 |

Les [32 tables gelées](CROISEMENT.md) ratent toutes les mêmes 81 cibles et déclenchent ensemble sur 2 301 négatifs C14. C14 ne contient aucun positif. Le classement entre B et C s'inverse sur les fausses alertes communes. B y laisse moins de conflits que C, malgré un résultat moins favorable sur tous les négatifs C14. A sépare les 2 301 fausses alertes de chaque positif observé. **Ces alertes restent produites par les tables.** Aucune décision nouvelle n'a été apprise ou évaluée. Déjà 20 omissions communes sur 81 se distinguent de tous les négatifs avec K7, dont 17 sur 24 en S16.

Les trois lectures prises séparément laissent chacune un opposé à 1 672 mêmes positifs, dont 26 omissions communes. En exigeant le même opposé dans les trois lectures, il reste 192 positifs (2,23 %), dont trois omissions communes. Par exemple la cible S16 de la graine 758176 à d = 15, s = 6 reste ambiguë dans les trois lectures séparées et se distingue avec leur union.

## Les 217 paires restantes

Observation exploratoire vérifiée par extraction directe des octets des 217 paires. **Les deux membres sont toujours en P4 à t = 22.** Pour 165 paires, même d et s coïncident. Les trois omissions résiduelles concernent les graines 758079, 758274 et 758441.

À d = 7 et s = 15, les graines 758079 et 758989 donnent les mêmes lectures réunies. Pour 758079, les issues (N, J, U, V) valent (23, 0, 0, 23), où zéro signifie aucune extinction observée à 512. Pour 758989, elles valent (23, 23, 23, 23). Dans les deux cas, la cellule intacte s'éteint au tick suivant. Ce qui diffère est la possibilité de changer l'issue par substitution.

La grille contient des observations dépendantes et les clés longues peuvent être rares. Ces effectifs ne donnent ni une performance prédictive sur d'autres graines ni une preuve d'impossibilité générale. Prochaine hypothèse à préenregistrer sur de nouvelles graines, vérifier si les conflits de l'union se concentrent de nouveau à P4, t = 22, puis comparer l'information de la boucle intacte à celle de la bande sans impulsion, cette dernière servant uniquement de diagnostic hors organisme.

## Reproduction et intégrité

Base 325d48e, [protocole](ABC_PROTOCOL.md) publié avant acquisition. Depuis la racine, avec les fichiers de référence PASS 10, Python, PyBoy et GCC C99, utiliser un dossier neuf.

```sh
python -B experiments/crossed.py build/abc01 --abc
python -B experiments/abc_pack.py build/abc01
python -B experiments/abc_summary.py build/abc01/analysis build/abc01/analysis
```

Pour rejouer uniquement les calculs depuis le dépôt, utiliser `python -B experiments/abc_summary.py docs/reports/data/abc build/abc-replay`. Les quatre CSV sont reproduits à fins de lignes normalisées. Les masques de conflicts.csv codent, du bit faible au fort, K7, K9, A, B, C, A+, B+ et union. La colonne cross exige une autre graine. Dans groups.csv, les suffixes + et − indiquent la classe, all_three autorise des opposés différents. Dans union.csv chaque identifiant suit graine/préparation/d/s.

Les [16 archives](data/abc/parity.json) suivent l'ordre graine, préparation (R12, S15, S16, P4, C14), délai. Chaque essai contient 40 états de 13 octets (K7 puis rangs 2 à 4, huit états de contexte puis 32 positions) et 32 enregistrements little-endian `<BI4H` (contrôles, décisions, N, J, U, V). Les négatifs sans K7 positif sont comptés dans les dénominateurs et ne peuvent participer à aucune paire puisque toutes les clés contiennent K7.

Les flux C99 entiers, fenêtres comprises, concordent sur deux exécutions. Reconstruction Python des contrôles et décisions, vérification des empreintes des tables et audit R12 sur la première graine de chaque lot. Les 59 trajectoires de contrôle sous PyBoy à phase fixe concordent sur 38 067 ticks et sur les 2 360 états des fenêtres contrôlées. Les regroupements par clé concordent avec l'énumération des paires K7 pour les paires et les observations ambiguës, avec et sans exclusion de la même graine. Aucun changement de noyau, ROM, oubli ou seuil. Aucun coût console mesuré.
