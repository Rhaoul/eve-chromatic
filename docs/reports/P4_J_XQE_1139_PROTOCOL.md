# P4 · Croisement X4, Q4, E4 sur J, préenregistrement

Base dbbd395, [essai X4 seule](P4_X4_1139.md). Graine 779041,
délai 3, X5 initial 70, L → H, état J (Q3 = 26, Q4 = 54 après
1132). Restaurer les deux états après 1139, issus de 255 × 6 et
255 × 7. Copier du donneur opposé en cellule 4 les champs suivants
dans les deux sens, aucun, X, Q, E, XQ, XE, QE, XQE. Garder tous
les autres octets du receveur. Identifier les éventuels doublons.
Aucune autre intervention, boucle intacte de 1140 à 1644 inclus.

Les deux témoins donnent X8 = 83 à 1491 et X seul donne 84.
Critère principal, retrouver un bit nul (X8 < 84) en ajoutant Q,
E ou les deux à X, dans chaque sens puis dans les deux. Identifier
les compléments minimaux par inclusion. Distinguer égalité exacte
à 83 et simple suppression de la bascule. Tester aussi Q, E et QE
sans X. Comparer X8 et le bit sur les 505 ticks à chaque témoin
intact, dénombrer et dater les écarts et signaler toute autre
bascule. Vérifier si XQE reconstruit le donneur sur 148 octets.

Contrôler les empreintes des archives, les champs échangés, deux
exécutions natives identiques, les témoins intacts et X seul contre
les archives, les tirages, l’entrée en 4 et les 16 transitions par
tick. Suspendre en cas d’échec technique. Une configuration choisie
pour son résultat, aucune généralisation. Banc seul, noyau, ROM,
oubli et seuils préservés.
