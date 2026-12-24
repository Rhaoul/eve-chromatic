# P4 · Reprise et trace après une entrée omise, préenregistrement

Base `119e339`. Analyse secondaire des [silences spontanés](P4_NATURAL_DROPS.md).
Question inspirée par le retour A–B–A′. Quand le signal redevient
positif après une perturbation, la trajectoire rejoint-elle celle du
témoin ? Une divergence déterministe ne suffit pas à établir un
apprentissage.

## Paire par épisode

Inclure les 856 épisodes de 8 avec baisse nette et reprise après
réception et les 28 témoins sans appui supplémentaire, une fois par
épisode, indépendamment du nombre de coupes. Geler la sélection
avant d’examiner l’entrée de reprise. Restaurer les 148 octets
précédant le premier signal positif t. Dans le banc, omettre uniquement
l’entrée endogène en 8 à t. Consommer le même tirage et reprendre
ensuite la boucle intacte jusqu’à 512. Aucun ajustement d’énergie,
de charge, d’oubli ou de signal. Si l’entrée était nulle, garder la
paire comme contrôle négatif. Rejouer chaque témoin intact intégralement.

## Critères

Distinguer reprise immédiate maintenue, retard en ticks, extinction,
absence de retour à 512. Relever les écarts de franchissement du seuil
d’émission existant (84) à t et jusqu’à 512. Aux horizons t+16,
t+64 et 512, comparer les quatre octets de 8, les 64 de l’anneau et
l’état complet. Dénominateurs limités aux horizons disponibles. Dater
la première réunion complète, vérifier son maintien. Compter aussi
les retours de signal suivis d’une divergence à t+64 et le nombre
de graines. Détailler séparément les témoins d = 0. Signaler toute
absence de contrôle négatif, toute reprise sans entrée et toute
absence de trace. Ne pas traiter les délais comme indépendants.

Contrôles bloquants, double exécution C99, rejeu intact identique
aux archives à chaque tick, tirages alignés, même état avant la
transition. Aucun changement de ROM, noyau, oubli ou seuil.
