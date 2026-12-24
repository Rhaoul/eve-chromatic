# P4 · Après 576, la charge de 8 supprime la réponse dans un seul sens

**Aucun des trois échanges locaux ne transfère réciproquement le
bit à 592.** Les quatre paires contredisent la prévision pour la
charge et la réserve ensemble. Donner à A la charge de B suffit
à supprimer la réponse de A. Donner à B la charge et la réserve
de A ne lui donne pas la réponse de A.

[Préenregistrement c9b4657](P4_LOCAL_576_PROTOCOL.md) ·
[Résultats par sens](data/p4_local_576/outcomes.csv) ·
[Interactions](data/p4_local_576/interactions.csv) ·
[Premiers ticks](data/p4_local_576/early.csv) ·
[Effets de chaque champ](data/p4_local_576/effects.csv)

## Paire et témoins

Base `bd9b712`. Quatre paires de [P4_LATENT](P4_LATENT.md), graine
779041, délais 1 et 3, masque A = 7 ou 11 et cible B = 15. Ce sont
deux couples à réflexion près sur une seule graine. Les deux histoires
ont évolué librement de 513 à 576. La cellule 8 possède une charge Q
de 214 dans A et 215 dans B. Sa réserve du milieu R vaut respectivement
9 et 8. Son énergie interne est conservée à chaque échange local.

Chaque essai repart de la coupe après 576. Les deux copies de chaque
receveur suivent la boucle sans nouvel appui jusqu’à 1088. Une seule
reçoit +1 en 8 à 577. La réponse est la série signée avec sonde moins
sans sonde, sur le signal entier ou le bit (signal ≥ 84).

## Critère principal

Les valeurs ci-dessous sont identiques dans les quatre paires.
Les colonnes de signal donnent le bras libre puis le bras sondé.
Un transfert dans les deux sens exige que chaque receveur reproduise
la réponse du donneur sans échange.

| Intervention | Signal de A à 592 | Signal de B à 592 | B vers A, bit | A vers B, bit | Réciproque |
|---|---|---|---:|---:|---:|
| Aucune | 82 → 84 | 82 → 82 | 0/4 | 0/4 | 0/4 |
| Q | 82 → 82 | 82 → 82 | 4/4 | 0/4 | 0/4 |
| R | 82 → 84 | 82 → 82 | 0/4 | 0/4 | 0/4 |
| QR | 82 → 82 | 82 → 82 | 4/4 | 0/4 | 0/4 |
| État complet | 82 → 82 | 82 → 84 | 4/4 | 4/4 | 4/4 |

À 592, la réponse du bit de A passe donc de +1 à 0 sous Q ou QR.
Celle de B reste nulle. L’égalité des réponses après intervention
correspond à la perte du contraste initial.

## Du premier paiement au seuil

- À 577, les deux valeurs de réserve permettent la même absorption
  de 4. Après le coût basal, 253 unités sont disponibles. Dans les
  quatre configurations locales, les signaux libre et sondé valent
  99 et 100, l’énergie finale vaut 247. Les charges 214 et 215 ont
  le même quotient entier par quatre. Après mise à jour elles valent
  218 et 219. Les réserves initiales 9 et 8 passent à 11 et 10.
- Dès 580, les réponses du signal entier diffèrent entre histoires.
  A donne 13 → 12 et B donne 13 → 13, même après QR. C’est le
  premier écart de chaque receveur au donneur sur la série entière.
- À 584, remplacer Q modifie pour la première fois le signal de 8
  par rapport au même receveur. Les charges entrantes 199 et 200
  donnent 49 et 50 par division entière. Dans A, la paire 26 → 25
  devient 25 → 24. Dans B, 25 → 25 devient 26 → 26. À ce tick le
  changement de niveau laisse encore la réponse signée inchangée.

## Persistance et limites

Sur 512 ticks, Q et QR donnent à A toute la réponse du bit de B.
La réponse du signal entier de A diffère des deux références. Dans
B, les deux séries de réponse restent celles de B. R seule conserve
les réponses de chaque receveur. Aucun des échanges locaux ne donne
la série entière du signal du donneur dans les deux sens.

En comparant R à la copie sans échange, seul l’octet 72 de la réserve
diffère de 577 à 676 inclus, puis les états coïncident à 677. Comparer
QR à Q donne aussi un écart limité à la réserve, de 95 à 101 ticks
selon la branche. Aucune différence d’absorption dans ces comparaisons.
Le terme d’interaction QR − Q − R + témoin est nul à 592 et à chacun
des 512 ticks pour les deux mesures, les deux sens et les quatre paires.

Ces réserves et ces sollicitations ne permettent pas de conclure que
la ressource serait toujours sans effet. La charge de 8 ne suffit pas
à transporter la sensibilité dans le sens A vers B. Une prochaine
expérience pourrait garder la charge de A chez B et échanger les
cellules 7 et 9 séparément puis ensemble, avec leurs témoins sans
transfert de charge, pour localiser l’écart déjà présent à 580.

## Reproduction

Banc natif, GCC MSYS2 16.1.0, C99 -O2, Python 3.12.9. Les 80 trajectoires
comprennent les témoins. Deux flux concordants, octets échangés
et tirages vérifiés, références libres et signaux sondés identiques
aux archives. L’échange complet reproduit les deux trajectoires du
donneur. Recalcul entier des 655 360 transitions cellulaires. Les
quatre CSV se reproduisent octet par octet. Aucune nouvelle émulation.
Noyau, ROM, oubli et seuils inchangés.

```sh
python -B experiments/p4_local_576.py build/p4_local_576
python -B experiments/p4_local_576.py docs/reports/data/p4_local_576 build/p4_local_576/recount
```

Dossier neuf pour la collecte. [Flux](data/p4_local_576/runs.xz) et
[empreinte](data/p4_local_576/sha256.txt). Ordre par délai, masque,
intervention (aucune, Q, R, QR, complète), receveur A puis B, bras
libre puis sondé. Chaque tick contient 148 octets d’état, 16 entrées
et 16 absorptions. Les dates vides signalent une absence d’écart.
