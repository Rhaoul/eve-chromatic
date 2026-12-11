# E5 — Fenêtre de 3 072 ticks et coût d’une décision

## Plan fixé avant exécution

Sur les 64 graines inédites 1 409 à 1 472, reprendre le [banc précédent](E5_CONFIRMATION_DEUX_CHOIX.md) au commit `22c1519`. Comparer 3 072 sans confirmation, 2 048 avec deux choix et 4 096 sans confirmation. Réutiliser les cinq conditions, les mêmes bandes par graine, les seuils gelés 0,0025 et 0,0030, le catalogue 0 à 7, le pas de 256 et l’horizon de 8 192 ticks. La vérification inclut les contrôles à délai fixe, les changements 1 → 6 et 6 → 1 et la source autonome. Garder la récupération au deuxième choix exact émis consécutivement, les mêmes mesures de censure, de rechute et de rejeu, et les IC appariés par graine. Les comparaisons restent descriptives.

Pour l’essai de portage, utiliser la graine 1 473 en copie faible à délai fixe 6, avec 4 096 ticks d’apprentissage et 256 d’évaluation. Comparer le JavaScript et le C99 sur les mêmes émissions et réponses. Vérifier les tables, les sommes entières et le choix final. Si l’outillage est disponible, mesurer une décision complète sur SM83 dans un binaire de banc indépendant. La décision inclut le réapprentissage de toutes les tables et le choix avec abstention. Mesurer les cycles émulés et interpréter le résultat face à un pas de 256 ticks. Le banc et la ROM E0 restent indépendants.
