# P4 · Réserve au-delà de 4D, préenregistrement

Base `02df79c`. Reprendre les 80 états de [P4_4D_ENERGY](P4_4D_ENERGY.md)
après 20, délai 16. Flux témoin décompressé SHA-256
`397d6bfd8c989fc89f14d9394b1d79398f8c046a6fa6fc697d0c0c7c6bc14884`.
Pour chaque état, fixer la charge centrale q de 4D à 255 inclus,
D calculée à la coupe. Balayer toutes les énergies E de 0 à 255
à charge fixée. Les 146 autres octets restent ceux de l’archive.
Aucune intervention de 21 à 512, même après extinction.

## Critères gelés

Survie si aucun zéro simultané du signal et de l’énergie de 20 à 512
inclus. Par état et charge, relever le premier E survivant M, le début
de la plage terminale de survie, les inversions et les profils constants.
Dater émission, absorption, extinction et reprise. Signaler les
absences de minimum ou d’émission séparément.

Test principal sur q > 4D. Au minimum M, compter S ticks sans émission
de 21 inclus à la veille de la première émission (S = 0 si elle
survient à 21). Prévoir M = 5 + 2(S − 1) = 2S + 3. Comparer aussi
deux charges consécutives du même état, témoin 4D compris. Tester
ΔM = 2ΔS, en isolant les pas de +1 tick, les plateaux et les autres
sauts. Compter écarts signés et publier les exceptions. Une exception
réfute la loi stricte correspondante.

## Contrôle de la dépendance à E

Le terme entier d’énergie peut avancer l’émission. Construire aussi
un calendrier indépendant du minimum sur la trajectoire silencieuse
E = 0. À chaque tick t dès 21, utiliser les voisins avant mise à jour
et le poids initial pour calculer la diffusion D(t). Définir S0 par
le premier t où D(t) dépasse strictement la division entière par 4
de max(0, q − 8(t − 21)), avec S0 = t − 21. C’est une ouverture
théorique sans contribution énergétique. Comparer M à 2S0 + 3 et
S à S0. Pour les deux règles, compter les faux positifs et négatifs
de survie sur les 256 énergies. Distinguer erreurs d’ouverture et
extinctions après émission. Aucune extrapolation à d’autres états.

## Vérifications

Deux exécutions C99 concordantes, contrôle des octets, reconstruction
des états depuis P4, égalité des dates et issues à 4D avec l’archive.
Recalculer la première émission avec les voisins silencieux et la
contribution énergétique jusqu’à la reprise. Suspendre l’interprétation
en cas de désaccord technique. Banc seul, noyau, ROM et oubli inchangés.
