# P4 · Croisements de 594 à 599, préenregistrement

Base `465d3dd`. Reprendre [la chaîne à 601](P4_CHAIN_601.md)
et les mêmes états A → B de 779041, délais 1 et 3, masques 7 et 11.
SHA-256 décompressé du flux initial de P4_FIRST_FIELDS_576
`e6952e2dfea47181f842d386ce4210e583e3fe4594df6ff7d3da60be36540348`.

À chaque coupe après 594, 595, 596, 597, 598 ou 599, opposer
séparément 21, 23 et 29 à 31. Échanger une fois, dans les deux sens,
tous les sous-ensembles de X et Q (signal et charge) des cellules
6, 7, 9 et 10. Inclure ainsi X6, Q6, Q7 et leur reflet, ainsi que X7
et X9. Chercher aussi sur tout l’anneau toutes les combinaisons
d’au plus quatre octets X ou Q. Omettre les champs identiques dans
les deux conditions, équivalents à l’absence d’intervention.
Même liste pour libre et sondé, source de condition homologue.
Préserver le reste du receveur, sans nouvelle sonde, jusqu’à 601.

Critère principal inchangé, égalité à 601 de X8 sondé moins X8 libre
avec la source dans les deux orientations pour les quatre paires.
Hypothèse, deux octets au plus suffisent à chaque coupe pour chacun
des bras unilatéraux 23 et 29, quatre pour le bras bilatéral 21.
Tout dépassement ou absence de succès réfute la prévision concernée.
Lister tous les minima de taille par coupe et bras, tous les minima
locaux par inclusion et les éventuelles pertes en ajoutant un champ.
Au-delà de quatre, borner la conclusion au voisinage testé. Vérifier
aussi si un même ensemble local suffit aux six coupes par bras.
Distinguer égalité brute, transfert unilatéral et réponse tierce.

Témoins sans échange, substitutions unitaires et paire X7+X9 comparés
aux résultats historiques quand applicables. Rejouer aussi les 80
octets ensemble hors compétition. Deux flux C99 concordants, vérification
des substitutions, restaurations, tirages et transitions entières.
Suspendre les conclusions en cas d’échec technique. Quatre paires
apparentées sur une graine. Banc seul, noyau, ROM, oubli et seuils figés.
