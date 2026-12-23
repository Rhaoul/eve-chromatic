# P4 · énergie et signaux à état fixé · préenregistrement

Branche `exp/extinction-cellulaire`, base `f3695f8`. Une unité d'énergie supplémentaire suffit-elle à supprimer la dépendance de la survie à la frontière 53 → 54 au tick 22 ?

## Cohorte et intervention

Reprendre la [grille P4](P4_GRID.md) archivée (SHA-256 décompressé `643096148223b389f23985a1b78663d6240299cc042e86362bca1f1f31575a67`). Sélection uniquement avant intervention, signal 0, charge 105 à 107, énergie 4 ou 5, poids gauche 32, ressource 64, entrée directe nulle à 22. Conserver chaque couple graine et délai, dans l'ordre initial, y compris les répétitions. Attendus d'après le relevé précédent, 8 613 observations à 4 et 163 à 5. Aucune sélection par issue, aucune nouvelle graine.

Restaurer N après 256 + 4 + 21 mises à jour pour chacun des quatre bras. Fixer seulement l'énergie de la cellule 0 à 4 ou 5 avant la mise à jour relative 22, sans compenser dans la ressource. Croiser cette intervention avec ses lectures (53,53) ou (54,54) pendant cette seule mise à jour. Aucun maintien de l'énergie imposée. Laisser évoluer naturellement dès 23. Suivre tous les bras jusqu'à 512 inclus même après extinction (premier tick où énergie et signal sont simultanément nuls, zéro comme date si absente à 512).

## Critères

Hypothèse stricte par observation, extinction en (4,53) et aucune extinction dans les trois autres bras. Toute exception sera comptée et identifiée. Rapporter les quatre dates, les profils d'issue, les contrastes appariés de signal à chaque énergie et d'énergie à chaque signal, globalement et par énergie d'origine. Distinguer les résultats déjà mesurés des deux interventions à énergie modifiée par état.

Relever signal, énergie et absorption aux ticks 22, 23 et 24, première absorption à partir de 22, signal et énergie à 512. À énergie 5, comparer aussi les 148 octets des deux bras à 512 pour distinguer même survie et même état final. Aucune extrapolation au-delà de 512.

## Témoins

Exiger deux flux C99 identiques. Vérifier les 148 octets de départ et N contre l'archive, l'identité des 147 autres octets après fixation, les mesures communes des bras à énergie d'origine et les transitions locales 22 et 23 par calcul entier. Vérifier chaque trajectoire par rejeu depuis la fin de la préparation, en appliquant l'intervention au même instant. PyBoy à phase fixe sur N et état de départ pour la première observation de chaque énergie d'origine dans chaque lot représenté. Arrêter sur divergence des contrôles. Banc hôte uniquement, sans changement du noyau, de la ROM, de l'oubli ou des seuils.
