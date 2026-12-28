# P4 · Signal de 5 après 626, préenregistrement

Base `8fe098f`, [banc précédent](P4_ENERGY_625.md), SHA-256
du flux décompressé `12a956e8f396e194067dcd0fc0f7f56db47383bd57e8ed81147a214057d7d83c`.
Graine 779041, délais 1 et 3, états dédupliqués. L et H sont les
témoins intacts issus des réserves 63 et 64 après 612, entrée 255
en 5 de 613 à 625. Après 626, sur copies fraîches, transférer
seulement X5 (octet 20) de H vers L puis de L vers H. Garder les
147 autres octets du receveur dont son énergie de 5. Rejouer les
témoins. Aucune autre intervention, suivi de 627 à 1132 inclus.

## Critères

Tester séparément le transfert réciproque de X8 à 632, puis celui
des 49 écarts (égalité exacte à la valeur du donneur aux ticks où
les témoins divergent). Un seul échec réfute le critère correspondant.
Reconstituer les 49 dates par délai depuis les témoins. Distinguer
donneur, receveur et valeur tierce sur ces dates. Compter aussi
les dates transférées dans les deux sens simultanément. Sur les
457 autres ticks, relever les nouveaux écarts. Comparer les séries
entières, premier et dernier écarts, maximum absolu et bit de 8
(seuil 84). Dater les divergences de X5 à X8, et suivre la distance
en octets aux deux témoins dès la coupe. Si seule l’énergie résiduelle
distingue la copie du donneur, comparer aussi X8 à signal initial
fixé entre les deux niveaux d’énergie. Conserver les échecs.

Deux flux C99 concordants, octet changé, restauration, entrées,
tirages, contrôle des témoins contre les archives, recalcul des
16 cellules. Suspendre les conclusions en cas d’échec technique.
Une graine, aucun seuil ajusté. Banc seul, noyau, ROM et oubli
inchangés.
