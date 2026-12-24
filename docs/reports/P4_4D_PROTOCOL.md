# P4 · Charge critique et diffusion, préenregistrement

Base `01e77da`. Prolonger [107–108](P4_D16_UNIT.md) sur 64 nouvelles
graines consécutives 777001–777064, sans sélection sur les issues.
Test principal au délai d = 16, extension séparée à 12, 14, 18 et 20
pour faire varier la diffusion. Même préparation P4, impulsion unique
à d, énergie de 0 fixée à 3 ou 4 juste après d. Après d+4, conserver
l’état complet et remplacer uniquement la charge de 0 par chacun
des entiers 0 à 255. Aucune autre intervention jusqu’à 512 inclus.

## Deux hypothèses distinctes

Calculer D avant d+5 par division entière de
`(gauche × poids + droite × (64 − poids) + 64 × signal) / 128`.
Pour chaque charge q, prédire un signal positif à d+5 puis, séparément,
une survie jusqu’à 512 si et seulement si q < 4D. Extinction au premier
zéro simultané du signal et de l’énergie après la coupe. Relever les
reprises après extinction et les premières absorptions. Contrôler aussi
la prédiction sur la charge d’origine sans modification.

Exiger l’accord sur les 256 valeurs pour valider chaque frontière,
sans supposer la monotonie. Compter faux positifs, faux négatifs,
inversions, première charge d’échec et profils constants, par délai,
énergie et D. Isoler les deux charges 4D−1 et 4D quand représentables.
Un contre-exemple suffit à rejeter la règle stricte correspondante.
Si D ne varie pas, le transfert entre diffusions reste indécis.

Publier la grille entière et distinguer le domaine de l’essai précédent
(signal nul après d+4, entrée nulle à d+5, énergie disponible de 1 à 7
après absorption et coût basal, cellule encore viable à la coupe)
des autres états. Signaler toute extinction antérieure à la coupe.
Ne pas confondre frontière arithmétique immédiate et issue durable.
Les charges et les délais d’une graine sont appariés.

## Contrôles

Deux flux C99 concordants, intégrité des 147 octets, rejeu continu à
charge originale, recalcul indépendant du premier signal pour toute la
grille. Parité PyBoy des témoins naturels aux cinq délais sur les graines
777001, 777017, 777033, 777049. Suspendre les conclusions en cas de
désaccord technique. Banc seul, noyau, ROM, oubli et seuils inchangés.
