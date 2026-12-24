# P4 · Croisement du deuxième rang, préenregistrement

Base `b42f0fe`, graine 779041, délais 1 et 3 de
[P4_CHARGE_TRANSFER](P4_CHARGE_TRANSFER.md). Flux décompressé
`0e929f57e2f1b9f408cd5f1dec0a9ccba6b6aeb5dfddb80ccc3add97838e85eb`.

Après 150, transférer 7 et 9 intégralement, I vers O et O vers I.
Croiser les charges Q, signaux X et énergies E de 6 et 10 en gardant
les autres octets du receveur. Test principal avec les deux charges
transférées, puis X seuls en plus, E seules en plus et X et E en
plus. Témoins sans ces charges et croisement exhaustif des six champs
binaires (chacun reçu ou conservé, 64 masques) pour distinguer les
côtés. Chaque branche repart de la coupe, avec ou sans +64 en 8
au seul tick 151. Suivre jusqu’à 512.

Comparer les réponses signées avec moins sans sonde au donneur sans
échange et à la référence R2 des deux rangs complets. Critère principal,
égalité exacte du bit (seuil 84) sur 151–214 dans les deux sens.
Signaler aussi chaque sens, le signal entier, les résultats sur
151–512, les premiers écarts à R2, les valeurs à 174 et 196 et les
ensembles minimaux par inclusion. Distinguer une coïncidence du bit
d’une reproduction du signal. Aucun crédit de réplication indépendante
pour les deux délais. Double flux C99, contrôle des octets, entrées,
tirages et reproduction des témoins historiques R1, Q6, Q10, Q6+10
et R2. Suspendre les conclusions si un contrôle échoue. Banc seul,
noyau, ROM, oubli et seuils inchangés.
