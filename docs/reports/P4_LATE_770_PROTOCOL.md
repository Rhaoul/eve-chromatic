# P4 · Deux échanges à 665, suivi à 770, préenregistrement

Base `2f2d26b`, [localisation de la trace](P4_LATE_665.md).
SHA-256 du flux décompressé
`225701125e68811e93bafbb2f18b69b82d769155806fb91cb33649a429796a7e`.
Graine 779041, délais 1 et 3, X5 initial fixé à 69 puis 70 après
626. L et H désignent les énergies initiales de 5, 163 et 164.
Depuis des copies fraîches après 665, transférer une fois E5 + Q5
puis séparément E5 + Q6 du donneur au receveur, dans les deux sens.
E désigne l’énergie et Q la charge. Témoins intacts et E5 seul.
Garder les 146 autres octets du receveur dans chaque double échange.
Les charges déjà égales à X5 initial 69 sont des copies sans effet.
Aucun autre apport, de 666 à 770 inclus.

## Critères gelés

Reconstruire les 34 dates discordantes de X8 à partir des témoins
de [P4_X5_626](P4_X5_626.md). Tester séparément pour chaque échange
si X8 suit exactement le donneur aux 34 dates dans les deux sens.
Un échec réfute le transfert intégral. Compter succès réciproques
aux mêmes dates, unilatéraux, retours au receveur et valeurs tierces.
Relever les écarts nouveaux aux 71 autres ticks, en séparant
666–708 et 709–770. Comparer directement les deux séries de X8,
dater les premier et dernier désaccords, mesurer leur nombre et
leur amplitude maximale. Vérifier le bit au seuil 84, l’identité
des séries au donneur et les distances en octets au donneur et entre
échanges. Distinguer égalité de signal et réunion des états complets.
L’égalité à 709 est déjà connue.

Deux exécutions natives concordantes, restauration et champs vérifiés,
tirages et entrées contrôlés, parité avec les témoins intacts jusqu’à
770 et les trajectoires précédentes jusqu’à 709. Recalcul entier des
16 cellules. Suspendre les conclusions en cas d’échec technique.
Une graine, sans généralisation. Banc seul, noyau, ROM, oubli et
seuils préservés.
