# P4 · Baisses de diffusion en silence spontané, préenregistrement

Base `131f879`. 64 nouvelles graines 779001–779064, préparation P4
inchangée, un appui à chacun des délais 1 à 32 dans des essais
distincts et un témoin sans appui supplémentaire (d = 0). Suivi
jusqu’à 512. Aucune écriture dans les états après préparation,
y compris au délai ou à la coupe. Examiner les 16 cellules, en
séparant 0, directement stimulée, du reste de l’anneau.

## Fenêtre d’observation

Chaque instant c de 0 à 511 après mise à jour est une coupe possible
si le signal est nul, l’énergie positive et aucune extinction antérieure.
0 est l’état de fin de préparation. Grouper en épisodes maximaux de
silence vivant. Marquer les épisodes déjà ouverts à 0. Distinguer
premier retour du signal, extinction et censure à 512. Pour chaque
coupe mesurer la diffusion entière pondérée avant les mises à jour
de c+1 jusqu’au retour ou à l’extinction inclus (sinon jusqu’à 512).
Baisse locale si un pas strictement négatif, nette si valeur finale
inférieure à l’initiale. Une seule lecture ne permet aucune comparaison.

## Décomptes gelés

Critère principal, baisse nette sur une coupe suivie d’une émission
après réception de la dernière entrée programmée (c ≥ d+1, ou c ≥ 1
pour le témoin). Séparer le témoin, les coupes précédant cette limite,
les extinctions et les baisses locales. Compter aussi épisodes distincts,
graines, cellules, délais et positions relatives c−d. Distinguer les
épisodes dont le début est postérieur ou égal à la réception de ceux
qui la traversent. Relever les baisses aux coupes d+3 et d+4 de la
[campagne précédente](P4_SILENCE_DELAYS.md). Les suffixes d’un épisode
et les essais d’une graine sont liés. Une absence est un résultat
de couverture. Ne pas forcer une reprise ou en déduire une pente.

Deux flux C99 concordants, vérification des 16 cellules et des dates
sur les états archivés, parité PyBoy des références de 779001 à
d = 0, 10, 14, 15, 16, 17, 18, 20, 32. Suspendre les conclusions
en cas de désaccord technique. Banc seul, noyau, ROM, oubli inchangés.
