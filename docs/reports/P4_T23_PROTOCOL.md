# P4 · les deux exceptions au tick 23 · préenregistrement

Branche `exp/extinction-cellulaire`, base `f833c0a`. Reprendre exclusivement les deux exceptions de [P4 énergie](P4_ENERGY.md), graines 762104 et 762873, délai 10. Archive native décompressée SHA-256 `f76a2824b23ba5e022df4a2e2016e7df5993bbef0b3eaee0fd6c625f07744b8a`. Étude causale sur ces deux cas sélectionnés, sans nouvelle graine.

## Intervention

Reconstituer l'antécédent commun à chaque paire de bras. Rejouer N après P4 jusqu'à 21 inclus, fixer l'énergie de la cellule 0 à 5 avant la mise à jour 22 et lui donner les lectures (53,53) pour cette seule mise à jour, comme dans le bras précédent. Sauvegarder les 148 octets après 22. Avant chacun des deux essais, restaurer cet état complet sans retoucher l'énergie. À la mise à jour relative 23 uniquement, imposer à la cellule 0 les deux lectures (49,49) ou (50,50). Ne pas écrire dans les cellules voisines. Lectures naturelles dès 24 et suivi jusqu'à 512 inclus, même après extinction.

## Critère et contrôles

Hypothèse stricte pour chaque graine, extinction au tick 24 avec 49, reprise d'absorption au tick 24 et absence d'extinction jusqu'à 512 avec 50. Une seule exception suffit à la réfuter. Distinguer une reprise transitoire et la survie à horizon fixé. Publier chaque issue, première extinction (signal et énergie simultanément nuls), première absorption depuis 23, signal, énergie et absorption aux ticks 22 à 25 et 512. Date nulle si événement absent.

Exiger deux flux natifs C99 concordants. Vérifier l'état N après 21, les mesures communes et l'état final du témoin historique. Vérifier que les lectures naturelles à 23 sont (49,49) et que les forcer reproduit le bras historique à chaque tick. Vérifier les deux bras par rejeu depuis la fin de la préparation, les transitions locales 23 et 24 par calcul entier et les deux trajectoires intactes sous PyBoy à phase fixe. Arrêt sur divergence de contrôle. Interventions sur le banc hôte uniquement, sans changement du noyau, de la ROM, de l'oubli ou des seuils.
