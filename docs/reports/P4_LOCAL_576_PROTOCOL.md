# P4 · Charge et réserve de 8 après 576, préenregistrement

Base `bd9b712`. Quatre paires de [P4_LATENT](P4_LATENT.md), graine
779041, délais 1 et 3, masques A = 7 et 11, cible B = 15. Restaurer
les deux trajectoires libres après le tick 576 depuis l’archive.
Aucune sélection supplémentaire. Ces paires sont apparentées.

## Croisement

Dans chaque sens, repartir de la coupe originale. Conserver les
deux octets, prendre chez le donneur la charge de 8 seule (Q, octet
33), sa réserve locale du milieu seule (R, octet 72), ou les deux
(QR). Les valeurs attendues (Q, R) sont (214, 9) dans A et (215, 8)
dans B. L’énergie interne reste celle du receveur. Ajouter un témoin
d’échange complet. Pour chaque branche suivre deux copies, libre et
sondée par +1 en 8 au seul tick 577, jusqu’à 1088 inclus. Même tirage
endogène, aucun nouvel appui.

## Décision

Comparer les réponses signées avec sonde moins sans sonde. Critère
principal, transfert exact du bit (signal ≥ 84) au tick 592 dans
les deux sens. Prévision stricte à éprouver, QR suffit aux quatre
paires. Tester aussi Q et R séparément, documenter réponses propres
au receveur et réponses nouvelles. Sur les 512 ticks comparer les
séries complètes du bit et du signal entier aux deux références,
dater le premier écart au donneur. Publier les signaux libres et
sondés à 592, l’absorption et l’état local à 577. Mesurer par
receveur l’interaction QR − Q − R + témoin sur chaque réponse à 592
et le nombre de ticks où elle est non nulle. L’égalité d’un bit
isolé ne suffit pas à prouver le transfert de toute la trajectoire.

Contrôles bloquants, double flux C99, intégrité des octets, tirages
alignés, reproduction des signaux archivés libres et sondés, échange
complet, recalcul entier des cellules à chaque tick. Banc seul,
noyau, ROM, oubli et seuils inchangés.
