# P4 · prédire à la réception de l’impulsion, préenregistrement

Base `c782b8c`, suite de [P4_QUIET4](P4_QUIET4.md). Préparation P4
intacte, impulsion aux délais d = 1 à 32, suivi jusqu’à 512. Calibration
773001–773128 puis évaluation 774001–774128 après publication des tables
gelées. Aucun ajustement après calibration.

## Repères et groupes

Cellule 0. Lire énergie E et charge Q juste après la mise à jour r = d+1
qui reçoit l’impulsion (entrée 128). Vérifier l’entrée effective.
Conserver t, fin du premier silence de quatre ticks au sens précédent
(signal propre nul avant chacune des quatre mises à jour). Reprise =
première absorption positive strictement après t. Extinction = premier
zéro simultané du signal et de l’énergie après mise à jour.

Classer sans utiliser le futur à r, dans cet ordre.

1. Éteinte avant r ou à r, dates séparées et hors score.
2. Vivante sans premier silence achevé à r (t absent ou t > r).
3. Vivante avec t ≤ r et reprise déjà observée, y compris au tick r.
4. Vivante avec t ≤ r sans reprise à r. Distinguer le signal encore nul
   après r du signal redevenu positif sans absorption depuis t.

Compter aussi les reprises déjà survenues chez les éteintes. Ne jamais
assimiler un signal produit à r à une absorption reçue à r.

## Prédictions

- R sur le groupe 4 uniquement, première reprise dans ]r,512].
- S sur les groupes 3 et 4 réunis, survie à 512. Ventiler les erreurs
  par groupe et par signal après réception. En complément, mesurer S
  sur toutes les vivantes avec une table distincte, y compris le groupe 2.
- Comparaison appariée sur les mêmes essais pour R et S principales,
  avec les tables historiques EQ au premier silence (commit 3be1fa9).
  Le sous-ensemble est défini à r, donc il ne mesure pas la performance
  prospective sur toute la grille à t.

Par cible, comparer constant négatif, E, Q et EQ à r avec la règle
entière de P4_QUIET4. Positif si positifs locaux × négatifs totaux
> négatifs locaux × positifs totaux. Égalité ou case inconnue donne
négatif. Aucun tick, délai ou signal dans les variables du vote.
Si une classe manque en calibration ou en évaluation, déclarer la
comparaison indécise, sans interpréter le vote dégénéré. Ne pas
réintroduire les éteintes pour fabriquer une classe négative.

Prévoir pour chaque cible principale une exactitude équilibrée de EQ
à r strictement supérieure à celle de EQ à t et des trois témoins à r.
Égalité = échec. Publier effectifs, VP, FP, VN, FN, cases inédites,
ambiguïtés EQ et erreurs minimales descriptives par vote majoritaire.
Relever les dates de reprise et d’extinction et les reprises transitoires.
Les délais partagent des préfixes. Les groupes vides restent visibles.

## Contrôles

Deux flux C99 identiques par lot, trajectoires N historiques, recomptage
des repères, absorptions et scores, PyBoy à phase fixe sur la première
graine de chaque bloc de 32 aux délais 1, 10, 22 et 32. Suspendre
l’interprétation si un contrôle échoue. Banc seul, sans modification
du noyau, de la ROM, de l’oubli ou des seuils.
