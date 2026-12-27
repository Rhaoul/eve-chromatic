# P4 · Échange isolé de X6 après 599, préenregistrement

Base `e1a9819`. Reprendre le [croisement après 598](P4_X6_X8_598.md),
flux décompressé `b88ae81b077da8d0c6dee5d635b57cf49c1dfd9b02ef5701b76b121f6300234b`.
Graine 779041, délais 1 et 3, masques 7 et 11, historiques X7+ et
X7− conservés comme doublons de vérification. X7 = 83 à la coupe
598. A et B désignent ici les trajectoires libres (X6, X8) = (70, 42)
et (71, 42) à cette coupe.

Après 599, copier une seule fois X6 de B vers A (77 → 78) puis
indépendamment de A vers B (78 → 77), depuis les originaux.
Conserver les 147 autres octets du receveur et sa copie sondée
historique (+1 en 8 à 577). Rejouer aussi les témoins intacts.
Laisser évoluer 600 et 601 sans autre substitution.

Hypothèse principale, la réponse à 601 (X8 sondé moins libre) suit
le donneur dans les deux sens, donc −1 en B → A et 0 en A → B.
Un seul échec réfute ce transfert réciproque sur le lot. Tester aussi
X7 à 600 (58 et 57 respectivement), les deux niveaux bruts à 601,
les termes entiers et les écarts sur les 148 octets face au donneur
avant et après substitution puis à chaque tick. Si les états sont
déjà identiques après échange, distinguer la reprise déterministe
du donneur d’un transfert entre états encore distincts.

Deux flux C99 concordants, octet changé, restauration, tirages,
identité des témoins avec les archives et recalcul des 16 cellules.
Suspendre les conclusions en cas d’échec technique. Quatre paires
apparentées sur une graine. Banc seul, noyau, ROM, oubli et seuils
inchangés.
