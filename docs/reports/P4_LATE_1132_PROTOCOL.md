# P4 · Suivi des doubles échanges après 770, préenregistrement

Base `bd6fd8b`, [comparaison précédente](P4_LATE_770.md), SHA-256
du flux décompressé `2cf01c76469b26a037cc565bcce9804819cd521669b90c440109e73395e4c950`.
Graine 779041, délais 1 et 3, X5 initial 69 et 70 après 626.
L et H désignent les énergies initiales de 5, 163 et 164.
Reprendre les 32 états après 770, sans nouvelle intervention.
Boucle autonome de 771 à 1132 inclus (362 ticks).

## Critères

Comparer E5 + Q5 à E5 + Q6 à receveur identique, dans les deux sens.
Cas principaux à X5 initial 70. À 69, les deux charges étaient déjà
égales à la coupe de 665, vérifier l’identité avec E5 seul.
Hypothèse principale, aucune divergence de X8 entre les deux doubles
échanges. Un seul écart la réfute. Vérifier également chaque série
de X8 par rapport au donneur intact pour détecter une dérive commune.
Comparer les bits au seuil 84.

Mesurer séparément la distance sur les 148 octets, les 64 octets
cellulaires, les 16 réserves et le reste. Dater première égalité,
dernier écart et réapparitions, compter les ticks différents et les
maxima. Détail pour la réserve de 5 et les signaux X5 à X8. Relever
les champs distincts à 1132. Distinguer une réunion complète d’une
égalité locale transitoire et d’une persistance sans effet sur X8.
Ne pas conclure à une persistance au-delà de l’horizon.

Deux flux C99 concordants, reprise à 770 identique à la continuation
depuis 665, parité avec les archives jusqu’à 770 et avec les témoins
intacts jusqu’à 1132. Restaurations, entrées et tirages vérifiés,
recalcul des 16 cellules à chaque tick. Suspendre les conclusions
si échec technique. Une graine. Banc seul, noyau, ROM, oubli et
seuils inchangés.
