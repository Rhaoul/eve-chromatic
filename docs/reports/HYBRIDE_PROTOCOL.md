# Hybride 3+4+1 · préenregistrement

Branche `exp/extinction-cellulaire`, base `75954fd`. Comparaison principale H contre TL sur les mêmes trajectoires. H doit réduire strictement le minimum empirique d'erreurs sur les vecteurs locaux complets augmentés de l'index et le nombre de trajectoires négatives C14 alertées. Exiger aussi un rappel global et un rappel en S16 chacun au moins égal à 90 % de celui de E. Comparaisons entières, égalité insuffisante pour les deux baisses, dénominateur manquant indécis. Aucun remplacement du contraste principal.

## Encodage fixé

Reprendre [les bits faibles](BITS_FAIBLES_PROTOCOL.md), la [marge](PARTAGE_BITS_PROTOCOL.md) et les [contrôles](TEMPS_ESPACE_PROTOCOL.md). Poser j = m modulo 8, t = T1 (intensité pondérée précédente), v = V1 (moyenne entière courante à deux liaisons), b = ⌊v/4⌋ modulo 2. Le bit spatial de poids 4 sépare 67 de 68–70 dans l'[exemple historique](PARTAGE_BITS.md). Cette motivation ne garantit rien sur le nouveau lot.

- TL = 32j + (t modulo 32).
- T4 = 32j + (t modulo 16). Cette ablation force à zéro le bit temporel de poids 16.
- H = T4 + 16b. Un seul bit spatial, aucune recherche de bit ou de seuil après mesure.

Ordre des décisions B, T1, T4, MS, V1, H, TL, VL. Témoins M, Z, A, E, F inchangés. Chaque variante dispose d'un octet par cellule au maximum et d'une table de 64 octets partagée, sans cumul. H lit v à la demande. Même ligne M ou D de F, cases vues activées à partir de 25 % de positifs, inédites éteintes.

## Exécution

Calibration 743001–743064, gel avant évaluation 744001–744064. Lots synthétiques disjoints. Même tâche bilatérale exacte à horizon 512, cinq préparations, 32 délais et 32 positions. Conserver les métriques précédentes et comparer aussi T4 à TL et H à T4. Distinguer les ambiguïtés complètes et de table, les alertes C14, les détections et FP S16 par ligne. Relever parmi F les cases temporelles T4 divisées par b, et parmi elles les cases mixtes devenues entièrement pures. Doubler les flux natifs, reconstruire en Python, audit R12 sur 743001 et 744001 et parité PyBoy sur 744001 selon le protocole précédent. Noyau, ROM, oubli et seuils inchangés.
