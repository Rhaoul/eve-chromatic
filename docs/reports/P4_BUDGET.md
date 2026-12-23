# P4 · deux phases dans l’écart d’énergie entre 0 et ses voisines

**L’écart s’ouvre au tick absolu 245 dans les 128 préparations.** Au
tick 260, chacune des voisines a 92 à 94 unités d’avance. Le coût
d’activité explique tout cet écart. Ensuite, dans les 3 023 essais où
0 s’éteint, l’écart se creuse grâce à l’absorption malgré un coût
d’activité désormais plus élevé chez les voisines.

[Préenregistrement 4834c68](P4_BUDGET_PROTOCOL.md) · [Sommes](data/p4_budget/summary.csv)
· [Essais](data/p4_budget/windows.csv) · [Traces](data/p4_budget/scan.txt.xz)
· [Contrôles](data/p4_budget/parity.json)

## Depuis le départ à froid

Base `9f8fb74`. Graines 769001–769128. La [règle PASS 10](../../platforms/gbc/p10_main.c#L234-L296)
ajoute l’absorption U à l’énergie, retire le coût basal B (au plus 2),
puis le coût d’activité A (signal produit divisé par 16, partie entière).
Pour D = E1 − E0, la variation est (U1 − U0) + (B0 − B1) + (A0 − A1).
Les trois flux et l’énergie des cellules 1 et 15 sont identiques à chaque
tick, conformément à [la réflexion](P4_MIRROR.md). Chaque colonne
« voisine » décrit une seule cellule.

Sommes sur 128 préparations, sans répéter les 32 délais. L’absorption
et le coût basal coïncident à chaque tick entre les trois cellules.

| Ticks absolus | U par cellule | B par cellule | A de 0 | A par voisine | Variation de D cumulée |
|---|---:|---:|---:|---:|---:|
| 1–244 | 190 720 | 62 464 | 124 928 | 124 928 | 0 |
| 245–256 | 9 216 | 3 072 | 20 222 | 9 988 | +10 234 |
| 257 | 768 | 256 | 256 | 640 | −384 |
| 258–260 | 2 304 | 768 | 3 072 | 1 024 | +2 048 |
| Total | 203 008 | 66 560 | 148 478 | 136 580 | +11 898 |

Les trois cellules partent à 128 et atteignent 154 au tick 244. Le
premier train reçu en 0 porte l’écart à 79–81 au tick 256. L’interruption
à 257 le réduit de 3 par graine. Les trois entrées suivantes l’augmentent
de 16. À 260, 0 conserve 34–35 unités et chaque voisine 126–128.
La dernière entrée de préparation arrive au premier tick relatif.

## Jusqu’à l’extinction

Chaque préparation alimente 32 trajectoires intactes avec une impulsion
au délai d, reçue à d+1. Sur 4 096 essais, 0 s’éteint 126 fois au tick
20, 1 640 fois à 21, 126 fois à 22 et 1 131 fois à 23. Le bilan suivant
commence après 260 et s’arrête au premier zéro simultané du signal et
de l’énergie, inclus, pour chacune des 3 023 extinctions.

| Sommes sur ces essais | Énergie initiale | U | B | A | Énergie finale |
|---|---:|---:|---:|---:|---:|
| 0 | 102 786 | 60 568 | 131 486 | 31 868 | 0 |
| 1 ou 15 | 383 825 | 375 777 | 131 490 | 128 168 | 499 944 |

L’avance initiale cumulée de 281 039 augmente de 218 905 unités
(+315 209 d’absorption, −4 de basal, −96 300 d’activité). À l’extinction,
chaque voisine conserve 159–169 unités. Dans **3 023 cas sur 3 023**,
l’avance acquise pendant la préparation dépasse l’écart supplémentaire
jusqu’à l’extinction. Aucune égalité ni inversion. Les trois prévisions
du protocole sont satisfaites.

## Les essais où 0 récupère

Sommes par groupe défini à 512. Les effectifs comptent les délais
partageant une même préparation. Une issue à 512 ne préjuge pas de la suite.

| Groupe | Essais | D après préparation | D après 23 | D après 512 |
|---|---:|---:|---:|---:|
| Extinction | 3 023 | 281 039 | 507 512 | 556 064 |
| Survie | 1 073 | 99 697 | 169 482 | 55 033 |

Dans les essais avec survie, l’écart se réduit entre 24 et 512. La
cellule 0 absorbe 44 436 unités de plus et dépense 70 013 unités de
moins en activité, à coût basal égal. Dans les autres essais, les trois
flux de 0 sont nuls dès 24. Ces différences tardives ne peuvent expliquer
l’extinction antérieure. Le bilan comptable ne permet pas de trancher
entre les causes d’une faible absorption. La prochaine mesure pourrait
séparer les ticks sans demande (signal nul) de ceux où la réserve ou
la place disponible limite une demande positive.

## Reproduction et limites

C99 hôte GCC 16.1.0 MSYS2, Python 3.12.9. Deux flux natifs identiques,
préparation et référence N conformes. Les 16 contrôles PyBoy à phase fixe
concordent sur 774 ticks chacun. Les trois flux ont aussi été recalculés
à partir des états des 512 transitions relatives de ces contrôles.
Le recomptage des bilans reproduit les deux CSV octet pour octet.
Aucune modification du noyau, de la ROM, de l’oubli ou des seuils.

```sh
python -B experiments/p4_budget.py build/p4_budget
python -B experiments/p4_budget_summary.py build/p4_budget/analysis build/p4_budget/analysis
python -B experiments/p4_budget_summary.py docs/reports/data/p4_budget build/p4_budget/recount
```

Utiliser un dossier neuf pour la collecte. Les lignes L de l’archive
donnent graine, délai (0 pour la préparation), extinction (0 si absente),
puis par tick les octets U, B, A et énergie finale en hexadécimal pour
0, 1 et 15. T conserve les 513 états de contrôle. P1 à P4 suivent les
quatre fenêtres du premier tableau. early, late, post et until couvrent
1–23, 24–512, 1–512 et 1–extinction. Les colonnes positive, zero et
negative classent le signe de D final en préparation et de D initial
moins la variation de D dans les autres fenêtres. Le test préenregistré
sur l’extinction utilise uniquement until.
