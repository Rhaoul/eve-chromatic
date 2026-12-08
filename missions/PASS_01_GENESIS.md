# PASS 01 — Genesis : éprouver la première dynamique

## Mission à coller dans Codex

Lis AGENTS.md et les documents de référence. Travaille sur une branche dédiée à partir des fondations. Ne développe pas encore un Tamagotchi, un réseau neuronal ou un moteur de jeu générique. Je souhaite caractériser les dynamiques élémentaires du témoin E0 et vérifier leur compatibilité avec la cible SM83.

### P0 — Reproduire et instrumenter
- Vérifie git status, préserve les changements locaux.
- Exécute make test, make sanitize, make demo. Consigne versions, architecture, commandes, erreurs et sizeof ; ne prétends pas avoir compilé pour GBC.
- Ajoute des tests des bornes et extrêmes, de symétrie par rotation de l'anneau, de propagation synchrone, de silence, de saturation, de non-modification des entrées. Teste le débordement défini du tick.
- Ajoute un runner natif déterministe paramétrable (scénario, seed, durée, variante). Génère CSV d'états et synthèse de métriques ; compare aux variantes d'ablation du protocole E0. Conserve le témoin inchangé.

### P1 — Première ROM de diagnostic
- Vérifie la disponibilité de GBDK-2020/SDCC, note leur version et leur provenance ; si absent, explique l'installation à l'utilisateur sans prétendre l'avoir faite.
- Ajoute platforms/gbc/main.c et une cible make gbc explicite. Une ROM GBC standard avec représentation en tuiles des 16 cellules, mise à jour bornée et un bouton émettant une impulsion brute. Aucun script narratif ni modification du firmware.
- Démarre en vitesse normale ; vise 10 ticks/s, mesure cadence, coût du tick et budget WRAM/ROM/stack avec la map et l'émulateur. Garde le rendu hors du noyau.
- Vérifie une suite d'entrées prédéfinie en comparant l'état canonique (cellules puis tick encodé explicitement) entre natif et émulateur via trace ou checksum. Tester plusieurs entrées, pas seulement le silence. Documente comment reproduire. Emulicious ou autre émulateur fiable ; ne présume pas sa présence.
- Si l'outillage cible manque, livre les résultats natifs, indique le blocage et le prochain ordre concret. Pas de validation fictive.

### P2 — Clôture
- Produis un rapport dans docs/reports/ avec tableaux, traces (ou fichiers référencés), versions, commandes, limites, observations négatives et prochaine hypothèse. N'écrase aucun résultat historique.
- Ne commence E1 qu'après examen de la dynamique E0. Ne prétends pas avoir prouvé l'émergence, l'autonomie ou la vie.
- Pas de flashage de la Chromatic pendant cette passe. Ne fusionne pas automatiquement. Prépare une PR examinable.

### Critères de livraison

Tests reproductibles, traces interprétables, contrôles explicites, parité cible si outillage disponible, état exact des validations et des blocages. Le succès est un résultat informatif, y compris si le réseau s'éteint ou se sature. Ne change pas les lois pour obtenir artificiellement un résultat séduisant.
