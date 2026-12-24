# P4 · Transfert des charges de 6 et 10, préenregistrement

Base `9dfd074`. Graine 779041, délais 1 à 32 de
[P4_NEIGHBOUR_TRANSFER](P4_NEIGHBOUR_TRANSFER.md). Empreinte SHA-256
du flux antérieur décompressé
`b8307596b5e1eaaff5dd87ea1341187895d87945f5aa2d5b1cff5b6ead67c8c5`.

## Intervention à état fixé

Après le tick 150, repartir à chaque essai des états archivés I
(entrée intacte à 86) et O (entrée omise à 86). Dans les deux sens,
échanger les quatre octets de 7 et 9, puis ajouter au même instant
la charge seule de 6, celle de 10 ou les deux. Aucun autre champ
du second rang ne suit. Témoins sans échange, premier rang seul,
deux rangs complets. Conserver 8, le milieu, le prédicteur et le
générateur du receveur. Rejouer chaque état avec et sans +64 en 8
au seul tick 151, jusqu’à 512.

## Critères gelés

Réponse signée avec sonde moins sans sonde à chaque tick. Critère
principal sur le bit au seuil 84, ticks 151–214 inclus. Comparer
chaque séquence aux références I et O sans échange. Aux 20 délais
distinguables, compter les transferts exacts par sens, réciproques,
les maintiens chez le receveur et les réponses tierces. Aux 12
autres délais, compter les réponses nouvelles et les contrastes
créés sans créditer de transfert.

Prévision à tester, les deux charges avec le premier rang reproduisent
les deux réponses du rayon 2 complet sur les 32 délais. Pour chaque
charge isolée tester la même égalité, les écarts entre côtés et les
cas où seule la combinaison réussit. Un écart réfute la suffisance
stricte correspondante. Distinguer les états où le transfert conjoint
reconstruit déjà intégralement le rayon 2 des cas où des champs
diffèrent encore. Mesurer aussi l’égalité avec le premier rang seul.
Analyses secondaires sur le signal entier à 64 ticks et les deux
mesures à 362 ticks. Garder les dates des premiers écarts.

Double exécution C99 concordante, contrôle octet par octet des
transferts, des tirages alignés, de l’entrée de sonde et des trois
témoins historiques. Suspendre les conclusions en cas de désaccord
technique. Délais appariés, une graine. Banc seul, noyau, ROM, oubli
et seuils inchangés.
