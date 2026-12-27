# P4 · Les écarts disparaissent, avec une réponse tierce à 605 dans un sens

[Préenregistrement](P4_FOLLOW_601_PROTOCOL.md) `5f194ea` sur `61e97ad`.
**L’hypothèse d’une réponse toujours identique au donneur est réfutée.**
En A → B, le signal de 8 diffère une seule fois du donneur, à 605.
En B → A, la réponse reste identique pendant les 512 ticks. Dans
les deux sens, les 148 octets finissent par coïncider avec ceux du
donneur et restent identiques jusqu’à 1113.

## Comparaisons

Graine 779041, délais 1 et 3, masques 7 et 11. A et B désignent
respectivement (X6, X8) = (70, 42) et (71, 42) après 598.
Reprise de [l’échange de X7 après 600](P4_X7_600.md). À 601,
seuls X5 et X6 diffèrent du donneur intact. La flèche va du donneur
au receveur. La réponse vaut X8 sondé moins X8 libre. Les copies
sondées (+1 à 577) sont identiques. Aucun nouvel échange, appui
ou sonde de 602 à 1113 inclus. Le tick 601 est hors décompte.

| Mesure par comparaison | B → A | A → B |
|---|---:|---:|
| Ticks avec X5 différent | 2 | 6 |
| Première égalité de X5 | 604 | 607 |
| Dernier écart de X5 | 603 | 611 |
| Ticks avec X6 différent | 1 | 3 |
| Première égalité durable de X6 | 603 | 605 |
| Maximum d’octets différents | 2 | 5 |
| Première identité des 148 octets | 604 | 621 |
| Réponse identique au donneur | 512/512 | 511/512 |
| Réponse binaire identique au donneur | 512/512 | 512/512 |

Les quatre paires donnent la même chronologie. X7+ et X7− sont
des doublons de vérification. Dans chaque sens, 18 ticks donnent
la réponse du donneur seul. Les deux témoins et la trajectoire
échangée s’accordent sur 494 ticks en B → A et 493 en A → B.
Aucun retour exclusif à la réponse du receveur. Le dernier tick
à classer en A → B est une réponse différente des deux témoins.

## À 605, les deux témoins répondent 0 et la branche A → B répond −1

À 603, X6 vaut 59 chez A et 60 dans A → B. X7 vaut 47 et X8 vaut
84 dans les deux cas. À 604 en cellule 7, le numérateur
`8 × X6 + 56 × X8 + 64 × X7` vaut 8 184 et 8 192. La division entière
par 128 donne 63 et 64, conduisant à X7 = 74 et 75.

À 605 en cellule 8, X9 précédent vaut 75 et X8 précédent 35.
Les numérateurs valent 7 008 et 7 040, soit 54 et 55 après division.
Le signal libre de 8 vaut 38 chez les deux témoins et 39 dans A → B.
Avec le signal sondé à 38, la réponse passe de 0 à −1. L’écart
absolu maximal est donc une unité. Aucun des signaux ne franchit
le seuil 84 à cet instant. Dès 606, la réponse suit de nouveau
le donneur pour toute la suite.

## Une égalité locale provisoire en A → B

- De 602 à 604, X5 et X6 diffèrent. À 604, la charge et l’énergie
  de 5 ainsi que X7 diffèrent aussi. X6 rejoint le donneur à 605.
- De 607 à 610, les deux signaux coïncident. Seule la charge de 5
  distingue les états. À 610 elle vaut 60 contre 59 chez A.
  Le coût entier passe ainsi de 14 à 15. À 611, X5 diffère à nouveau,
  79 contre 80, avec une unité d’énergie de plus. Les charges se rejoignent.
- De 612 à 620, seule la réserve du milieu en 5 diffère, 64 contre
  63. À 612, les absorptions respectives sont 6 et 7. À 621, les
  deux cellules absorbent 5 et la recharge de 6 porte les réserves
  au plafond de 64. Aucun écart ne subsiste.

Ces trajectoires montrent une réapparition locale après quatre
ticks d’égalité et un effet transitoire sur la réponse, sur une
seule graine. Le suivi ne sépare pas les contributions de X5 et X6.
Pour les distinguer, échanger séparément X5 puis X6 après 601 entre
A → B et A, puis comparer la réponse à 605 et le retour de X5 à 611.

## Reproduction

[Pilote C99](../../experiments/p4_follow_601.c) et
[analyse](../../experiments/p4_follow_601.py), GCC MSYS2 16.1.0 -O2,
Python 3.12.9. Deux flux concordants. Pour chacune des 48 trajectoires,
le départ après 600 reproduit le tick 601 archivé, puis exactement
les 512 ticks obtenus par restauration après 601. Tirages et copies
sondées vérifiés, 393 216 transitions cellulaires recalculées sur
le suivi. Les deux tableaux se reproduisent octet par octet. Banc
natif seul, noyau, ROM, oubli et seuils préservés.

```sh
python -B experiments/p4_follow_601.py build/follow_new
python -B experiments/p4_follow_601.py docs/reports/data/p4_follow_601 build/follow_check
```

[Synthèse](data/p4_follow_601/summary.csv), [suivi détaillé](data/p4_follow_601/ticks.csv.xz),
[flux](data/p4_follow_601/runs.xz) et [empreinte](data/p4_follow_601/sha256.txt).
Le flux suit l’ordre des 48 blocs de l’archive précédente, 512 lignes
de 180 octets par bloc. Le détail inclut le repère 601. Les écarts
sont calculés par rapport au donneur, les positions partent de zéro.
Dans la synthèse, starts compte les débuts d’écart après une égalité,
equal la première égalité observée et une date vide signifie que
l’événement ne s’est pas produit.
