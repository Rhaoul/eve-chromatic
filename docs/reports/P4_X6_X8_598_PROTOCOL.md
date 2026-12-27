# P4 · Croisement X6 × X8 après 598, préenregistrement

Base `aeabcea`, [rétablissement de X7](P4_X7_598.md), flux décompressé
`7e9c8b1e5ec5052903bfd2cc6b2b466d500dbe123c5c91a1fa3f733fc03d9fc9`.
Graine 779041, délais 1 et 3, masques 7 et 11. Reprendre les deux
états libres du receveur 29 après X7+ et X7− à 597 et correction
de X7 à 83 après 598. Pour chacun, sur copies fraîches, croiser
X6 ∈ {70,71} et X8 ∈ {41,42} au même instant après 598. Ne modifier
aucun autre octet. Ne rien maintenir ensuite. Suivre 599 à 601
inclus avec la copie sondée historique intacte (+1 en 8 à 577).

La formule de diffusion en 7 prédit X7 à 599 égal à 62 pour X8 = 41
et 63 pour X8 = 42 indépendamment de X6. Tester séparément si X8 = 42
suffit et est nécessaire dans cette grille à la réponse −1 à 601
(X8 sondé moins libre, cible brute 24 libre et 23 sondé). Un seul
contre-exemple réfute la prévision correspondante. Conserver les
autres réponses. Calculer les effets simples de chaque hausse d’une
unité à autre facteur fixé et l’interaction par différence des effets
sur ces deux critères. Distinguer même réponse et identité des états
complets à facteurs fixés. Publier les signaux de 6 à 9, les termes
entiers et les échecs.

Deux flux C99 concordants, octets et restaurations vérifiés, tirages
identiques, recalcul des 16 cellules, parité avec les trajectoires
libres corrigées non déplacées et les copies sondées. Suspendre les
conclusions en cas d’échec technique. Quatre paires apparentées,
aucune inférence hors grille. Banc seul, noyau, ROM, oubli et seuils
inchangés.
