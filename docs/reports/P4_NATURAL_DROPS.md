# P4 · Quand la diffusion baisse pendant un silence spontané

**La cellule 0 reprend avec une diffusion plus faible dans 67 épisodes
sur 43 graines.** Les coupes d+3 et d+4 en retrouvent 62. Varier la
coupe en ajoute cinq. Aucune charge, énergie ou activité n’a été imposée
après la préparation. Le délai désigne ici le moment de l’appui.

[Préenregistrement f17fbfe](P4_NATURAL_DROPS_PROTOCOL.md) ·
[Épisodes](data/p4_natural/episodes.csv) · [Coupes avec baisse](data/p4_natural/drops.csv)
· [Décomptes](data/p4_natural/summary.csv)

## Population et mesure

Base `131f879`. 64 graines 779001–779064, préparation P4, 32 délais
et témoin sans appui supplémentaire, soit 2 112 trajectoires jusqu’à
512. Parmi les 16 cellules, seules 0 et 8 connaissent un silence vivant
(signal nul, énergie positive). Les 42 662 coupes admissibles décrivent
5 890 épisodes. Aucun épisode ouvert à 0 ou censuré à 512.

Chaque coupe c donne un suffixe jusqu’au retour du signal ou à
l’extinction. La diffusion pondérée est lue avant chaque mise à jour
de c+1 à l’issue incluse. Une baisse locale demande au moins un pas
négatif et une baisse nette une dernière valeur sous la première.
Une lecture unique ne permet aucune comparaison. Le critère principal
retient les reprises avec c ≥ d+1, après réception, ou c ≥ 1 à d = 0.

| Appui | Cellule | Issue | Coupes | ≥ 2 lectures | Baisse locale | Baisse nette | Épisodes avec baisse nette |
|---|---:|---|---:|---:|---:|---:|---:|
| oui | 0 | reprise | 1 674 | 1 409 | 298 | 74 | 67 |
| oui | 0 | extinction | 10 116 | 9 421 | 1 280 | 212 | 212 |
| oui | 8 | reprise | 4 506 | 1 811 | 1 028 | 888 | 856 |
| témoin | 0 | reprise | 18 | 17 | 2 | 0 | 0 |
| témoin | 0 | extinction | 1 134 | 1 071 | 126 | 0 | 0 |
| témoin | 8 | reprise | 150 | 61 | 35 | 29 | 28 |

Les baisses nettes avec reprise du tableau viennent toutes d’épisodes
commencés au plus tôt à réception. Avant réception, 528 coupes sur
10 026 suivies de reprise en 0 et 29 sur 296 en 8 ont une baisse nette.
Aucune des 14 742 coupes précoces suivies d’extinction en 0 n’en a.
Ces coupes peuvent inclure l’effet de l’entrée à venir. Les épisodes
peuvent traverser la limite, les totaux d’épisodes par période ne
s’additionnent donc pas en général.

## Ce que change le moment de coupe

En 0, les 74 coupes positives se répartissent entre d+2 (4), d+3 (17),
d+4 (45), d+5 (7) et d+6 (1). Les 67 épisodes commencent à d+2 (4),
d+3 (17), d+4 (45) ou d+5 (1). Par délai, on en trouve un à chacun
des délais 8 à 11, puis 17 à 13, 24 à 14 et 22 à 15. Aucun aux
autres délais. La graine 779001 à d = 14 fournit deux coupes d’un
même épisode. La diffusion passe de 26 après 18 à 25 après 19 puis
vaut 24 avant la reprise à 24. Les 212 épisodes avec extinction
malgré une baisse nette montrent que cette baisse ne détermine
pas l’issue. La pente énergétique n’est pas testée ici.

En 8, les 888 coupes positives concernent 24 graines et tous les
délais. Une seule tombe à d+3 et aucune à d+4. Le témoin en donne
déjà 29 sur 23 graines. La cellule 8 reçoit des impulsions endogènes.
Un silence spontané signifie uniquement que le banc n’a pas forcé
le signal. Il ne garantit pas une reprise indépendante des entrées.
Le même calendrier endogène est réutilisé entre délais d’une graine.
Les effectifs ne sont pas des répétitions indépendantes.

## Reproduction

GCC MSYS2 16.1.0, C99 -O2, Python 3.12.9, PyBoy 2.9.0. Deux flux
natifs identiques. Les neuf témoins de 779001 concordent sous PyBoy
sur 774 ticks chacun. Masques de silence des 16 cellules recalculés,
dates d’extinction centrale vérifiées, trois CSV reproduits octet
par octet. Noyau, ROM, oubli et seuils inchangés.

```sh
python -B experiments/p4_natural.py build/p4_natural
python -B experiments/p4_natural_summary.py build/p4_natural/analysis build/p4_natural/analysis
python -B experiments/p4_natural_summary.py docs/reports/data/p4_natural build/p4_natural/recount
```

Dossier neuf pour la collecte. [Archives](data/p4_natural/) par graine,
délais 0 à 32. Chaque bloc commence par la date d’extinction de 0
(zéro si absente), puis 513 masques de silence suivis chacun des
148 octets de l’état. Date et masques sur deux octets, poids fort
en premier. Les colonnes `post` et `post_start` se rapportent à la
coupe et au début de l’épisode.

Prochaine question, retirer l’entrée endogène au seul tick de reprise
en 8 retarde-t-il le retour et laisse-t-il une différence durable ?
