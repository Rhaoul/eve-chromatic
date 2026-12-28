# P4 · Sur J, Q5 ne départage X8 qu’à E4 = 176 sur la grille testée

**À Q5 = 66, passer de 175 à 176 supprime la bascule à 1491 et
les 30 écarts de X8. À Q5 = 67, ce même changement laisse les
498 valeurs de X8 intactes.** Le passage 175 → 176 est le seul
qui modifie l’effet de Q5 sur la grille. Une hausse d’énergie
peut donc aussi faire revenir le bit à zéro.

## Comparaison préenregistrée

[Protocole 74fa7bb](P4_J_E4_Q5_PROTOCOL.md), base 6d3b029.
Graine 779041, délai 3, X5 initial 70, L → H, J (26,54), 255 × 7.
Les témoins 161 et 162 sont nommés d’après E4 après 1139.
Départ du témoin intact 161 après 1146. Seules E4 et Q5 varient
à la coupe. Les 146 autres octets restent identiques, dont X4 = 1,
X5 = 55 et la réserve environnementale de 4 (R4) = 18. Boucle
libre de 1147 à 1644 inclus.

Chaque colonne d’écarts compte les valeurs exactes du témoin 162
aux 30 dates où il diffère du témoin 161. À 1491, 83 donne le bit
0 et 84 le bit 1 au seuil gelé de 84.

| E4 | X8 à 1491 si Q5 = 66 | Écarts reproduits | X8 à 1491 si Q5 = 67 | Écarts reproduits |
|---:|---:|---:|---:|---:|
| 171 | 83 | 0 | 83 | 0 |
| 172 | 84 | 30 | 84 | 30 |
| 173 | 84 | 30 | 84 | 30 |
| 174 | 84 | 30 | 84 | 30 |
| 175 | 84 | 30 | 84 | 30 |
| 176 | 83 | 0 | 84 | 30 |

## Résultats et échecs

Neuf configurations sur douze reproduisent intégralement le témoin
162. Les trois autres reproduisent intégralement le témoin 161.
Aucune valeur tierce aux 30 dates entre 1478 et 1560, aucun écart
aux 468 autres dates, aucune autre différence de bit. Les trois
critères de succès coïncident ici.

- **171 → 172** rétablit le bit et les 30 écarts avec les deux
  charges. À 171, relever Q5 seul échoue.
- De **172 à 175**, les huit séries de X8 sont identiques.
- **175 → 176** ramène X8 de 84 à 83 à 1491 pour Q5 = 66.
  Pour Q5 = 67, X8 reste à 84. Ainsi, l’effet de Q5 à 176 vient
  du retour à zéro de la branche à 66. Le [résultat à 176](P4_J_176_GRID.md)
  se reproduit, mais la nécessité de Q5 = 67 ne s’étend pas aux
  énergies intermédiaires.

### Pourquoi le cas antérieur à 175 demande un contrôle supplémentaire

Comparaison exploratoire des 148 octets après 1146. À E4 = 175
et Q5 = 67, l’[échange de X4 après 1142](P4_J_X4_1142.md)
dans le sens 162 → 161 donnait X8 = 83 à 1491. Le présent essai
donne 84. Les deux états de départ diffèrent exactement sur trois
champs.

| Après 1146 | Échange antérieur | Grille présente |
|---|---:|---:|
| X4 | 2 | 1 |
| X5 | 56 | 55 |
| R4 | 14 | 18 |

Les deux résultats à 175 ne permettent donc pas d’attribuer la
différence à E4 ou à Q5. La grille à 176 ne tranche pas non plus
ce cas, car elle testait X4 = 1 ou 3. Prochaine question proposée,
croiser ces trois champs sur les huit configurations à E4 = 175
et Q5 = 67. Chercher quel changement supprime la bascule et si
les 30 écarts disparaissent ensemble. Une seule coupe sélectionnée,
aucune inférence sur d’autres graines ou énergies.

## Reproduction

[Analyse Python](../../experiments/p4_j_e4_q5.py) 3.12.9,
[pilote C99 inchangé](../../experiments/p4_cell4_1133.c), GCC
MSYS2 16.1.0 -O2. Empreintes, états, tirages et entrée nulle en 4
contrôlés. Les parcours (171,66), (176,66) et (176,67) reproduisent
les archives sur les 498 pas retenus. Les 95 616 transitions
cellulaires ont été recalculées. Deux exécutions natives identiques,
seconde analyse identique à l’octet près et comparaison directe
des douze séries aux [témoins archivés](data/p4_j_e4_1491/runs.xz).
Banc seul, noyau, ROM, oubli et seuils préservés.

```sh
python -B experiments/p4_j_e4_q5.py build/j_e4_q5_new
```

[Synthèse](data/p4_j_e4_q5/summary.csv),
[16 comparaisons adjacentes](data/p4_j_e4_q5/pairs.csv),
[détail par tick](data/p4_j_e4_q5/ticks.csv),
[flux](data/p4_j_e4_q5/runs.xz) et
[empreinte décompressée](data/p4_j_e4_q5/sha256.txt).
Ordre du flux, E4 croissante puis Q5 = 66 et 67 à chaque énergie.
Chaque parcours contient 498 lignes de 180 octets. Les différences
signées sont calculées du niveau supérieur moins le niveau inférieur.
full indique l’égalité exacte de X8 au témoin 162 sur tout le suivi.
Une date vide indique une absence d’événement.
