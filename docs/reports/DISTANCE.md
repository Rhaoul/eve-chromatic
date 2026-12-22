# À quelle distance les 22 paires P4 deviennent-elles distinguables ?

**Le rang 2 suffit pour les 22 paires si l'on conserve le passé des signaux.** Le premier écart en remontant depuis la décision se trouve entre 1 et 25 ticks auparavant. Avec les seuls signaux présents, il faut atteindre le rang 3 pour 18 paires et le rang 4 pour les quatre autres. Les signaux du rang 3 au présent et au tick précédent suffisent à eux seuls pour les 22.

[Préenregistrement 6e1b6e6](DISTANCE_PROTOCOL.md) · [Paires d'origine](data/depth/identical_K9.csv) · [Distances par paire](data/distance/pairs.csv) · [Détail des rangs](data/distance/ranks.csv) · [Rayons et profondeurs](data/distance/grid.csv) · [Anneaux avant décision](data/distance/rings.bin.xz) · [Contrôles](data/distance/parity.json)

## Signal présent et passé

Les 22 paires retenues dans la [campagne de profondeur](PROFONDEUR.md) correspondent à 16 couples de graines et 44 observations. Plusieurs délais réutilisent les mêmes graines. Dans chaque paire, les deux boucles intactes N s'éteignent au tick 23. La différence d'étiquette porte sur l'effet de la substitution au tick 22. Seules les mesures de N avant cette mise à jour entrent dans la comparaison.

Sur l'anneau de 16 cellules, le rang 2 désigne les cellules 14 et 2, le rang 3 les cellules 13 et 3. Le rang 8 se réduit à la cellule opposée. Le rayon inclut tous les rangs jusqu'à la distance indiquée. Chaque ligne compte les paires présentant au moins une différence de signal entre le présent et la profondeur donnée, bornes incluses.

| Ticks de passé ajoutés | Rayon 1 | Rayon 2 | Rayon 3 | Rayon 4 |
|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 18 | 22 |
| 1 | 0 | 6 | 22 | 22 |
| 2 | 0 | 13 | 22 | 22 |
| 4 | 0 | 18 | 22 | 22 |
| 8 | 0 | 21 | 22 | 22 |
| 16 | 0 | 21 | 22 | 22 |
| 32 | 0 | 22 | 22 | 22 |
| 281 | 0 | 22 | 22 | 22 |

Au rang 2, le retard minimal médian est de deux ticks. On observe de 1 à 34 positions différentes sur 282 lectures par paire. L'écart absolu maximal de chaque paire est de 1 ou 2 unités. Le premier écart chronologique se situe entre 154 et 25 ticks avant la décision. Les quatre paires qui demandent le rayon 4 au présent sont les paires 3, 8, 10 et 19. Toutes se distinguent au rang 3 un tick plus tôt.

![Écarts de signal par paire et par retard](data/distance/lags.svg)

**La paire 17 explique à elle seule le passage de 8 à 25 ticks.** Graines 756543 et 756716, délai 3, position 19. Au rang 2, les deux côtés valent 75 pour le positif et 76 pour le négatif à la fin de la préparation de 256 ticks, juste avant le maintien de quatre ticks. Les 281 autres lectures de ce rang sont identiques entre les deux trajectoires. Au moment de la décision, les signaux du rang 3 valent 72 et 71 respectivement.

## Contrôles de représentation

- Les signaux gauche et droit d'un même rang sont égaux dans chacune des 12 408 lectures d'anneau. La moyenne entière reproduit donc exactement la séparation par signaux ordonnés. La symétrie limite la portée de ce résultat.
- Au rang 1, même en observant signal, charge, énergie, poids gauche et ressource de chaque voisin, les 22 paires restent identiques sur les 282 instants.
- En ajoutant ces cinq champs au rang 2, 15 paires diffèrent au présent. Les poids diffèrent pour 12 paires, les charges pour six et les énergies pour quatre, avec recouvrement. Les signaux et ressources restent identiques au présent. Au rayon 3, les cinq champs distinguent toutes les paires au présent. Ce contrôle lit des états internes supplémentaires sur le banc hôte.

## Limites et prochaine question

Une différence dans chaque paire ne fournit ni une règle commune de classement ni une preuve que le rang observé cause la différence d'issue. La sélection exigeait déjà l'égalité de la moyenne présente du rang 2. La mesure concerne ces 22 paires, sans estimation de faux positifs sur le reste de la grille. Les 25 ticks donnent la longueur minimale d'une fenêtre contiguë de passé au rang 2 couvrant ces paires avec le présent. Aucune quantité minimale de mémoire physique n'en découle.

**Hypothèse suivante.** Sur de nouvelles graines, combien de conflits subsistent entre chaque positif et tous les négatifs, avec le rang 2 sur huit ticks de passé, le rang 3 sur un tick ou le rayon 4 au présent ? Conserver les mêmes témoins et mesurer les conflits apparus hors de ces 22 paires avant d'envisager une modification de l'organisme.

## Intégrité et reproduction

Base `c1b791a`, Windows, Python 3.12.9, PyBoy 2.9.0, GCC MSYS2 UCRT64 16.1.0, C99 entier `-std=c99 -O2 -Wall -Wextra -pedantic -Werror`. Depuis la racine avec ROM PASS 10 et symboles de référence, choisir un dossier neuf.

```sh
python -B experiments/distance.py build/distance
python -B experiments/distance_summary.py build/distance/analysis
```

[Acquisition](../../experiments/distance.py) · [Initialisation C99](../../experiments/distance_initial.c) · [Substitutions](../../experiments/depth_replay.c) · [Analyse](../../experiments/distance_summary.py). Pour l'analyse seule, copier rings.bin.xz et parity.json dans build/distance/analysis et lancer uniquement la seconde commande avec les [archives de profondeur](data/depth/) du dépôt.

Les 44 relectures natives doublées et les états initiaux concordent avec PyBoy, soit 34 056 états de 148 octets après mise à jour, plus 44 états initiaux. Les quatre issues N, J, U, V sont identiques aux archives après rejeu complet. Contrôle des historiques locaux, des V1 archivés et de K9. Une seconde extraction par indices physiques confirme les 4 224 comparaisons de rayon, profondeur, paire et représentation. La première exportation des CSV a échoué sur un appel incorrect de la fonction d'écriture. L'appel corrigé et le rejeu depuis les anneaux compressés reproduisent les trois CSV à l'identique, sans changement des mesures.

Dans rings.bin.xz, l'ordre suit les paires archivées, positif puis négatif. Chaque trajectoire contient 282 instantanés de 80 octets, depuis l'initial jusqu'après 256 + 4 + 21 mises à jour. Les 64 premiers octets contiennent signal, charge, énergie et poids gauche pour les 16 cellules, puis viennent les 16 ressources. Aucune valeur future, graine ou bande de remplacement dans ces anneaux. SHA-256 décompressé `ef758c89af834599e0a7eb8f688c2e5337e6286183748f41c8dccef57d79c594`. Dans ranks.csv, nearest et earliest désignent le retard le plus court et le plus long où un écart existe. Une case vide indique une égalité complète.

Aucun apprentissage ni changement du noyau, de la ROM, de l'oubli ou des seuils. Instrumentation hôte uniquement. Aucune mesure de coût sur console.
