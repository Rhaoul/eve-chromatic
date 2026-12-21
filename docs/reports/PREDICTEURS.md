# Peut-on prévoir un tick critique à partir de la cellule et de ses deux voisines ?

**La règle principale M repère 483 des 509 ticks critiques, mais seulement 24,43 % de ses alertes sont correctes.** À rappel identique, la prise en compte des voisins réduit les fausses alertes de 3 997 à 1 494 par rapport à la règle énergétique E (−62,6 %). Les deux critères [préenregistrés dans 83bbb13](PREDICTEURS_PROTOCOL.md) sont satisfaits. Ce résultat ne qualifie aucun indicateur de jeu.

[Scores détaillés](data/predictors/scores.csv) · [Alertes par trajectoire](data/predictors/trials.csv) · [États ambigus](data/predictors/conflicts.csv) · [Relevés complets compressés](data/predictors/runs.csv.gz) · [Parité](data/predictors/parity.json)

## Quelle prédiction ?

N est la boucle intacte. J lit les signaux des voisins enregistrés sans impulsion. Un tick est critique si les issues de N et J diffèrent à 512 ticks et si [échanger les deux lectures à cet instant](SUBSTITUTIONS.md) inverse les deux issues. Aucune tolérance de décalage. Ce test prédit la sensibilité à une intervention précise. Il ne prédit pas directement la mort de la cellule.

Les alertes sont calculées sur N avant toute simulation des substitutions. Les règles ne voient ni J, ni le geste, ni le numéro du tick, ni la graine. Pour le tick t, elles lisent la fin de t−1 avant la mise à jour. Seule A remonte à t−2, soit un pas supplémentaire d'environ 100 ms en temps émulé. Aucune règle n'est entraînée.

64 graines 735001–735064, cinq préparations, 32 délais d'impulsion par préparation, 32 ticks évalués par trajectoire. Sur 327 680 ticks, 509 positifs (0,155 %) répartis sur 59 graines, un par trajectoire positive. Les 9 731 autres trajectoires sont sans cible. Les fenêtres partagent des graines et des préfixes. Ce sont des observations synthétiques dépendantes.

## Sept règles entières

En silence, la marge m est la contribution des voisins pondérée et divisée par 128, moins la charge divisée par 4, chaque quotient étant tronqué séparément. E exige un signal nul et 3 ou 4 unités d'énergie. M ajoute une marge entre −2 et 2, Z impose zéro, L conserve les marges −2 à 0. R ajoute à M une réserve locale d'au moins 4. B étend M jusqu'à 12 unités d'énergie. A projette la baisse de charge en gardant les voisins fixes, à partir de 5 ou 6 unités d'énergie un pas plus tôt.

| Règle | VP | FP | VN | FN | Rappel | Précision | FP / tick négatif | Trajectoires sans cible alertées sur 9 731 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| E · énergie | 483 | 3 997 | 323 174 | 26 | 94,89 % | 10,78 % | 1,222 % | 3 870 (39,77 %) |
| M · marge ±2 | 483 | 1 494 | 325 677 | 26 | 94,89 % | 24,43 % | 0,457 % | 1 481 (15,22 %) |
| Z · marge nulle | 145 | 40 | 327 131 | 364 | 28,49 % | 78,38 % | 0,012 % | 40 (0,41 %) |
| L · marge −2 à 0 | 463 | 1 025 | 326 146 | 46 | 90,96 % | 31,12 % | 0,313 % | 1 025 (10,53 %) |
| R · réserve suffisante | 483 | 1 494 | 325 677 | 26 | 94,89 % | 24,43 % | 0,457 % | 1 481 (15,22 %) |
| B · énergie élargie | 483 | 3 084 | 324 087 | 26 | 94,89 % | 13,54 % | 0,943 % | 1 956 (20,10 %) |
| A · un pas plus tôt | 481 | 1 211 | 325 960 | 28 | 94,50 % | 28,43 % | 0,370 % | 1 187 (12,20 %) |

VP et FN portent sur les 509 ticks critiques. FP et VN portent sur les 327 171 autres ticks. La précision est la part des alertes correctes, le rappel la part des cibles retrouvées. La dernière colonne mesure une exposition de 32 ticks, sans extrapolation à deux minutes.

- M donne une première alerte exacte pour ses 483 détections, sur 57 graines. Les 64 graines rencontrent au moins une fausse alerte. Au total, 1 494 trajectoires ont un FP, dont 13 avec une cible manquée. Pour E, 20 détections sont précédées d'une erreur et pour B, 79. Pour A, L, R et Z, aucune.
- La réserve R ne change aucune décision de M. Élargir la plage énergétique avec B ne gagne aucune détection. Z limite fortement les FP en manquant 364 cibles. L manque toute la direction où la boucle intacte survit et J s'éteint.
- A anticipe d'un pas avec 283 FP de moins que M et deux détections de moins. Ce gain global dépend de la préparation. Sur P4, A passe de 281 à 340 FP. Sur les survies communes, elle passe de 519 à 635 FP.

## Où M se trompe

Les lettres décrivent l'histoire avant maintien. C à froid, S après 256 ticks sans A, P et R après 12 ticks de stimulation puis respectivement 1 et 33 ticks de repos dans un historique de 256 ticks. Le nombre indique la durée du maintien en ticks. Chaque ligne contient 2 048 trajectoires.

| Préparation | Cibles | Détectées | FP | Précision | Trajectoires sans cible alertées |
|---|---:|---:|---:|---:|---:|
| R12 | 64 | 64 | 176 | 26,67 % | 176 / 1 984 |
| S15 | 20 | 20 | 262 | 7,09 % | 262 / 2 028 |
| S16 | 46 | 20 | 101 | 16,53 % | 88 / 2 002 |
| P4 | 379 | 379 | 281 | 57,42 % | 281 / 1 669 |
| C14 | 0 | 0 | 674 | 0 % | 674 / 2 048 |

**Le rappel global masque une asymétrie.** Quand N s'éteint et J survit, M détecte 463/463 instants sans FP dans ce sous-ensemble. Quand N survit et J s'éteint, M ne détecte que 20/46 instants et émet 13 FP. Ces groupes sont connus seulement après les simulations. On ne peut les utiliser pour filtrer les alertes en direct.

En survie commune, 519/1 691 trajectoires déclenchent M (30,69 %). En extinction commune, 962/8 040 (11,97 %). Sur les 147 positions où une seule substitution bascule l'issue malgré des références concordantes, M ne déclenche jamais. Ces changements unilatéraux sont hors cible.

Les 26 échecs de M se concentrent en S16. Inspection descriptive après lecture des scores, 13 présentent un signal de 10 et une énergie de 8 avant la lecture, 13 un signal de 7 et une énergie de 6. J s'éteint respectivement cinq et quatre ticks après le tick critique. La cellule N est encore active dans les deux cas. Toutes les règles exigent le silence au moment de leur observation et aucune ne récupère ces 26 cas.

## Limite des observations locales

Parmi 16 327 vecteurs distincts à t−1, dix portent les deux étiquettes. Ils couvrent 368 ticks positifs et 158 négatifs. Exemple, signal 0, charge 105, énergie 4, réserve 64, poids gauche 32 et deux voisins à 51. Les sept valeurs sont identiques pour 59 positifs et 25 négatifs. Tout prédicteur déterministe qui ne lit que ce vecteur donnera la même réponse aux 84 occurrences. À t−2, 24 des 15 998 vecteurs sont ambigus, couvrant 447 positifs et 186 négatifs.

Cette ambiguïté établit une limite de la lecture instantanée sur cette grille. Elle ne dit pas si une mémoire locale courte la lèverait. Prochaine question proposée sur d'autres graines, tester si le changement du signal et de la charge sur deux pas permet de distinguer les états ambigus et les transitions encore actives en S16. Conserver M, Z et A comme témoins et publier les faux positifs sur C14.

## Reproduction et intégrité

Base `f2a856b`. [Règles C99](../../experiments/predictors.c), [pilote](../../experiments/predictors.py) et [analyse](../../experiments/predictors_summary.py). Windows x86-64, GCC MSYS2 UCRT64 16.1.0, options `-std=c99 -O2 -Wall -Wextra -Werror -pedantic`, Python 3.12.9, PyBoy 2.9.0. ROM PASS 10 SHA-256 `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133`. Noyau, ROM, oubli 1/128, seuils 1 536 et 768 et confirmation 16 inchangés. Aucun coût cible mesuré.

Deux exécutions identiques par flux. Empreinte des alertes produite avant les étiquettes. Égalité des sept variables aux deux instants entre flux de prédiction et calcul de référence, et recalcul Python des sept règles sur toute la grille. Contrôle sans raccourci de 2 048 substitutions R12 sur 735001. PyBoy à phase fixe, 47 trajectoires intactes, 35 989 états de 148 octets conformes et 1 504 positions vérifiées aux deux instants de lecture. Aucun écart technique. Seule la référence intacte est émulée. Aucun test humain ou matériel.

Depuis la racine avec ROM et symboles de référence, choisir un dossier neuf.

```sh
python -B experiments/predictors.py build/predictors
python -B experiments/predictors_summary.py build/predictors
```

Dans runs.csv.gz, mask contient les règles E M Z L R B A du bit faible au bit fort. Les champs préfixés par p décrivent t−2. N, J, U et V donnent le premier tick d'extinction ou 0 en cas de survie. Dans trials.csv, un masque hexadécimal par règle et cible indique les positions s, bit faible pour s=1. Dans scores.csv, X signifie extinction et A survie, N puis J. Les lignes par préparation, direction, croisement et graine se recouvrent. Une proportion sans dénominateur est laissée vide.
