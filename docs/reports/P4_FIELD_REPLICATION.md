# P4 · Réplication sur 128 graines, une nouvelle graine informative pour le bit

**780050 reproduit le transfert réciproque du bit aux 32 délais.
Les deux charges avec le premier rang suffisent déjà.** Sur cette
graine, les énergies de 6 et 10 coïncident avant l’échange.
La nécessité de transférer aussi les énergies observée sur 779041
aux délais 1 et 3 reste sans test indépendant.

[Préenregistrement 3d7f18a](P4_FIELD_REPLICATION_PROTOCOL.md) ·
[Sélection](data/p4_field_replication/episodes.csv) ·
[Comparaisons](data/p4_field_replication/pairs.csv) ·
[Flux](data/p4_field_replication/runs.xz)

## Couverture

Base `89f3250`. Graines 780001–780128, P4, délais 1–32. Sur
4 096 trajectoires intactes, 55 graines fournissent 2 412 épisodes
de reprise en 8 après une baisse nette de diffusion mesurée sur au
moins une coupe après réception. Une seule paire par épisode.
I conserve l’entrée endogène au retour t. O l’omet à ce seul tick
avec le même tirage. Comparaison après t+64.

| Situation | Épisodes |
|---|---:|
| Coupe au-delà de 512 | 448 |
| États locaux de 8 différents à la coupe | 1 740 |
| Même cellule, anneau différent, moins de 64 ticks disponibles | 101 |
| Même cellule, anneau différent, suivi complet | 91 |
| États complets identiques, contrôles négatifs complets | 32 |

Huit graines ont une coupe locale appariée avec anneau différent,
quatre disposent du suivi requis. Les deux réserves locales du
milieu et les deux entrées de base à la sonde coïncident dans chaque
paire complète. Les 32 contrôles de 780074 restent sans contraste.
Les 101 suivis incomplets ne sont pas assimilés à des échecs.

## Test de la sonde

La sonde ajoute 64 à l’entrée de 8 à t+65. Chaque réponse est
la séquence signée avec moins sans sonde sur 64 ticks. On compare
les deux histoires sans échange, puis avec échange des cellules 7
et 9 (R1), en y ajoutant les charges de 6 et 10 (Q), leurs charges
et énergies (QE) ou le deuxième rang complet (R2).
Le transfert exige que les deux réponses suivent exactement leurs
donneurs respectifs, distinguables sans échange.

| Graine | Paires | Contraste initial du bit | Contraste initial du signal | Signal transféré par QE |
|---|---:|---:|---:|---:|
| 780050 | 32 | 32 | 32 | 32 |
| 780103 | 32 | 0 | 32 | 21 |
| 780108 | 22 | 0 | 22 | 20 |
| 780116 | 5 | 0 | 0 | non identifiable |

Sur les 32 comparaisons informatives du bit, R1 échoue partout.
Q, QE et R2 réussissent partout. Sur 780050, t = 288 et la sonde
arrive à 353. Les deux histoires présentent une réponse de −1 aux
9e et 13e ticks. I seule en présente une au 18e (tick 370).
Les charges de 6 et 10 valent 57 dans I et 58 dans O. Leur échange
avec R1 déplace cette réponse tardive dans les deux sens.
Aucun contraste du bit n’est créé sur les 59 autres paires.

Sur le signal entier, R1 réussit dans 21 cas sur 86 distinguables.
Q, QE et R2 réussissent chacun dans 73 cas sur 86. Les 13 échecs
restent présents avec le deuxième rang complet. Il n’y a aucun
contraste nouveau dans les cinq paires sans différence initiale.

## Limite de la réplication

Les 91 paires donnent les mêmes réponses avec Q, QE et R2. Pour 59,
les charges sont les seuls champs différents du deuxième rang. Les
32 autres, toutes sur 780103, diffèrent seulement par les signaux
de 6 et 10. Les énergies ne varient donc dans **aucune des 91
paires**. L’expérience retrouve la dépendance au voisinage sur une
nouvelle graine pour le bit, sans confirmer le rôle spécifique de
l’énergie. Les délais réutilisent le même calendrier endogène et ne
forment pas 32 réplications indépendantes. Une prochaine campagne
devrait annoncer avant mesure un critère de couverture fondé sur la
présence d’écarts énergétiques au second rang.

## Contrôles et reproduction

Double flux C99 natif, GCC MSYS2 16.1.0, -O2, Python 3.12.9.
Les 2 412 identifiants d’épisodes ont aussi été retrouvés par le
parcours indépendant du banc P4_NATURAL. État intact vérifié tick
par tick pour les bras libres de référence, contrôles des octets
échangés et des tirages jusqu’à 512. CSV reproduits octet par octet.
Pas de nouvelle émulation. Noyau, ROM, oubli et seuils inchangés.

```sh
python -B experiments/p4_field_replication.py build/p4_field_replication
python -B experiments/p4_field_replication.py docs/reports/data/p4_field_replication build/p4_field_replication/recount
```

Dossier neuf pour la collecte. Tailles par graine dans
[les métadonnées](data/p4_field_replication/keys.json). En-tête
`>BHHB` par épisode (délai, début, retour, statut). Statuts 0 coupe
absente, 1 cellule distincte, 2 anneau distinct à cellule égale,
3 anneau identique avec état global distinct, 4 état identique.
Pour 2 et 4 complets, ordre R0, R1, Q, QE, R2 puis receveur I et O.
Chaque bloc contient 148 octets après échange puis les paires signal
et entrée de 8 du bras libre et du bras sondé jusqu’à 512.
