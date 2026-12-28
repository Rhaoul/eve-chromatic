# P4 · Le septième tick à 255, préenregistrement

Base d14f444. Analyse ciblée des [huit parcours déjà archivés](P4_Q34_GRID.md),
SHA-256 décompressé 9364334c935288be272ebba97d1262871fae47d62c85740ebca1c4b0741a0bd8.
Les issues de X8 sont connues. Sur 779041, délai 3, X5 initial 70,
L → H, comparer pour chaque état initial (Q3,Q4) A (26,55), H (24,55),
J (26,54), B (24,54) les entrées en 4 à 255 pendant six ou sept
ticks dès 1133. Vérifier le préfixe commun par état jusqu’à 1138,
puis rejouer depuis cette coupe sans autre intervention que le
septième tick dans la branche longue. Suivi de 1139 à 1644 inclus.

Pour chaque cellule et chaque champ signal X, charge Q et énergie E,
mesurer séparément l’écart brut entre durées pour chaque état et
les effets conditionnels signés des charges initiales au sein de
chaque durée. Pour Q3 prendre (A − H, J − B), pour Q4 (A − J, H − B).
L’interaction vaut A − H − J + B. Effet présent si au moins une
composante est non nulle. Critère principal, première date où le
vecteur signé change entre durées, par charge initiale et par champ,
toutes cellules ex æquo comprises. Distinguer apparition, disparition
et modification d’un effet présent dans les deux durées. Publier
aussi les dates extrêmes, nombres de ticks, absences et premier
passage direct de Q4 seule à six ticks à Q3 seule à sept ticks
pour un même champ au même instant. Vérifier X8 et le bit ≥ 84 à 1491.

Deux exécutions natives identiques, conformité exacte aux archives,
tirages et entrée en 4 contrôlés, recalcul des transitions entières.
Suspendre en cas d’échec technique. Aucun trajet causal unique
déduit de la chronologie. Une paire, deux durées sélectionnées.
Banc seul, noyau, ROM, oubli et seuils préservés.
