# P4 · Même cellule locale, réponse à une même sonde

**Le contraste d’émission apparaît dans 20 des 128 paires suivies
64 ticks, toutes les 20 sur la seule graine 779041.** Les 108 autres
paires ne montrent aucun contraste du bit sur cette fenêtre. L’effet
sur le signal entier touche 100 paires sur les quatre graines complètes.
Aucun contraste immédiat. Cette série ne démontre pas de généralisation
de l’effet sur l’émission à d’autres graines.

[Préenregistrement 19b24dc](P4_MATCHED_PROBE_PROTOCOL.md) ·
[Résultats](data/p4_matched_probe/outcomes.csv) ·
[Traces](data/p4_matched_probe/runs.xz) · [Clés](data/p4_matched_probe/keys.json)

## Quatre branches

Base `a3952bc`. Les 160 paires avec appui de [l’ablation précédente](P4_RETURN_TRACE.md)
ont le même signal, la même charge, la même énergie et le même poids
en 8 à t+64, mais un anneau différent. t est la reprise de référence.
I conserve l’entrée endogène à t, O l’omet. Au tick t+65, ajouter
64 à l’entrée de 8 dans une copie de chaque histoire. Conserver les
deux autres trajectoires libres. L’entrée de base est identique entre
les deux histoires dans toutes les paires.

Pour le signal puis le bit (signal ≥ 84), calculer à chaque tick
`(O avec sonde − O libre) − (I avec sonde − I libre)`. La sonde
compte comme premier tick. Le seuil et la durée sont gelés. Les
colonnes de résultats comptent les paires avec au moins un contraste
non nul dans les 64 premiers ticks disponibles.

| Graine | Suivi après coupe | Réserve du milieu I / O | Signal | Bit |
|---|---:|---|---:|---:|
| 779010 | 181 | 6 / 6 | 4/32 | 0/32 |
| 779018 | 71 | 18 / 19 | 32/32 | 0/32 |
| 779041 | 362 | 6 / 6 | 32/32 | 20/32 |
| 779062 | 397 | 6 / 6 | 32/32 | 0/32 |
| 779056 | 9, incomplet | 22 / 20 | 0/32 | 0/32 |

Les 32 contrôles négatifs à état complet identique (779034) ne
montrent aucun contraste pendant leurs 20 ticks disponibles. Aucun
contrôle négatif ne couvre les 64 ticks. Aucune coupe à 512. Les
32 délais d’une même graine réutilisent les mêmes tirages. Les 160
paires ne représentent que cinq graines. La réserve du milieu
diffère dans 64 paires, dont 32 complètes. On ne peut donc pas
attribuer tous les écarts à la seule organisation de l’anneau.

## Exemple et limites

Graine 779041, délai 1, t = 86. À la sonde, les signaux libres
I et O valent 117 et 118, les signaux sondés 181 et 182. Les deux
réponses valent +64. Au troisième tick, les signaux libres valent
47 et 48, les signaux sondés 62 et 62. Le contraste entier vaut −1.

Au 46e tick, I passe de 83 à 83 et O de 84 à 83 sous la sonde.
Le contraste du bit vaut −1. Dans les 20 paires positives, cet
écart ne dure qu’un tick sur la fenêtre. Aux 12 autres délais de
779041, le premier contraste du bit survient au 100e tick, hors
critère. Le déplacement de la fenêtre changerait donc le décompte.

Cette mesure montre une dépendance de la réponse à des différences
non décrites par les quatre octets locaux. La cause précise reste
ouverte. Un prochain test ciblé pourrait échanger le voisinage
entre les deux histoires de 779041 et vérifier si le contraste se
déplace avec lui, en gardant les bras sans sonde. Il faudrait aussi
chercher une réplication sur des graines indépendantes.

## Reproduction

Banc natif C99, GCC MSYS2 16.1.0, -O2, Python 3.12.9. Le premier
assemblage a rencontré deux points d’entrée C. La correction est
locale au nouveau banc, avant mesure. Double flux concordant, quatre
tirages alignés, vérification des octets locaux à la coupe et de
toutes les mesures libres contre les traces antérieures. Le CSV
recompté est identique. Aucune nouvelle émulation. Noyau, ROM, oubli
et seuils inchangés.

```sh
python -B experiments/p4_matched_probe.py build/p4_matched_probe_run
python -B experiments/p4_matched_probe.py docs/reports/data/p4_matched_probe build/p4_matched_probe_run/recount
```

Dossier neuf pour la collecte. Pour chaque clé du flux décompressé,
65 lignes de quatre octets au format de l’ablation précédente puis
deux réserves du milieu à la coupe. Chaque tick suivant contient
les quatre octets libres, les deux entrées libres puis les deux
signaux sondés, dans l’ordre I et O. Les colonnes `first` couvrent
tout le suivi, les colonnes `count64` et `sum64` les 64 premiers
ticks au plus. Une date vide signifie absence sur le suivi.
