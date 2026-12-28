# P4 · La durée de stimulation change la charge qui suffit à transférer X8

**Q4 seule échoue sur 42 des 160 stimulations.** Parmi les 57
séparations historiques de X8, Q4 seule reproduit les deux trajectoires
dans 22 cas, Q3 seule dans 21. Dans 14 cas, aucune charge isolée ne
suffit dans les deux sens. Parmi les 103 égalités, sept masquaient
une différence révélée par le croisement.

## Essai et critère

[Préenregistrement fa90aee](P4_Q34_GRID_PROTOCOL.md), base 1bb6387.
Même paire après 1132 sur 779041, délai 3, X5 initial 70, L → H.
[Grille historique](P4_CELL4_1133.md) de dix amplitudes et seize
durées, entrée en 4 dès 1133. Témoin sans stimulation hors décompte.
Boucle conservée jusqu’à 1644. Les quatre états sont donnés dans
l’ordre utilisé par le banc et les tableaux.

| État | Q3 | Q4 | Depuis A | Depuis B |
|---|---:|---:|---|---|
| A | 26 | 55 | intact | les deux |
| H | 24 | 55 | Q3 | Q4 |
| J | 26 | 54 | Q4 | Q3 |
| B | 24 | 54 | les deux | intact |

Les 146 autres octets sont identiques. Pour attribuer la réponse
à Q4, exiger H = A et J = B sur chaque tick de la mesure. Pour Q3,
exiger H = B et J = A. Quand les quatre sont égaux, aucun transfert
ne peut être identifié. L’interaction mesurée est A − H − J + B.

## Résultats sur les 512 ticks

| Mesure et groupe historique | Q4 seule | Q3 seule | Aucune isolément | Quatre égaux |
|---|---:|---:|---:|---:|
| X8, 45 séparations avec bascule | 17 | 17 | 11 | 0 |
| X8, 12 séparations sans bascule | 5 | 4 | 3 | 0 |
| X8, 103 égalités | 0 | 0 | 7 | 96 |
| Bit, 45 bascules | 17 | 21 | 7 | 0 |
| Bit, 115 égalités | 0 | 0 | 5 | 110 |

Pour X8, Q4 échoue donc sur 35 séparations et sept égalités.
Pour le bit, elle échoue sur 28 bascules et cinq égalités. Quatre
essais où Q3 suffit pour le bit échouent à reproduire tout X8.
Toutes les différences du bit entre les quatre états tombent à
**1491**, entre 83 et 84 au seuil gelé de 84. Sans stimulation,
les quatre trajectoires de X8 coïncident.

### Les totaux masquent des changements de conditions

Les hybrides H et J divergent en X8 dans 57 essais comme A et B,
mais seuls 50 essais sont communs. Les écarts cumulés passent de
1 579 à 1 533 ticks. Le bit sépare H et J dans 43 essais, dont
38 communs aux 45 bascules historiques. Chaque couple ci-dessous
indique amplitude × durée.

- Sept séparations X8 disparaissent entre H et J pour 16×13, 32×5,
  48×4, 96×10, 128×3, 128×9 et 255×8.
- Sept apparaissent pour 32×11, 48×13, 64×6, 64×8, 64×15, 64×16
  et 96×5. Seuls 32×11 et 64×16 gardent le bit commun. Dans les
  96 autres échecs historiques, les hybrides restent identiques aux
  deux témoins en X8.

### Deux durées consécutives à 255

| Durée | X8 à 1491, A / H / J / B | Charge suffisante sur 512 ticks |
|---:|---|---|
| 6 | 84 / 84 / 83 / 83 | Q4 |
| 7 | 83 / 84 / 83 / 84 | Q3 |

Dans les deux cas, A et B divergent sur 30 ticks entre 1478 et
1560, avec un maximum absolu de 2. Un seul tick d’entrée en plus,
à 1139, inverse l’ordre des réponses à 1491 et change la charge
qui les reproduit. Ce contraste a été repéré après analyse.

### Interactions et contrôles locaux

| Mesure | Écart A/B | Échec Q4 | Échec Q3 | Interaction non nulle |
|---|---:|---:|---:|---:|
| X4 | 160 | 106 | 152 | 93 |
| X5 | 142 | 97 | 133 | 82 |
| X8 | 57 | 42 | 43 | 21 |
| Bit | 45 | 33 | 29 | 12 |

En X8, les interactions cumulent 502 ticks entre 1159 et 1560.
Le bit en présente 12 à 1491. Par exemple à 48×13, X8 vaut
83 / 84 / 83 / 83 à 1491. Seul H franchit le seuil. Le résultat
du [pilote 4×1](P4_Q34_1491.md) est reproduit, mais la charge
suffisante dépend de la stimulation sur cette paire. Ces conditions
ne sont pas des répétitions indépendantes. Elles ne déterminent
ni le trajet de propagation ni la fréquence sur d’autres graines.

Prochaine question proposée, comparer les quatre états à 255×6
et 255×7 depuis leur préfixe commun après 1138. Dater le premier
changement d’effet de Q3 et Q4 dans les signaux, charges et
énergies avant de chercher à le transférer par intervention.

## Reproduction et données

[Analyse Python](../../experiments/p4_q34_grid.py) 3.12.9,
[pilote C99 inchangé](../../experiments/p4_cell4_1133.c), GCC
MSYS2 16.1.0 -O2. Les deux exécutions natives concordent. Les
322 parcours intacts, le pilote et le témoin sans entrée reproduisent
les archives. Identités des échanges, préfixes, entrée en 4 et
tirages vérifiés. 644 parcours, 5 275 648 transitions cellulaires
recalculées. La relecture reproduit le CSV à l’octet près.
Banc seul, noyau, ROM, oubli et seuils préservés.

```sh
python -B experiments/p4_q34_grid.py build/q34_grid_new
python -B experiments/p4_q34_grid.py docs/reports/data/p4_q34_grid build/q34_grid_check
```

[Synthèse](data/p4_q34_grid/summary.csv), [flux](data/p4_q34_grid/runs.xz)
et [SHA-256 décompressé](data/p4_q34_grid/sha256.txt). Témoin puis
amplitudes et durées croissantes, A/H/J/B, 512 lignes de 180 octets
par état (148 d’état, 16 d’entrées, 16 d’absorption). Dans le CSV,
original compare A/B, hybrids H/J, fixed55 A/H, fixed54 J/B,
fixed26 A/J et fixed24 H/B. Pour chaque comparaison, nombre de
ticks différents, premier et dernier ticks, maximum absolu et
nombre pendant l’entrée. Les dates vides traduisent l’égalité.
