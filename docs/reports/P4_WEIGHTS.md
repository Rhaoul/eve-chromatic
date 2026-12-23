# P4 · échange des poids voisins après le tick 19

**Un seul poids suffit à faire perdre la survie à la trajectoire 203. Pour sauver la trajectoire 204, il faut lui transférer les deux poids.** Le résultat est le même à gauche et à droite. Les deux configurations mixtes échouent au tick 24.

[Préenregistrement eee0fd4](P4_WEIGHTS_PROTOCOL.md) · [Huit issues et premiers écarts](data/p4_weights/outcomes.csv) · [Relevés par tick](data/p4_weights/ticks.csv) · [Comparaison des copies simples](data/p4_weights/singles.csv) · [États complets](data/p4_weights/runs.bin.xz)

## Échange réciproque

Graine 764001, préparation P4, délai 1. Les noms 203 et 204 désignent les [lectures symétriques imposées au tick 16](P4_203.md). Après la mise à jour 19, seuls les octets 63 et 7 diffèrent entre les deux trajectoires. Ils contiennent les poids gauches des cellules 15 et 1, voisines gauche et droite de la cellule 0. Le poids droit de chaque cellule est le complément à 64.

Pour chaque essai, le banc repart du même receveur intact après 19 et copie les poids indiqués depuis les mêmes positions chez l'autre trajectoire. Les poids évoluent ensuite librement. Aucune autre intervention jusqu'à 512 inclus.

| Receveur | Poids copiés depuis l'autre bras | Octets (63, 7) après copie | Lectures à 23 | Extinction | Signal, énergie à 512 |
|---|---|---|---|---|---|
| 203 | Aucun | 34, 30 | 52, 52 | Aucune | 67, 123 |
| 203 | Gauche | 33, 30 | 51, 52 | 24 | 0, 0 |
| 203 | Droite | 34, 31 | 52, 51 | 24 | 0, 0 |
| 203 | Les deux | 33, 31 | 51, 51 | 24 | 0, 0 |
| 204 | Aucun | 33, 31 | 51, 51 | 24 | 0, 0 |
| 204 | Gauche | 34, 31 | 52, 51 | 24 | 0, 0 |
| 204 | Droite | 33, 30 | 51, 52 | 24 | 0, 0 |
| 204 | Les deux | 34, 30 | 52, 52 | Aucune | 67, 123 |

## Pourquoi un seul côté ne sauve pas 204

Le changement de poids modifie le signal émis par le voisin concerné au tick 20. La cellule 0 reçoit la première lecture différente à 21. Les lectures restent stables jusqu'à 23. Le signal central reste nul à 21 et 22 dans les quatre configurations.

Au tick 23, la cellule 0 a une charge de 103, un poids gauche de 32, un signal nul et 4 unités d'énergie avant le coût basal. La [diffusion entière](../../platforms/gbc/p10_main.c#L240-L292) vaut ici la somme des deux lectures divisée par quatre et tronquée. La charge retranche 25.

| Lectures | Somme | Diffusion | Signal à 23 | Absorption à 24 |
|---|---:|---:|---:|---:|
| 51 et 51 | 102 | 25 | 0 | 0 |
| 51 et 52, dans les deux ordres | 103 | 25 | 0 | 0 |
| 52 et 52 | 104 | 26 | 1 | 4 |

La première copie depuis 203 fait gagner une unité à la somme, sans changer le résultat de la division entière. La seconde porte la somme à 104. Le signal central passe à 1 et permet d'absorber quatre unités au tick 24. En sens inverse, perdre un seul point à partir de 104 suffit à supprimer cette absorption. Les premiers écarts d'énergie et d'absorption face au témoin apparaissent à 24 dans les quatre essais qui inversent l'issue.

## Échecs et portée

Les deux transferts simples vers 204 échouent à rétablir la survie. Ils modifient une lecture dès 21, sans jamais changer le signal, l'énergie ou l'absorption de la cellule 0 par rapport à son témoin. Les deux configurations mixtes donnent exactement les mêmes quatre champs centraux, la même ressource locale et la même absorption pendant les 493 mises à jour. Leurs états complets diffèrent encore sur 24 octets à 512.

Les huit trajectoires représentent quatre états de départ distincts. La copie double reconstitue exactement le donneur puisque les deux octets étaient les seules différences. La mesure nouvelle porte sur les deux combinaisons mixtes. Pour ce cas et ces valeurs, chaque poids de 203 est nécessaire à la survie de la cellule 0. On ne peut pas en déduire une nécessité générale de deux voisins. Une prochaine expérience pourrait tester si une lecture plus forte d'un seul côté, par exemple (53,51) puis (51,53) à 23, compense le point manquant et maintient la survie à 512.

## Vérification et reproduction

Base `4b66df2`, Windows, GCC MSYS2 16.1.0, C99 entier `-std=c99 -O2 -Wall -Wextra -pedantic -Werror`, Python 3.12.9 et PyBoy 2.9.0. Depuis la racine avec ROM PASS 10 et symboles de référence, choisir un dossier neuf.

```sh
python -B experiments/p4_weights.py build/p4_weights
python -B experiments/p4_weights.py docs/reports/data/p4_weights build/weights-recount
```

Deux exécutions du [banc C99](../../experiments/p4_weights.c) concordent. Vérification des seuls octets changés et des deux témoins contre les archives. Chaque reprise sur bloc modifié reproduit le rejeu depuis la fin de la préparation avec copie directe dans les cellules. Les échanges doubles reproduisent les donneurs et les copies simples complémentaires coïncident, entrées et absorptions comprises. Le [recalcul Python](../../experiments/p4_weights.py) vérifie les 63 104 transitions cellulaires. Les trois CSV sont reproduits à l'identique depuis les archives. Une lecture séparée des octets confirme les issues et les lectures à 23. [PyBoy à phase fixe](data/p4_weights/parity.json) confirme les 774 ticks du témoin naturel sans intervention. Les échanges restent sur hôte. Aucun changement de noyau, de ROM, d'oubli ou de seuil.

Dans runs.bin.xz, les 148 premiers octets décrivent N après 15. Viennent ensuite les bras de 203 puis de 204, dans l'ordre témoin, G, D, GD. Chaque bloc commence par l'état de 148 octets après copie, suivi de 493 relevés de 180 octets (état, 16 entrées, 16 absorptions). Dans outcomes.csv, death vaut zéro sans extinction observée. Les colonnes first indiquent le premier écart face au receveur, vide sans écart. Donor_outcome compare la survie et donor_trace l'intégralité des relevés.
