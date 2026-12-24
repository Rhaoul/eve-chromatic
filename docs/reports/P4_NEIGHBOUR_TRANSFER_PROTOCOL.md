# P4 · Transfert de la réponse par voisinage, préenregistrement

Base `6e88f52`. Reprendre les 32 délais de la graine 779041
de [P4_MATCHED_PROBE](P4_MATCHED_PROBE.md). Même omission O de
l’entrée de 8 à 86, même histoire intacte I. Après 150, les quatre
octets de 8 et sa réserve locale sont identiques. Ne sélectionner
aucun délai supplémentaire.

## Échanges

À partir des deux instantanés originaux pour chaque essai, transférer
I vers O et O vers I les cellules de distance circulaire 1 à r autour
de 8. Rayons r = 0 à 8 inclus, 0 sans échange, 8 incluant une seule
fois la cellule opposée 0. Le centre reste au receveur. Intervention
unique avant 151. Test principal avec les quatre octets de chaque
cellule (signal, charge, énergie, poids). Garder le milieu, le
prédicteur et le générateur du receveur. Contrôle séparé avec
transfert additionnel des réserves du milieu aux mêmes positions.

Pour chaque état obtenu, rejouer jusqu’à 512 avec et sans la sonde
de +64 en 8 à 151. Réponse = différence signée avec moins sans sonde,
séparément pour le signal et pour le bit au seuil 84.

## Critères

Comparer les séquences entières de réponse aux deux références
sans échange. Critère principal sur les 64 ticks 151–214 inclus,
bit des 20 délais distinguables avant échange. Classer chaque
sens comme donneur seul, receveur seul, autre ou commun aux deux.
Les 12 délais indiscernables sur le bit contrôlent les réponses
nouvelles, sans créditer de transfert. Compter les transferts
simultanés dans les deux sens et les inversions exactes du contraste
O moins I. Relever premier rayon de transfert réciproque et premier
rayon à partir duquel il persiste jusqu’à 8, sans présumer la
monotonie. Signaler les échecs et les pertes de transfert.

Même analyse secondaire sur le signal et sur les 362 ticks de
suivi pour les deux mesures. Comparer les deux politiques de
réserves, inventorier les positions effectivement différentes.
Un rayon suffisant ne prouve pas la nécessité de chaque voisin.

Deux flux C99 concordants, intégrité des octets transférés et
préservés, tirages alignés, entrée de base identique à la sonde,
références sans échange identiques aux traces précédentes. Si les
états complets sont identiques, exiger des suites identiques.
Suspendre les conclusions en cas de défaut technique. Une graine,
délais appariés. Banc seul, noyau, ROM, oubli et seuils inchangés.
