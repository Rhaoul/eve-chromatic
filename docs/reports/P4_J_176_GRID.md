# P4 · À E4 = 176 sur J, Q5 seule rétablit les 30 écarts de X8

**Passer Q5 de 66 à 67 après 1146 suffit à retrouver X8 = 84
à 1491 et la trajectoire complète du témoin 162.** Cette condition
est aussi nécessaire parmi les 16 combinaisons testées. Les huit
cas à 66 reproduisent le témoin 161, les huit à 67 le témoin 162.

## Comparaison préenregistrée

[Protocole 36bfc53](P4_J_176_GRID_PROTOCOL.md), base d258f63.
Graine 779041, délai 3, X5 initial 70, L → H, J (26,54),
255 × 7. Les témoins 161 et 162 sont nommés d’après E4 après
1139. Le départ est le [témoin 161 dont E4 a été portée à 176
après 1146](P4_J_E4_1146.md). À cette coupe, copier chaque
sous-ensemble des quatre autres champs distincts du témoin 162.
R4 désigne la réserve environnementale de la cellule 4. E4 est
fixée uniquement à la coupe. Boucle libre de 1147 à 1644 inclus.

Chaque ligne ci-dessous compare deux configurations à X4, X5 et
R4 identiques. Les colonnes indiquent X8 à 1491 et le nombre des
30 écarts historiques reproduits à la date et à la valeur exactes.

| X4 | X5 | R4 | X8 si Q5 = 66 | Écarts reproduits | X8 si Q5 = 67 | Écarts reproduits |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 55 | 18 | 83 | 0 | 84 | 30 |
| 1 | 55 | 14 | 83 | 0 | 84 | 30 |
| 1 | 56 | 18 | 83 | 0 | 84 | 30 |
| 1 | 56 | 14 | 83 | 0 | 84 | 30 |
| 3 | 55 | 18 | 83 | 0 | 84 | 30 |
| 3 | 55 | 14 | 83 | 0 | 84 | 30 |
| 3 | 56 | 18 | 83 | 0 | 84 | 30 |
| 3 | 56 | 14 | 83 | 0 | 84 | 30 |

## Suffisance et échecs

- La première ligne isole Q5 seule sur le départ à 176. La dernière
  montre l’échec du transfert de X4, X5 et R4 ensemble sans Q5.
- Q5 est l’unique ensemble minimal par inclusion pour le bit à 1,
  la valeur exacte 84 et les 498 valeurs de X8 du témoin 162.
  Aucun ajout de champ ne supprime le succès.
- Les 30 différences se situent entre 1478 et 1560. Aucune valeur
  tierce et aucun nouvel écart sur les 468 autres ticks. Seul 1491
  sépare les bits au seuil 84.
- Dans les huit comparaisons par champ à reste fixé, changer Q5
  déplace 30 valeurs de X8 à chaque fois. Changer X4, X5 ou R4
  en déplace zéro dans chacune des 24 autres comparaisons.

### Limite et prochaine question

Le résultat concerne X8 sur une seule paire et les niveaux indiqués.
Il ne démontre ni l’égalité des états internes ni la suffisance de
Q5 à une autre énergie. Le [premier échange de X4](P4_J_X4_1142.md)
avait déjà produit Q5 = 67 avec E4 = 175 à 1146 sans rétablir
la bascule. Plusieurs champs pouvaient alors différer.

Prochaine expérience proposée, fixer X4 = 1, X5 = 55 et R4 = 18
après 1146, puis croiser Q5 = 66 ou 67 avec chaque E4 de 171 à
176. Tester si l’unité de 175 à 176 change la réponse à Q5 et
vérifier les 498 ticks, y compris les écarts hors des 30 dates.

## Reproduction

[Analyse Python](../../experiments/p4_j_176_grid.py) 3.12.9,
[pilote C99 inchangé](../../experiments/p4_cell4_1133.c), GCC
MSYS2 16.1.0 -O2. Les deux extrêmes reproduisent les [archives
précédentes](data/p4_j_e4_1146/runs.xz) sur les 498 pas retenus.
Empreintes, 16 coupes distinctes, tirages et entrée nulle en 4
contrôlés, 127 488 transitions cellulaires recalculées. Deux
exécutions natives identiques, seconde analyse identique à l’octet
près. Comparaison directe des 16 séries au [balayage initial](data/p4_j_e4_1491/runs.xz)
et des 32 paires à un champ variable concordante. Banc seul,
noyau, ROM, oubli et seuils préservés.

```sh
python -B experiments/p4_j_176_grid.py build/j_176_new
```

[Synthèse](data/p4_j_176_grid/summary.csv),
[détail par tick](data/p4_j_176_grid/ticks.csv),
[flux](data/p4_j_176_grid/runs.xz) et
[empreinte décompressée](data/p4_j_176_grid/sha256.txt).
Ordre du flux selon la synthèse, 498 lignes de 180 octets par
configuration. fields liste les champs copiés en plus de E4.
match162 et match161 portent sur les 30 ticks discriminants,
third sur les valeurs tierces, new sur les écarts aux dates
d’égalité et other_bit sur les différences de bit hors 1491.
Les colonnes lost_by listent les surensembles en échec pour chaque
succès. Une date vide indique une absence d’écart ou d’accord.
