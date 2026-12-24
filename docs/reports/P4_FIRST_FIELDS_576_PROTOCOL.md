# P4 · Signal et charge du premier rang à 576, préenregistrement

Base `d078e8a`. Reprendre les quatre paires de [P4_NEIGHBOURS_576](P4_NEIGHBOURS_576.md)
sur 779041, délais 1 et 3, A de masque 7 ou 11 face à B de masque 15.
SHA-256 décompressé de la référence
`3fd878e7194976e0375b9a9b053defe5af928e6dbb9212785c9aba20273d416c`.

Après 576, transférer une fois du donneur au receveur chaque sous-ensemble
des cinq octets Q8, X7, Q7, X9, Q9 (bits 0 à 4 du masque expérimental,
X signal, Q charge). Préserver tous les autres octets du receveur.
Ajouter l’échange intégral comme témoin hors compétition. Deux sens,
avec et sans +1 en 8 à 577 seulement, puis évolution libre jusqu’à 1088
inclus. Total de 528 trajectoires.

Critère principal, égalité exacte au donneur intact des 512 différences
signées de signal en 8 (sonde moins libre), dans les deux sens sur
les quatre paires. Hypothèse testée, Q8 et les deux signaux suffisent
sans les charges voisines. Un seul écart la réfute. Énumérer tous les
succès minimaux par inclusion et leur taille, par paire et globalement,
par sens puis réciproquement. Vérifier les surensembles sans présumer
la monotonie. Conserver les échecs et le premier tick discordant.

Même comparaison secondaire pour les 512 différences de bit (X ≥ 84),
les deux séries brutes de signal prises ensemble, le signal différentiel
à 580 et le bit différentiel à 592. Distinguer réponse du receveur,
du donneur et tierce sur les séries différentielles.

Contrôler les octets, la sonde, les tirages, deux exécutions C99,
le recalcul entier des 16 cellules à chaque tick et l’identité des
neuf branches historiques par paire et sens, échange complet compris.
Suspendre les conclusions si un contrôle échoue. Une seule graine,
deux paires à réflexion près. Banc seul, noyau, ROM, oubli et seuils inchangés.
