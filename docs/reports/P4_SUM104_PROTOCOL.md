# P4 · compensation à somme 104 · préenregistrement

Branche `exp/extinction-cellulaire`, base `347c1c6`. Les lectures (53,51) et (51,53) reproduisent-elles l'effet de (52,52) au seul tick relatif 23, jusqu'à 512 inclus ?

## États et intervention

Conserver les quatre états distincts des [échanges de poids](P4_WEIGHTS.md), sans compter deux fois les copies complémentaires. Graine 764001, P4, délai 1. Prendre les témoins 203 et 204 et les copies simples G et D sur 203. Source décompressée SHA-256 `89bfdc92502a97dd7a47446be35e583632ed72b22e13063b3e29d821c7fd36e3`. Garder l'antécédent propre à chaque état (lecture au tick 16 et éventuel échange après 19).

Après la mise à jour 22, restaurer les mêmes 148 octets pour chaque essai d'un état. Tester un témoin sans intervention supplémentaire, puis les lectures gauche et droite (53,51), (51,53) et (52,52) par la cellule 0 à 23 uniquement. Aucune écriture dans les voisins. Reprise naturelle dès 24 sans correction ultérieure. Suivi des 16 trajectoires jusqu'à 512, même après extinction.

## Critères et contrôles

Hypothèse stricte par état de départ, les trois couples donnent la même trajectoire complète à chaque tick de 23 à 512, réactivent le signal à 23, permettent une absorption à 24 et maintiennent la cellule en vie à 512. La pondération équilibrée et l'écart de deux unités au plus font attendre une même diffusion sans modification du poids. Distinguer égalité entre couples pour un même état et égalité entre états de départ. Publier chaque échec, première divergence éventuelle, première extinction (signal et énergie simultanément nuls), première absorption depuis 23, signal et énergie à 512. Distinguer les extinctions évitées des témoins survivant déjà.

Vérifier deux flux natifs C99, les états initiaux, les témoins contre les archives, le rejeu de chaque bras depuis la fin de la préparation et le calcul entier des transitions des 16 cellules. Vérifier la trajectoire intacte N sous PyBoy à phase fixe. Arrêt sur divergence des contrôles. Cas unique, interventions sur le banc hôte seulement, sans modification du noyau, de la ROM, de l'oubli ou des seuils.
