# 32 tables gelées sur 16 nouveaux lots de test

**La composition du lot de calibration explique la plus grande part des écarts de rappel S16 observés dans cette grille. En C14, les 32 tables donnent exactement les mêmes alertes.** Aucun réapprentissage. Aucune table ne franchit le seuil S16 sur les 16 lots. Aucune paire ne satisfait le contraste complet en faveur de H.

[Préenregistrement 6f62fd0](CROISEMENT_PROTOCOL.md) · [Tables originales](data/cell_stability/calibration.json) · [512 mesures](data/crossed/scores.csv) · [Lots](data/crossed/lots.csv) · [Moyennes et étendues](data/crossed/groups.csv) · [Décomposition](data/crossed/decomposition.csv) · [Omissions communes](data/crossed/misses.csv) · [Exploration C14](data/crossed/c14_exploratory.csv) · [Relevés et contrôles](data/crossed/)

## Plan et résultats

Seize lots disjoints de 64 graines de 754001 à 755024, croisés avec les 16 paires TL et H de la [campagne de stabilité](STABILITE_CASES.md). TL lit les cinq bits faibles de l'intensité précédente. H remplace le cinquième par un bit de la moyenne courante à deux liaisons. Même marge, filtre et tables binaires de 64 octets obtenues au seuil de 25 %. Les décisions utilisent directement les octets archivés.

Même [cible de substitution bilatérale](TEMPS_ESPACE_PROTOCOL.md), horizon 512, cinq préparations, 32 délais et 32 positions. Les 5 242 880 observations sont partagées entre tables. Les 512 couples ne sont pas indépendants. Les tableaux décrivent cette grille déterministe. Le témoin E retrouve les 587 cibles S16. Chaque passage exige au moins 90 % de son rappel sur le lot correspondant, comparaison entière.

| Famille | Rappel S16 moyen | Rappel groupé | Étendue par couple | Seuil S16 atteint | FP S16 moyens en ticks |
|---|---:|---:|---:|---:|---:|
| TL | 85,58 % | 85,52 % | 63,41–100 % | 105/256 | 32,90 |
| H | 86,54 % | 86,84 % | 58,54–100 % | 120/256 | 36,14 |

La moyenne pondère chaque couple également. Le rappel groupé pondère par les cibles, de 22 à 57 par lot S16. Les 512 couples passent le rappel global. À calibration et test appariés, H retrouve davantage de cibles S16 dans 90 comparaisons, autant dans 47 et moins dans 119. Son léger avantage moyen coexiste avec plus de FP S16. Aucun des 256 contrastes ne réduit strictement les trajectoires C14 alertées.

## Quelle part varie avec la table ou le test ?

Pour chaque famille, décomposer la somme des carrés des écarts au rappel moyen sur la grille 16 × 16. La contribution des tables est 16 fois la somme des carrés des écarts des moyennes par table à la moyenne générale. Même calcul pour les lots. Le résidu mesure la variation propre aux combinaisons. Calcul en fractions exactes sans test d'inférence.

| Famille | Tables | Lots de test | Interaction | Moyennes par table | Moyennes par lot |
|---|---:|---:|---:|---:|---:|
| TL | 82,48 % | 11,34 % | 6,18 % | 75,09–97,01 % | 76,22–90,55 % |
| H | 71,02 % | 22,95 % | 6,02 % | 70,40–96,22 % | 76,98–95,14 % |

Avec TL 429 éteinte, le rappel moyen atteint 76,93 % et aucun des 128 couples ne passe S16. Avec la case active, il atteint 94,23 % et 105/128 passent. H 461 sépare moins les résultats, avec 85,97 % et 79/176 passages quand elle est éteinte, 87,78 % et 41/80 quand elle est active. Ces comparaisons conditionnelles incluent les différences entre les autres cases. Elles ne mesurent pas l'effet isolé d'une intervention.

## Ce que toutes les tables manquent en S16

Après 256 ticks sans A et 16 de maintien, sur 587 cibles, **384 sont retrouvées par toutes les tables, 186 par une partie et 17 par aucune**. L'union des détections atteint 570/587 et franchirait le seuil sur 15 lots sur 16. Elle décrit une limite observée de cet ensemble de tables, sans constituer une règle de décision supplémentaire.

Le lot 13 concentre cinq omissions sur 41 cibles. Même réunies, les tables plafonnent à 36/41, pour 37 requises. Elles avaient déjà échoué ensemble sur le [test précédent](STABILITE_CASES.md). Le croisement montre que cette situation varie d'un lot à l'autre.

Les 17 omissions passent toutes le filtre F. Les cases 425 et 427 réunissent à elles seules dix omissions pour chaque famille. Pour chaque omission, rechercher parmi tous les ticks négatifs de la grille une égalité exacte des mesures disponibles avant la mise à jour.

| Information comparée | Omissions avec au moins un négatif identique |
|---|---:|
| Signal, charge, énergie, ressource, poids gauche, deux voisins immédiats | 4/17 |
| Même vecteur plus T1 et V1 bruts | 3/17 |

Deux omissions (754336 et 754730, d=13, s=9) partagent un même état enrichi avec 270 négatifs. Une troisième (754720, d=15, s=6) coïncide avec cinq négatifs. Un prédicteur déterministe limité à ces neuf valeurs doit donner une décision identique pour des étiquettes opposées. Pour les 14 autres omissions, l'absence de négatif identique sur cet échantillon ne prouve ni séparation hors échantillon ni faisabilité à budget constant.

## C14 et limite de perception

À froid après 14 ticks de maintien, aucune cible. Pour chacune des 32 tables, **2 318 FP sur 1 048 576 ticks** (0,22 %), dans **2 318 des 32 768 trajectoires** (7,07 %), de 134 à 156 par lot. Les alertes touchent 60 à 64 graines par lot, soit 992 des 1 024 graines. Les intersections et unions coïncident à chaque lot, au tick près. Toutes ces alertes utilisent la case 242.

### Analyse exploratoire ajoutée après mesure

Appliquer aux FP C14 la recherche de coïncidences préenregistrée pour les omissions S16, cette fois face à tous les positifs. Le vecteur local seul donne 1 886 FP en conflit. Avec T1 et V1 bruts, il en reste 1 860, soit 80,24 % des FP C14.

| Vecteur local (x, q, e, r, w, g, h) | T1 | V1 | FP C14 | Positifs de même état enrichi |
|---|---:|---:|---:|---:|
| 0, 108, 3, 64, 32, 52, 52 | 50 | 68 | 498 | 2 |
| 0, 108, 3, 64, 32, 52, 52 | 50 | 69 | 1 362 | 2 |

Éteindre ces deux états exacts ferait aussi perdre quatre détections. Ce décompte concerne les états enrichis. Éteindre toute la case 242 aurait un autre coût. Aucun réglage n'a été changé. Les relevés décrivent des situations synthétiques et ne renseignent pas sur une perception humaine.

**Prochaine question.** À états enrichis identiques, à quelle profondeur dans le passé les trajectoires opposées deviennent-elles distinguables avec les seules mesures locales ? Mesurer cette profondeur sur des graines neuves, en gardant les 32 tables comme témoins, avant de proposer un autre encodage.

## Reproduction et intégrité

Base `64ba18f`, Windows, GCC MSYS2 UCRT64 16.1.0, C99 entier `-std=c99 -O2 -Wall -Wextra -pedantic -Werror -DSTABILITY -DCROSSED`, Python 3.12.9 et PyBoy 2.9.0. Depuis la racine avec ROM PASS 10 et symboles de référence, choisir un dossier neuf.

```sh
python -B experiments/crossed.py build/crossed
python -B experiments/crossed_summary.py build/crossed
```

[Banc](../../experiments/time_space.c) · [Pilote commun](../../experiments/time_space.py) · [Croisement](../../experiments/crossed.py) · [Analyse](../../experiments/crossed_summary.py). Pour rejouer seulement l'analyse, copier les 16 fichiers NN.csv.xz et parity.json dans build/crossed/analysis puis lancer uniquement la seconde commande. Ce rejeu vérifie les empreintes des relevés et les masques de décision sans refaire l'émulation. Les bits de choices suivent TL01, H01, …, TL16, H16. Les champs state codent en hexadécimal neuf octets dans l'ordre x, q, e, r, w, g, h, T1, V1. Les champs local_neg et raw_neg comptent les occurrences négatives dans la grille entière.

SHA-256 concaténé avant et après `9879c844b357a3b398e09df33b727d6e9318d7fd50220b682c042368512b33c6`. Flux natifs doublés, prédictions avant étiquettes, audit R12 sur la première graine de chaque lot, reconstruction Python. Parité PyBoy sur 59 trajectoires intactes, 38 067 états de 148 octets et 1 888 positions de lecture. Recalcul indépendant des VP et FP S16 et FP C14 depuis les effectifs par case et les tables gelées pour les 512 couples. Un rejeu depuis les archives a reproduit les cinq CSV préenregistrés et le fichier de parité à l'identique.

Aucun changement du noyau, de la ROM, de l'oubli ou du budget logique de 80 octets par variante. Le masque de 32 décisions appartient au banc hôte. Aucun essai humain ou matériel. Pile et cycles sur console non mesurés.
