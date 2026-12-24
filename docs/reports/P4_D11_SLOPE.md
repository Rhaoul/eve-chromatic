# P4 · pendant le silence, le minimum baisse de deux unités par tick

**Les 1 248 intervalles testés donnent tous une pente de −2.** Pour
chacune des 78 graines et des deux bases, l’énergie minimale qui permet
la survie à 512 après la coupe c vaut **2 × (23 − c) + 1**. La prévision
de la date de reprise échoue cependant dans 1 242 essais à énergie élevée.

[Préenregistrement 1fe2ee5](P4_D11_SLOPE_PROTOCOL.md) ·
[Profils](data/p4_d11_slope/profiles.csv) · [Essais](data/p4_d11_slope/outcomes.csv)
· [Reprises précoces](data/p4_d11_slope/exploratory.csv)

## Grille et résultats

Base `0822830`. Reprise du [délai 11](P4_D11_THRESHOLD.md).
B33 et B34 proviennent de la lecture de deux signaux de 33 ou de 34
au tick 13. Pour chaque base, le signal central est nul après chacun
des ticks 14 à 22 de référence. À chaque coupe, le banc restaure
l’état correspondant, fixe une fois l’énergie centrale à un entier
de 1 à 22, conserve les 147 autres octets et suit la boucle jusqu’à 512.
Chaque ligne regroupe 156 balayages de 22 énergies, soit 3 432 branches.

| Après le tick | Minimum de survie | Extinctions | Survies | Absorptions dès 23 |
|---|---:|---:|---:|---:|
| 14 | 19 | 2 808 | 624 | 0 |
| 15 | 17 | 2 496 | 936 | 0 |
| 16 | 15 | 2 184 | 1 248 | 0 |
| 17 | 13 | 1 872 | 1 560 | 0 |
| 18 | 11 | 1 560 | 1 872 | 0 |
| 19 | 9 | 1 248 | 2 184 | 138 |
| 20 | 7 | 936 | 2 496 | 414 |
| 21 | 5 | 624 | 2 808 | 690 |
| 22 | 3 | 312 | 3 120 | 0 |

Sur 30 888 branches, 14 040 extinctions et 16 848 survies. Aucun
minimum inattendu, aucune inversion de survie dans les 1 404 balayages,
aucun désaccord de date d’extinction ou d’issue entre bases. Sous le
minimum, l’extinction survient à c + plafond(E/2), sans absorption ni
réactivation. Aucune reprise suivie d’une extinction à l’horizon observé.

## Pourquoi la pente tient à la frontière

Aux deux énergies qui encadrent la frontière, la dépense jusqu’à 23
inclus est exclusivement basale, deux unités par tick, sans absorption
ni coût d’activité. Au niveau inférieur, il reste zéro à 23. Au minimum
de survie, il reste une unité. Le signal redevient positif à 23 et la
cellule absorbe à 24. Au minimum, son énergie finale est comprise entre
119 et 127 pour chaque coupe.

Une partie des essais reproduit exactement le même avenir. Pour c de
14 à 21 et E de 3 à 22, on compare l’état après un tick à celui de
l’intervention suivante avec E − 2. Les 148 octets coïncident dans
24 270 des 24 960 comparaisons, y compris toutes celles qui encadrent
la frontière. Le déterminisme impose alors la même suite sous les
mêmes entrées. Les 690 écarts concernent uniquement la coupe 21 aux
énergies 18–22. Ces branches partagent leurs préfixes ou leurs suites.
Les effectifs ne représentent pas des répétitions indépendantes.

## Échec de la prévision temporelle

15 606 branches reprennent à 24 comme prévu. Les 1 242 autres survivantes
émettent dès 22 et absorbent quatre unités à 23. Cela concerne 69 graines
dans chaque base, pour les coupes et énergies suivantes.

| Coupe | Énergies avec reprise précoce sur ces graines |
|---|---|
| 19 | 22 |
| 20 | 20 à 22 |
| 21 | 18 à 22 |

**Explication exploratoire après mesure.** Jusqu’à la première émission,
le signal propre reste nul. La charge et les signaux voisins avant 22
sont donc ceux de la référence. La [commande entière](../../platforms/gbc/p10_main.c#L252-L278)
vaut ⌊v/2⌋ − 26 + ⌊A/8⌋ pour deux voisins de signal v, une charge de
107 et une énergie disponible A après coût basal. Dans ces essais,
A atteint 16 à 20 et v vaut 50 ou 51. La commande atteint 1. Avec
v = 49, elle reste nulle. Ce calcul retrouve les 1 242 écarts. La
coupe après 22 intervient trop tard pour influer sur l’émission à 22.

La formule du minimum est établie sur ces deux bases, ce délai, les
neuf coupes et la plage 1–22. Le coût basal explique le déplacement
observé tant que la première émission à la frontière reste à 23.
Une prochaine vérification pourrait faire varier le délai pour déterminer
si la frontière suit encore le premier tick où les voisins permettent
une émission avec une seule unité disponible.

## Contrôles et reproduction

C99 hôte GCC 16.1.0 MSYS2, Python 3.12.9. Un conflit de nom avec une
fonction historique a été corrigé dans le banc avant acquisition.
Deux collectes identiques, 1 404 coupes et 780 trajectoires historiques
vérifiées octet par octet. Bilan énergétique contrôlé à chaque tick,
transitions centrales recalculées aux deux niveaux encadrant la frontière
jusqu’à 24. Quatre contrôles PyBoy à phase fixe de N intacte, 774 ticks
chacun. Recompte des issues et des profils identique. Noyau, ROM, oubli
et seuils inchangés.

```sh
python -B experiments/p4_d11_slope.py build/p4_d11_slope_run
python -B experiments/p4_d11_slope_summary.py build/p4_d11_slope_run/analysis build/p4_d11_slope_run/analysis
python -B experiments/p4_d11_slope_summary.py docs/reports/data/p4_d11_slope build/p4_d11_slope_run/recount
```

Dossier neuf pour la collecte. [Archive](data/p4_d11_slope/runs.txt.xz)
et [empreintes](data/p4_d11_slope/parity.json). Chaque ligne contient
les champs de outcomes.csv jusqu’à energy512, puis, aux deux niveaux
frontaliers, les sorties de c+1 à 24 (148 octets d’état, 16 entrées,
16 absorptions par tick en hexadécimal). Au-delà, les bilans et dates
sont conservés. Une date nulle signifie aucun événement. aligned vaut
−1 hors comparaison. mechanism vaut 0 si le profil préenregistré échoue.
