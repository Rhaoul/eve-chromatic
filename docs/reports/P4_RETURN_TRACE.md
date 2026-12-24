# P4 · Une impulsion omise peut déplacer une émission ultérieure

**Dans les 824 épisodes avec appui où une entrée endogène est présente
à la reprise de 8, son omission retarde le signal 800 fois.** Le bit
d’émission reste identique au tick de l’intervention. Il diffère plus
tard dans 644 de ces 824 paires. Le retour d’un signal positif et la
réunion des trajectoires sont donc deux événements distincts.

[Préenregistrement 32f4661](P4_RETURN_TRACE_PROTOCOL.md) ·
[Résultats par paire](data/p4_return_trace/outcomes.csv) ·
[Traces](data/p4_return_trace/pairs.xz) · [Clés](data/p4_return_trace/keys.json)

## Intervention

Base `119e339`. Analyse secondaire des [silences spontanés](P4_NATURAL_DROPS.md)
avec baisse nette et reprise après réception en 8. Une paire par
épisode, même lorsque plusieurs coupes le décrivent. La sélection
dépend de la trajectoire intacte. Les 856 épisodes avec appui viennent
de 24 graines, les 28 sans appui supplémentaire de 23 graines.

Au tick t du premier signal positif, on restaure l’état précédant t
et on omet uniquement l’entrée de 8 dans un bras. Le tirage est
consommé dans les deux bras. La boucle reprend librement jusqu’à 512.
Le seuil d’émission de PASS 10 reste fixé à 84. L’appui externe
précède la coupe. Le témoin sans appui supplémentaire conserve la
préparation P4 et ses propres entrées endogènes.

| Mesure | Avec appui | Sans appui supplémentaire |
|---|---:|---:|
| Épisodes retenus | 856 | 28 |
| Entrée nulle, contrôle identique de t à 512 | 32 | 1 |
| Entrée de 64 effectivement omise | 824 | 27 |
| Signal positif à t malgré l’omission réelle | 24 | 1 |
| Retour retardé de 1 / 2 / 3 / 4 / 5 ticks | 383 / 225 / 96 / 64 / 32 | 13 / 7 / 3 / 2 / 1 |
| Extinction ou absence de retour | 0 | 0 |
| Bit différent à t | 0 | 0 |
| Au moins un bit différent après t | 644 | 22 |
| Omission réelle sans écart du bit jusqu’à 512 | 180 | 5 |

Une entrée présente ne suffit donc pas pour conclure qu’elle est
nécessaire au retour à t. Dans les 24 cas avec appui où la reprise
reste immédiate malgré l’omission, le bit diffère néanmoins ensuite.
À l’inverse, 180 reprises retardées ne produisent aucun changement
de ce bit pendant le suivi disponible.

## Où reste une différence après le retour ?

Chaque ligne inclut les contrôles à entrée nulle. Les nombres sont
les paires différentes à l’instant indiqué. Toutes les reprises
ont déjà eu lieu à t+16. La dernière observation est à horizon
variable selon t.

| Appui | Instant | Disponibles | Cellule 8 | Anneau | État complet | Graines avec écart complet |
|---|---|---:|---:|---:|---:|---:|
| oui | t+16 | 824 | 792 | 792 | 792 | 23 |
| oui | t+64 | 728 | 536 | 696 | 696 | 22 |
| oui | 512 | 856 | 507 | 821 | 824 | 24 |
| témoin | t+16 | 27 | 26 | 26 | 26 | 22 |
| témoin | t+64 | 24 | 18 | 23 | 23 | 21 |
| témoin | 512 | 28 | 16 | 27 | 27 | 23 |

À t+64, dans 160 paires avec appui, les quatre octets de 8 coïncident
alors que l’anneau diffère. Aucune omission réelle ne donne une réunion
complète avant ou à 512. Dans trois paires avec appui, l’anneau a
pourtant retrouvé les mêmes 64 octets à 512. L’état complet comprend
aussi les réserves du milieu et les variables de la boucle de prédiction.
La comparaison ne localise pas à elle seule la cause de ces écarts.

**Exemple.** Graine 779002, délai 1. Au tick 125 le signal de référence
vaut 58 et celui du bras modifié vaut 0. Le signal revient dès 126.
À 191, les signaux valent 83 et 85. À 247, ils valent 84 et 83.
Les deux bras totalisent chacun 163 ticks au-dessus ou au niveau du
seuil depuis 125. Ce total masque deux différences de calendrier.

La même graine réutilise la même suite de tirages entre délais.
Les épisodes peuvent aussi se chevaucher dans leur suivi. Ces
décomptes décrivent des contrastes appariés. Ils ne mesurent ni un
apprentissage ni la reconnaissance d’un joueur. Une suite possible
serait de présenter une même sonde aux deux bras quand les quatre
octets de 8 coïncident à t+64 et que l’anneau diffère, avec deux
témoins sans sonde pour isoler l’effet de cette histoire sur la réponse.

## Reproduction et contrôles

Banc natif C99, GCC MSYS2 16.1.0, -O2, Python 3.12.9. Deux flux
concordants. Les 148 octets de départ sont identiques, le rejeu
intact correspond aux archives à chaque tick et les générateurs
restent alignés. Les 33 contrôles négatifs restent identiques. Le
recomptage reproduit le CSV octet par octet. Pas de nouvelle émulation
de l’ablation. Noyau, ROM, oubli et seuils inchangés.

```sh
python -B experiments/p4_return_trace.py build/p4_return_trace
python -B experiments/p4_return_trace.py docs/reports/data/p4_return_trace build/p4_return_trace/recount
```

Dossier neuf pour la collecte. Pour chaque clé (graine, délai, début,
t), un octet d’entrée intacte puis quatre octets par tick de t à 512
donnent les deux signaux, l’énergie de 8 après omission et le masque
des écarts (1 cellule 8, 2 anneau, 4 état complet). Une case vide
indique une date absente ou un horizon indisponible.
