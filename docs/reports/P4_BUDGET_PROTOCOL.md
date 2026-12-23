# P4 · bilan énergétique des cellules 0, 1 et 15, préenregistrement

Base `9f8fb74`, suite de [P4_MIRROR](P4_MIRROR.md). L’avance énergétique
des voisines est-elle déjà acquise au terme de la préparation ou se
construit-elle surtout pendant l’épuisement de 0 ?

## Grille et découpage

128 nouvelles graines 769001 à 769128. Départ à froid, préparation P4
comptée une fois par graine. Découper les mises à jour absolues en
1–244 (avant la première entrée en 0), 245–256 (train reçu), 257
(interruption), 258–260 (début de la dose reçue). Relever aussi le total
1–260. Le dernier appui est reçu au tick relatif 1. Depuis cet état,
32 délais d’une impulsion unique (reçue à d+1), boucle N intacte,
ticks relatifs 1–23, 24–512 et total 1–512. Garder les extinctions et
les préfixes partagés. Aucune intervention sur les états ou les lectures.

## Mesures et prévisions

Pour chaque cellule et chaque tick, enregistrer absorption U, coût basal
B, coût d’activité A et énergie finale E. Vérifier E’ = E + U − B − A.
Publier les sommes par fenêtre, cellule et essai, les énergies initiales
et finales et les écarts appariés. Pour D = E1 − E0, décomposer la variation
en U1 − U0, B0 − B1 et A0 − A1. Contrôler 15 séparément. Prévoir égalité
exacte des deux voisines à chaque tick. Rapporter les exceptions.

Prévisions réfutables : D strictement positif à 260 pour chaque graine,
économie d’activité cumulée supérieure au gain d’absorption cumulé
en préparation (comparaison des contributions signées sur les 128 graines).
Pour chaque extinction de 0 (premier zéro simultané du signal et de
l’énergie), arrêter aussi un bilan au tick d’extinction inclus. Prévoir
D à 260 supérieur à la variation de D entre 260 et l’extinction dans
la majorité stricte de ces essais. Compter gains, égalités et pertes
face à ce critère. En l’absence d’extinctions, laisser ce test indécis.
Distinguer les trajectoires avec et sans extinction à 512, notamment
au tick 23. Ces groupes sont descriptifs. Les coûts après extinction
ne renseignent pas sur son déclenchement.

## Contrôles

Deux flux C99 identiques, préparation et référence N historiques,
recomptage des bilans depuis les traces, contrôle PyBoy à phase fixe
des graines 769001, 769033, 769065 et 769097 aux délais 1, 10, 22 et 32.
Suspendre l’interprétation si un contrôle échoue. Banc seul, noyau,
ROM, oubli et seuils inchangés.
