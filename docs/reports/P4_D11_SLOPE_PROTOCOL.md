# P4 · déplacement de la frontière pendant le silence, préenregistrement

Base `0822830`. Reprendre les 78 graines et les deux bases B33 et B34
du [balayage après 14](P4_D11_THRESHOLD.md), délai 11. SHA-256 décompressé
des témoins `f83d132a5bf8b52b8c8460a6bbff73fe9c11246f1975eb9ea13b1016c68ad3d0`.

## Grille fixée

Pour chaque graine et base, reconstruire la trajectoire de référence
(lecture 33 ou 34 des deux côtés à 13 uniquement, sans échange d’énergie).
Couper séparément après chacun des ticks relatifs c de 14 à 22 inclus,
du premier signal nul commun après 13 au dernier avant la divergence
à 23. Vérifier ce silence. Chaque essai repart de sa propre coupe
de référence, jamais d’un autre essai modifié. Fixer seulement l’énergie
centrale à chaque entier de 1 à 22, sans compensation de réserve.
Boucle naturelle de c+1 à 512 inclus même après extinction.
30 888 essais, dont les 780 témoins à c = 14 et E de 18 à 22.
Zéro est exclu car il imposerait d’emblée l’extinction au signal nul.

## Prévisions réfutables

Minimum prévu pour la survie à 512, M(c) = 2 × (23 − c) + 1,
soit 19, 17, 15, 13, 11, 9, 7, 5, 3. Exiger pour chaque graine et base
la pente −2 sur chaque intervalle, une survie monotone sur 1–22 et
l’absence de désaccord entre bases. Compter séparément les échecs du
minimum, de la pente, de la monotonie et du mécanisme suivant.

À E < M, prévoir l’extinction (signal et énergie simultanément nuls)
au tick c + plafond(E/2), sans absorption ni réactivation. À E ≥ M,
prévoir signal nul jusqu’à 22, signal positif à 23, première absorption
à 24 et survie à 512. Une reprise suivie d’extinction compte comme échec.
Vérifier sur les deux valeurs encadrant la frontière la dépense basale,
l’activité et l’absorption jusqu’à 23. Relever les dates, les issues,
les exceptions et les énergies finales. Comparer à énergie décalée de
deux les états à la coupe suivante pour distinguer une répétition du
même état d’une nouvelle trajectoire. Les branches sont appariées.

## Contrôles

Deux collectes C99 concordantes, restauration et conservation des
147 autres octets, rejeu des coupes et des 780 témoins historiques
octet par octet, recalcul des transitions centrales autour de la
frontière et recomptage des résultats. PyBoy à phase fixe sur N intacte
pour 774052, 774117, 774001 et 774128. Suspendre l’interprétation si un
contrôle échoue. Banc seul. Noyau, ROM, oubli et seuils inchangés.
