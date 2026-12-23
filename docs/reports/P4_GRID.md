# Frontière 53 → 54 au tick 22 sur la grille P4 indépendante

**Le passage de (53,53) à (54,54) évite 8 613 extinctions sur 32 768 essais (26,28 %).** La généralisation stricte à toute la grille échoue. En revanche, les 8 613 états correspondant au profil local préenregistré basculent tous, et aucun des 24 155 essais hors profil ne bascule. Les 16 lots contiennent chacun de 513 à 552 succès sur 2 048 essais.

[Préenregistrement 47af6f7](P4_GRID_PROTOCOL.md) · [Synthèse](data/p4_grid/summary.csv) · [Délais](data/p4_grid/delays.csv) · [Lots](data/p4_grid/lots.csv) · [États](data/p4_grid/states.csv) · [Dates](data/p4_grid/times.csv) · [Tous les essais](data/p4_grid/trials.csv)

## Population et contraste

1 024 nouvelles graines (762001–763024), chacune aux 32 délais d de la préparation P4. Pour chaque essai, le banc rejoue N avec l'impulsion d'origine et restaure deux fois son état complet après 256 + 4 + 21 mises à jour. Au seul tick relatif 22, la cellule 0 lit deux signaux égaux à 53 ou deux signaux égaux à 54. Dès 23, chaque trajectoire suit sa propre boucle naturelle. Les 65 536 interventions vont jusqu'à 512 inclus, même après extinction. Aucune sélection par ambiguïté, survie ou réponse.

| Issue en passant de 53 à 54 | d = 1 à 21 | d = 22 à 32 | Ensemble |
|---|---:|---:|---:|
| Extinction évitée | 8 613 | 0 | 8 613 |
| Extinction provoquée | 0 | 0 | 0 |
| Déjà éteinte avant 22 | 3 032 | 11 044 | 14 076 |
| Extinction dans les deux bras à partir de 22 | 1 433 | 66 | 1 499 |
| Aucune extinction dans les deux bras | 8 426 | 154 | 8 580 |
| **Total** | **21 504** | **11 264** | **32 768** |

Dans les délais 1 à 21, comparables à [l'expérience précédente](ABC22_FIXED.md) où s = 22 − d était positif, le taux est de 40,05 %. Pour d ≥ 22, l'entrée de l'impulsion arrive après l'intervention, à d + 1. Les onze essais tardifs d'une graine partagent le même état au départ. La grille représente 22 528 états complets distincts. Les 8 613 succès concernent 8 613 états distincts et 1 004 graines. Les fréquences dépendent du choix des délais et les essais d'une même graine sont liés.

**Le témoin intact N et le bras 53 ont exactement les mêmes dates d'extinction sur toute la grille**, y compris les absences d'extinction. Dans les 8 613 bascules, N et 53 s'éteignent au tick 23, alors que 54 atteint 512 sans extinction. Le bras 54 ne provoque aucune extinction supplémentaire par rapport à N. L'égalité des dates entre N et 53 ne garantit pas des états identiques.

## Quand la frontière agit

Toutes les bascules apparaissent aux délais 3 à 11. Aux délais 3 à 9, on compte 1 004 succès sur 1 024 à chaque délai. Il en reste 805 à d = 10 et 780 à d = 11. Le profil fixé avant le calcul est un signal nul, une énergie de 4, une ressource de 64, un poids gauche de 32, aucune entrée directe à 22 et une charge de 105, 106 ou 107 (respectivement 3 220, 3 292 et 2 101 succès).

Dans ce profil, la charge divisée par quatre et tronquée vaut 26. Les [règles de PASS 10](../../platforms/gbc/p10_main.c#L240-L292) donnent une diffusion de 26 ou 27. Au tick 22, le signal vaut donc 0 ou 1 et l'énergie restante vaut 2 dans les deux bras. Au tick 23, le premier bras n'absorbe rien et épuise ses réserves. Le second absorbe quatre unités et conserve quatre unités d'énergie. Les écarts de signal et d'absorption ont été vérifiés dans chaque essai du profil.

## Échecs et contre-exemples

- **Trop tard dans 14 076 essais.** La cellule s'est éteinte au tick 20 dans 1 004 essais et au tick 21 dans 13 072. Le banc conserve la première date et inclut ces essais dans le dénominateur.
- **Énergie insuffisante au tick 22.** Dans 1 076 essais, la cellule arrive avec un signal nul et une ou deux unités d'énergie. Le coût basal les épuise avant que la diffusion puisse entretenir un signal. Cela inclut six essais avec entrée directe de 128.
- **Signal toujours nul malgré 54.** Dans les 423 autres extinctions persistantes, la charge vaut 108 ou 109. Sa contribution entière vaut 27 et annule même la diffusion haute. Les deux bras s'éteignent au tick 23 dans 418 cas et au tick 24 dans cinq cas.
- **Une unité de signal ne suffit pas à prédire un changement d'issue.** Sur 10 639 passages de 0 à 1 au tick 22, 2 026 donnent une survie dans les deux bras. Ces cellules ont initialement entre 5 et 17 unités d'énergie. Parmi elles, 163 présentent le profil précédent à une unité d'énergie près (5 au lieu de 4). Les 6 554 autres doubles survies ne présentent pas ce passage de 0 à 1.

Ces sous-groupes décrivent la grille observée. Le profil était déclaré à l'avance, les détails des exceptions sont descriptifs. La correspondance exacte n'établit ni la nécessité de chaque composante du profil ni la survie au-delà de 512. Une prochaine expérience pourrait isoler l'effet de la réserve initiale en comparant 4 et 5 unités à état autrement identique dans le banc, croisé avec les deux couples de signaux.

## Reproduction et intégrité

Base `03f2d5d`, Windows, GCC MSYS2 16.1.0, C99 entier `-std=c99 -O2 -Wall -Wextra -pedantic -Werror`, Python 3.12.9 et PyBoy 2.9.0. Depuis la racine avec ROM PASS 10 et symboles de référence, choisir un dossier neuf.

```sh
python -B experiments/p4_grid.py build/p4_grid
python -B experiments/p4_grid_summary.py build/p4_grid/analysis build/p4_grid/analysis
```

Pour recompter depuis les [archives](data/p4_grid/), utiliser `python -B experiments/p4_grid_summary.py docs/reports/data/p4_grid build/p4-recount`. Les six CSV ont été reproduits à l'identique. Le contrôle direct des dates et du profil à partir des octets bruts confirme les 8 613 bascules.

Les deux exécutions du [banc C99](../../experiments/p4_grid.c) concordent. La substitution des lectures propres de N reproduit N. Pour chaque intervention, le rejeu depuis la fin de la préparation reproduit les 148 octets à chaque tick de la reprise à état fixé. Le [recalcul Python](../../experiments/p4_grid_summary.py) confirme signal, énergie et absorption aux deux mises à jour. Les [64 contrôles PyBoy](data/p4_grid/parity.json) à phase fixe sur N concordent sur 49 536 ticks, y compris les états de départ. Interventions sur hôte uniquement. Noyau, ROM, oubli et seuils inchangés.

Dans runs.txt.xz, chaque ligne contient graine, délai, première extinction N, état de départ hexadécimal, puis deux blocs (53, 54). Chaque bloc donne la première extinction, les voisins gauche et droit après 22, les triplets signal, énergie, absorption après 22 puis 23 et le couple signal, énergie à 512. Zéro comme date désigne l'absence d'extinction à 512. Dans trials.csv, prior indique une extinction antérieure à 22, step01 le changement immédiat de signal entre bras et profile le profil préenregistré.
