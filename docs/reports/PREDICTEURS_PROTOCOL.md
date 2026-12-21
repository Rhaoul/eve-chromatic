# Prédiction locale des instants critiques · préenregistrement

Base `f2a856b`, branche `exp/extinction-cellulaire`. Peut-on signaler avant sa mise à jour le tick où une substitution réciproque des deux lectures voisines change les deux issues ? Hypothèse principale sur toute la grille, la règle M conserve au moins la moitié des positifs et divise au moins par deux les fausses alertes de E (strictement moins si E en produit). Deux critères descriptifs conjoints. Aucune optimisation sur les résultats. Un critère sans dénominateur est indécis.

## Population et cible

64 nouvelles graines 735001 à 735064, conversion PASS 11. Reprendre [les substitutions unitaires](SUBSTITUTIONS_PROTOCOL.md), R12, S15, S16, P4 et C14, les 32 délais d et les 32 positions s. Aucune sélection par issue ou par activité. 10 240 trajectoires N et 327 680 ticks candidats, y compris les états éteints. t=d+s après maintien. Aucune donnée humaine. ROM PASS 10, régénération +6, stimulation 128, oubli 1/128, seuils 1536 et 768, confirmation 16.

Étiquette positive exacte si N et J ont des issues opposées et si, pour la même lecture au tick t, U inverse N et V inverse J à l'horizon 512. N est la boucle intacte avec impulsion, J reçoit les signaux des voisins du témoin sans impulsion. U et V échangent les lectures pour un seul tick selon le protocole précédent. Une alerte sur un autre tick est fausse même sur une trajectoire positive. Aucun crédit à ±1. Rapporter séparément les changements unilatéraux sur références concordantes. Cette cible dépend d'une trajectoire contrefactuelle, elle ne désigne pas toute extinction.

## Règles entières fixées

Avant le calcul de t, lire uniquement dans N à la fin de t−1 le signal x, la charge q, l'énergie e, la réserve r, le poids gauche w de la cellule 0 et les signaux g et h des cellules 15 et 1. Aucun bouton, tick, graine, délai, étiquette, état futur ou état J. Divisions positives tronquées. Poser m = ⌊(w g + (64−w) h)/128⌋ − ⌊q/4⌋. En silence et à faible énergie, cette marge donne le terme local de relance hors stimulation.

- E, alerte de réserve interne basse si x=0 et 3≤e≤4. Le coût basal de 2 laisse alors un seul pas avant épuisement en silence.
- M principale, E et −2≤m≤2. Z, E et m=0. L, E et −2≤m≤0, côté extinction. R, M et r≥4 (prélèvement minimal d'un signal faible).
- B, version élargie, x=0, 3≤e≤12 et −2≤m≤2.
- A, anticipation à un pas supplémentaire, lecture exclusivement à t−2 dans N. Exiger x=0, 5≤e≤6 et −2≤m'≤2 avec m' calculée en gardant les voisins fixes et en remplaçant q par max(0,q−8). Le calcul ignore une éventuelle reprise intermédiaire. Évaluer sur les mêmes cibles, y compris s=1, t−2 disponible dès la fin du maintien.

Produire les alertes sur un flux N séparé avant de calculer les étiquettes. Aucune temporisation ni inhibition des alertes répétées. Entiers C99, banc hôte seulement, aucune modification du noyau, de la ROM ou de l'oubli.

## Mesures et contrôles

Pour chaque règle, effectifs VP, FP, VN, FN, rappel, précision, FP par tick négatif et fraction de trajectoires sans cible avec au moins une alerte. Donner aussi toutes les trajectoires avec FP, les faux positifs sur survie commune et extinction commune, les deux directions de divergence, chaque préparation et les graines représentées. Distinguer une première alerte correcte d'une détection précédée d'une erreur. Compter les vecteurs locaux identiques portant les deux étiquettes, sans en tirer de règle ajustée.

Exiger deux exécutions natives identiques, recalcul indépendant des règles depuis les observations, contrôles des étiquettes par recalcul sans raccourci sur les 32 délais et 32 débuts de R12 sur 735001. PyBoy 2.9.0 à phase fixe, comparer à N les 148 octets par tick pour 735001, chaque préparation aux délais 1, 13 et 32, plus tous les délais de la première graine R12 avec positif, dédupliquer. Seule la référence intacte est émulée. Documenter les anomalies et rejouer après correction du banc. Les trajectoires réutilisent des graines et des préfixes. Ce ne sont ni des personnes indépendantes ni des sessions de jeu.
