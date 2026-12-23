# P4 · la faible énergie et l’asymétrie restent séparées

**Aucun cas critique spontané sur la grille.** Les 3 827 observations
à 3 ou 4 unités d’énergie concernent toutes la cellule 0, toujours à poids
gauche 32. Les poids asymétriques apparaissent aux 14 positions autres
que 0 et 8. Cette séparation suffit à expliquer l’absence du croisement
recherché, même en relâchant les contraintes de charge et de voisinage.

[Préenregistrement 1df69a1](P4_NATURAL104_PROTOCOL.md) ·
[Comptages, graines représentées et positions](data/p4_natural104/summary.csv) ·
[Archive](data/p4_natural104/scan.txt.xz) · [Contrôles](data/p4_natural104/parity.json)

## Recherche passive

Base `64353d3`. Graines 767001–767128, préparation P4 de
[prepare](../../experiments/neighbours.c), 32 délais d’une impulsion unique,
16 cellules, ticks relatifs 1 à 512. La boucle N évolue sans substitution.
Les 4 096 trajectoires partagent des préfixes. Les comptes incluent les
répétitions et les cellules éteintes. Ils ne constituent pas des tirages indépendants.

| Avant mise à jour | Ensemble | Tick 23 seul |
|---|---:|---:|
| Observations | 33 554 432 | 65 536 |
| Poids gauche différent de 32 | 29 092 002 | 56 714 |
| Poids 31 ou 33 | 580 208 | 1 536 |
| Voisins (53,51), (51,53) ou (52,52) | 40 230 | 849 |
| Un de ces couples et poids asymétrique | 378 | 0 |
| Énergie 3 ou 4 | 3 827 | 10 |
| Énergie 3 ou 4 et poids asymétrique | 0 | 0 |
| Profil exact P, tous poids et voisins confondus | 0 | 0 |
| P avec poids 31/33 et l’un des trois couples | 0 | 0 |
| Profil élargi | 2 | 2 |

P exige signal nul, charge 103, énergie 4, réserve 64 et entrée nulle.
Même le témoin exact à 32 manque. Les 378 rencontres entre asymétrie
et couples recherchés se limitent aux positions 6 et 10 sur sept graines.
Les poids 31/33 se trouvent uniquement aux positions 1 à 4 et 12 à 15.
Il n’y a donc aucune rencontre des trois couples avec ces deux poids,
quelle que soit l’énergie. La sensibilité à l’orientation démontrée sous
[intervention](P4_CROSS104.md) reste **indécidable en régime naturel** ici.

## Deux récupérations proches

Le profil élargi accepte les charges 100–103, l’énergie 3 ou 4 et une
réserve d’au moins 4. Graine 767082, délais 10 et 11, cellule 0 avant 23,
signal et entrée nuls, charge 100, énergie 3, réserve 64, poids 32,
voisins (52,52). La diffusion vaut 26 et la charge retire 25. Le signal
atteint 1, l’absorption vaut 4 au tick 24 et aucune extinction ne survient
jusqu’à 512. Ces deux observations d’une seule graine vérifient le calcul
élargi. Elles ne remplissent ni le profil exact ni la condition d’asymétrie.

## Vérification et reproduction

C99 hôte GCC 16.1.0 MSYS2, Python 3.12.9. Deux flux natifs identiques.
Les 16 contrôles PyBoy à phase fixe concordent sur 774 ticks chacun,
avec comparaison directe des 148 octets après préparation et après chacune
des 512 mises à jour du balayage. Le recomptage des lignes de faible énergie
concorde par graine, délai et position. La réanalyse reproduit le CSV
octet pour octet. Noyau, ROM, oubli et seuils inchangés.

```sh
python -B experiments/p4_natural104.py build/p4_natural104
python -B experiments/p4_natural104.py docs/reports/data/p4_natural104 build/p4_natural104/recount
```

Utiliser un dossier neuf pour la première commande. Dans l’archive texte
compressée, les champs sont séparés par des virgules.

- L donne graine, délai, position, tick, signal, charge, énergie, réserve,
  poids gauche, entrée, gauche, droite, signal produit, absorption suivante
  (−1 si censurée), première extinction (0 si absente à 512).
- C donne graine, délai, position, fenêtre (0 ensemble, 1 tick 23), puis
  asymétrie, poids 31/33, couple, faible énergie, faible énergie avec
  asymétrie, couple avec asymétrie. Dans le CSV, near désigne 31/33.
- T conserve graine, délai, extinction centrale et trace hexadécimale
  des 513 états contrôlés. Hors contrôles, seuls les comptes et les
  observations de faible énergie sont archivés.

## Prochaine question

La symétrie des entrées en 0 et 8 et de l’initialisation suggère une
explication structurelle. Vérifier si la réflexion de l’anneau conserve
à chaque tick les signaux, charges, réserves et énergies des positions
opposées par réflexion, avec des poids gauches complémentaires.
Cela pourrait expliquer le maintien du poids 32 sur l’axe. Il resterait
à expliquer séparément pourquoi seule la cellule 0 atteint ces faibles énergies.
