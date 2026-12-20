# PASS 11 — Préenregistrement de la position du silence

Base `84ae508`. La [campagne précédente](PASS_11_TEMPS.md) a montré une perte puis une reprise après un silence central de 511 ticks. **En déplaçant ce même intervalle dans une suite d'impulsions, combien de temps le verrouillage persiste-t-il à partir du début du silence et quand revient-il après la reprise ?** Comparer des délais relatifs évite de confondre un simple déplacement du calendrier avec une différence de dynamique.

## Plan fermé avant acquisition

24 graines nouvelles 61 001–61 024, cinq positions appariées, 120 sessions de 1 200 ticks. Unité de comparaison : une graine. Les 176 premiers ticks restent naturels et identiques entre positions. Le banc [d'intervention](PASS_11_RAREFACTION_PROTOCOL.md) conserve les deux lectures de [phase](PASS_11_PHASE_PROTOCOL.md), l'initialisation directe et la copie exacte au délai 3. ROM PASS 10 SHA-256 `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133`, PyBoy 2.9.0, CGB accéléré, son émulé. Émission à 84, catalogue 0–7, seuils 1 536 et 768, confirmation à 16, oubli 1/128. Aucun ajustement.

Sur les ticks 177–1 200, placer l'impulsion k (1 à 32) au tick 176 + 16k, additionné de 496 si k > m. Le facteur manipulé m est le nombre d'impulsions avant le grand silence.

| m | Dernière impulsion avant | Silence inclusif | Première impulsion après |
|---:|---:|---:|---:|
| 6 | 272 | 273–783 | 784 |
| 11 | 352 | 353–863 | 864 |
| 16 | 432 | 433–943 | 944 |
| 21 | 512 | 513–1 023 | 1 024 |
| 26 | 592 | 593–1 103 | 1 104 |

Les cinq bandes ont les mêmes extrémités actives (192 et 1 184), 32 bits actifs isolés, 32 transitions montantes et 32 descendantes internes, 30 intervalles internes de 15 zéros et un de 511. Les marges initiale et finale comportent 15 et 16 zéros. Seul le rang du grand intervalle varie. Les 32 réponses décalées sont toutes reçues avant la fin. Les trois premières réponses de la fenêtre proviennent du même préfixe. L'égalité porte sur le canal effectif et ses copies, sans contraindre les états internes.

## Mesures et décision

1. Contrôles obligatoires : égalité de l'initialisation et des 148 octets sur les 176 ticks communs, puis égalité deux à deux tant que les calendriers ne divergent pas. Vérifier chaque bande effectivement inscrite dans E5, ses transitions, ses intervalles, les réponses consommées, la restauration du signal, les lectures à phase fixe et audio, le recalcul entier des erreurs de Brier et les sorties à gain ≤ 768. Rapporter séparément les échecs historiques de cadence audio. Un défaut technique rend la confirmation incomplète. Conserver les erreurs, poursuivre les cas indépendants, aucune substitution de graine.
2. Contraste principal apparié m = 26 moins m = 6. Inclure les graines verrouillées au délai 3 au tick 176 et encore à 3 à la dernière impulsion avant le silence dans ces deux bras. Rapporter toute exclusion et toute perte antérieure. Moins de 20 paires éligibles donne un résultat indécis. Une perte est une transition d'un délai actif vers 255. Un changement direct de délai est compté séparément.
3. Mesurer le nombre de ticks initiaux du silence restés verrouillés avant la première perte, borné à 511. Perte au premier tick = 0, aucune perte = 511 avec censure explicite. Calculer par graine la différence tardif moins précoce. Publier minimum, médiane, maximum et nombres négatifs, nuls et positifs. Retenir un effet directionnel reproductible sur le lot si au moins 80 % des paires éligibles montrent une différence strictement de même signe (égalités au dénominateur). Sinon critère non satisfait. Aucune hypothèse de signe ni d'extrapolation à l'humain.
4. Secondaires descriptifs sur les cinq positions : état à la dernière impulsion, gain au délai 3 à cet instant et à la fin du silence, pertes pendant le silence, délai depuis son début (première occasion = 1), reprises éventuelles pendant le silence, changements de délai, total des rechutes et délai actif final. Décrire les profils individuels sans exiger une évolution monotone.
5. Pour les essais au délai 3 juste avant le silence et en abstention à son terme, mesurer le premier retour au délai 3 dans les **96 ticks communs** à partir de la première impulsion de reprise incluse. Première occasion = 1. Les 96 ticks contiennent six impulsions et six copies dans chaque bras. Censurer à 96 et compter séparément les non-retours. Comparer les temps tardif moins précoce sur les paires revenues des deux côtés. Un maintien n'est pas une récupération. Ne pas attribuer une différence au seul temps écoulé : déplacer le silence change aussi le nombre de réponses reçues avant lui.

Correction de borne avant toute acquisition, après `36834fc`. La 97ᵉ occasion est disponible partout, mais elle contient une septième impulsion pour m < 26 seulement (décalage 6 × 16 = 96). Retenir les 96 premières garantit des entrées identiques. Aucun changement du contraste principal.
