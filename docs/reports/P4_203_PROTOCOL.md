# P4 · divergence entre 203 et 204 · préenregistrement

Branche `exp/extinction-cellulaire`, base `6b653e2`. Étude d'un cas sélectionné dans la [grille mobile](P4_MOBILE.md), graine 764001, préparation P4, délai 1. La survie avec 203 et l'extinction avec 204 sont connues. L'objectif est de dater et expliquer les divergences, sans estimation de fréquence ni nouvelle sélection. SHA-256 décompressé du premier lot `725d4d2971a1162029847ac8b92f84b84c4e5e01ebcfe2dd60a384fe71baffba`.

## Comparaison fixée

Restaurer pour chaque bras les mêmes 148 octets après 256 + 4 + 15 mises à jour. Au tick relatif 16 uniquement, remplacer les deux lectures de la cellule 0 par (203,203) ou (204,204). Conserver les états voisins. Reprendre les lectures naturelles dès 17. Suivre les deux bras jusqu'à 512 inclus même après extinction, définie par signal et énergie simultanément nuls. Conserver N sans substitution comme témoin.

À chaque tick de 16 à 512, relever signaux lus, diffusion, charge, énergie, absorption, coût basal et d'activité, ressource, poids et signal produit pour la cellule 0. Dater le premier écart de chaque mesure, la première différence d'état de chacune des 16 cellules, le premier retour différent des voisins après 16 et les éventuelles réunions des états. Compter par tick les cellules et octets distincts, vérifier aussi entrées, prédicteur et générateur. Comparer les bilans énergétiques cumulés depuis 16 jusqu'à la première extinction et à 512. Distinguer une chronologie vérifiée de la nécessité causale d'une étape intermédiaire. Aucune autre intervention.

## Contrôles

Deux flux C99 identiques. Vérifier l'état après 15, le signal à 16 et les dates d'extinction contre l'archive. Imposer les lectures propres de N comme contrôle. Vérifier chaque bras par rejeu depuis la fin de la préparation, état complet, entrées et absorptions à chaque tick. Recalcul entier des transitions des 16 cellules sous Python. Vérifier N et l'état de départ sous PyBoy à phase fixe. Arrêt sur divergence de contrôle. Interventions sur le banc hôte uniquement. Aucun changement de noyau, de ROM, d'oubli ou de seuil.
