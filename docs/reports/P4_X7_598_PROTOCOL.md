# P4 · Rétablissement de X7 après 598, préenregistrement

Base `0eda096`, [interventions signées](P4_RELAY_597.md), SHA-256
du flux décompressé `14b9ab70129d73c7d9c897e41dac0fc857299300de6edff2c341a02b9613bfce`.
Graine 779041, délais 1 et 3, masques 7 et 11. Reprendre uniquement
le receveur 29 depuis 31 (fix), Q6 et Q7 transférées après 597,
X7+ et X7− séparément. La sonde historique est +1 en 8 à 577.

Après le calcul de 598, remettre une fois X7 à 83 dans les deux
trajectoires libres qui atteignaient 84. Conserver les 147 autres
octets, notamment X6, et laisser évoluer jusqu’à 601 inclus.
Comparer au rejeu intact avec la même copie sondée. En complément,
appliquer aussi 83 à la copie sondée et publier les quatre appariements
(sans intervention, libre seule, sondée seule, les deux). Distinguer
un écrasement d’une valeur différente d’une copie sans effet.

Hypothèse principale, la correction libre suffit pour chaque signe
et chaque paire à rétablir à 601 la réponse de 31 (X8 sondé moins
libre = −1, contre 0 avant correction). Un échec réfute la suffisance
commune. Distinguer l’égalité des niveaux bruts 24 et 23 de celle
de leur différence. Détailler les termes entiers et les signaux de
6, 7 et 8 jusqu’à 601, conserver les échecs et les réponses tierces.
Aucun test de nécessité ni de réciprocité.

Deux flux natifs identiques, restauration, contrôle des octets,
tirages et témoins intacts identiques aux archives, recalcul entier
des 16 cellules à chaque tick. Suspendre les conclusions en cas
d’échec technique. Quatre paires apparentées, une graine. Banc seul,
noyau, ROM, oubli et seuils inchangés.
