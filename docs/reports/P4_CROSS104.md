# P4 — Quand le côté qui reçoit 53 décide de la récupération

[Préenregistrement](P4_CROSS104_PROTOCOL.md) publié dans `05dda3e` avant exécution.
Les quatre états donnent la même matrice. **8 extinctions au tick 24,
28 survies jusqu’à 512, aucune exception au profil prévu.**

| Poids gauche / droit | (53,51) | (51,53) | (52,52) |
|---|---|---|---|
| 31 / 33 | 4 extinctions | 4 survies | 4 survies |
| 32 / 32 | 4 survies | 4 survies | 4 survies |
| 33 / 31 | 4 survies | 4 extinctions | 4 survies |

Chaque case reprend 203, 203G, 203D et 204 de [P4_SUM104](P4_SUM104.md),
graine 764001, délai 1. Après le tick 22, seul le poids gauche de la
cellule 0 est réglé. Au tick 23, seule sa lecture des deux voisins est
substituée. Dès 24, toutes les lectures sont naturelles. Les poids restent
libres après le réglage. Le poids central ne change dans aucun essai.

## Deux unités avant la division entière

Avec un signal initial nul, le numérateur de diffusion vaut 3326 quand
53 arrive du côté de poids 31, 3328 à égalité et 3330 quand 53 arrive du
côté de poids 33. La division entière par 128 donne respectivement 25,
26 et 26. La charge 103 retire 25. Il reste 2 unités d’énergie après le
coût basal du tick 23, sans autre contribution au signal.

- À 3326, le signal reste nul. Au tick 24, la cellule n’absorbe rien et
  dépense ses deux dernières unités. Aucune reprise jusqu’à 512.
- À 3328 ou 3330, le signal atteint 1. Au tick 24, la première absorption
  apporte 4 unités. Aucune extinction ultérieure observée.

Pour les survivantes, les couples (signal, énergie) à 512 valent (67,123)
pour 203, (68,124) pour 203G et 203D, (67,121) pour 204, quel que soit le
poids testé. Les cellules éteintes restent à (0,0).

À histoire et poids fixés, 20 des 36 comparaisons deux à deux ont des
traces de sortie identiques sur les 490 ticks. Les 16 autres divergent
dès 23 et diffèrent encore de 21, 22 ou 44 octets d’état à 512.
L’avantage de 3330 sur 3328 disparaît donc à la division entière.

## Portée et limites

Dans [P4_ASYM](P4_ASYM.md), les asymétries naturelles testées n’avaient
déplacé aucune extinction. Ici, déplacer une unité du poids gauche vers
la droite ou inversement suffit à rendre l’orientation décisive dans
quatre états déjà critiques. Ils partagent une graine et le même état
central. Les 36 essais ne permettent pas d’estimer la fréquence naturelle
de cette conjonction. Une question reste ouverte pour une grille indépendante
sans réglage du poids. Une cellule naturellement asymétrique atteint-elle
simultanément ce niveau de charge, ce faible reliquat d’énergie et un signal nul ?

## Contrôles et reproduction

Deux exécutions natives C99 concordent. La restauration après 22 et la
reconstruction depuis P4 concordent à chaque tick. Les 12 témoins à 32
reproduisent intégralement P4_SUM104. Les 282 240 transitions cellulaires
ont été recalculées en Python. Le contrôle SM83 sous PyBoy porte sur
les 774 ticks de référence naturelle uniquement. Les interventions
restent dans le banc natif. Aucun changement du noyau, de la ROM ou de l’oubli.

Depuis la racine, utiliser des dossiers de sortie neufs.

```sh
python -B experiments/p4_cross104.py build/p4_cross104
python -B experiments/p4_cross104.py docs/reports/data/p4_cross104 build/p4_cross104/recount
```

Le recomptage reproduit les trois CSV octet pour octet.
[Issues](data/p4_cross104/outcomes.csv), [ticks](data/p4_cross104/ticks.csv),
[comparaisons](data/p4_cross104/comparisons.csv),
[empreintes](data/p4_cross104/parity.json) et [archive](data/p4_cross104/runs.bin.xz).
Les dates d’événements à zéro indiquent une absence jusqu’à 512.
L’archive décompressée suit l’ordre du tableau des issues, puis les ticks
23 à 512, avec 148 octets d’état, 16 entrées et 16 absorptions par tick.
