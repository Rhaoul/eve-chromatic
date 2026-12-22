# Stabilité des cases TL 429 et H 461 · préenregistrement

Branche `exp/extinction-cellulaire`, base `8cdec6e`. Reprendre les [règles de calibration](CALIBRATION_TAILLE_PROTOCOL.md) et les [encodages TL et H](HYBRIDE_PROTOCOL.md). Seule la composition du lot de calibration varie.

## Plan

Seize lots disjoints de 256 graines neuves, première taille qui avait permis aux deux règles de franchir le rappel S16. Pour i de 0 à 15, utiliser 748001 + 256i à 748256 + 256i inclus, soit 748001–752096. Aucun cumul entre lots. TL et H sont appariés dans chaque lot. Figer les 32 tables et leurs empreintes avant un test commun neuf sur 753001–753064. Aucune exclusion, sélection de lot ou modification de seuil. Les suites sont synthétiques déterministes, le test partagé ne constitue pas seize réplications indépendantes de l'évaluation.

Même filtre F, lignes M et D, cases 0–255 et 256–511. Activer une case vue si 4 × positifs ≥ occurrences, sinon la laisser éteinte. Budget maximal de 16 octets par anneau et 64 octets de décisions par variante. Aucun cumul en cible.

## Décisions et mesures

Pour chaque case désignée, publier les effectifs négatifs et positifs, le taux, la marge entière 4 × positifs − occurrences, la décision par lot et la fréquence d'activation. Qualifier la décision d'invariante sur ces lots uniquement si les 16 décisions coïncident, en précisant le sens. Dénominateur nul pour une case non vue, signaler son absence. Dénombrer les quatre combinaisons appariées. Ne pas inférer de stabilité en population.

Mesurer par lot et règle le rappel global et S16, les détections et FP S16 par ligne et dans la case étudiée, les FP C14 par tick, trajectoire négative et graine. Rapporter les étendues, la moyenne des rappels S16, la fréquence de franchissement et les résultats conditionnés à l'activation. Distinguer les effets des autres cases. Conserver les exigences de 90 % du rappel de E globalement et séparément en S16. Pour le contraste secondaire H contre TL de chaque paire, exiger aussi une baisse stricte des trajectoires négatives C14 alertées et du minimum empirique d'erreurs sur les vecteurs complets augmentés de l'index. Comparaisons entières, égalité insuffisante pour les baisses, dénominateur manquant indécis.

Même tâche de substitution bilatérale exacte à horizon 512, cinq préparations, 32 délais et 32 positions. Doubler les flux natifs, reconstruire en Python, audit R12 sur la première graine de chaque bloc de 64 et du test, parité PyBoy sur 753001 selon le [plan antérieur](TEMPS_ESPACE_PROTOCOL.md). Noyau, ROM, oubli et seuils inchangés.
