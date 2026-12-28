# P4 · Énergie de 5 après 625, préenregistrement

Base `c39ca1f`, [balayage des durées](P4_DURATION_613.md).
SHA-256 du flux décompressé
`35540ac8d8b29eff78592df13588fe926f934bfbf624ca825d0267733108aec5`.
Graine 779041, délais 1 et 3, mêmes états dédupliqués par délai.
Nommer L et H les copies aux réserves de 5 initialement 63 et 64
après 612. Entrée commune de 255 en 5 de 613 à 625 inclus.

Reprendre chaque état après le treizième tick de stimulation.
Transférer uniquement l’énergie de 5 (octet 22) de H vers L, puis
indépendamment de L vers H. Garder les 147 autres octets de chaque
receveur, y compris les réserves. Rejouer aussi les témoins intacts.
Aucune stimulation supplémentaire, boucle libre de 626 à 1132 inclus.

Hypothèse principale, X5 à 626 puis X8 à 632 suivent le donneur
dans les deux sens et aux deux délais. Un échec réfute ce transfert
sur le lot. Tester séparément l’identité au donneur sur les séries
entières de X5 et X8. Face au receveur intact, dater premier et
dernier écart, compter les ticks différents et l’écart absolu maximal
pour X5 à X8 et le bit de 8 (seuil 84). Relever les écarts des 148
octets au donneur avant et après copie puis jusqu’à 1132. Distinguer
la reconstitution déterministe du donneur d’un transfert entre états
qui restent différents. Ne pas extrapoler à d’autres graines.

Deux flux C99 concordants, vérification des octets, restaurations,
entrées et tirages, parité des deux témoins avec l’archive, recalcul
des transitions des 16 cellules. Suspendre les conclusions en cas
d’échec technique. Banc seul, noyau, ROM, oubli et seuils préservés.
