# P4 · Deux échanges distincts reproduisent les 34 écarts tardifs de X8

[Préenregistrement](P4_LATE_770_PROTOCOL.md) `f55a52f` sur `2f2d26b`.
**E5 + Q5 et E5 + Q6 transfèrent chacun les 34 écarts de X8 dans les
deux sens, aux deux délais et aux deux valeurs initiales de X5.**
Les deux séries de X8 reproduisent exactement celle du donneur de
666 à 770. À X5 initial égal à 70, les états issus des deux échanges
restent distincts à chacun de ces 105 ticks.

## Comparaison

Graine 779041, délais 1 et 3. À X5 fixé à 69 ou 70 après 626,
L et H désignent les énergies initiales de 5, respectivement 163
et 164. À la [coupe après 665](P4_LATE_665.md), l’énergie de 5
(E5) vaut 208 ou 209. Sur copies fraîches, transférer E5 avec la
charge de 5 (Q5) ou celle de 6 (Q6), une seule fois. Rejouer aussi
E5 seul et les deux témoins intacts. Aucun autre apport.

Le tableau donne les dates de transfert exact de X8 sur les 34
dates discordantes des [témoins](P4_X5_626.md). Chaque case indique
le nombre de succès H → L puis L → H.

| Délai | X5 à 626 | E5 seul | E5 + Q5 | E5 + Q6 |
|---|---:|---:|---:|---:|
| 1 | 69 | 34 / 34 | 34 / 34 | 34 / 34 |
| 3 | 69 | 34 / 34 | 34 / 34 | 34 / 34 |
| 1 | 70 | 34 / 0 | 34 / 34 | 34 / 34 |
| 3 | 70 | 0 / 0 | 34 / 34 | 34 / 34 |

- À 69, les deux charges sont déjà égales entre L et H à 665.
  Les trois manipulations produisent donc le même état.
- À 70, Q5 vaut 62 chez L et 64 chez H, Q6 vaut 57 chez L et 56
  chez H. L’énergie seule échoue dans trois des quatre orientations
  testées. Dans chaque échec, X8 suit le receveur aux 34 dates,
  de 709 à 770, avec un écart maximal de 2 au donneur.
- Aucun échange ne donne de valeur tierce ni d’écart nouveau sur
  les 43 ticks de 666 à 708 ou les 28 dates communes de 709 à 770.
  Aucun changement du bit de 8 au seuil 84. L’accord à 709 était
  connu. Les 33 dates suivantes confirment ici le même classement.

## Même sortie, états encore différents

À X5 initial 70, les deux doubles échanges diffèrent entre eux par
Q5 et Q6 après 665. Le tableau compare directement les deux branches
pour le même receveur. Les distances concernent les 148 octets.
Les comptes de signaux intermédiaires sont une observation complémentaire
tirée des flux bruts.

| Délai | Sens | Distance maximale | Distance à 770 | Ticks différents X5 | X6 | X7 | X8 |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 | H → L | 6 | 3 | 16 | 4 | 0 | 0 |
| 1 | L → H | 11 | 7 | 28 | 15 | 2 | 0 |
| 3 | H → L | 6 | 3 | 13 | 7 | 0 | 0 |
| 3 | L → H | 9 | 7 | 28 | 15 | 2 | 0 |

En L → H, X7 diffère à 670 (43 contre 42) et 671 (42 contre 41),
dans l’ordre E5 + Q5 puis E5 + Q6. Après division entière, les
deux diffusions en 8 valent 30 à 671 puis 29 à 672. Ces différences
de X7 n’atteignent donc pas X8. Les deux doubles échanges restent
aussi distincts du donneur sur les 148 octets à chaque tick, y
compris pour X5 initial 69.

Le résultat porte sur une graine et une sortie jusqu’à 770. Il ne
prouve pas une équivalence générale des charges. À 770, la réserve
du milieu en 5 figure parmi les écarts entre les deux échanges
dans les quatre comparaisons à X5 initial 70. Prochaine question,
ces écarts disparaissent-ils ou produisent-ils une divergence de
X8 de 771 à 1132, sans intervention supplémentaire ?

## Reproduction

[Analyse Python](../../experiments/p4_late_770.py) 3.12.9 et
[pilote C99](../../experiments/p4_follow_601.c) inchangé, GCC MSYS2
16.1.0 -O2. Le paramètre 601 du pilote demande 512 pas autonomes
depuis l’état restauré après 665. Seuls les 105 premiers sont
archivés. Deux exécutions concordantes. Sur les 32 trajectoires,
préfixes identiques aux archives jusqu’à 709 et huit témoins
conformes jusqu’à 770. Restaurations, octets échangés, entrées et
tirages vérifiés, 53 760 transitions cellulaires recalculées.
Après correction d’un doublon de nom de colonne lors du premier
export, une collecte complète reproduit les flux et les quatre
CSV octet par octet. Banc natif, noyau, ROM, oubli et seuils préservés.

```sh
python -B experiments/p4_late_770.py build/late770_new
python -B experiments/p4_late_770.py docs/reports/data/p4_late_770 build/late770_check
```

[Dates réciproques](data/p4_late_770/paired.csv),
[bilan par sens](data/p4_late_770/summary.csv),
[comparaison directe](data/p4_late_770/comparison.csv),
[suivi](data/p4_late_770/ticks.csv), [flux](data/p4_late_770/runs.xz)
et [empreinte](data/p4_late_770/sha256.txt). Ordre du flux par délai
1 puis 3, X5 initial 69 puis 70, receveur L puis H, témoin, E5,
E5 + Q5, E5 + Q6. Chaque bloc contient 105 lignes de 180 octets.
