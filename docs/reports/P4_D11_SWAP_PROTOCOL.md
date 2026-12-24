# P4 · lectures 33 et 34 au tick 13, préenregistrement

Base `8c9e9ab`. Reprendre sans exclusion les 78 trajectoires de
[P4_D11](P4_D11.md), délai 11. SHA-256 de l’archive décompressée
`8e88f32285452857f246bae5149e6f9877713b490c2fa6c00bda19cdb84a8877`.

## Intervention appariée

Pour chaque graine, restaurer les mêmes 148 octets après le tick relatif
12 pour trois bras. N conserve la boucle intacte. Les deux autres imposent
les lectures (33,33) ou (34,34) à la seule cellule 0 durant la mise à jour
13. Ne modifier ni les voisins, ni les poids, ni les réserves. Reprendre
les lectures naturelles dès 14. Suivre les 234 trajectoires jusqu’à 512
inclus, même après extinction.

## Critères gelés

Prévision stricte pour chaque état, extinction de 0 à 23 sous 33 et
survie à 512 sous 34. Extinction = premier tick après mise à jour avec
signal et énergie nuls ensemble. Compter les quatre profils de survie,
les extinctions provoquées et évitées face à N, leurs dates, les reprises
après extinction et toutes les exceptions par graine. Distinguer les
lectures naturelles 32, 33 et 34. Rapporter séparément les deux
survivantes naturelles 774052 et 774117.

Prévision intermédiaire, seul le signal central diffère dans les sorties
après 13 (0 contre 1), puis absorption 0 contre 4 à 14 et énergie 18
contre 22. Relever les lectures, signaux et énergies à 22–24, l’état
central final, et la première différence ou l’égalité complète avec N.
Distinguer une validation du mécanisme immédiat et une inversion durable
de l’issue. Aucune extrapolation à une grille indépendante.

## Contrôles

Exiger deux flux natifs C99 identiques, reconstruction de la coupe depuis
P4 et rejeu sans restauration, identité intégrale de N avec l’archive,
recalcul entier des 16 cellules à chaque tick, recomptage des résultats.
Contrôle PyBoy à phase fixe de N sur 774052, 774117, 774001 et 774128.
Suspendre l’interprétation si un contrôle échoue. Substitutions sur banc
hôte uniquement. Noyau, ROM, oubli et seuils inchangés.
