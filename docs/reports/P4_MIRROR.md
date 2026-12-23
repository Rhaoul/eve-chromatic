# P4 · ce que la réflexion impose à l’anneau

**La réflexion impose un poids de 32 aux cellules 0 et 8. Elle laisse
ouverte la possibilité d’une faible énergie hors axe.** Sur 128 nouvelles
graines, seule la cellule 0 descend à 3 ou 4. Le minimum hors axe vaut
126. La séparation se reproduit, mais son explication énergétique reste ouverte.

[Protocole 4f67dd6](P4_MIRROR_PROTOCOL.md) · [Positions](data/p4_mirror/positions.csv)
· [Contrôles](data/p4_mirror/parity.json) · [Archive](data/p4_mirror/scan.txt.xz)

## Démonstration pour les trajectoires intactes P4

Posons R(i) = (16 − i) modulo 16. L’invariant associe aux positions i et
R(i) les mêmes signal, charge, énergie et réserve, avec des poids gauches
w et 64 − w. Les cellules 0 et 8 sont chacune leur propre image.
La réflexion ne demande aucune égalité entre 0 et 8.

1. Au [départ à froid](../../platforms/gbc/p10_main.c#L124-L146), chaque
   cellule a un signal de 64, une charge nulle, une énergie de 128, une
   réserve de 32 et un poids de 32. La relation est donc satisfaite.
2. Les [entrées P4](../../platforms/gbc/p10_main.c#L664-L678) sont
   localisées en 0 et 8. Leur intensité peut varier avec la graine,
   l’impulsion et le prédicteur sans rompre la réflexion. La régénération
   est uniforme. Le protocole ne déplace pas le curseur.
3. Supposons la relation vraie avant un tick. Dans la [mise à jour
   synchrone](../../platforms/gbc/p10_main.c#L234-L303), la demande, la place
   libre, l’absorption, le coût basal et l’énergie disponible coïncident
   pour chaque paire. Les voisins gauche G et droit D s’échangent. Le
   terme wG + (64 − w)D devient (64 − w)D + wG. Le numérateur entier
   complet reste identique avant décalage. Le signal produit, le coût
   d’activité, la charge et l’énergie suivants coïncident donc aussi,
   y compris à énergie disponible nulle. Les réserves restent égales.
4. La condition de plasticité est la même des deux côtés. Un écart
   directionnel d’au moins 8 change de signe par réflexion. Les bornes
   8 et 56 sont complémentaires sur 64, donc chaque incrément correspond
   à un décrément et chaque blocage à un blocage. La somme reste 64.

Par récurrence, pour toute durée et toute graine sous ces hypothèses,
w = 64 − w aux points fixes, donc w = 32. Les deux signaux voisins y
sont égaux. Une lecture naturelle (53,51) ou (51,53) en 0 ou 8 est
également exclue. Cette conclusion ne couvre ni une sauvegarde initiale
asymétrique ni une stimulation unilatérale hors axe.

### Limite logique

Partons sur le papier de l’état initial et attribuons aux positions 1
et 15 une énergie de 4, avec des poids respectifs de 31 et 33. Toutes
les relations de réflexion restent satisfaites. Cette configuration
abstraite suffit à réfuter l’implication « réflexion ⇒ aucune faible
énergie sous asymétrie ». Elle n’a été ni injectée ni simulée. Son
accessibilité depuis P4 demeure inconnue.

## Mesures

Base `aeb2258`, graines 768001–768128, 32 délais par graine.
Sur 2 130 560 états contrôlés (128 départs, 128 × 260 mises à jour de
préparation, 4 096 × 512 mises à jour relatives), aucun écart des cinq
champs d’état. Aucun écart d’entrée ou d’absorption sur les transitions.

| Avant mise à jour | Ticks 1 à 512 | Tick 23 |
|---|---:|---:|
| Observations cellulaires | 33 554 432 | 65 536 |
| Poids gauche différent de 32 | 29 132 080 | 56 704 |
| Énergie 3 ou 4 | 3 862 | 31 |
| Graines avec énergie 3 ou 4 | 128 | 2 |
| Faible énergie et asymétrie | 0 | 0 |
| Minimum d’énergie en 0 | 0 | 0 |
| Minimum en 8 | 122 | 126 |
| Minimum hors axe, avec ou sans restriction aux poids asymétriques | 126 | 154 |

Les préfixes partagés restent comptés. Les 14 positions hors axe présentent
une asymétrie dans chacune des 128 graines. Le minimum de 126 est atteint
en 1 et 15. Il s’agit d’un minimum observé sur cette grille. Même sur
l’axe, les deux cellules à poids fixe se distinguent fortement par leur
énergie. La [première grille](P4_NATURAL104.md) donnait déjà une séparation complète.

## Contrôles et reproduction

C99 hôte GCC 16.1.0 MSYS2, Python 3.12.9. Les sept perturbations unitaires
et le changement de poids sur l’axe ont tous été détectés sur copies.
Deux flux natifs identiques. Concordance des 148 octets après préparation
avec la préparation historique, puis à chaque tick avec N. Les 16 contrôles
PyBoy à phase fixe concordent sur 774 ticks chacun. Une seconde lecture
Python des 16 traces archivées a confirmé les cinq relations d’état.
Le recomptage reproduit le CSV octet pour octet.

```sh
python -B experiments/p4_mirror.py build/p4_mirror
python -B experiments/p4_mirror.py docs/reports/data/p4_mirror build/p4_mirror/recount
```

Utiliser un dossier neuf pour la première commande. Dans l’archive, C donne
graine, délai, position, fenêtre (0 ensemble, 1 tick 23), comptes faible
énergie, asymétrie, intersection, minimum et minimum sous asymétrie
(256 si absent). T donne graine, délai, extinction centrale et trace
hexadécimale de 513 états. M donne le nombre d’états puis les défauts de
signal, charge, énergie, poids, réserve, entrée et absorption. E localiserait
le premier défaut de chaque champ. Hors contrôles, seuls les agrégats
sont conservés. Noyau, ROM, oubli et seuils inchangés.

**Question suivante.** Quel bilan entre absorption, coût basal et activité
protège les cellules 1 et 15 au moment où la cellule 0 s’épuise ?
Relever ces trois flux depuis la préparation permettrait de distinguer
une avance énergétique déjà acquise d’un avantage entretenu pendant la récupération.
