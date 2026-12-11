# E5 — Robustesse du sélecteur aux lois et aux délais

## Plan fixé le 11 décembre 2026

Suite du [test de sélection](E5_SELECTION_DELAI.md) au commit `bdd5812`. Le sélecteur conserve les candidats 0, 1, 3 et 7 ticks, les tables et leur initialisation, les 256 ticks d’apprentissage avec prédiction avant correction, puis les 256 ticks d’évaluation avec le choix et les paramètres gelés. L’essai utilise les 64 graines 193 à 256. Toutes les conditions partagent les mêmes deux suites d’émissions et les mêmes tirages par graine, avec le préremplissage de sept ticks. Dans chaque paire, le rejeu reçoit exactement la bande réactive et utilise sa propre suite d’émissions.

| Loi de source | Branche dépendant de l’émission | Persistance | Bruit |
|---|---|---|---|
| Copie | Tirage < 128, `x_(t−d)` | 128 à 223, réponse précédente | Reste, parité du tirage |
| Copie faible | Tirage < 32, `x_(t−d)` | 32 à 127, réponse précédente | Reste, parité du tirage |
| Inversion | Tirage < 128, `1 − x_(t−d)` | 128 à 223, réponse précédente | Reste, parité du tirage |
| XOR avec l’historique | Tirage < 128, `x_(t−d) XOR y_(t−1)` | 128 à 223, réponse précédente | Reste, parité du tirage |
| Source autonome | Aucune | 0 à 95, réponse précédente | Reste, parité du tirage |

Croiser les quatre lois sensibles aux émissions avec le délai réel 3 (dans le catalogue) et les délais 2, 5 et 6 (hors catalogue). La source autonome forme une seule condition, sans délai réel. Les deux bras utilisent le même sélecteur. Dans les 16 conditions à délai réel, un **modèle de référence** à une seule table avec le vrai délai reçoit les mêmes données d’apprentissage dans chaque bras. Il est gelé et évalué séparément, sans informer la sélection. Il sert à distinguer une limite du catalogue d’un gain faible même lorsque le bon décalage est fourni.

Pour chaque condition, publier les histogrammes de choix et égalités, les gains Brier face au témoin et le contraste réactif moins rejeu. Donner les IC à 95 % bilatéraux de Student sur les différences appariées par graine. Les verdicts suivants sont descriptifs, sans correction de multiplicité. Réutiliser les critères de gain réactif moyen ≥ 0,03, de valeur absolue du gain signé moyen en rejeu ≤ 0,01 et de borne basse de l’IC du contraste > 0. En catalogue, ajouter au moins 58 choix exacts sur 64. Hors catalogue, publier le taux exact structurellement nul. Les trois critères de gain y mesurent uniquement la conservation d’un avantage prédictif. Pour le modèle de référence, appliquer seulement les trois critères de gain. Pour la source autonome, vérifier que le contraste inclut zéro dans son IC et que sa moyenne absolue est ≤ 0,01. Publier les résultats même si un seuil ou un contrôle échoue.

Vérifier l’identité des bandes et du témoin entre bras, le gel des choix et paramètres, et l’invariance du choix si on inverse toutes les émissions et réponses de l’évaluation. Tester séparément l’intervention sur le bit lu par la source, à passé et tirage fixés. Une inversion forcée doit changer la réponse uniquement dans la branche dépendant de l’émission. Aucun changement n’est attendu pour le rejeu ou la source autonome. Archiver les choix, les tables, les sommes d’erreur entières et les bandes avec empreintes. L’expérience mesure la robustesse du banc pour ces lois et délais fixes.
