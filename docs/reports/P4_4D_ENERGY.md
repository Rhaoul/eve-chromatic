# P4 · Cinq unités après 20 suffisent à charge 4D

**Les 80 états ont le même minimum de survie jusqu’à 512.** Il faut
5 unités d’énergie après le tick 20, ce qui en laisse 3 après le coût
basal à 21, puis 1 à 22. À 4 unités, les 80 cellules s’éteignent à 22.

[Préenregistrement febfd20](P4_4D_ENERGY_PROTOCOL.md) ·
[Résultats par état](data/p4_4d_energy/states.csv) ·
[Flux](data/p4_4d_energy/runs.bin.xz) · [Contrôles](data/p4_4d_energy/parity.json)

## Balayage à état fixé

Base `cf541c2`. Reprise des 80 états admissibles de [P4_4D](P4_4D.md),
64 graines 777001–777064, délai 16. Les bases 3 et 4 désignent
l’énergie imposée après 16. Après 20, on fixe la charge de la cellule
0 à quatre fois la diffusion entière D calculée sur l’état archivé.
Seule son énergie E varie ensuite entre les 256 essais d’un état.
Aucune intervention de 21 à 512, même après extinction.

| D | Charge | États base 3 | États base 4 | Premier E viable | Tous viables dès |
|---:|---:|---:|---:|---:|---:|
| 26 | 104 | 3 | 10 | 5 | 5 |
| 27 | 108 | 13 | 54 | 5 | 5 |

| E après 20 | Première émission | Première absorption | Extinction | Survies à 512 |
|---|---|---|---|---:|
| 0 | aucune | aucune | déjà éteinte à 20 | 0/80 |
| 1–2 | aucune | aucune | 21 | 0/160 |
| 3–4 | aucune | aucune | 22 | 0/160 |
| 5–9 | 22 | 23 | aucune | 400/400 |
| 10–255 | 21 | 22 | aucune | 19 680/19 680 |

La règle E ≥ 5 donne 0 faux positif et 0 faux négatif sur les 800
essais à E < 10 comme sur les 19 680 autres. Les 400 échecs de
survie incluent les 80 extinctions à la coupe. Aucun profil constant,
aucune inversion de survie en augmentant E, aucune reprise après
extinction. Ces essais sont appariés.

## Pourquoi une unité change l’issue

À 21, le signal antérieur et l’entrée sont nuls. La diffusion compense
exactement la pénalité de charge. La réserve après paiement basal
est trop faible pour ajouter du signal à E = 4 ou 5. Pendant ce
silence, la charge descend de 104 à 96 ou de 108 à 100.

À 22, E = 4 laisse zéro après les deux paiements successifs.
Avec E = 5, l’unité restante permet une émission de 1 dans 18 états,
de 2 dans 57 et de 3 dans 5. Ces trois intensités ont un coût
d’activité entier nul. La cellule conserve donc son unité et absorbe
à 23. À 512, son signal vaut 65 à 68 et son énergie 120 à 128.
À partir de E = 10, la réserve après le premier paiement atteint
8 et contribue déjà au signal à 21.

La variation du signal à 22 ne déplace pas le minimum dans cet
échantillon. Le voisinage n’a pas été manipulé. Cette mesure sur
états sélectionnés ne permet ni d’isoler son effet causal ni de
généraliser à une autre charge, un autre délai ou au-delà de 512.

## Contrôles et reproduction

Banc natif C99, GCC MSYS2 16.1.0, -O2, Python 3.12.9. Le premier
essai de compilation a échoué sur un nom de fonction déjà utilisé
dans le banc historique. Renommage local avant toute mesure.
Deux collectes concordantes. Les 147 octets hors énergie sont
inchangés à charge fixée. Pour chaque essai, la reconstruction depuis
P4 et la restauration concordent à chaque tick sur les 180 octets
d’état, entrées et absorptions. Recalcul entier des 16 cellules à
21 et 22. Les 80 contrôles à énergie d’origine reproduisent les
mesures archivées à charge 4D. Le recomptage reproduit le CSV octet
par octet. Aucune nouvelle exécution en émulation. Noyau, ROM, oubli
et seuils inchangés.

Depuis la racine, avec un dossier neuf pour la collecte, puis pour
le recomptage de l’archive publiée seule, exécuter respectivement

```sh
python -B experiments/p4_4d_energy.py build/p4_4d_energy_run
python -B experiments/p4_4d_energy.py docs/reports/data/p4_4d_energy build/p4_4d_energy_run/recount
```

Le flux décompressé suit les triplets (graine, base, D) de
`parity.json`, puis E croissant. Chaque enregistrement de 371 octets
contient deux lignes de 180 octets (état 148, entrées 16, absorptions
16), puis E, les dates de première émission, absorption, extinction,
reprise et enfin signal et énergie à 512. Format final Python
`>BHHHHBB`, zéro pour une date absente.

Prochaine question possible, à état fixé, de combien le minimum
énergétique augmente-t-il quand la charge dépasse 4D et prolonge
le silence ?
