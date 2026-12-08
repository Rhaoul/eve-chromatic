# Instructions de contribution — EVE Chromatic

Lire README.md, docs/MANIFESTE.md, docs/ARCHITECTURE.md, docs/EXPERIMENTS.md et la mission active avant modification. Priorité à missions/PASS_01_GENESIS.md.

- C99 portable pour core/, sans heap, récursion de pile, flottants ni dépendance à GBDK. Types de largeur fixe, bornes explicites, attention aux promotions sur cible 16 bits et aux débordements signés. Utiliser des buffers bornés et mesurer la pile.
- Séparer noyau, environnement, stimuli, rendu, stockage et instrumentation. Aucun identifiant de source, de joueur, de récompense ou de comportement scénarisé transmis au noyau.
- Le déterminisme est un outil de vérification ; toute stochasticité future doit être contrôlée et reproductible par état/seed.
- Pas de définition ad hoc de l'émergence ni d'interprétation anthropomorphique comme résultat. Distinguer hypothèse, observation, interprétation et preuve. Contrôles et ablations avant conclusion.
- Préserver les données historiques ; consigner commit, compilateur, configuration, entrées, graines, métriques, résultats négatifs et limites. Ne pas modifier les seuils après observation sans nouvelle campagne déclarée.
- Une passe = une question expérimentale ; ne pas anticiper E1–E6 pendant E0. Pas de grand refactoring, pas d'ajout de dépendance sans justification.
- Ce dépôt est public : ne pas copier du code, corpus ou résultats non publics d'autres dépôts sans autorisation explicite. Ne pas inclure de secrets ou de chemins personnels.
- Ne pas modifier le firmware de la console. Pas d'écriture sur cartouche de valeur ni de test matériel non autorisé. Tester d'abord l'émulateur et une cartouche de développement adaptée.
- Ne pas écraser le travail local, ne pas pousser de force, ne pas fusionner automatiquement. Laisser un compte rendu reproductible et la prochaine question.
