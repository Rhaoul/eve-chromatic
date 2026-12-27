# P4 · Stimuler 5 prolonge la trace sans la réactiver

[Préenregistrement](P4_POOL_612_PROTOCOL.md) `17e7392` sur `6eb2a21`.
**Aucune des 360 stimulations principales ne fait diverger les deux
organismes, à chacun des deux délais.** Dans 301 cas sur 360, la
différence d’une unité entre les réserves de 5 dure plus longtemps
que sans stimulation. Le gain maximal est de 44 ticks.

## Ce que le banc compare

[Trace de départ](P4_FOLLOW_601.md), graine 779041, délais 1 et 3,
masques 7 et 11, historiques X7+ et X7−. Après 612, les 148 octets
des deux copies ne diffèrent qu’en position 69. La réserve du milieu
en 5 vaut 63 chez A et 64 chez A → B. Sans intervention, les états
deviennent identiques à 621. Les masques et les signes donnent des
états de départ identiques à délai fixé. Les résultats sont comptés
par délai, sans multiplier les effectifs par ces doublons.

Sur copies fraîches, appliquer la même entrée externe à la cellule 5
pendant chaque intervalle contigu de 613 à 620 inclus, avec chacune
des dix amplitudes. L’entrée de 5 modifie X5 dès le premier tick
dans **tous** les essais par rapport au témoin non stimulé.
En revanche, X5 reste identique entre les deux copies stimulées.
Il en va de même de tous les octets de l’anneau, de X8 et de son
bit au seuil 84. Aucune nouvelle sonde en 8.

| Amplitude | Réunions après 621 sur 36, par délai | Première à dernière réunion, deux délais |
|---:|---:|---:|
| 1 | 0 | 621–621 |
| 4 | 21 | 621–624 |
| 8 | 30 | 621–626 |
| 16 | 34 | 621–630 |
| 32 | 36 | 622–645 |
| 48 | 36 | 624–645 |
| 64 | 36 | 625–649 |
| 96 | 36 | 628–662 |
| 128 | 36 | 629–661 |
| 255 | 36 | 632–665 |

À chaque délai, 59 réunions ont lieu à 621, aucune avant. Avec
255 de 613 à 620, la réunion a lieu à 665. Seuls deux calendriers
principaux changent de date selon le délai, tous deux à 255.
De 613 à 619, la réunion passe de 655 à 661 entre les délais 1 et 3.
De 617 à 620, elle passe de 651 à 652.

## Pourquoi l’écart reste dans le milieu

Quand X5 est non nul, la demande avant limitation par la réserve
est le minimum de 12, de 4 + la partie entière de X5/16 et de la
place disponible (255 − énergie). À signal nul elle vaut zéro.
L’absorption est ensuite limitée par le stock. Pour que deux stocks
consécutifs donnent des absorptions différentes à état cellulaire
identique, le plus faible doit être **strictement inférieur** à la
demande.

Dans la grille principale, le stock minimal avant absorption vaut
13 et la marge minimale (stock moins demande au même tick) vaut +7.
Par exemple, à 622 après 255 de 613 à 620, le stock inférieur vaut
15 pour une demande de 8. Les absorptions restent égales. Tant que
la recharge de 6 ne ramène pas les deux stocks au plafond de 64,
leur écart reste exactement d’une unité. Le seul octet différent
est celui de la réserve jusqu’à la réunion complète.

## Cas séparés commençant à 612

Les 90 calendriers supplémentaires par délai partent de la fin de
611. X5 et l’énergie y diffèrent encore. À 612, A absorbe 7 et
A → B absorbe 6 comme sans stimulation. À la fin du tick, seule la
réserve diffère dans les 90 cas. Aucune divergence d’absorption
ultérieure ni réactivation. Par délai, 79 réunions sont retardées
et 11 inchangées. Le maximum est 666 avec 128 de 612 à 620.

La marge la plus faible est **+1 à 622** après 255 de 612 à 620,
avec un stock inférieur de 9 pour une demande de 8. La réunion
a pourtant lieu dès 633. Le minimum de stock et la persistance
maximale ne désignent donc pas le même essai. À 255 de 612 à 618,
la réunion passe de 654 à 655 entre délais, et à 128 de 612 à 619,
de 661 à 655.

## Limites et prochaine question

Une graine, deux délais, amplitudes constantes et intervalles uniques.
L’échec concerne cette grille. Il ne prouve pas l’impossibilité
d’une réactivation. La stimulation est une entrée locale du banc.
La prochaine expérience pourrait prolonger la stimulation commune
de 255 débutant à 613, un tick de plus à la fois, pour chercher la
première limitation d’absorption par la réserve puis mesurer si la
différence atteint X5 ou X8.

## Reproduction

[Pilote C99](../../experiments/p4_pool_612.c) et
[analyse](../../experiments/p4_pool_612.py), GCC MSYS2 16.1.0 -O2,
Python 3.12.9. 904 essais appariés distincts, dont quatre témoins
sans stimulation (deux coupes par délai). Deux flux concordants,
états restaurés, entrées communes et tirages vérifiés, témoins
conformes aux archives, 605 568 transitions cellulaires recalculées.
Arrêt à la première égalité complète, car les entrées futures sont
communes et la suite déterministe. Aucun essai censuré à 1132.
Trois tableaux reproduits octet par octet. Banc natif, noyau, ROM,
oubli et seuils préservés.

```sh
python -B experiments/p4_pool_612.py build/pool_new
python -B experiments/p4_pool_612.py docs/reports/data/p4_pool_612 build/pool_check
```

[Correspondances](data/p4_pool_612/links.csv),
[synthèse](data/p4_pool_612/summary.csv),
[détail par tick](data/p4_pool_612/ticks.csv.xz),
[flux](data/p4_pool_612/runs.xz) et [empreinte](data/p4_pool_612/sha256.txt).
Par job puis tick, deux blocs de 180 octets, A (0) puis A → B (1).
cut est le dernier tick archivé avant reprise. Les dates vides
indiquent un événement absent. effect compare X5 de A au témoin
au début de la stimulation. uptake inclut la formation de la trace
à 612 pour les départs après 611.
