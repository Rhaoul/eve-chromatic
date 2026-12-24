# P4 · Deux unités par tick de silence au-delà de 4D

Sur les 80 états archivés, **les 1 213 augmentations de silence
d’un tick exigent chacune deux unités supplémentaires**. Les 10 599
autres pas de charge laissent la durée et le minimum inchangés.
Aucune exception sur la grille. Une même charge et une même diffusion
initiale peuvent toutefois donner deux durées différentes.

[Préenregistrement d498a20](P4_4D_SILENCE_PROTOCOL.md) ·
[Carte par état et charge](data/p4_4d_silence/map.csv) ·
[Flux](data/p4_4d_silence/runs.bin.xz) · [Empreinte et ordre](data/p4_4d_silence/parity.json)

## Mesure et dénominateurs

Base `02df79c`. Reprise des [80 états silencieux](P4_4D_ENERGY.md)
après 20, sur 64 graines P4, délai 16. D est la diffusion initiale
(26 pour 13 états, 27 pour 67). Pour chaque charge q de 4D à 255,
seule l’énergie centrale E varie de 0 à 255. Suivi libre de 21 à
512, y compris après extinction. Le premier zéro simultané de signal
et énergie dès 20 compte comme extinction.

Le témoin q = 4D représente 20 480 essais, comptés séparément. Les
11 812 couples état–charge au-delà de 4D représentent **3 023 872
essais**, dont 2 783 620 survies et 240 252 extinctions. Chaque
pas compare q à q − 1 dans le même état, témoin inclus au premier
pas. Les essais sont appariés.

## Carte au-delà de 4D

M est la plus petite énergie après 20 qui permet de survivre à 512.
S compte les ticks silencieux à ce minimum, de 21 à la veille de
la première émission. Les plages de surcharge sont les extrêmes
observés entre états. Leur chevauchement interdit de déduire S
de la seule surcharge.

| S | M | q − 4D, min–max | Couples état–charge |
|---:|---:|---:|---:|
| 1 | 5 | 1–11 | 508 |
| 2 | 7 | 4–19 | 812 |
| 3 | 9 | 12–31 | 756 |
| 4 | 11 | 20–39 | 700 |
| 5 | 13 | 28–47 | 680 |
| 6 | 15 | 36–59 | 688 |
| 7 | 17 | 48–71 | 916 |
| 8 | 19 | 56–79 | 740 |
| 9 | 21 | 68–87 | 816 |
| 10 | 23 | 76–99 | 652 |
| 11 | 25 | 84–107 | 676 |
| 12 | 27 | 92–119 | 788 |
| 13 | 29 | 100–127 | 836 |
| 14 | 31 | 112–135 | 740 |
| 15 | 33 | 120–143 | 784 |
| 16 | 35 | 132–151 | 636 |
| 17 | 37 | 140–147 | 84 |

## Vérification de la pente et recherche d’exceptions

La relation **M = 2S + 3** tient dans les 11 812 cas. La première
émission demande de payer les S ticks silencieux puis le tick
d’émission et de conserver une unité. À M − 1, l’extinction survient
exactement au tick où M permet d’émettre. À M, l’absorption suit
toujours un tick plus tard. Aucune extinction après émission, reprise
après extinction, inversion de survie ou absence de minimum.
Chaque minimum ouvre une plage continue jusqu’à E = 255.

Le calendrier S0 utilise les voisins de la trajectoire à énergie
nulle. Il donne le premier instant où la diffusion dépasse la
pénalité de charge décroissante, sans contribution de l’énergie.
S0 = S partout. Les deux règles ont chacune zéro faux positif et
zéro faux négatif sur les 3 023 872 essais. Tous les résidus de
niveau et de pente sont nuls. La règle utilisant S est descriptive
puisqu’elle nécessite de connaître M. S0 est indépendant de M, mais
suppose de simuler la suite des signaux voisins.

Cette égalité est spécifique au minimum. Dans les 11 812 cas,
E = 255 avance la première émission par rapport à M. Le terme
énergétique peut donc modifier l’attente au-dessus de la frontière.

## Même charge, deux durées

À q = 255, 67 états demandent 35 unités et 13 en demandent 37.
Deux exemples de base 4, D = 27, montrent où apparaît l’écart.
Avant le tick 37, après 16 ticks silencieux, la charge vaut 127
et sa pénalité entière vaut 31.

| Graine | Voisins avant 37 | Diffusion à 37 | M | Émission | Absorption |
|---|---|---:|---:|---:|---:|
| 777001 | 65, 65 | 32 | 35 | 37 | 38 |
| 777008 | 62, 62 | 31 | 37 | 38 | 39 |

Pour 777008, l’égalité à 37 laisse le signal nul. Au tick 38, la
pénalité descend à 29 et la diffusion reste à 31. Le tick d’attente
supplémentaire coûte deux unités. Cette comparaison ne sépare pas
causalement le voisinage des autres différences entre graines.

## Contrôles et reproduction

GCC MSYS2 16.1.0, C99 -O2, Python 3.12.9. Deux flux natifs identiques,
reconstruction depuis P4, vérification des octets hors intervention
et reproduction des dates et issues des 20 480 témoins. Le recalcul
de la première émission tient compte à chaque tick silencieux de
la réserve après coût basal et de sa division entière par huit.
Il concorde pour les 3 044 352 trajectoires. Une lecture séparée des
signaux et énergies à 512 retrouve les mêmes minima et plages.
Le recomptage reproduit la carte octet par octet. Banc seul, sans
nouvelle émulation ni modification du noyau, de la ROM ou de l’oubli.

```sh
python -B experiments/p4_4d_silence.py build/p4_4d_silence
python -B experiments/p4_4d_silence_summary.py build/p4_4d_silence/analysis build/p4_4d_silence/analysis
python -B experiments/p4_4d_silence_summary.py docs/reports/data/p4_4d_silence build/p4_4d_silence/recount
```

Dossier neuf pour la collecte. Pour chaque triplet de `parity.json`,
le flux décompressé contient 492 paires gauche/droite avant mise à
jour sur le témoin silencieux, puis, par charge et énergie croissantes,
les dates de première émission, absorption, extinction et reprise et
le signal et l’énergie à 512 (format Python `>HHHHBB`, date nulle si
absente). Dans la carte, `error` et `error0` sont les écarts observé
moins prévu, `step_error` vaut ΔM − 2ΔS. La première ligne par état
est le témoin sans pas précédent.

La vérification reste limitée à ces états, ce délai et cet horizon.
Prochaine question possible, le calendrier silencieux prédit-il
encore le minimum sur de nouvelles graines et à d’autres délais,
en particulier quand la diffusion décroît pendant le silence ?
