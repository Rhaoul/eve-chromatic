# Un bit spatial à la place du cinquième bit temporel

**L'hybride 3+4+1 échoue au test préenregistré.** Face au temporel faible TL, il réduit le minimum empirique d'erreurs sur les vecteurs complets de 132 à 131 et dépasse le rappel global requis. Les mêmes 154 trajectoires C14 déclenchent une fausse alerte. En S16, H retrouve 30 cibles contre 29 pour TL, en dessous des 34 requises.

[Préenregistrement e8c4452](HYBRIDE_PROTOCOL.md) · [Scores](data/hybrid/scores.csv) · [Gains et pertes](data/hybrid/paired.csv) · [S16 par ligne](data/hybrid/s16.csv) · [Partition](data/hybrid/partition.csv) · [Signaux](data/hybrid/signals.csv) · [Ambiguïtés](data/hybrid/ambiguity.csv) · [Conflits](data/hybrid/conflicts.csv) · [Trajectoires](data/hybrid/trials.csv) · [Relevés](data/hybrid/runs.csv.gz) · [Calibration](data/hybrid/calibration.json) · [Parité](data/hybrid/parity.json)

## Mesure sur les graines réservées

Calibration sur 743001–743064, puis tables gelées avant évaluation sur 744001–744064. La [tâche de substitution](TEMPS_ESPACE_PROTOCOL.md) exige que l'échange des lectures voisines à un seul tick inverse les deux issues à horizon 512. Cinq préparations, 32 délais et 32 positions par graine donnent 327 680 observations. Les préfixes et graines sont partagés. Sur 10 240 trajectoires, 582 présentent une cible chacune, réparties sur 57 graines. E retrouve les 582 dont les 37 de S16. À 90 % de son rappel, il faut au moins 524 et 34 détections respectivement.

Dans chaque ligne du filtre F, les trois bits de marge restent identiques. TL conserve les cinq bits faibles de l'intensité pondérée précédente. T4 force à zéro le bit de poids 16. H y inscrit le bit de poids 4 de la moyenne entière courante des deux signaux à distance deux. Les cases vues avec au moins 25 % de positifs en calibration déclenchent une alerte. Les autres restent éteintes.

| Règle | VP / 582 | FP en ticks | Rappel | Précision | C14 alertées / 2 048 | S16 VP / 37 | S16 FP en ticks |
|---|---:|---:|---:|---:|---:|---:|---:|
| TL temporel faible | 565 | 391 | 97,08 % | 59,10 % | 154 | 29 | 42 |
| T4 ablation | 565 | 392 | 97,08 % | 59,04 % | 154 | 29 | 42 |
| H hybride | 563 | 390 | 96,74 % | 59,08 % | 154 | 30 | 41 |
| MS marge seule | 528 | 398 | 90,72 % | 57,02 % | 154 | 0 | 52 |
| VL spatial faible | 528 | 390 | 90,72 % | 57,52 % | 154 | 12 | 50 |
| E témoin | 582 | 1 597 | 100 % | 26,71 % | 662 | 37 | 159 |

**Sept décisions changent entre TL et H.** Enlever le cinquième bit temporel ajoute un FP en R12. Ajouter le bit spatial à T4 évite deux FP (R12 et S16), gagne une cible S16 et perd trois cibles (une R12 et deux S15). Aucune différence en P4 ou C14.

| Graine | Cas | d, s | Changement avec H face à TL | Case H | Positifs / observations en calibration |
|---|---|---|---|---:|---:|
| 744029 | S16 | 15, 3 | FP évité | 445 | 0/3 |
| 744039 | R12 | 9, 8 | cible perdue | 24 | inédite |
| 744041 | R12 | 5, 12 | FP évité | 38 | 0/1 |
| 744043 | S16 | 15, 3 | cible gagnée | 477 | 2/2 |
| 744046 | R12 | 11, 4 | FP ajouté | 462 | 2/2 |
| 744060 et 744062 | S15 | 12, 11 | deux cibles perdues | 2 | inédite |

Les trois pertes sont dans des cases absentes de la calibration. Les deux alertes ajoutées reposent chacune sur deux observations de calibration. Le gain S16 est donc fragile. Dans la ligne silencieuse M, les trois règles TL, T4 et H retrouvent 11/11 avec 18 FP. Sur la ligne active D, H passe de 18 à 19/26 et de 24 à 23 FP. Ses sept omissions S16 concernent des cases vues, quatre en 461, deux en 425 et une en 460.

## Ce que sépare le bit spatial

Les minima additionnent les effectifs minoritaires observés par état sur le lot réservé. Ils quantifient les contradictions empiriques, indépendamment des décisions apprises. Le vecteur complet inclut les sept mesures locales et l'index. La table voit seulement la ligne du filtre et l'index.

| Index | Minimum complet | Minimum table | C14 en conflit avec un positif parmi 915 candidats F | Cases inédites / observations / cibles |
|---|---:|---:|---:|---:|
| TL | 132 | 337 | 380 | 18 / 23 / 1 |
| T4 | 132 | 337 | 380 | 11 / 13 / 1 |
| H | 131 | 328 | 254 | 23 / 32 / 4 |

Sur les 134 cases T4 visitées, le bit spatial en divise 54. Il divise 11 des 17 cases mixtes et sépare entièrement les deux étiquettes dans deux cas seulement (6 et 38). Le nombre de cases visitées passe à 188. Cette séparation plus fine augmente aussi le nombre de cases inédites.

**Pourquoi C14 résiste.** Au départ à froid avec maintien de 14 ticks, aucune cible. Les 154 FP (7,52 % des trajectoires, 63 graines touchées) partagent une marge de −1 et un signal temporel de 50. La case T4 226 reste indivise. Toutes ses observations ont le bit spatial à 1 et vont dans la case H 242, activée en calibration avec 139/341 positifs. En évaluation, cette case réunit 213 négatifs et 171 positifs.

| Moyenne spatiale brute | FP C14 | Cibles P4 dans la même case |
|---|---:|---:|
| 68 | 47 | 40 |
| 69 | 102 | 64 |
| 70 | 5 | 64 |
| 71 | 0 | 3 |

Même la moyenne spatiale exacte laisserait un recouvrement pour chacune des trois valeurs C14 à ligne, marge et signal temporel identiques. À l'inverse, aucun des 65 536 vecteurs locaux complets C14 de ce lot ne coïncide avec un positif, même pour B. Ce résultat varie selon les graines, comme le montre le [lot précédent](BITS_FAIBLES.md). Il ne prouve pas qu'une règle apprise généraliserait.

**Prochaine question.** À règles et budget constants, une calibration plus large stabilise-t-elle les décisions des cases rares de H face à TL ? Comparer les tailles sur le même lot réservé, sans modifier le seuil. Cela testerait les pertes sur cases inédites. Le recouvrement C14 avec P4 resterait une limite distincte.

## Intégrité et reproduction

Base `75954fd`, Windows, GCC MSYS2 UCRT64 16.1.0, C99 entier `-std=c99 -O2 -Wall -Wextra -pedantic -Werror -DHYBRID`, Python 3.12.9 et PyBoy 2.9.0. Depuis la racine avec ROM PASS 10 et symboles de référence, choisir un dossier neuf.

```sh
python -B experiments/time_space.py build/hybrid --hybrid
python -B experiments/time_space_summary.py build/hybrid
```

[Banc](../../experiments/time_space.c) · [Pilote](../../experiments/time_space.py) · [Analyse](../../experiments/time_space_summary.py). Format des relevés [temps et espace](TEMPS_ESPACE.md), bits 0 à 7 de choices dans l'ordre B, T1, T4, MS, V1, H, TL, VL. Les cases sont numérotées 0–255 pour M et 256–511 pour D. Dans signals.csv, H indique les valeurs temporelles avant réduction. Dans partition.csv, les suffixes 0 et 1 décrivent les deux valeurs du bit spatial. SHA-256 des tables gelées `eff212d98421cfb043c6edddde93fa4814a7dcc97f10054193cd026eec7dae22`.

Flux natifs doublés, prédictions avant étiquettes, reconstruction Python, audit R12 sans raccourci sur 743001 et 744001. Sur 744001 sous PyBoy, 44 trajectoires intactes, 26 277 états de 148 octets et 1 408 positions de lecture conformes. Recalcul des VP, FP et trajectoires négatives alertées depuis les masques pour 13 règles sur l'ensemble, C14 et S16. Les sept CSV d'analyse de la campagne précédente sont reproduits à l'identique depuis ses relevés.

Budget logique par variante de 16 octets au maximum pour 16 cellules et 64 octets de décisions partagés. Le bit spatial se lit à la demande. Les variantes sont instrumentées ensemble sur le banc. Aucun coût en cycles ou en pile mesuré sur console. Seule la référence intacte est émulée. Aucun essai humain ni matériel. Noyau, ROM, oubli 1/128 et seuils inchangés.
