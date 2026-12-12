# E5 — Fenêtre de 3 072 ticks et coût d’une décision

## Plan fixé avant exécution

Sur les 64 graines inédites 1 409 à 1 472, reprendre le [banc précédent](E5_CONFIRMATION_DEUX_CHOIX.md) au commit `22c1519`. Comparer 3 072 sans confirmation, 2 048 avec deux choix et 4 096 sans confirmation. Réutiliser les cinq conditions, les mêmes bandes par graine, les seuils gelés 0,0025 et 0,0030, le catalogue 0 à 7, le pas de 256 et l’horizon de 8 192 ticks. La vérification inclut les contrôles à délai fixe, les changements 1 → 6 et 6 → 1 et la source autonome. Garder la récupération au deuxième choix exact émis consécutivement, les mêmes mesures de censure, de rechute et de rejeu, et les IC appariés par graine. Les comparaisons restent descriptives.

Pour l’essai de portage, utiliser la graine 1 473 en copie faible à délai fixe 6, avec 4 096 ticks d’apprentissage et 256 d’évaluation. Comparer le JavaScript et le C99 sur les mêmes émissions et réponses. Vérifier les tables, les sommes entières et le choix final. Si l’outillage est disponible, mesurer une décision complète sur SM83 dans un binaire de banc indépendant. La décision inclut le réapprentissage de toutes les tables et le choix avec abstention. Mesurer les cycles émulés et interpréter le résultat face à un pas de 256 ticks. Le banc et la ROM E0 restent indépendants.

## Comparaison des fenêtres

Plan enregistré au commit `4a2d66867c8395d68e31057642d64ab968b99d4a`. Node.js 24.18.0, 64 graines inédites et 320 bandes appariées. Les seuils restent identiques. Les médianes de récupération portent sur les essais récupérés, et le temps moyen plafonné inclut les censures à 8 192 ticks.

| Changement | Méthode | Récupérés sur 64 | Récupération médiane | Temps moyen plafonné | Sans rechute parmi les récupérés | Exacts au dernier bloc sur 64 |
|---|---|---:|---:|---:|---:|---:|
| 1 → 6 | 2 048, deux choix | 57 | 2 816 | 4 024 | 5/57 | 21 |
| 1 → 6 | 3 072 | 58 | 3 328 | 4 364 | 12/58 | 29 |
| 1 → 6 | 4 096 | 53 | 4 096 | 5 148 | 18/53 | 30 |
| 6 → 1 | 2 048, deux choix | 61 | 3 072 | 3 956 | 11/61 | 30 |
| 6 → 1 | 3 072 | 58 | 3 328 | 4 152 | 14/58 | 35 |
| 6 → 1 | 4 096 | 58 | 3 968 | 4 716 | 24/58 | 40 |

| 3 072 comparé à | Changement | Différence de temps plafonné, IC à 95 % | Différence de récupération sans rechute, IC à 95 % en points sur 64 bandes |
|---|---|---|---|
| 2 048, deux choix | 1 → 6 | +340 ticks [36 ; 644] | +10,94 [3,08 ; 18,80] |
| 2 048, deux choix | 6 → 1 | +196 ticks [−38 ; 430] | +4,69 [−5,68 ; 15,06] |
| 4 096 | 1 → 6 | −784 ticks [−1 163 ; −405] | −9,38 [−17,96 ; −0,79] |
| 4 096 | 6 → 1 | −564 ticks [−863 ; −265] | −15,63 [−26,72 ; −4,53] |

**Rechutes et erreurs.** À 3 072, six essais restent censurés dans chaque sens, et 46/58 puis 44/58 récupérations rechutent. Dans chaque sens, une confirmation au dernier bloc ne comporte aucun suivi. Après changement, 3 072 retient 95 et 101 décisions erronées, contre 57 et 56 à 2 048 avec deux choix et 127 et 122 à 4 096. Les gains Brier en réactif, repli inclus, valent +0,001273 et +0,001783 à 3 072. Les comparaisons par sens sont descriptives.

| Méthode | Décisions en rejeu retenues sur 10 560 | Bandes rejouées retenues sur 320 | Graines avec au moins un rejeu retenu sur 64 (IC de Wilson à 95 %) | Source autonome réactive, décisions retenues |
|---|---:|---:|---|---:|
| 2 048, deux choix | 8 | 6 | 3 [1,61 ; 12,90] % | 3 |
| 3 072 | 3 | 3 | 2 [0,86 ; 10,70] % | 0 |
| 4 096 | 0 | 0 | 0 [0 ; 5,66] % | 0 |

La fenêtre de 3 072 retient trois rejeux que les deux autres méthodes écartent. Pour la graine 1 429 au tick 8 960, il s’agit du délai fixe 1 et du changement 6 → 1. Pour la graine 1 443 au tick 5 376, il s’agit de la source autonome. Face à 2 048 avec deux confirmations, 3 072 écarte les six bandes acceptées à tort par ce comparateur. Les nombres de graines regroupent les décisions et les bandes dépendantes. Zéro faux positif à 4 096 décrit ce lot.

Le banc vérifie l’égalité des réponses et du témoin entre bras, les préfixes des contrôles fixes et les interventions. Un contrôle Python retrouve les empreintes des 320 bandes et recalcule, à partir des blocs archivés, les confirmations, récupérations, critères d’absence de rechute et comptes de rejeux. Le test précédent à deux choix reproduit son archive à l’octet près.

## Parité du C99 et mesure SM83

**Essai fixe.** Graine 1 473, copie faible à délai 6. Le JS et le C99 natif (GCC MSYS2 16.1.0, C99 strict) produisent les mêmes **288 770 octets**. Après chacun des 4 096 ticks d’apprentissage, on compare les 34 probabilités et les neuf sommes d’erreur entières. Viennent ensuite le choix, la décision de repli et les deux sommes d’erreur cumulées à chacun des 256 ticks d’évaluation. Les deux sélecteurs choisissent 6 et s’abstiennent. Les sommes finales du témoin et du candidat brut sont respectivement 3 475 771 et 3 398 347, en unités de `1/255²`. SHA-256 de la trace `624a8117c24dba035cf3e84ef0a3b709d7135906d99c6b3f7a15ce815a9af363`.

**Mesure isolée.** GBDK-2020 4.6.0 et SDCC 4.6.2 produisent une ROM de banc séparée dans le dossier ignoré `build/e5-fixed`. PyBoy 2.9.0 en mode CGB à vitesse normale retrouve les 72 octets de fin d’apprentissage et de décision (SHA-256 `2554de94b82a76e0d98fda2e56772371967070f190baf158b602266093b2372c`). La mesure couvre l’entrée de la fonction jusqu’au retour à l’appelant, avec initialisation, réapprentissage des neuf modèles sur 4 096 ticks et décision d’abstention. L’encodage du résultat est hors mesure. Les interruptions sont désactivées et les émissions et réponses sont lues en ROM. La compilation stricte produit les avertissements attendus des en-têtes GBDK sur les structures anonymes.

| Ressource | Mesure |
|---|---|
| Décision complète | **84 908 020 T-cycles**, environ **20,24 s** à 4 194 304 T-cycles/s |
| Pile écrite | 32 octets depuis le sommet initial, mêmes traces avec les sentinelles `55` et `AA` |
| ROM | 32 Kio construits, 2 648 octets utilisés en banque 0 selon `romusage` |
| WRAM fixe | 163 octets de données liés, plus 160 octets d’OAM ombre |

Le coût mesuré absorbe environ 79 % du budget CPU de 256 ticks à la cadence de démonstration d’E0 (6 trames par tick). Exécuter ce calcul en un seul appel bloquerait l’interaction pendant environ 20 secondes. Une version embarquée devrait mesurer le coût d’une planification progressive ou d’un autre algorithme, ainsi que l’historique en RAM et l’exécution avec le rendu. Le résultat couvre un seul cas et une seule décision, au banc et en émulation. La fenêtre de 4 096 reste une référence expérimentale. Le choix d’une durée de session et d’une tolérance aux faux déclenchements par session reste à définir pour une interaction réelle. Ce test porte sur la dépendance de la réponse à une émission.

## Reproduction

```sh
node experiments/e5_three_choices.js docs/reports/data/e5-delay/safety_frozen.json e5-3072.json --3072
cmp e5-3072.json docs/reports/data/e5-delay/window_3072.json
node experiments/e5_fixed_fixture.js build/e5-fixed
gcc -std=c99 -O2 -Wall -Wextra -Werror -pedantic -Ibuild/e5-fixed experiments/e5_fixed_bench.c -o build/e5-fixed/native
./build/e5-fixed/native build/e5-fixed/c.bin
cmp build/e5-fixed/js.bin build/e5-fixed/c.bin
lcc -msm83:gb -debug -Wl-m -Wm-yS -Wm-yC -Wm-yo2 -Wm-yt0 -Wf--std-c99 -DE5_GBC -Ibuild/e5-fixed -o build/e5-fixed/e5-bench.gbc experiments/e5_fixed_bench.c
python experiments/e5_fixed_probe.py build/e5-fixed/e5-bench.gbc build/e5-fixed/c.bin
romusage build/e5-fixed/e5-bench.noi -g
```

Le fichier de fenêtre suit le [format précédent](E5_CONFIRMATION_DEUX_CHOIX.md#reproduction), avec `middle` pour 3 072 et `middleComparisons` pour ses comparaisons appariées. SHA-256 du JSON `1bc644c30c226ead1c8b52d4324524bb28395082dfaf23f912a8f00f01eeea32`. [Données](data/e5-delay/window_3072.json) · [C99](../../experiments/e5_fixed_bench.c) · [Sonde PyBoy](../../experiments/e5_fixed_probe.py)
