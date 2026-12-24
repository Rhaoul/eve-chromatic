# P4 · Coût du silence quand la diffusion baisse

**Hors délai témoin 16, les 9 750 pas qui prolongent le silence
d’un tick demandent tous deux unités d’énergie de plus.** Parmi
eux, 1 415 comparent deux charges pour lesquelles la diffusion finit
plus bas qu’elle ne commence. La pente tient dans les 1 415 cas.

La portée de ce résultat dépend de la préparation. Sur les cellules
déjà silencieuses et encore vivantes, ces 1 415 cas se réduisent à
**52 comparaisons, toutes au délai 15**. Les autres demandent une
coupure du signal ou une réinitialisation dans le banc.

[Préenregistrement cfd1062](P4_SILENCE_DELAYS_PROTOCOL.md) ·
[Coupes](data/p4_silence_delays/cuts.csv) ·
[Carte complète](data/p4_silence_delays/map.csv) ·
[Décomptes](data/p4_silence_delays/summary.csv)

## Grille et critères

Base `7adfde6`. Graines P4 778001–778032, impulsion à d, énergie
centrale fixée à 3 ou 4 juste après d. Coupe principale à c = d+4.
Si cette coupe ne donne pas une cellule vivante silencieuse sans
extinction préalable, prendre aussi la dernière coupe répondant à
ces conditions entre d+1 et d+3, lorsqu’elle existe.

D est la diffusion entière initiale avec signal central nul. Pour
chaque coupe, q parcourt 4D, 4D+4, …, 252 puis 255. Chaque charge
est testée aux 256 énergies E jusqu’à 512. M est la première énergie
sans extinction (signal et énergie simultanément nuls dès la coupe
modifiée). S compte les ticks silencieux de c+1 à la veille de la
première émission à M. Le calendrier S0 utilise les voisins du bras
E = 0 et la première diffusion strictement supérieure à la pénalité
de charge, sans contribution de l’énergie centrale.

Un pas compare deux charges successives d’une même coupe. Les
effectifs se rapportent à la charge d’arrivée q > 4D. Une baisse
locale est une diminution entre deux lectures successives, une
baisse nette une diffusion avant émission inférieure à la première
lecture. Les deux critères peuvent se recouvrir.

| Délai | Pas | +1 tick, +2 unités | Plateau | Baisse locale | Baisse nette | Baisse nette aux deux charges et +1 tick |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 5 730 | 2 042 | 3 688 | 12 | 0 | 0 |
| 14 | 5 008 | 2 001 | 3 007 | 48 | 0 | 0 |
| 15 | 4 818 | 1 940 | 2 878 | 1 385 | 106 | 52 |
| 17 | 2 334 | 971 | 1 363 | 571 | 23 | 7 |
| 18 | 2 250 | 966 | 1 284 | 1 601 | 222 | 101 |
| 20 | 2 147 | 958 | 1 189 | 2 077 | 807 | 383 |
| 32 | 1 764 | 872 | 892 | 1 764 | 1 764 | 872 |
| Hors témoin | 24 051 | 9 750 | 14 301 | 7 458 | 2 922 | 1 415 |
| 16, témoin | 3 184 | 1 286 | 1 898 | 494 | 6 | 3 |

## Ce que les interventions permettent de conclure

Les 512 coupes principales et 212 complémentaires sont toutes
testables. Le tableau suivant exclut le délai 16. Les catégories
se rapportent à l’état avant le balayage de charge et d’énergie.

| Préparation | Coupes | Pas | Baisse nette | Baisse nette aux deux charges | Dont +1 tick |
|---|---:|---:|---:|---:|---:|
| Vivante silencieuse à d+4 (`silent`) | 1 | 37 | 2 | 2 | 1 |
| Vivante silencieuse à d+3 (`extra`) | 191 | 7 793 | 104 | 102 | 51 |
| Active, signal mis à zéro (`active`) | 194 | 6 785 | 1 106 | 1 069 | 517 |
| Extinction antérieure ou à la coupe (`reset`) | 253 | 9 436 | 1 710 | 1 710 | 846 |

Les 106 baisses nettes observées sans couper un signal actif ni
réinitialiser une cellule éteinte concernent 24 graines au délai
15. Les délais 10 et 14 donnent des baisses locales sans baisse
nette. À 17, 18, 20 et 32, la grille ne fournit aucune coupe
vivante déjà silencieuse. Les résultats à ces délais caractérisent
la réponse aux interventions. Ils ne mesurent pas la fréquence de
ces situations dans la boucle intacte.

Exemple à la graine 778001, délai 15, base 4, coupe vivante
silencieuse après 18. Pour les deux charges, la diffusion passe
de 27 à 26 entre la première lecture et l’émission.

| q | S | M | Émission à M | Absorption à M | Extinction à M − 1 |
|---:|---:|---:|---:|---:|---:|
| 108 | 1 | 5 | 20 | 21 | 20 |
| 112 | 2 | 7 | 21 | 22 | 21 |

## Recherche d’exceptions

Sur les 6 157 056 essais hors délai 16 et au-delà de 4D, 5 650 343
survivent. Les deux prédictions E ≥ 2S + 3 et E ≥ 2S0 + 3 donnent
zéro faux positif et zéro faux négatif. S est mesuré au minimum
observé, tandis que S0 demande une simulation des voisins silencieux
indépendante de ce minimum. S = S0 dans chaque cas.

Aucun écart à M = 2S + 3 ni à ΔM = 2ΔS, aucun autre saut, minimum
absent, trou de survie, décès après émission ou retour après extinction.
Ces constats tiennent aussi sur le témoin 16. Les charges 4D, incluses
comme points de départ, vérifient également la formule de niveau.
Il n’y a donc aucune ligne d’exception à publier. La carte conserve
les résidus, les dates et les échecs de survie à énergie insuffisante.

Les observations sont appariées. La grille échantillonne les quotients
de charge. Elle ne permet pas de conclure pour tous les entiers
intermédiaires, toutes les préparations ou au-delà de 512. Une suite
utile serait de rechercher des baisses nettes sur des coupes vivantes
silencieuses à d’autres délais, en faisant varier le moment de coupe
plutôt que le signal.

## Reproduction et contrôles

GCC MSYS2 16.1.0, C99 -O2, Python 3.12.9, PyBoy 2.9.0. Deux flux
natifs identiques, 145 octets hors intervention vérifiés. Les huit
témoins intacts de 778001 concordent sous PyBoy sur 774 ticks chacun.
Les interventions sont natives. Le calcul des premières émissions
incluant la contribution énergétique concorde sur les 7 157 504 essais,
témoins compris. Une lecture séparée des états finaux et des signaux
voisins retrouve les minima et les baisses nettes. Les trois CSV ont
été reproduits octet par octet. Noyau, ROM, oubli et seuils inchangés.

```sh
python -B experiments/p4_silence_delays.py build/p4_silence_delays
python -B experiments/p4_silence_delays_summary.py build/p4_silence_delays/analysis build/p4_silence_delays/analysis
python -B experiments/p4_silence_delays_summary.py docs/reports/data/p4_silence_delays build/p4_silence_delays/recount
```

Dossier neuf pour la collecte. [Empreinte et tailles](data/p4_silence_delays/parity.json)
du [flux](data/p4_silence_delays/runs.bin.xz), par graine puis délai
croissants. Chaque bloc contient la date d’extinction intacte sur deux
octets, les 513 états de 148 octets pour la première graine seulement,
puis un indicateur d’extinction jusqu’à d. Pour chaque base, quatre
états après d+1 à d+4 précèdent la coupe principale puis l’éventuelle
coupe complémentaire. Par coupe, les paires de signaux voisins avant
chaque tick du bras épuisé précèdent les essais par q et E croissants.
Le format `>HHHHBB` donne les dates d’émission, absorption, extinction,
reprise, puis le signal et l’énergie à 512. Une date nulle indique
un événement absent.
