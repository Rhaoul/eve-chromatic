# P4 · Localisation à 665 et transfert à 709, préenregistrement

Base `4dce86a`, [croisement après 626](P4_X5_626.md). Empreinte
SHA-256 du flux décompressé
`6b11db43ba78ef52ebb796c096202d80227ab0a43107a54c1f3fcec2e9ec7e1e`.
Graine 779041, délais 1 et 3. À chaque délai, comparer à X5 initial
fixé (69 puis 70 après 626) les deux énergies initiales de 5,
L = 163 et H = 164. Ne pas confondre la valeur initiale avec celle
du tick 665.

Recenser les différences des 148 octets après 665 et leur évolution
naturelle jusqu’à 709. Depuis les originaux, échanger une seule fois
après 665 les octets différents dans les deux orientations. Par paire,
tester tous les sous-ensembles si au plus 12 octets diffèrent.
Au-delà, procéder par taille croissante jusqu’au premier niveau de
succès réciproque inclus, plus les retraits unitaires de l’ensemble
complet. Inclure les témoins intacts et la copie intégrale. Conserver
tous les autres octets du receveur. Boucle libre de 666 à 709 inclus.

Critère principal, X8 à 709 égal à celui du donneur dans les deux
sens (43 vers L, 44 vers H). Chercher si un seul champ suffit,
puis identifier les minima par taille et par inclusion dans les
grilles exhaustives. Comparer les solutions entre paires, y compris
les champs inactifs quand leurs valeurs coïncident. Séparer transferts
unilatéraux, réponses tierces et échecs. Critère secondaire, conserver
l’égalité naturelle de X8 sur 666–708 puis transférer l’écart de 709.
Distinguer égalité de signal et identité des 148 octets à la coupe
et à 709. Relever les changements de bit au seuil 84.

Deux exécutions natives identiques, octets échangés, restauration,
entrées, tirages et témoins intacts et complets conformes aux archives.
Recalcul entier des 16 cellules à chaque tick. Suspendre les conclusions
en cas d’échec technique. Une seule graine, aucun changement de seuil.
Banc seul, noyau, ROM et oubli préservés.
