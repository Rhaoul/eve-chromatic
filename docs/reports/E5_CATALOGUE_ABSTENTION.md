# E5 — Catalogue de 0 à 7 ticks et abstention

## Plan fixé le 11 décembre 2026

Suite de l'[épreuve de robustesse](E5_ROBUSTESSE_DELAI.md) au commit `5bbbe0a`. Utiliser les 64 graines inédites 257 à 320. Croiser les quatre lois sensibles aux émissions (copie, copie faible, inversion et XOR avec l'historique) avec les huit délais réels 0 à 7. Ajouter une condition de source autonome, sans délai réel. Conserver les générateurs, le préremplissage de sept ticks, les lois de réponse et le rejeu apparié. Tous les sélecteurs reçoivent les mêmes données dans chaque bras. Les 33 conditions forment 2 112 comparaisons appariées.

1. **Sélecteur actuel.** Tester les décalages 0, 1, 3 et 7. Calculer les erreurs quadratiques entières de prédiction avant chaque correction sur les 256 ticks d'apprentissage. Choisir le plus petit décalage d'erreur minimale.
2. **Catalogue complet.** Appliquer la même règle aux huit décalages 0 à 7.
3. **Catalogue complet avec abstention.** Reprendre le choix du catalogue complet. Le retenir uniquement si son gain Brier d'apprentissage sur le témoin est ≥ 0,02 **et** si son avance sur le deuxième candidat est ≥ 0,01. Le deuxième candidat est le meilleur des sept candidats restants, y compris un éventuel ex æquo. Diviser les différences des sommes entières par `256 × 255²`. En cas d'abstention, utiliser la table témoin à deux cases, avec l'historique seul. Les seuils sont des critères de travail fixés avant cette campagne. L'abstention n'utilise aucun score calculé sur l'évaluation.

Geler choix, décisions et tables à la coupure. Évaluer sur les 256 ticks suivants, sans remise à zéro de l'historique. Compter séparément choix exacts retenus, choix erronés retenus et abstentions. Publier le nombre de candidats retenus par décalage, les motifs d'abstention et les gains Brier sur **tous** les essais, avec un gain nul quand le témoin sert de repli. Utiliser des IC à 95 % bilatéraux de Student sur les différences appariées par graine. Les comparaisons par condition sont descriptives et les IC ne sont pas corrigés pour multiplicité.

- **Copie, inversion et XOR.** Pour chacun des huit délais et de ces trois lois, le catalogue complet sans abstention doit retrouver le délai au moins 58 fois sur 64. Avec abstention, exiger au moins 58 choix exacts retenus sur 64, un gain réactif moyen ≥ 0,03, une valeur absolue du gain signé moyen en rejeu ≤ 0,01 et une borne basse de l’IC du contraste réactif moins rejeu > 0.
- **Spécificité de l’abstention.** Attendre au plus 6 délais retenus sur 64 dans chacun des 33 bras rejeu et dans le bras réactif de la source autonome. Dans cette dernière condition, exiger en outre que l’IC du contraste inclue zéro et que la valeur absolue de sa moyenne soit ≤ 0,01.
- **Copie faible.** Publier la récupération du vrai délai, la couverture et le gain, sans seuil de réussite additionnel. Une abstention face à ce signal causal faible constitue un résultat à quantifier.

Vérifier l’égalité exacte des bandes et du témoin entre bras, le gel des choix et des tables, et l’invariance des choix et de la décision d’abstention à l’inversion des émissions et réponses d’évaluation. Vérifier les interventions de la même façon que dans l'épreuve précédente. Conserver les résultats par graine, les sommes entières, les bandes et empreintes. Publier les échecs sans ajuster ces seuils.
