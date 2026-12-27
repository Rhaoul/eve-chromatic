# P4 · X7 seul après 600, préenregistrement

Base `d20f6a7`, [banc précédent](P4_X6_599.md), SHA-256 décompressé
`e614a72300b9e448c5969bc933ca82ad299bb46c01b91a063f11a8c4cf1719ba`.
Graine 779041, délais 1 et 3, masques 7 et 11. Conserver X7+ et
X7− comme doublons de vérification. Partir des témoins libres
sans échange à 599, A = (70, 42) et B = (71, 42) après 598.

Après 600, depuis deux copies fraîches, transférer uniquement
X7 du donneur au receveur (B → A, 57 → 58 et A → B, 58 → 57).
Conserver les 147 autres octets, notamment X6 = 70 en A et 71 en B.
Aucun maintien à 601. Rejouer les témoins libres et les copies
sondées intactes (+1 en 8 à 577).

Critère principal, la réponse à 601 (X8 sondé moins libre) suit le
donneur dans les deux sens sur toutes les paires, −1 en B → A et
0 en A → B. Un échec réfute ce transfert réciproque. Comparer les
niveaux bruts, la diffusion et la commande de 8. Distinguer une
réponse transférée d’une identité d’état. Relever les écarts des
148 octets au donneur avant et après intervention puis à 601.
Tester séparément si l’état demeure distinct à ces deux derniers
instants. Une réunion à 601 ne réfute pas le transfert de réponse.

Deux exécutions C99 concordantes, restauration, octet changé,
tirages, témoins conformes aux archives et recalcul des 16 cellules.
Suspendre les conclusions en cas d’échec technique. Quatre paires
apparentées sur une graine. Banc seul, noyau, ROM, oubli et seuils
inchangés.
