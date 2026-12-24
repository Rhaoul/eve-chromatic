# P4 · Les deux charges du deuxième rang suffisent dans 18 cas sur 20

Sur la graine 779041, avec 7 et 9 déjà échangées, **transférer les
charges de 6 et 10 ensemble rétablit le transfert réciproque de la
réponse du bit dans 18 des 20 délais distinguables à 64 ticks**.
Chaque charge seule laisse le bit répondre comme avec le premier rang
seul. Les délais 1 et 3 réfutent la suffisance stricte des deux charges.

[Préenregistrement e175d1a](P4_CHARGE_TRANSFER_PROTOCOL.md) ·
[Résultats par délai et par sens](data/p4_charge_transfer/pairs.csv) ·
[Décomptes](data/p4_charge_transfer/summary.csv)

## Comparaisons à état fixé

Base `9dfd074`. Reprise des instantanés de [l’échange par rayon](P4_NEIGHBOUR_TRANSFER.md)
après 150. I conserve l’entrée interne à 86, O l’omet. Le receveur
garde la cellule 8, son milieu et son prédicteur. R0 conserve tout
l’état, R1 prend les quatre octets de 7 et 9 chez le donneur, R2
prend aussi les quatre octets de 6 et 10. Les trois interventions Q
ajoutent à R1 uniquement la charge de 6, de 10 ou des deux. Chaque
essai repart des instantanés originaux.

Chaque réponse est la série des différences signées avec sonde moins
sans sonde en 8. Sonde de +64 à 151, seuil du bit à 84. On exige une
égalité à chaque tick. I → O signifie que O reçoit les champs de I.
Le transfert réciproque exige que les deux receveurs reproduisent
chacun la réponse de leur donneur R0. Pour reproduire R2, il suffit
de retrouver les réponses des deux bras R2, même si elles sont
nouvelles par rapport à R0.

## Bit sur les ticks 151 à 214 inclus

| Intervention | I → O suit I / 20 | O → I suit O / 20 | Réciproque / 20 | Contraste nouveau / 12 | Même paire que R2 / 32 |
|---|---:|---:|---:|---:|---:|
| R1 | 20 | 0 | 0 | 0 | 0 |
| R1 + charge 6 | 20 | 0 | 0 | 0 | 0 |
| R1 + charge 10 | 20 | 0 | 0 | 0 | 0 |
| R1 + les deux charges | 20 | 18 | 18 | 12 | 30 |
| R2 | 20 | 20 | 20 | 12 | 32 |

Le premier sens réussissait déjà avec R1. Le gain des deux charges
porte sur O → I. Aux délais 1 et 3, I garde sa réponse initiale.
Aucune réponse tierce sur les 20 délais. Aux 12 autres, les deux
charges reproduisent aussi le contraste créé par R2. Le receveur I
s’écarte de la référence commune et O la conserve. Ces 12 cas ne
comptent pas comme transferts.

### Les deux échecs au tick 196

Aux délais 1 et 3, les deux cellules 6 et 10 ont les triplets
(signal, charge, énergie) (80, 48, 235) dans I et (79, 49, 236)
dans O. Chez le receveur I, chaque charge passe donc de 48 à 49.
Ces valeurs ont le même quotient entier par quatre à la coupe.

Avec les deux charges, le signal libre et le signal sondé en 8 valent
tous deux 84 au tick 196. Avec R2, ils valent 84 et 83. La réponse
du bit passe ainsi de 0 à −1. Le premier écart de réponse du signal
entier entre ces interventions survient dès le tick 174, avant que
le seuil ne le rende visible dans le bit.

### Quand les états diffèrent encore

| Écart entre Q6+10 et R2 à la coupe, par receveur | Délais | Paire identique à R2, bit à 64 | Signal à 64 |
|---|---:|---:|---:|
| Aucun octet | 15 | 15 | 15 |
| Deux signaux | 15 | 15 | 3 |
| Deux signaux et deux énergies | 2 | 0 | 0 |

Sur les 18 transferts réciproques du critère principal, 15 reconstruisent
déjà l’état complet de R2. Seuls les délais 4, 5 et 17 transfèrent
la réponse malgré les deux signaux restés chez le receveur.
Sur les 17 cas qui laissent subsister des différences, le
bit reproduit R2 dans 15 cas mais le signal entier dans trois seulement.
Dans les 12 autres cas à deux signaux différents, la première différence
de réponse entière apparaît au tick 155.

## Effet de la durée et des charges isolées

Les substitutions isolées de 6 et de 10 donnent des traces identiques
entre elles en 8 pour les deux sens et les 32 délais, jusqu’à 512.
Elles reproduisent la réponse du bit de R1 sur tout le suivi. Leur
effet sur le signal entier est mesurable. Dans chaque délai, au moins
un des deux sens s’écarte de R1 dès les 64 premiers ticks.

| Mesure | Délais distinguables | Q6+10 réciproque | R2 réciproque | Q6+10 reproduit R2, tous délais |
|---|---:|---:|---:|---:|
| Signal, 64 ticks | 32 | 18 | 20 | 18/32 |
| Bit, 362 ticks | 32 | 4 | 6 | 20/32 |
| Signal, 362 ticks | 32 | 0 | 0 | 18/32 |

Sur le bit à 362 ticks, dix écarts supplémentaires à R2 apparaissent
au tick 250 (délais 7, 9, 11–16, 18 et 19). R1 et chaque charge
isolée transfèrent réciproquement le bit dans 6 cas sur 32 à cet
horizon. L’ajout conjoint des charges ne garantit donc pas un gain
durable. Ces mesures concernent des délais appariés d’une seule graine.

Prochaine hypothèse, aux délais 1 et 3, ajouter aux deux charges
les signaux seuls, les énergies seules, puis les deux champs de 6
et 10. Ce croisement permettrait de distinguer leur contribution
au premier écart à 174 et au franchissement à 196.

## Contrôles et reproduction

Banc natif C99, GCC MSYS2 16.1.0, -O2, Python 3.12.9. Les 768
trajectoires incluent les trois témoins, les deux sens et les copies
libres et sondées. Deux exécutions concordantes. Vérification des
148 octets après échange, des tirages alignés et des entrées à 151.
Les trois témoins reproduisent les blocs archivés octet par octet.
Le recomptage reproduit les deux CSV. Aucune nouvelle émulation.
Noyau, ROM, oubli et seuils inchangés.

```sh
python -B experiments/p4_charge_transfer.py build/p4_charge_transfer
python -B experiments/p4_charge_transfer.py docs/reports/data/p4_charge_transfer build/p4_charge_transfer/recount
```

Dossier neuf pour la collecte. [Flux](data/p4_charge_transfer/runs.xz)
et [empreinte décompressée](data/p4_charge_transfer/sha256.txt).
Ordre par délai croissant, R0, R1, Q6, Q10, Q6+10, R2, puis receveur
I et O. Par bloc, 148 octets à la coupe et 362 paires signal et
entrée de 8 sans sonde puis autant avec sonde. Dans le CSV, 1
désigne le tick 151 pour la première différence à R2. Une case vide
signifie égalité sur la fenêtre. Les champs `joint_remaining_bytes`,
`same_sides` et `joint_only` décrivent la comparaison des interventions
pour le délai et la mesure, indépendamment de la ligne du bras.
