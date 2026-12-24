# P4 · la pente vaut −2 aux délais 1 à 15

**Hors délai 11, les 10 252 intervalles mesurables donnent tous −2
unités d’énergie par tick.** Ils couvrent 14 autres délais sur 64
nouvelles graines. Les délais 16 à 32 ne présentent aucune coupe
admissible dans la fenêtre prévue. La généralisation y reste indécise.

[Préenregistrement 3ed3141](P4_DELAY_SLOPE_PROTOCOL.md) ·
[Résultats par délai](data/p4_delay_slope/summary.csv) ·
[Références](data/p4_delay_slope/references.csv) ·
[Coupes](data/p4_delay_slope/cuts.csv) ·
[Intervalles](data/p4_delay_slope/pairs.csv)

## Population et mesures

Base `4802c7f`, graines 775001–775064, préparation P4, impulsion unique
au délai d de 1 à 32. Contrairement au [balayage précédent](P4_D11_SLOPE.md),
les références N conservent les lectures naturelles. Le délai 11 sert
de comparaison interne sur ces nouvelles graines.

Sur chaque trajectoire, examiner les 32 états après les ticks d+1 à
d+32. Une coupe c exige un signal central nul et une énergie positive.
Pour chaque coupe, le banc restaure les 148 octets puis fixe uniquement
l’énergie centrale à chacun des entiers de 1 à 64. Chaque branche évolue
librement jusqu’à 512. M(c) est la plus petite valeur testée qui évite
le premier zéro simultané du signal et de l’énergie à cet horizon.

| Mesure | Hors délai 11 | Délai 11 | Ensemble |
|---|---:|---:|---:|
| Références | 1 984 | 64 | 2 048 |
| Références avec paire | 896 | 64 | 960 |
| Coupes | 11 148 | 638 | 11 786 |
| Intervalles consécutifs | 10 252 | 574 | 10 826 |
| Pentes différentes de −2 | 0 | 0 | 0 |
| Branches suivies | 713 472 | 40 832 | 754 304 |
| Survies à 512 | 537 602 | 33 832 | 571 434 |
| Extinctions | 175 870 | 7 000 | 182 870 |

Aucun minimum censuré, aucune inversion de survie en augmentant
l’énergie. Les extinctions surviennent toutes sans absorption après
la coupe, au tick c + plafond(E/2). Aucune réactivation ni reprise
suivie d’une extinction jusqu’à 512.

### Limite de couverture

Les 1 088 références sans paire n’ont même pas de coupe isolée.
Sur les délais 16–19, les 256 références sont vivantes à réception
et n’offrent aucun état vivant silencieux dans la fenêtre. Sur les
délais 20–32, 818 des 832 références sont déjà éteintes au plus tard
à réception. Les 14 autres ne fournissent pas non plus de coupe.
Il serait incorrect de compter ces 17 délais comme des confirmations.

## Le seuil se déplace avec le premier instant favorable

Sur la branche à une unité initiale, la cellule 0 s’éteint dès la
première mise à jour après la coupe. Sa charge continue de décroître
et les voisins évoluent. F désigne le premier tick après c où, sur
cette trajectoire silencieuse, la diffusion entière excède la charge
divisée par quatre et arrondie vers le bas. Avec une unité disponible
après coût basal et aucune entrée directe, le calcul du signal serait
alors positif. F est une mesure rétrospective du banc.

| F | Coupes | Délais concernés |
|---|---:|---|
| 22 | 994 | 1 |
| 23 | 10 123 | 1 à 15 |
| 24 | 669 | 10, 12, 13, 14 et 15 |

Pour les 11 786 coupes, **M(c) = 2 × (F − c) + 1**. Les minima vont
de 3 à 39. À ce minimum, le premier signal positif apparaît à F et la
première absorption à F+1 dans tous les cas. La dépense basale de deux
unités par tick laisse alors une unité disponible à F. La survie à
512 a été mesurée séparément. La formule décrit aussi les coupes où
le premier instant favorable diffère du tick 23 du précédent essai.

### Ce que la pente ne prédit pas

Au-dessus du seuil, 372 104 branches absorbent avant F+1. Une énergie
disponible plus élevée peut augmenter la commande du signal par son
terme entier de division par huit. La formule du minimum ne donne donc
pas une date de reprise commune à toutes les énergies.

Comparer E à c avec E−2 à c+1 pour E de 3 à 64 donne 671 212 paires.
Dans 605 155 cas, les 148 octets coïncident à c+1. Les 66 057 autres
paires ont des états différents, sans écart de survie ou de date
d’extinction. Ces comparaisons partagent des préfixes ou des suites
entières. Elles ne sont pas indépendantes.

Une prochaine question serait de tester, pour les délais tardifs,
les coupes silencieuses **avant** réception. L’entrée directe future
devrait alors intervenir dans le calcul de F. Cette situation sort
du protocole actuel.

## Contrôles et reproduction

Deux collectes natives C99 concordent (GCC 16.1.0 MSYS2). Contrôle des
références, des 147 octets conservés et du bilan énergétique à chaque
transition. Rejeu continu à 1 et 64 pour la première graine de chaque
bloc de 16. Les 16 contrôles PyBoy à phase fixe sur N concordent sur
774 ticks chacun. Python 3.12.9 reproduit les quatre CSV à l’identique.
Noyau, ROM, oubli et seuils inchangés.

```sh
python -B experiments/p4_delay_slope.py build/p4_delay_slope
python -B experiments/p4_delay_slope_summary.py build/p4_delay_slope/analysis build/p4_delay_slope/analysis
python -B experiments/p4_delay_slope_summary.py docs/reports/data/p4_delay_slope build/p4_delay_slope/recount
```

Dossier neuf pour la collecte. [Archive](data/p4_delay_slope/scan.txt.xz)
et [empreintes](data/p4_delay_slope/parity.json). N contient graine,
délai, extinction et les 32 couples signal–énergie en hexadécimal.
T conserve les 513 états des contrôles. L donne graine, délai, coupe,
énergie imposée, dates du premier signal, de la première absorption,
de l’extinction et de la réactivation, F (calculé seulement à E = 1),
égalité décalée (−1 hors comparaison), puis signal, charge, énergie
et poids à 512. Dates nulles si absentes. Le banc conserve les résultats
par branche et les traces des contrôles.
