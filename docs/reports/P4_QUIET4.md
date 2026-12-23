# P4 · prédire après quatre ticks sans demande

**Énergie et charge ensemble améliorent les deux scores globaux, mais
ne permettent pas de prédire de façon fiable l’effet d’une impulsion
à venir.** Dans 3 328 des 4 096 essais indépendants, la cellule 0
n’a pas encore reçu cette impulsion au premier silence de quatre ticks.
Sur ce sous-ensemble, les scores équilibrés du couple restent proches de 50 %.

[Préenregistrement bce6b2](P4_QUIET4_PROTOCOL.md) ·
[Tables gelées dans 3be1fa9](data/p4_quiet4/train/tables.json) ·
[Scores](data/p4_quiet4/test/scores.csv) · [Ambiguïtés](data/p4_quiet4/test/conflicts.csv)

## Repère et résultats

Base `f220c94`. Calibration sur 771001–771128, puis évaluation sur
772001–772128 après publication des tables. Pour chaque graine, 32 délais
d’une impulsion unique en P4 intacte. Tous les essais des deux lots
ont un repère exploitable, aucune exclusion. Le signal propre est nul
avant chacune des quatre mises à jour. E et Q sont lus juste après la
quatrième, au tick t. La reprise R exige une absorption positive après t.
La survie S exige l’absence d’extinction à 512 inclus.

| Issue | Calibration | Évaluation |
|---|---:|---:|
| Aucune reprise, extinction | 2 304 | 2 300 |
| Reprise puis extinction | 763 | 760 |
| Reprise et survie | 1 029 | 1 036 |
| Survie sans reprise | 0 | 0 |

En évaluation, t va de 7 à 11. Les 1 796 premières reprises se répartissent
à raison de 128 par tick de 8 à 21, puis une à 22 et trois à 24.
Les 3 060 extinctions se répartissent entre les ticks 20 (127), 21
(1 652), 22 (139) et 23 (1 142). Aucune conclusion au-delà de 512.

## Comparaison indépendante

Chaque table prédit positif lorsque la fréquence de la cible dans la
case dépasse celle de la calibration entière. Égalités et cases inédites
donnent négatif. L’exactitude équilibrée donne le même poids au rappel
et à la spécificité. Les scores sont arrondis pour affichage.

| Cible | Prédicteur | VP | FP | VN | FN | Exactitude équilibrée |
|---|---|---:|---:|---:|---:|---:|
| R | Constant | 0 | 0 | 2 300 | 1 796 | 50,00 % |
| R | Énergie | 1 778 | 1 905 | 395 | 18 | 58,09 % |
| R | Charge | 1 793 | 1 791 | 509 | 3 | 60,98 % |
| R | Couple | 1 778 | 1 651 | 649 | 18 | **63,61 %** |
| S | Constant | 0 | 0 | 3 060 | 1 036 | 50,00 % |
| S | Énergie | 1 018 | 2 538 | 522 | 18 | 57,66 % |
| S | Charge | 1 032 | 2 424 | 636 | 4 | 60,20 % |
| S | Couple | 1 018 | 2 284 | 776 | 18 | **61,81 %** |

Le critère strict de supériorité du couple est satisfait pour les deux
cibles. Face à la charge seule, le couple réduit les faux positifs de
140 pour chacune, au prix de 15 omissions supplémentaires pour R et 14
pour S. Sept couples inédits couvrent 32 observations. Trois énergies
inédites en couvrent 31. Toutes les charges étaient connues.

## Échecs et effet du calendrier

| Cible du couple | Impulsion reçue par 0 | Essais | FP | FN | Exactitude équilibrée |
|---|---|---:|---:|---:|---:|
| R | Oui | 768 | 0 | 4 | 98,47 % |
| R | Non | 3 328 | 1 651 | 14 | 49,94 % |
| S | Oui | 768 | 0 | 4 | 50,00 % |
| S | Non | 3 328 | 2 284 | 14 | 49,58 % |

Une reprise après impulsion déjà reçue est souvent transitoire.
Dans ce groupe, le couple prédit toujours l’extinction et manque les
quatre survies. Les groupes diffèrent par la fréquence des issues.
Le score global de survie peut ainsi dépasser 60 % même si aucun
des deux scores par groupe ne dépasse 50 %. L’impulsion au délai d
est reçue par 0 à d+1. Au délai d lui-même, le prédicteur interne de
la ROM peut déjà avoir enregistré l’appui.

Trois des 21 couples observés, (28,207), (28,208) et (29,208), ont des
issues mixtes pour chaque cible. Ils regroupent 3 328 essais. Même un
vote majoritaire calculé après observation sur ces données ferait au
minimum 1 663 erreurs pour R et 1 030 pour S. En distinguant les 1 024
états complets, 128 restent mixtes et regroupent 3 200 essais. Les
minima correspondants sont 1 536 et 1 030. Ces minima descriptifs
portent sur le nombre brut d’erreurs, sans pondération des classes.

**Exemple vérifié, graine 772001.** Au tick 7, les délais 8 à 32 partagent
les mêmes 148 octets, dont E = 28 et Q = 207.

| Délai | Première absorption après le silence | Extinction |
|---|---:|---:|
| 8 | 10 | 23 |
| 12 | 14 | Aucune à 512 |
| 20 | Aucune à 512 | 21 |

Les futurs diffèrent par l’entrée programmée. Une mesure plus détaillée
du même état initial ne peut séparer ces trois cas à elle seule. Les
délais partagent des préfixes et ne sont pas indépendants. Une suite
utile serait de prédire à nouveau après réception de l’impulsion, en
isolant les cellules déjà éteintes et les reprises déjà survenues.

## Contrôles et reproduction

C99 hôte GCC 16.1.0 MSYS2, Python 3.12.9. La première compilation de
calibration a rencontré un conflit de nom avec une fonction du banc.
Renommage local avant acquisition. Deux flux natifs identiques par lot,
états conformes à N, premier silence, absorption et date d’extinction
recalculés. Les 32 contrôles PyBoy à phase fixe concordent sur 774 ticks
chacun ([calibration](data/p4_quiet4/train/parity.json),
[évaluation](data/p4_quiet4/test/parity.json)). Le recomptage reproduit
les CSV à l’identique. Noyau, ROM, oubli et seuils inchangés.

Depuis la racine, dossiers de collecte neufs. Les lignes L des archives
[train](data/p4_quiet4/train/scan.txt.xz) et [test](data/p4_quiet4/test/scan.txt.xz)
donnent graine, délai, extinction, trace hexadécimale (signal, charge,
énergie et réserve avant chaque tick, absorption du tick, puis signal,
charge et énergie finaux), t et état complet à t. T conserve les états
de contrôle. Les tables donnent négatifs, positifs et décision par case.
Les dates nulles dans cases.csv signalent une absence à 512.

```sh
python -B experiments/p4_quiet4.py build/quiet4/train train
python -B experiments/p4_quiet4_score.py build/quiet4/train/analysis build/quiet4/fit
python -B experiments/p4_quiet4.py build/quiet4/test test
python -B experiments/p4_quiet4_score.py build/quiet4/test/analysis build/quiet4/score build/quiet4/fit/tables.json
python -B experiments/p4_quiet4_score.py docs/reports/data/p4_quiet4/test build/quiet4/recount docs/reports/data/p4_quiet4/train/tables.json
```
