# P4 · avant réception, la pente tient mais la survie peut avoir un trou

**Le minimum de survie baisse de deux unités par tick dans les 17 856
intervalles des délais 16 à 32.** Au délai 16, ce minimum ne garantit
pas que toutes les énergies supérieures permettent la survie. Sur
12 graines, la cellule survit à 3, s’éteint à 4 et survit à 5 lorsque
l’énergie est fixée après le tick 16.

[Préenregistrement f77fc25](P4_PRE_PULSE_PROTOCOL.md) ·
[Résultats par délai](data/p4_pre_pulse/summary.csv) ·
[Références naturelles](data/p4_pre_pulse/references.csv) ·
[Coupes et exceptions](data/p4_pre_pulse/cuts.csv) ·
[Intervalles](data/p4_pre_pulse/pairs.csv)

## Population et comparaison

Base `8d56af0`, 64 graines 776001–776064, préparation P4, impulsion
à d reçue en 0 à r = d+1. Sur les 1 088 références, retenir tous les
états vivants à signal central nul après les ticks c de 1 à d.
Chaque référence fournit au moins une paire consécutive. L’énergie
centrale est fixée une fois à chaque entier de 1 à 64. Les 147 autres
octets sont conservés. Comparaison à même graine, coupe et énergie
avec un témoin sans impulsion supplémentaire. Suivi jusqu’à 512 inclus.

- 18 944 coupes, 1 212 416 branches avec impulsion. 854 870 survies,
  356 384 extinctions sans reprise, 1 162 reprises suivies d’extinction.
  Aucune réactivation après le premier zéro simultané du signal et de
  l’énergie. Aucun minimum censuré.
- 1 152 coupes témoins, 73 728 branches sans impulsion, 51 336 survies.
  Les témoins sont réutilisés pour plusieurs délais. Les effectifs
  appariés ne sont pas indépendants.
- 18 624 coupes précèdent strictement l’appui. Les 320 coupes à c = d
  ont le même état physique que le témoin mais le prédicteur a déjà
  enregistré l’appui. Chaque bras repart de sa propre référence.
  La pente reste −2 dans les deux cas.

## Effet de l’impulsion

F₀ est le premier tick favorable sans impulsion. Comme dans
[P4_DELAY_SLOPE](P4_DELAY_SLOPE.md), le banc observe la branche épuisée
à énergie initiale 1, où le signal reste nul. F est le premier tick
où la diffusion entière, augmentée de l’entrée reçue, dépasse la charge
divisée par quatre et arrondie vers le bas. Il s’agit d’un diagnostic
rétrospectif. F₀ vaut 21 ou 22 sur cette grille.

| Délai | Réception | Coupes | Survies gagnées face au témoin | Reprises suivies d’extinction |
|---|---:|---:|---:|---:|
| 16 | 17 | 896 | 6 398 | 1 162 |
| 17 | 18 | 960 | 6 180 | 0 |
| 18 | 19 | 1 024 | 4 544 | 0 |
| 19 | 20 | 1 088 | 2 652 | 0 |
| 20 | 21 | 1 152 | 504 | 0 |
| 21–32 | 22–33 | 13 824 | 0 | 0 |
| **Total** | | **18 944** | **20 278** | **1 162** |

Aucune survie perdue face au témoin à énergie égale. Le minimum de
survie baisse dans les 4 220 coupes où r précède F₀. Il reste inchangé
dans les 14 724 autres. Les gains se répartissent entre 18 941 avant
appui et 1 337 à c = d.

Sur les références **sans modification d’énergie**, 256 cellules
survivent aux délais 16–19. Les 64 cellules du délai 20 s’éteignent
à réception et les 768 des délais 21–32 avant réception. Toutes les
références sans impulsion s’éteignent à 21. Les 504 gains au délai 20
concernent donc les interventions énergétiques.

## Deux minima à distinguer

F = min(F₀, r) et le minimum de reprise vaut **2 × (F − c) + 1** dans
les 18 944 coupes. La formule du minimum de survie échoue dans 700
coupes au délai 16. Le minimum observé dépasse la prévision d’une unité
dans 406 cas et de deux dans 294. Il reste exactement parallèle à la
prévision pour chaque graine, d’où une pente correcte malgré le décalage.

Au délai 16, les 64 graines fournissent chacune 14 coupes de 3 à 16.
Pour la dernière coupe, la première absorption exige 3 unités. Le
minimum de survie vaut 3 pour 14 graines, 4 pour 29 et 5 pour 21.
Douze des 14 premières présentent un profil non monotone sur chacune
des 14 coupes, soit 168 profils. Ce sont les graines 776001, 776004,
776009, 776026, 776046, 776047, 776051, 776054, 776059, 776060,
776063 et 776064.

**Exemple contrôlé dans l’archive, graine 776001, coupe 16.**

| Énergie | Premier signal | Première absorption | Issue |
|---|---:|---:|---|
| 3 | 17 | 18 | Survie à 512 |
| 4 | 17 | 18 | Extinction à 22 |
| 5 | 17 | 18 | Survie à 512 |

Les 1 162 reprises transitoires ont toutes une émission à 17 et une
absorption à 18. L’extinction survient à 20 dans 602 cas et à 22 dans
560 cas. La première absorption ne garantit donc pas la récupération.
Une prochaine expérience pourrait comparer les trois trajectoires
après réception sur ces 12 graines pour identifier le premier écart
de coût ou de signal qui précède l’échec à 4.

## Contrôles et limites

À énergie décalée de deux, 1 054 216 des 1 107 072 comparaisons entre
coupes adjacentes retrouvent exactement le même état. Aucun écart de
date d’extinction ou de survie, même dans les 52 856 autres cas.
Les préfixes partagés limitent la portée des effectifs.

Deux flux C99 concordent (GCC 16.1.0 MSYS2). Contrôle des références,
de l’entrée et du bilan énergétique, rejeu continu à 1 et 64 pour
quatre graines. Les 16 contrôles PyBoy à phase fixe concordent sur
774 ticks chacun. Python 3.12.9 reproduit les quatre CSV à l’identique.
Noyau, ROM, oubli et seuils inchangés.

```sh
python -B experiments/p4_pre_pulse.py build/p4_pre_pulse
python -B experiments/p4_pre_pulse_summary.py build/p4_pre_pulse/analysis build/p4_pre_pulse/analysis
python -B experiments/p4_pre_pulse_summary.py docs/reports/data/p4_pre_pulse build/p4_pre_pulse/recount
```

Dossier neuf pour la collecte. [Archive](data/p4_pre_pulse/scan.txt.xz)
et [empreintes](data/p4_pre_pulse/parity.json). Délai 0 pour le témoin.
N contient graine, délai, extinction et couples signal–énergie jusqu’à
d (32 pour le témoin). T conserve les 513 états de contrôle. L donne
graine, délai, coupe, énergie imposée, dates du premier signal, de la
première absorption, de l’extinction et de la réactivation, F pour E = 1,
égalité décalée (−1 hors comparaison), puis signal, charge, énergie et
poids à 512. Les dates nulles indiquent une absence à 512.
