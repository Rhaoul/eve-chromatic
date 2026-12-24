# P4 · Deux rangs transfèrent la réponse à 64 ticks sur 779041

**Aux 20 délais où le bit distinguait les histoires, échanger les
cellules 6, 7, 9 et 10 suffit pour échanger exactement les deux
réponses de la cellule 8 pendant 64 ticks.** Échanger seulement
7 et 9 réussit dans un seul sens. Aux 12 autres délais, le rayon 2
crée une différence absente des références. Le résultat dépend donc
de l’état de l’anneau et de la durée du suivi.

[Préenregistrement 34e05e9](P4_NEIGHBOUR_TRANSFER_PROTOCOL.md) ·
[Comparaisons par sens](data/p4_neighbour_transfer/pairs.csv) ·
[Rayons par délai](data/p4_neighbour_transfer/radii.csv) ·
[Décomptes](data/p4_neighbour_transfer/summary.csv)

## Intervention

Base `6e88f52`. Reprise des 32 délais de la graine 779041 de
[P4_MATCHED_PROBE](P4_MATCHED_PROBE.md). I conserve l’entrée interne
de 8 au tick 86, O l’omet. Après 150, la cellule 8 est identique.
Pour chaque rayon r, on repart des deux états originaux. Chaque
receveur prend les quatre octets de chaque cellule du donneur à
distance 1 à r autour de 8. Le rayon 8 inclut la cellule 0 une fois.
Le centre, le prédicteur et le générateur du receveur sont conservés.

Le banc compare deux copies de chaque état ainsi obtenu. Une seule
reçoit +64 en 8 à 151, en plus de l’entrée de base de 64. La réponse
à chaque tick est la valeur avec sonde moins la valeur sans sonde,
séparément pour le signal et pour le bit (signal ≥ 84). Le transfert
exige l’égalité de toute la séquence signée avec celle du donneur,
quand elle se distingue de celle du receveur. Le transfert réciproque
exige les deux sens au même rayon.

## Critère principal, bit de 151 à 214 inclus

Les délais distinguables sont 1–5, 8, 17 et 20–32. Les deux références
donnent −1 au 19e tick de suivi. O seul donne aussi −1 au 46e
(tick 196). Les autres valeurs de réponse sont nulles.

| Rayon | I vers O, donneur seul / 20 | O vers I, donneur seul / 20 | Réciproque / 20 | Contraste nouveau / 12 autres |
|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 | 0 |
| 1 | 20 | 0 | 0 | 0 |
| 2 | 20 | 20 | 20 | 12 |
| 3 | 20 | 20 | 20 | 12 |
| 4 | 20 | 20 | 20 | 1 |
| 5 à 8, chacun | 20 | 20 | 20 | 0 |

Au rayon 1, les deux receveurs donnent la réponse de I. Le contraste
disparaît. Au rayon 2, le contraste O moins I passe de −1 à +1 au
tick 196. L’inversion est exacte sur les 64 ticks et persiste aux
rayons supérieurs. Le signal entier se transfère aussi dans les deux
sens à partir du rayon 2 pour ces mêmes 20 délais.

**Échec sur les 12 témoins initialement indiscernables.** Aux rayons
2 et 3, le receveur I portant le voisinage de O présente un −1 au
tick 196 alors qu’aucune référence ne le présente. L’autre sens
conserve la réponse commune. Le délai 19 garde cet écart au rayon
4. Dès le rayon 5, il disparaît partout. Une inversion du signe
observée isolément ne permettrait donc pas de conclure à un transfert.

## Effet de la durée et du niveau d’observation

Nombre de délais avec transfert réciproque exact. Les 32 délais
sont distinguables sur les trois mesures secondaires.

| Rayon | Signal sur 64 | Bit sur 362 | Signal sur 362 |
|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 |
| 1 | 0 | 6 | 0 |
| 2 | 20 | 6 | 0 |
| 3 | 20 | 18 | 0 |
| 4 | 31 | 29 | 27 |
| 5 | 32 | 30 | 30 |
| 6 | 32 | 32 | 31 |
| 7 et 8, chacun | 32 | 32 | 32 |

Sur 362 ticks, jusqu’à 512, les six réussites du bit au rayon 1
et les six au rayon 2 concernent des délais disjoints. Huit délais
perdent au moins une fois un transfert acquis. Aux délais 9, 10, 11,
14, 15 et 16, le premier succès est au rayon 1 et le succès durable
dès 4. Au délai 8, ces rayons valent 2 et 4. Au délai 4, ils valent
2 et 6. Aucun autre critère ne présente de perte après succès.
Les inversions exactes de contraste coïncident ici avec les transferts
réciproques sur les références distinguables.

## Ce que l’échange isole

Les [positions différentes](data/p4_neighbour_transfer/positions.csv)
sont toutes dans l’anneau. Les 16 réserves du milieu sont déjà
identiques, comme les octets 80 à 147. Le contrôle qui échange aussi
les réserves produit donc des données identiques. Il ne teste pas
l’effet d’une différence de milieu. Au rayon 7 toutes les différences
initiales ont été transférées, ce qui explique le succès intégral.
La cellule 0 ne diffère jamais à la coupe.

Aux positions 7 et 9, I et O donnent respectivement des signaux
96 et 98 et des énergies 233 et 234 aux 32 délais. Au deuxième rang,
la charge des cellules 6 et 10 diffère à chaque délai. D’autres
champs y diffèrent selon le délai. L’expérience établit la suffisance
d’un ensemble dans les conditions testées. Elle ne démontre ni la
nécessité de chaque cellule, ni une mémoire acquise, ni un transfert
à une autre graine. Les 32 délais sont appariés.

Une prochaine ablation pourrait conserver le premier rang échangé
et transférer au second rang la seule charge de 6, de 10, puis des
deux. Garder les 12 témoins permettrait de vérifier simultanément
le transfert attendu et la création de réponses nouvelles.

## Vérification et reproduction

Banc natif C99, GCC MSYS2 16.1.0, -O2, Python 3.12.9. Deux flux
concordants. Les 2 304 branches incluent les contrôles dupliqués.
Contrôle des 148 octets par échange, des tirages alignés, des entrées
de sonde et des trajectoires issues d’états identiques. Au rayon 0,
signaux libres et sondés et entrées libres concordent avec les
archives sur les 362 ticks. Les quatre CSV sont reproductibles
octet par octet. Pas de nouvelle émulation. Noyau, ROM, oubli et
seuils inchangés.

```sh
python -B experiments/p4_neighbour_transfer.py build/p4_neighbour_transfer
python -B experiments/p4_neighbour_transfer.py docs/reports/data/p4_neighbour_transfer build/p4_neighbour_transfer/recount
```

Dossier neuf pour la collecte. [Flux](data/p4_neighbour_transfer/runs.xz)
et [empreinte décompressée](data/p4_neighbour_transfer/sha256.txt).
Ordre des blocs par délai croissant, cellules seules puis cellules
et réserves, rayon croissant, receveur I puis O. Chaque bloc contient
148 octets d’état, puis 362 paires signal et entrée en 8 sans sonde,
puis autant avec sonde. Les dates `first` de `pairs.csv` sont relatives
à la sonde (1 à 151). Dans `radii.csv`, `first` indique le premier
rayon de transfert réciproque et `stable` le premier qui le conserve
jusqu’à 8. Cases vides en l’absence de transfert.
