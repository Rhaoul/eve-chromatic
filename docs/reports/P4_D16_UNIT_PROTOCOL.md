# P4 · frontière 107–108 après 20, préenregistrement

Base `3f5ebb8`. Conserver les douze graines et les deux états par
graine de [P4_D16_CHARGE](P4_D16_CHARGE.md). SHA-256 décompressé de
l’archive des échanges
`36edc41959893f988175638184eff351ef704d8ac77bd01877b1274ff6d61e27`.

## Test apparié

B3 et B4 désignent les trajectoires obtenues en fixant l’énergie
centrale à 3 ou 4 après 16, délai 16. Restaurer chaque état après
20 et fixer une seule fois la charge de la cellule 0 à 107 ou 108.
Les 147 autres octets restent ceux du receveur. Les deux états de
départ de chaque paire ne diffèrent donc que d’une unité de charge.
Aucune intervention de 21 à 512 inclus, même après extinction.

À chaque graine, l’échange précédent fournit déjà 107 ou 108 dans
les deux bases. Distinguer les 24 reproductions et les 24 combinaisons
nouvelles. Pour ces dernières, comparer aussi au bras antérieur de
même quotient entier (106 pour 107, 109 pour 108).

## Critères gelés

Prévision immédiate dans chacune des 24 paires, diffusion 27 à 21,
signal 1 sous 107 et 0 sous 108, puis absorption 4 contre 0 à 22.
Prévision durable séparée, aucune extinction sous 107 et extinction
à 22 sous 108 (premier zéro simultané de signal et énergie après mise
à jour). Compter inversions et échecs par base et graine, reprises
après extinction et absorptions suivies d’extinction. Comparer les
quatre champs centraux entre bases à charge égale, première et dernière
différence et égalité à 512. Relever les dates, les calculs centraux
par tick et l’état final. Une seule exception réfute le profil strict
correspondant. Pas d’extrapolation hors de la cohorte.

## Contrôles

Deux flux C99 concordants, vérification des 147 octets, rejeu continu
depuis P4 et restauration, égalité intégrale des 24 bras historiques,
recalcul entier des 16 cellules, recomptage des issues. PyBoy à phase
fixe sur les douze références intactes N. Suspendre l’interprétation
si un contrôle échoue. Banc seul, noyau, ROM, oubli et seuils inchangés.
