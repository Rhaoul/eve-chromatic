# P4 · délai 16, première divergence à 3, 4 et 5, préenregistrement

Base `933d6f9`. Reprendre les douze profils non monotones de
[P4_PRE_PULSE](P4_PRE_PULSE.md), graines 776001, 776004, 776009, 776026,
776046, 776047, 776051, 776054, 776059, 776060, 776063, 776064.
SHA-256 décompressé de l’archive
`c62f2fa16324cdb98b983bf919e2bb0692dc44e2593c65ffb654193ebb804d06`.
Issues déjà connues, survie à 3 et 5, extinction à 22 à 4.

## Rejeu et comparaison

Après le tick relatif 16, appui mémorisé et entrée encore à recevoir,
restaurer pour chaque graine le même état P4. Fixer la seule énergie
de 0 à 3, 4 ou 5 sans compensation. Entrée naturelle 128 à 17,
aucune autre intervention. Suivre 17 à 512 inclus même après extinction.
Comparer dans chaque graine 3–4, 4–5 et 3–5. Conserver les 36 trajectoires.

Distinguer l’écart d’énergie imposé après 16, la première différence
de calcul et le premier champ de sortie divergent hors énergie.
Relever premier et dernier écart par champ de la cellule 0, lectures
voisines, diffusion, commande avant plafonnement, énergie disponible,
plafond, coûts basal et d’activité, absorption et réserve. Localiser
le premier écart de l’anneau hors cellule 0. Comparer les retours à
égalité, la première divergence de présence du signal et d’absorption,
les dates de reprise et d’extinction et l’état à 512. Chercher à quels
ticks le bras 4 se distingue simultanément des deux autres, notamment
par un signal nul ou une absorption nulle quand les deux autres sont
positifs. Rapporter les exceptions par graine.

Prévision stricte, à 17 une même commande dans chaque triplet est
plafonnée à 31, 47, 63 respectivement. Les coûts d’activité de 1, 2, 3
ramènent les trois énergies à zéro sans extinction, puis l’absorption
diffère à 18. Distinguer ce mécanisme immédiat et le premier écart
propre à l’échec de 4. Aucune conclusion de suffisance causale pour
un champ intermédiaire sans intervention spécifique.

## Contrôles

Deux flux C99 concordants, contrôle des 147 octets, restauration et
rejeu continu depuis P4, comparaison des événements et sorties finales
à l’archive, recalcul entier des 16 cellules à chaque mise à jour.
PyBoy à phase fixe sur les douze références intactes N. Recomptage
depuis les traces. Suspendre l’interprétation si un contrôle échoue.
Banc seul, aucune modification du noyau, de la ROM ou de l’oubli.
