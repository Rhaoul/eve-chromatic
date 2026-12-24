# P4 · délai 11, une unité sépare 18 de la récupération à 19

**19 est la plus petite énergie testée après 14 qui permet la survie à
512, pour chacune des 78 graines et dans les deux bases.** Les 468 essais
nouveaux à 19, 20 et 21 survivent. Les 312 témoins reproduisent les
résultats antérieurs. Aucun échec immédiat, aucune extinction tardive
après reprise et aucune réactivation après extinction.

[Préenregistrement bcd95d3](P4_D11_THRESHOLD_PROTOCOL.md) ·
[Profils par graine](data/p4_d11_threshold/profiles.csv) ·
[Issues](data/p4_d11_threshold/outcomes.csv) ·
[Ticks clés](data/p4_d11_threshold/ticks.csv) ·
[Comparaisons des bases](data/p4_d11_threshold/pairs.csv)

## Expérience appariée

Base `d865fd4`. B33 et B34 reprennent les deux états de
[P4_D11_ENERGY](P4_D11_ENERGY.md) issus des lectures (33,33) et (34,34)
au seul tick 13. Pour chaque base, seul l’octet d’énergie de 0 est fixé
après 14. Les 147 autres octets, dont la réserve, sont conservés.
La boucle évolue librement de 15 à 512. Les 780 branches partagent
78 histoires. Les effectifs de survie sont donnés sur 78 par base.

| Énergie après 14 | Énergie après 22 | Après 23 | Après 24 | Survies B33 | Survies B34 | Énergie à 512 |
|---|---:|---:|---:|---:|---:|---:|
| 18 (témoin) | 2 | 0 | 0 | 0 | 0 | 0 |
| 19 | 3 | 1 | 3 | 78 | 78 | 119–127 |
| 20 | 4 | 2 | 4 | 78 | 78 | 119–127 |
| 21 | 5 | 3 | 5 | 78 | 78 | 120–128 |
| 22 (témoin) | 6 | 4 | 6 | 78 | 78 | 120–128 |

## Pourquoi 19 suffit ici

Le premier prélèvement après 14 intervient à 24 pour chaque essai à
19–22. Entre 15 et 23 inclus, les neuf coûts basaux de deux unités
consomment 18. À 18, l’énergie disponible tombe à zéro à 23. Le signal
reste nul et la cellule s’éteint. À 19, l’unité disponible permet encore
le calcul du signal.

À 23 sous 19, les voisins fournissent chacun 51, 52 ou 53.
La charge de 99 retire 24 à une diffusion entière de 25 ou 26.
Dans chaque base le signal atteint 1 pour 12 graines et 2 pour les 66
autres. Ces deux signaux ont un coût d’activité nul et déclenchent
une absorption de 4 à 24. Après paiement du coût basal, l’énergie passe
de 1 à 3. La survie jusqu’à 512 est vérifiée par le suivi complet.

## Ce qui varie encore

Aucune inversion de survie lorsque l’énergie augmente, aucun désaccord
de date d’extinction ou d’issue entre bases. Les deux survivantes
naturelles 774052 et 774117 suivent le même profil. L’hypothèse
d’une frontière différente entre B33 et B34 ne trouve aucun exemple.

À chacun des cinq niveaux, 70 paires ont des états complets identiques
de 15 à 512 et huit diffèrent à chaque tick. Sous 18, les quatre champs
centraux restent identiques entre bases dans les 78 paires. Pour chaque
énergie de 19 à 22, les premiers écarts centraux apparaissent à 24
dans sept paires et à 25 dans une. À 512, cinq paires diffèrent encore
au centre à chacun des niveaux 19, 20 et 21, et six au niveau 22.

Observation exploratoire, dans 74 des 156 comparaisons à graine et base
fixées, l’énergie finale est plus faible en partant de 20 que de 19.
La monotonie de la survie ne s’étend donc pas à l’énergie finale.

La frontière 18–19 concerne ces états sélectionnés au délai 11 et cette
coupe. Les valeurs sous 18 ne sont pas testées. Une prochaine question
serait de vérifier si le décalage d’un tick de la coupe déplace la
frontière de deux unités, comme le suggère le coût basal pendant le silence.

## Vérification et reproduction

Deux flux C99 concordent (GCC 16.1.0 MSYS2). Les restaurations reproduisent
le rejeu continu depuis P4 et les 312 témoins concordent octet par octet
avec l’archive précédente. Python 3.12.9 recalcule 6 215 040 transitions
cellulaires. Les quatre contrôles PyBoy à phase fixe portent sur N intacte,
774 ticks par graine. Le recomptage reproduit les quatre CSV à l’identique.
Noyau, ROM, oubli et seuils inchangés.

```sh
python -B experiments/p4_d11_threshold.py build/p4_d11_threshold
python -B experiments/p4_d11_threshold_summary.py build/p4_d11_threshold/analysis build/p4_d11_threshold/analysis
python -B experiments/p4_d11_threshold_summary.py docs/reports/data/p4_d11_threshold build/p4_d11_threshold/recount
```

Dossier neuf pour la collecte. [Traces](data/p4_d11_threshold/runs.bin.xz)
dans l’ordre des graines et des bras du [JSON](data/p4_d11_threshold/parity.json),
puis ticks 15 à 512, 148 octets d’état, 16 entrées et 16 absorptions.
Dates nulles si événement absent. Les comparaisons central, state et
trace portent sur les 4, 148 et 180 premiers octets de chaque ligne.
