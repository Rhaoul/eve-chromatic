# Combien de temps faut-il substituer le retour des voisins ?

**Un seul tick suffit dans les 85 cas R12 du contraste principal, sur 26 graines.** Dans chaque cas, il existe exactement un instant parmi les 32 testés où l'échange des deux lectures voisines inverse l'issue dans les deux sens. La prédiction préenregistrée était d'au moins la moitié. Ces 85 cas sont sélectionnés par la divergence des deux références. Ils représentent 85 des 2 048 combinaisons R12, pas 85 expériences humaines ni 85 graines indépendantes.

[Préenregistrement 177af2d](SUBSTITUTIONS_PROTOCOL.md) · [Effectifs](data/substitutions/summary.csv) · [Débuts efficaces](data/substitutions/starts.csv) · [Paires individuelles](data/substitutions/pairs.csv) · [Temps d'extinction compressés](data/substitutions/runs.csv.gz) · [Parité](data/substitutions/parity.json) · [Audit exploratoire](data/substitutions/audit.json)

## Quatre trajectoires par comparaison

Les 64 graines 734001–734064 reprennent les [cinq préparations](VOISINS.md). C démarre à froid. S commence après 256 ticks sans A. P et R reçoivent 12 ticks de A durant la préparation, suivis de 1 et 33 ticks de repos respectivement. Le nombre après la lettre donne la durée du maintien en ticks. Un seul bit A supplémentaire arrive au délai d de 1 à 32 après le dernier bit du maintien. Il agit sur la cellule 0 à d+1.

- **N**, boucle intacte avec impulsion. **J**, même impulsion mais la cellule 0 lit les deux signaux voisins enregistrés dans la boucle intacte sans impulsion. Le prédicteur et les voisins continuent de fonctionner.
- **U**, depuis N, lire les signaux du témoin sans impulsion pendant le bloc, puis reprendre les voisins réels de la trajectoire modifiée. **V**, depuis J, lire pendant le bloc les signaux enregistrés dans N avec impulsion, puis reprendre J. Les signaux de J désignent ici ses entrées rejouées. Aucun remplacement d'état cellulaire, de poids ou de ressource.
- Début s de 1 à 32 après l'impulsion, longueur L de 1, 2, 4 ou 8. Lectures remplacées à d+s…d+s+L−1, pour la diffusion et la plasticité de 0. Un tick vaut environ 100 ms en temps émulé. L'extinction exige signal et énergie simultanément nuls à l'horizon 512 après maintien. Cet état est absorbant. Un simple retard ne compte pas.
- Succès bidirectionnel si U diffère de N **et** V de J pour la même position et la même durée. Le terme « inversion » désigne deux trajectoires alternatives calculées depuis le même historique. Aucune cellule éteinte n'a été réanimée.

## Résultat principal et préparations secondaires

Une paire correspond à une graine, une préparation et un délai d. Les colonnes de durée comptent les paires ayant au moins un début efficace dans les deux sens. Entre parenthèses, nombre de débuts efficaces cumulés sur ces paires. Chaque paire a 32 débuts possibles par durée.

| Préparation | Référence éteinte, autre survivante | Graines | Paires | 1 tick | 2 ticks | 4 ticks | 8 ticks |
|---|---|---:|---:|---:|---:|---:|---:|
| R12 | N | 26 | 85 | 85 (85) | 85 (170) | 85 (340) | 85 (674) |
| R12 | J | 1 | 1 | 1 (1) | 1 (2) | 1 (3) | 1 (3) |
| S15 | N | 15 | 26 | 26 (26) | 26 (52) | 26 (104) | 26 (208) |
| S16 | N | 2 | 3 | 3 (3) | 3 (6) | 3 (12) | 3 (22) |
| S16 | J | 17 | 36 | 36 (36) | 36 (72) | 36 (121) | 36 (134) |
| P4 | N | 41 | 337 | 337 (337) | 337 (674) | 337 (1 348) | 337 (2 696) |
| C14 | aucune divergence | 0 | 0 | — | — | — | — |

En R12, 79 des 85 cas principaux sont des trous internes de la fenêtre N sur 24 graines, les six autres sont hors de ces trous. Tous inversent les deux issues au même tick. Sur S15, 22 des 26 sont des trous internes. Parmi les 488 paires discordantes sur 57 graines, N s'éteint seule dans 451 cas et J seule dans 37. Les positions efficaces de U et V coïncident pour chaque paire discordante et chaque longueur. La longueur minimale testée est toujours 1. Aucun exemple n'exige plusieurs ticks dans ce sous-ensemble.

**Localiser le tick reste difficile.** Sur R12 principal, à L=1 il y a 85 succès sur 2 720 positions, soit une position sur 32 par paire. Les débuts efficaces vont de 5 à 14. Les plus fréquents, s=8 et s=9, ne couvrent chacun que 23 paires sur 85. À L=8 le meilleur début commun, s=7, couvre 83 paires. Ces maxima sont descriptifs, choisis après observation. La substitution porte sur deux lectures internes, pas sur la durée d'un geste humain.

## Échecs et limites de l'allongement

Les deux références sont d'accord sur 9 752 paires. Leurs issues communes ne garantissent pas la stabilité des traitements mixtes.

- **8 084 extinctions communes**. Aucun basculement dans les deux bras, quelle que soit la durée.
- **1 668 survies communes**. Dans 82 paires (11 R12, 69 S15 et 2 S16), U et V peuvent chacune provoquer l'extinction avec un bloc de 1, 2 ou 4 ticks, mais à des débuts différents. À 8 ticks, V la provoque encore sur ces 82 paires, U sur aucune. Les 1 586 autres paires résistent à toutes les substitutions.
- À début fixe, passer de 4 à 8 ticks supprime 246 basculements U sur les survies communes. Aucune perte à 1→2 ou 2→4, aucune perte pour V ni pour les inversions simultanées. Exemple R12, graine 734001, d=10. À un tick U éteint la cellule à la suite d'une substitution à s=3 et V à s=7. Un bloc U de huit ticks débutant à s=3 laisse la cellule survivre.
- Aucune conclusion sur une durée minimale universelle, sur d'autres états, sur les débuts après 32 ni sur le comportement physique de la console. L'observation s'arrête à 512 ticks et les délais d'une graine sont dépendants. Les deux côtés sont substitués ensemble.

## Analyse exploratoire après lecture des résultats

Sur les 488 paires discordantes, tester si le bloc inclut le tick efficace unitaire suffit à reproduire tous les succès bidirectionnels de la grille. Pour les longueurs 1, 2, 4 et 8 on obtient respectivement 488, 976, 1 928 et 3 737 débuts efficaces. Les blocs commençant avant s=1 ne sont pas testés. Aucun écart sur les 62 464 comparaisons de couverture. Les durées plus longues donnent donc plus de liberté sur le début dans ces cas. Cette régularité a été identifiée sur les données, sans confirmation indépendante.

Le tick efficace précède la première extinction de la référence qui s'éteint de **1 tick dans 464 cas, 4 dans 12 et 5 dans 12**. En R12 principal il la précède toujours d'un tick. Exemple 734001, R12 d=3, s=14. La lecture au tick 17 inverse les deux issues, N s'éteignant à 18. Contre-exemple à une règle générale de dernière occasion, 734004, S16 d=14, s=3. La lecture critique a également lieu à 17, mais J s'éteint à 22.

Prochaine hypothèse à préenregistrer sur d'autres graines. Distinguer à partir des états avant lecture les cas où le signal franchit immédiatement le seuil permettant le prélèvement suivant et les cas où la divergence métabolique n'apparaît qu'après plusieurs pas. Le temps d'extinction futur ne serait pas disponible pour une prédiction en direct.

## Contrôles et reproduction

Base `e99920f`. Windows x86-64, Python 3.12.9, GCC MSYS2 UCRT64 16.1.0, C99 entier `-O2 -Wall -Wextra -Werror -pedantic`, PyBoy 2.9.0. [Banc C99](../../experiments/substitutions.c) et [pilote](../../experiments/substitutions.py). Aucun geste humain. ROM PASS 10 SHA-256 `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133`, noyau, régénération +6, oubli 1/128, seuils 1 536 et 768 et confirmation 16 inchangés.

10 240 paires × 4 longueurs × 32 débuts × 2 sens, soit 2 621 440 issues calculées. Deux sorties natives identiques. Réutilisation des préfixes et des blocs où les lectures sont identiques, arrêt possible à l'état absorbant. Dates d'extinction de N, J et du témoin conformes au banc antérieur. Témoins sans impulsion identiques octet par octet. Contrôle prévu sans raccourcis sur 768 substitutions R12. Le contrôle complémentaire après observation a rejoué les 124 928 substitutions discordantes depuis la fin du maintien jusqu'à 512 sans raccourci, avec les mêmes routines de transition. Aucune différence de date d'extinction.

Sous PyBoy, parité des 148 octets sur 37 298 ticks de 49 trajectoires intactes à phase fixe. Seule la référence intacte est exécutée sur la ROM. L'agrégation a été lancée une première fois avant disponibilité du fichier de parité et a refusé de démarrer. Relancée après validation, sans changement des critères.

Depuis la racine avec ROM et symboles de référence disponibles, choisir un dossier neuf.

```sh
python -B experiments/substitutions.py build/substitutions
python -B experiments/substitutions_summary.py build/substitutions
python -B experiments/substitutions_audit.py build/substitutions
```

Dans runs.csv.gz, base, N, J, U et V donnent le premier tick d'extinction ou 0 si survie. Dans pairs.csv, minimum vaut 0 si aucun succès simultané. Les masques hexadécimaux U et V codent les débuts de basculement, bit de poids faible pour s=1. Dans summary.csv et starts.csv, les deux lettres donnent N puis J, X pour extinction et A pour survie. Le suffixe hole désigne un sous-ensemble déjà inclus. both autorise deux débuts différents, same exige le même début, shortest compte les minima égaux à la longueur de la ligne, never est répété pour les quatre longueurs et lost compare à la durée précédente.
