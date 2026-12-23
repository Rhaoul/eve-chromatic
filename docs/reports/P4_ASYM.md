# P4 · quand la direction compte à somme 104

**Dès les poids 31 et 33, inverser (53,51) et (51,53) peut modifier le signal produit.** Sur cette grille, l'effet dépend de la parité du signal de la cellule juste avant le tick 23. Avec un signal pair, mettre 53 du côté le moins pondéré enlève une unité au signal produit par rapport à (52,52). Avec un signal impair, les trois trajectoires sont identiques jusqu'à 512.

**Aucune différence d'extinction.** Toutes les cellules naturellement asymétriques testées survivent déjà sans substitution. Le profil de faible énergie du [cas précédent](P4_SUM104.md) est absent. La grille permet donc de tester la sensibilité à la direction mais laisse ouverte sa conséquence sur la récupération en situation critique.

[Préenregistrement 7b333a2](P4_ASYM_PROTOCOL.md) · [Synthèse](data/p4_asym/summary.csv) · [Effets par couple](data/p4_asym/effects.csv) · [Poids](data/p4_asym/weights.csv) · [Déséquilibre et parité](data/p4_asym/offsets.csv) · [Positions](data/p4_asym/positions.csv) · [Toutes les observations](data/p4_asym/trials.csv)

## Population et comparaison

64 nouvelles graines (766001–766064), 32 délais d, préparation P4, 16 cellules à tour de rôle. Les 32 768 observations correspondent à 1 472 états intacts distincts et 23 552 combinaisons distinctes d'état et de position. Les délais tardifs peuvent partager le même état avant 23 et différer par la suite. Les effectifs conservent les répétitions. Chaque bras repart des mêmes 148 octets après 22. Seules les deux lectures de la cellule choisie sont remplacées au tick 23, puis les lectures naturelles reprennent. Les 98 304 interventions sont suivies jusqu'à 512 inclus.

Les cellules 0 et 8 restent équilibrées. Les 14 autres positions présentent toutes des asymétries, dans les 64 graines prises ensemble. Les 28 414 observations asymétriques couvrent 20 386 combinaisons distinctes d'état et de position. Aucun poids n'est modifié par le banc.

| Poids et signal initial | Observations | Trois trajectoires identiques | Écart à 23 résorbé à 512 | États encore différents à 512 |
|---|---:|---:|---:|---:|
| Équilibré | 4 354 | 4 354 | 0 | 0 |
| Asymétrique, impair | 13 568 | 13 568 | 0 | 0 |
| Asymétrique, pair | 14 846 | 0 | 8 478 | 6 368 |

Comparaison des 148 octets à chaque mise à jour. Toutes les premières divergences surviennent à 23. Parmi les 6 368 écarts persistants à 512, les quatre champs de la cellule visée diffèrent encore dans 3 672 cas. Dans les 2 696 autres, ces champs sont redevenus identiques alors que le bloc complet reste différent. Cette ventilation complémentaire ne localise pas à elle seule les octets restants.

## Pourquoi la parité intervient

Soit x le signal initial et w le poids gauche sur 64. Avant troncature, la [diffusion de PASS 10](../../platforms/gbc/p10_main.c#L240-L292) s'écrit ainsi.

```text
(52,52)   26 + x/2
(53,51)   26 + x/2 + (w − 32)/64
(51,53)   26 + x/2 − (w − 32)/64
```

La division finale conserve la partie entière. L'écart absolu est au plus 24/64, inférieur à un demi. Quand x est impair, aucune des deux corrections ne franchit un entier. Quand x est pair, la correction négative fait perdre une unité, dès le plus petit déséquilibre. Les lectures diffèrent de deux au maximum, en dessous des huit unités nécessaires pour modifier le poids. Les réserves et les charges observées permettent ici à chaque écart de diffusion de se traduire en écart de signal.

Placer 53 du côté le plus pondéré reproduit toujours la trajectoire de (52,52). L'autre orientation s'en écarte 14 846 fois, dont 7 423 pour chaque orientation géographique. Au déséquilibre minimal |w − 32| = 1, 492 observations divergent et 544 restent identiques. Les déséquilibres de 1 à 24 sont représentés sauf 21 (poids 11 ou 53).

Exemple, graine 766001, délai 14. La cellule 1 a un poids gauche de 31 et un signal de 52. Elle produit respectivement 59, 60 et 60 avec (53,51), (51,53) et (52,52). La cellule 15, de poids gauche 33, produit 60, 59 et 60. Les deux positions montrent l'inversion attendue. Pour ce délai, les différences ont disparu à 512. Au délai 15 de la même graine, les mêmes sorties immédiates laissent des différences à 512.

## Échecs et limites

Les récepteurs asymétriques ont un signal initial de 24 à 110, une charge de 0 à 57 et une énergie de 154 à 223. Aucun ne présente le profil préenregistré (signal nul, charge 103, énergie 4, ressource 64, entrée nulle). Ce profil est également absent des témoins équilibrés. On ne peut donc pas vérifier ici si l'orientation de 53 change l'issue de ce profil sous asymétrie.

Pour chaque couple, aucune extinction provoquée ou évitée face à la trajectoire intacte. Les 1 514 observations équilibrées avec extinction par couple conservent leur date naturelle. La date d'extinction de la cellule 0 reste également inchangée pour toutes les interventions, quelle que soit la cible. Une prochaine expérience pourrait croiser, sur les états critiques archivés, des poids imposés 31, 32 et 33 avec les trois couples. Ce serait une intervention causale supplémentaire à préenregistrer, distincte de l'asymétrie naturelle étudiée ici.

## Reproduction et intégrité

Base `0349f4c`, Windows, GCC MSYS2 16.1.0, C99 entier `-std=c99 -O2 -Wall -Wextra -pedantic -Werror`, Python 3.12.9 et PyBoy 2.9.0. Depuis la racine avec ROM PASS 10 et symboles de référence, choisir un dossier neuf.

```sh
python -B experiments/p4_asym.py build/p4_asym
python -B experiments/p4_asym_summary.py build/p4_asym/analysis build/p4_asym/analysis
```

Pour recompter depuis les [archives](data/p4_asym/), exécuter `python -B experiments/p4_asym_summary.py docs/reports/data/p4_asym build/asym-recount`. Les six CSV ont été reproduits à l'identique. La lecture directe des sorties brutes confirme les différences d'une unité, les dates et les égalités finales.

Deux flux [C99](../../experiments/p4_asym.c) concordants. Seul l'en-tête temporaire du banc est instrumenté pour choisir le récepteur. Les 192 rejeux depuis la préparation concordent à chaque tick. Le [recalcul Python](../../experiments/p4_asym_summary.py) vérifie les 1 572 864 transitions cellulaires au tick 23. Les [16 contrôles PyBoy](data/p4_asym/parity.json) à phase fixe retrouvent les trajectoires intactes sur 12 384 ticks, états de départ compris. Interventions sur hôte uniquement. Noyau, ROM, oubli et seuils inchangés.

Dans les huit archives txt.xz, chaque ligne donne graine, délai, position, dates naturelles d'extinction de la cible et de la cellule 0, puis état complet après 22. Les trois blocs L (53,51), R (51,53), B (52,52) contiennent entrée et absorption de la cible, état à 23, dates d'extinction de la cible et de la cellule 0, état à 512. Les trois derniers champs indiquent la première divergence LR, LB, RB. Zéro comme date désigne l'absence de l'événement. Dans effects.csv, heavy et light placent 53 du côté respectivement le plus et le moins pondéré. Dans trials.csv, formula désigne la diffusion théorique, diff la valeur appliquée, vide quand l'énergie disponible est nulle.
