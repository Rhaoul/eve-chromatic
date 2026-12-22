# Tables gelées et lots de test · préenregistrement

Branche `exp/extinction-cellulaire`, base `64ba18f`. Croiser les 32 [tables archivées](data/cell_stability/calibration.json) avec 16 nouveaux lots disjoints de 64 graines. Pour i de 0 à 15, utiliser 754001 + 64i à 754064 + 64i inclus, soit 754001–755024. Les 512 couples table × lot partagent leurs lignes et leurs colonnes. Aucun tirage supplémentaire, exclusion ou sélection.

## Gel et intégrité

Lire directement les octets hexadécimaux TL01, H01, …, TL16, H16. Vérifier leurs empreintes individuelles et le SHA-256 concaténé `9879c844b357a3b398e09df33b727d6e9318d7fd50220b682c042368512b33c6` avant et après. Aucun accès aux effectifs pour produire les décisions, aucun réapprentissage. Même [protocole de stabilité](STABILITE_CASES_PROTOCOL.md), filtre F, cases, témoins, 5 préparations, 32 délais et 32 positions, horizon 512, cible bilatérale exacte. Noyau, ROM, oubli, seuils et budget inchangés. Doubler les flux natifs et vérifier en Python les décisions, audit R12 sur la première graine de chaque lot. Parité PyBoy à phase fixe selon le plan précédent sur 754001, plus S16 au délai 13 sur la première graine de chacun des 15 autres lots.

## Mesures et décisions

Par couple, mesurer rappel global et S16, FP S16, FP C14 par tick, trajectoire négative et graine. Maintenir 90 % du rappel de E globalement et séparément en S16. À lot et calibration identiques, H doit aussi réduire strictement face à TL les trajectoires négatives C14 alertées et le minimum empirique d'erreurs sur vecteur complet augmenté de l'index. Comparaisons entières, égalité insuffisante pour les baisses, dénominateur manquant indécis.

Par famille, fournir rappel S16 moyen à poids égal par couple et rappel groupé pondéré par les cibles, fréquences de passage, étendues par table et lot. Décomposer descriptivement la somme des carrés des rappels S16 de chaque grille 16 × 16 équilibrée entre moyennes des tables, moyennes des lots de test et résidu d'interaction, sans inférence de population. Rapporter aussi les taux selon l'activation gelée de TL 429 et H 461.

Pour chaque lot, distinguer les cibles S16 retrouvées par toutes, certaines ou aucune des 32 tables. Mesurer combien de lots pourraient franchir le seuil par union des détections, et les intersections et unions des FP C14. L'union est une borne descriptive. Pour les omissions communes, compter sur la grille de test entière les coïncidences exactes avec des négatifs sur les sept mesures locales à t−1 puis en ajoutant T1 et V1 bruts. Distinguer une ambiguïté observée de l'échec des tables. Aucun prédicteur supplémentaire.
