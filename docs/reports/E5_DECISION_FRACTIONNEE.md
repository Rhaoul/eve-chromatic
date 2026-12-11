# E5 — Une décision C99 répartie sur 256 ticks

## Plan avant mesure

Reprendre l’[essai fixe](E5_FENETRE_3072.md#parité-du-c99-et-mesure-sm83) au commit `fc3ed1c`. Conserver la graine 1 473, la copie faible au délai 6, les 4 096 mises à jour d’apprentissage, les 256 réponses d’évaluation, les seuils et le format canonique. Le banc fractionne l’apprentissage en 256 appels de 16 mises à jour. Le premier initialise les tables et le dernier choisit le délai et décide de l’abstention. L’état d’apprentissage persiste entre appels.

- Comparer chaque sortie de tranche C99 native à l’état JavaScript au tick d’apprentissage correspondant. Comparer aussi la décision et chaque somme d’évaluation avec le même encodage. En émulation, vérifier les états de tranche et la décision finale.
- En mode CGB à vitesse normale, lancer une tranche toutes les six trames sur un binaire de banc indépendant. Garder les interruptions VBlank actives. Mesurer chaque coût de l’entrée de la fonction au retour à l’appelant et la latence du premier appel à la décision et à sa publication. Consigner les intervalles réels entre appels et le pire coût sur les 256 tranches. Comparer au budget de six trames, soit 421 344 T-cycles, et préciser les travaux hors mesure.

Ce résultat porte sur un seul cas et un ordonnancement de banc. Les entrées restent en ROM de banc. Le noyau et la ROM E0 restent indépendants de ce travail.
