# P4 · Dix ticks pour l’absorption, treize pour atteindre X8

[Préenregistrement](P4_DURATION_613_PROTOCOL.md) `74e27bf` sur
`6690db6`. **Une unité de réserve supplémentaire en 5 peut modifier
le signal de 8 après une stimulation commune.** L’effet dépend de
la durée et ne change jamais le bit de 8 au seuil 84 sur cette grille.

## Premières divergences

Reprise de la [trace environnementale](P4_POOL_612.md) de 779041
après 612. Les deux états de 148 octets ne diffèrent que par la
réserve de 5, 63 chez A et 64 chez A → B. Pour chaque durée D,
sur copies fraîches, entrée 255 en 5 de 613 à 612 + D inclus,
puis aucune entrée ajoutée. Pas de nouvelle sonde en 8.
Les deux délais donnent les mêmes premières durées.

| Mesure | D minimale | Premier écart à cette durée | Tick le plus précoce toutes durées confondues |
|---|---:|---:|---:|
| Absorption en 5 | 10 | 623 | 623 |
| Énergie en 5 | 10 | 623 | 623 |
| X5 | 11 | 626 | 626 |
| X6 | 11 | 667 | 627 |
| X7 | 13 | 630 | 630 |
| X8 | 13 | 632 | 632 |
| Bit de 8 | aucune | — | — |

Avec **9 ticks**, à 623 la demande est de 8 pour des stocks de 9
et 10. Les deux copies absorbent 8. Avec **10 ticks**, le dernier
apport a lieu à 622. X5 vaut alors 255 et la demande atteint 12
à 623. L’absorption tombe à 9 et 10 au premier tick sans stimulation.
Les deux réserves reviennent à 6 après recharge. Les énergies valent
196 et 197, mais X5 reste identique (70) et ne diverge pas avant
la réunion complète à 681. Pour toute durée supérieure, la première
différence d’absorption a lieu au même tick 623, sous stimulation.

## Suivi du premier essai qui atteint 8

Avec **13 ticks**, la stimulation s’arrête après 625. Les colonnes
numériques suivent l’ordre A puis A → B. Les valeurs sont identiques
aux deux délais.

| Tick | Observation | A | A → B |
|---|---|---:|---:|
| 623 | Absorption en 5 | 9 | 10 |
| 623 | Énergie après activité | 185 | 186 |
| 626 | Énergie disponible avant activité | 167 | 168 |
| 626 | X5 | 69 | 70 |
| 627 | X6 | 60 | 61 |
| 630 | X7 | 79 | 80 |
| 632 | X8 | 59 | 58 |

À 623, X5 est encore saturé à 255 dans les deux copies. À 626,
la division entière de l’énergie disponible par 8 donne 20 et 21.
L’écart devient visible dans X5. Le signal de 8 diverge sept ticks
après la fin de la stimulation. À 632, la copie initialement la plus
riche donne le signal le plus bas. Les dates retracent la propagation
observée, sans établir par ablation que chaque intermédiaire est
indispensable.

## Succès et échecs selon la durée

Toutes les divergences de X8 commencent après l’arrêt. Voici la
liste exhaustive des durées donnant un écart de X8. Les bornes
indiquent les premier et dernier ticks discordants, avec des
égalités possibles entre les deux.

| D | Délai historique | Premier–dernier tick | Ticks différents | Écart absolu maximal |
|---:|---|---|---:|---:|
| 13 | 1 et 3 | 632–770 | 49 | 2 |
| 14 | 1 | 717–801 | 38 | 2 |
| 15 | 1 et 3 | 709–777 | 13 | 2 |
| 22 | 3 | 763–777 | 9 | 2 |
| 28 | 1 et 3 | 702–726 | 8 | 1 |

La propagation n’est pas monotone. X5 diverge à D = 11, puis plus à
12. Malgré une absorption différente dès 623, X5 reste aussi identique
à D = 26 et 27. À chacun des deux délais, seules 4 des 520 durées
positives atteignent X8. Aucune différence de bit. La stimulation
continue entraîne un écart de X5 à 640 puis de X6 à 641, sans écart
de X7 ou X8 à l’horizon.

## Couverture et limites

Deux conditions de départ distinctes par paire de copies, une par
délai. Les masques 7 et 11 et les historiques X7+ et X7− redonnent
les mêmes états à délai fixé. Une seule graine, aucun taux de réussite
généralisable. Les 520 durées positives et le témoin D = 0 sont
couverts à chaque délai.

- Délai 1, exécution de D = 0 à 39 et D = 520. En continu, les 148
  octets se rejoignent à 652, après 40 ticks. Les durées 40 à 519
  sont déduites du préfixe commun. Une fois les états égaux, arrêter
  la stimulation à n’importe quel tick dans les deux copies ne peut
  plus les séparer. À 1132 restent distinctes les copies pour D = 11,
  13–19, 22–23 et 29–35, soit 17 durées.
- Délai 3, exécution de D = 0 à 520. À 1132 restent distinctes les
  copies pour D = 11, 13, 15–20, 22–24 et 28–520, soit 504 durées.
  En continu, seuls le poids de 2 et l’énergie de 4 diffèrent encore.

L’absence d’écart de X8 jusqu’à 1132 ne préjuge pas de la suite
pour les états encore distincts. Prochaine question, pour D = 13,
échanger uniquement l’énergie de 5 après 625 dans les deux sens.
Vérifier si X5 à 626 et X8 à 632 suivent le donneur et comparer les
148 octets avant et après échange.

## Reproduction

[Analyse](../../experiments/p4_duration_613.py) Python 3.12.9 et
[pilote C99](../../experiments/p4_pool_612.c) inchangé, GCC MSYS2
16.1.0 -O2. Deux exécutions concordantes, 562 essais appariés
exécutés, 8 759 424 transitions cellulaires recalculées. Contrôles
des restaurations, des entrées, des tirages et des préfixes avant
arrêt. Les 18 témoins D = 0 à 8 reproduisent les archives. Les
tableaux se reproduisent octet par octet. Banc natif seul, noyau,
ROM, oubli et seuils préservés.

```sh
python -B experiments/p4_duration_613.py build/duration_new
python -B experiments/p4_duration_613.py docs/reports/data/p4_duration_613 build/duration_check
```

[Synthèse](data/p4_duration_613/summary.csv),
[détail par tick](data/p4_duration_613/ticks.csv.xz),
[flux](data/p4_duration_613/runs.xz) et [empreinte](data/p4_duration_613/sha256.txt).
Seules les durées exécutées figurent dans les fichiers. Flux par
délai 1 puis 3, D = 520 puis durées croissantes depuis zéro. Deux
blocs de 180 octets par tick, A (0) et A → B (1), jusqu’à réunion
ou 1132 inclus. Les dates vides signalent les événements non observés.
