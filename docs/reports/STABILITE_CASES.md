# Stabilité de TL 429 et H 461 à calibration constante

**Les deux décisions varient entre lots.** TL 429 s'active 8 fois sur 16 et H 461, 5 fois sur 16. Les deux sont actives ensemble uniquement dans le lot 13. Le rappel S16 reste sous le seuil pour les 32 tables. Toutes alertent les mêmes 151 trajectoires C14.

[Préenregistrement a8a4d90](STABILITE_CASES_PROTOCOL.md) · [Détail par lot](data/cell_stability/stability.csv) · [Synthèse](data/cell_stability/summary.csv) · [Paires](data/cell_stability/pairs.csv) · [Scores](data/cell_stability/scores.csv) · [Cases du test](data/cell_stability/cells.csv) · [Trajectoires](data/cell_stability/trials.csv) · [Relevés](data/cell_stability/runs.csv.gz) · [Blocs](data/cell_stability/blocks.json) · [Tables](data/cell_stability/calibration.json) · [Parité](data/cell_stability/parity.json)

## Plan et décision

16 lots disjoints de 256 graines consécutives entre 748001 et 752096. La taille 256 est la première qui avait atteint le seuil S16 dans la [série imbriquée](CALIBRATION_TAILLE.md). Dans chaque lot, TL et H utilisent les mêmes observations. Les tables sont gelées avant un seul test commun sur 753001–753064. Ces suites synthétiques sont déterministes. Les fréquences décrivent la variabilité de la calibration à test fixé, sans estimation sur des populations de joueurs ou de nouveaux tests.

[TL et H](HYBRIDE_PROTOCOL.md) gardent trois bits de marge et les lignes M et D du filtre F. TL conserve les cinq bits faibles de l'intensité précédente. H remplace le cinquième par le bit de poids 4 de la moyenne spatiale à distance deux. Les deux cases étudiées sont sur D. Une case vue s'active si sa marge de calibration, quatre fois le nombre de positifs moins le nombre d'observations, est positive ou nulle. Ce seuil de 25 % est inchangé.

| Case | Lots actifs | Part de positifs en calibration, min–max | Marge, min–max | Lots actifs numérotés de 1 à 16 |
|---|---:|---:|---:|---|
| TL 429 | 8/16 (50 %) | 17,17–33,66 % | −31 à +35 | 3, 4, 6, 8, 9, 11, 13, 15 |
| H 461 | 5/16 (31,25 %) | 12,50–29,79 % | −20 à +10 | 1, 7, 10, 12, 13 |

Les deux cases ont été observées dans chaque lot. H 461 s'active exactement au seuil dans le lot 10 (9/36). Sept paires activent seulement TL 429, quatre seulement H 461, quatre aucune et une les deux. Les deux cases désignées ont des index différents et couvrent des observations différentes.

## Rappel et fausses alertes

La [tâche de substitution](TEMPS_ESPACE_PROTOCOL.md) exige l'inversion des deux issues à 512 ticks par échange des lectures voisines à un seul tick précis. Cinq préparations, 32 délais et 32 positions par graine. Sur 327 680 observations, 518 cibles dans 518 trajectoires issues de 60 graines. E les détecte toutes, dont 35 en S16. À 90 % de son rappel, il faut au moins 467 détections globales et 32 en S16.

| Règle et état de la case | Lots | VP S16 / 35 | Rappel S16 moyen | FP S16 en ticks | VP S16 hors case |
|---|---:|---:|---:|---:|---:|
| TL tous | 16 | 24–31 | 78,04 % | 26–44 | 21–25 |
| TL 429 éteinte | 8 | 24–25 | 70,71 % | 26–29 | 24–25 |
| TL 429 active | 8 | 27–31 | 85,36 % | 39–44 | 21–25 |
| H tous | 16 | 21–31 | 76,25 % | 24–46 | 21–27 |
| H 461 éteinte | 11 | 21–27 | 74,03 % | 24–43 | 21–27 |
| H 461 active | 5 | 25–31 | 81,14 % | 27–46 | 21–27 |

En S16, après 256 ticks sans A et 16 de maintien, TL 429 active contribue exactement **6 VP et 15 FP**. H 461 active contribue **4 VP et 2 FP**. Les autres cases changent aussi. Les écarts de moyennes entre lots actifs et inactifs ne mesurent donc pas à eux seuls l'effet de la case. Sur la ligne M, les deux règles retrouvent 12 à 13 cibles. Sur D, TL en retrouve 12 à 18 et H 8 à 18. Les FP par ligne figurent dans stability.csv.

Le rappel global atteint 95,17–97,49 % pour TL et 94,40–96,72 % pour H. Les 32 tables passent ce critère et aucune ne passe S16. Le minimum empirique d'erreurs sur les vecteurs locaux complets augmentés de l'index vaut 143 pour chaque représentation (somme des effectifs minoritaires par vecteur). Aucune paire ne satisfait le contraste secondaire en faveur de H.

**C14.** À froid avec maintien de 14 ticks, les 2 048 trajectoires sont négatives. Chaque table émet 151 FP sur 65 536 ticks (0,23 %), dans les mêmes 151 trajectoires (7,37 %) et sur les 64 graines. Toutes ces alertes proviennent de la case 242. Pour les deux règles, cette case couvre aussi 117 cibles P4, deux S15 et une S16. Les variations des cases 429 et 461 ne modifient aucune de ces alertes.

## Échec commun en S16

Examen descriptif après mesure. Quatre cibles sont manquées par toutes les tables. Même réunir toutes les détections observées ne donne que 31/35 (88,57 %). Cette borne concerne les 32 tables et ce test précis.

| Graine | Délai d | Position s | Case TL et H | Ligne |
|---|---:|---:|---:|---|
| 753028 | 14 | 3 | 425 | D |
| 753037 | 13 | 9 | 210 | M |
| 753049 | 14 | 3 | 425 | D |
| 753064 | 13 | 9 | 209 | M |

Les trois cases ont été vues dans chaque calibration pour chaque règle. Leur proportion de positifs ne dépasse jamais 4 %. Leurs omissions relèvent donc d'un autre mécanisme que les bascules proches du seuil de TL 429 et H 461. Le succès S16 du [lot précédent](CALIBRATION_TAILLE.md) ne se reproduit pas ici. Les graines de test ont également changé entre campagnes, ce qui empêche d'attribuer l'écart entre campagnes à la seule calibration.

**Question suivante.** Croiser les 32 tables déjà gelées avec plusieurs nouveaux lots de test disjoints pour séparer la variabilité du test de celle de la calibration. Compter les omissions communes et les alertes C14 par lot sans réapprentissage.

## Intégrité et reproduction

Base `8cdec6e`, Windows, GCC MSYS2 UCRT64 16.1.0, C99 entier `-std=c99 -O2 -Wall -Wextra -pedantic -Werror -DSTABILITY`, Python 3.12.9 et PyBoy 2.9.0. Depuis la racine avec ROM PASS 10 et symboles de référence, choisir un dossier neuf.

```sh
python -B experiments/cell_stability.py build/cell_stability
python -B experiments/cell_stability_summary.py build/cell_stability
```

[Banc C99](../../experiments/time_space.c) · [Contrôles communs](../../experiments/time_space.py) · [Calibration](../../experiments/cell_stability.py) · [Analyse](../../experiments/cell_stability_summary.py). Pour rejouer seulement l'analyse, copier blocks.json, calibration.json, parity.json et runs.csv.gz dans le dossier de sortie avant la seconde commande. Sans les traces binaires locales cette opération ne refait pas la vérification d'émulation.

Les blocs de 64 graines contiennent les effectifs [négatifs, positifs] pour B, T1, TL et H. Quatre blocs consécutifs par lot, sans cumul. Les bits de choices suivent TL01, H01, …, TL16, H16. Les masques de trials.csv sont décimaux, le bit faible désigne s=1. Les champs focus de stability.csv concernent la case désignée en S16, les champs other les autres cases S16. SHA-256 des tables concaténées `9879c844b357a3b398e09df33b727d6e9318d7fd50220b682c042368512b33c6`.

Deux calculs natifs identiques par flux, prédictions avant étiquettes, audit R12 sans raccourci sur la première graine des 65 blocs. Reconstruction Python des tables et décisions, puis contrôle des scores par les effectifs des cases pour les 32 tables sur l'ensemble, C14 et S16. Sur 753001, 44 trajectoires intactes conformes sous PyBoy, soit 26 277 états de 148 octets et 1 408 positions de lecture. Le banc recompilé reproduit l'empreinte des prédictions de la campagne précédente.

Budget par variante inchangé, 16 octets au maximum pour 16 cellules et 64 octets de décisions partagés. Le masque de 32 décisions sert uniquement à l'instrumentation hôte. Aucun essai humain ou matériel. Seule la référence intacte est émulée. Pile et cycles sur console non mesurés. Noyau, ROM, oubli 1/128 et seuils inchangés.
