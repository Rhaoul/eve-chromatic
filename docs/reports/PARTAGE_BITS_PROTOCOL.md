# Partage des huit bits · préenregistrement

Branche `exp/extinction-cellulaire`, base `2a5e689`. Le partage entre marge et signal permet-il au spatial de battre le temporel sans perdre le rappel requis ? Reprendre le [protocole temps et espace](TEMPS_ESPACE_PROTOCOL.md), y compris ses contrôles, avec les seules substitutions ci-dessous.

## Contraste et décision

Contraste principal VS contre TS. Pour conclure en faveur de VS, exiger simultanément moins d'erreurs minimales sur les vecteurs complets augmentés de l'index, moins de trajectoires négatives C14 alertées et un rappel au moins égal à 90 % de celui de E globalement et séparément en S16. Comparaisons entières, égalité insuffisante pour les deux baisses strictes, indécis si dénominateur manquant. Mesurer aussi l'ambiguïté des cases de table parmi F, distincte de celle des vecteurs. Comparer chaque partage à son propre témoin sans partage T1 ou V1 et à la marge seule, sur les mêmes trajectoires. Une amélioration sur le témoin exige les deux rappels et moins de trajectoires négatives C14 alertées, sans substitution au contraste principal.

## Index fixé avant mesure

Conserver la ligne M ou D de F et les 256 colonnes. Marge m = ⌊(wg + (64−w)h)/128⌋ − ⌊q/4⌋. Dans M, m va de −2 à +2, dans D de −6 à 0. Trois bits suffisent donc pour préserver toute la marge dans chaque ligne. Poser j = m modulo 8 entre 0 et 7, y compris hors F pour décrire les vecteurs. Cinq bits restent pour les poids forts du signal. Aucun autre découpage testé.

| Ordre | Index |
|---|---|
| B | intensité courante c du protocole précédent |
| T1 | c précédent |
| TS | 32j + ⌊T1/8⌋ |
| MS | 32j, sans signal |
| V1 | moyenne entière des signaux à distance deux |
| VS | 32j + ⌊V1/8⌋ |

Un octet par cellule au maximum et 64 octets de table par variante, hors témoins historiques M, Z, A, E, F. Pas de second registre persistant. Même seuil de calibration de 25 %, cases inédites éteintes. Calibration sur 739001–739064, gel avant évaluation sur 740001–740064. Nouvelles graines disjointes, mêmes cinq préparations, 32 délais et 32 positions, cible bilatérale exacte à horizon 512. Conserver toutes les mesures et vérifications du protocole précédent, avec audit R12 sur 739001 et 740001, parité PyBoy sur 740001. Aucun changement de noyau, ROM, oubli ou seuil.
