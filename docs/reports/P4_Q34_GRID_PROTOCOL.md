# P4 · Q3 et Q4 sur les 160 stimulations, préenregistrement

Base 1bb6387. Reprendre [la grille](P4_CELL4_1133_PROTOCOL.md) et
[les échanges](P4_Q34_1491_PROTOCOL.md) sur 779041, délai 3, X5
initial 70, L → H. Après 1132, A (26,55) et B (24,54) ne diffèrent
que par Q3 et Q4. Les deux hybrides (24,55) et (26,54) représentent
chacun un échange de Q3 dans un sens et de Q4 dans l’autre.
L’échange double reconstruit l’autre témoin. Vérifier ces identités
sur 148 octets puis exécuter les quatre états distincts par condition.

Entrée en 4 dès 1133, amplitudes 1, 4, 8, 16, 32, 48, 64, 96,
128, 255 et durées 1 à 16 ticks, boucle intacte jusqu’à 1644.
Ajouter le témoin sans stimulation hors décompte.

Critère strict pour Q4 seule, chaque hybride doit reproduire X8
du témoin de même Q4 sur les 512 ticks, pour les deux niveaux de
Q4 et les 160 conditions. Tester séparément le bit (X8 ≥ 84).
Recompter les 57 séparations historiques, dont 45 avec bascule
uniquement à 1491 et 12 sous le seuil de détection du bit, et les
103 égalités. Sur ces 103, chercher aussi un effet masqué de Q3,
même si les deux hybrides coïncident entre eux. Une égalité entre
témoins ne prouve aucun transfert. Inverser le critère pour Q3
seule sur les cas discriminants. Compter les interactions non nulles
X(26,55) − X(24,55) − X(26,54) + X(24,54) par tick et stimulus,
dater les exceptions et contrôler secondairement X4 et X5.

Contrôler les archives, le cas 4 × 1, les préfixes, les tirages,
les entrées en 4, la répétition native et les transitions des 16
cellules. Suspendre en cas d’échec technique. Une paire, grille
connue, aucun test de généralisation à de nouvelles graines.
Banc seul, noyau, ROM, oubli et seuils préservés.
