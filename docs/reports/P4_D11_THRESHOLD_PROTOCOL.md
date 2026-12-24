# P4 · énergies intermédiaires après 14, préenregistrement

Base `d865fd4`. Les 78 graines et les deux états B33 et B34 après
le tick 14 sont ceux de [P4_D11_ENERGY](P4_D11_ENERGY.md). Conserver
l’ordre et tous les cas, y compris 774052 et 774117. Empreinte SHA-256
décompressée des témoins à 18 et 22
`9cb61af7638593a4e3d2cd9f8cd200905773ae9e7b7ea0f6f8526e2a8406ae3d`.

## Intervention

Pour chaque base, fixer une seule fois après 14 l’énergie de la cellule
0 à 19, 20 ou 21. Conserver les 147 autres octets, sans compensation de
réserve. Rejouer aussi 18 et 22 comme témoins. Reprendre la boucle
naturelle de 15 à 512 inclus même après extinction, soit 468 essais
nouveaux et 312 témoins. Les bases diffèrent par la lecture substituée
à 13 et ses conséquences, sans nouvelle substitution après la coupe.

## Hypothèses et mesures

À 19 unités, neuf coûts basaux de deux laisseraient une unité à 23.
Prévision stricte pour chaque graine et base, extinction à 23 sous 18,
signal positif à 23, première absorption à 24 et survie à 512 pour
chacune des énergies 19 à 22. Une reprise ne garantit pas la survie.
Compter séparément les échecs immédiats et tardifs, les profils non
monotones et les désaccords de date ou d’issue entre bases à énergie
égale. Extinction = premier zéro simultané du signal et de l’énergie
après mise à jour. Signaler toute réactivation ultérieure.

Donner le minimum testé qui permet la survie à 512 par graine et base,
sans inférer une borne hors de 18–22. Relever les lectures, le signal,
l’absorption et l’énergie à 22–24, l’état final et les exceptions par
graine. À énergie égale comparer les trajectoires centrales et complètes
entre bases (premier et dernier écart, égalité à 512).

## Contrôles

Deux flux C99 identiques, restauration vérifiée contre le rejeu continu
depuis P4, contrôle des 147 octets et des 312 trajectoires historiques,
recalcul entier des 16 cellules, recomptage des résultats. PyBoy à phase
fixe sur N intacte pour 774052, 774117, 774001 et 774128. Suspendre
l’interprétation si un contrôle échoue. Banc hôte uniquement. Noyau,
ROM, oubli et seuils inchangés.
