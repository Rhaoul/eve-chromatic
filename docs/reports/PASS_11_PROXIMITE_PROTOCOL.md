# PASS 11 — Préenregistrement de la proximité des impulsions

Base `796291f`. Dans la [passe précédente](PASS_11_POSITION.md), déplacer le silence changeait aussi le nombre de réponses reçues avant lui. **À coupure fixe et nombre de réponses égal, rapprocher les impulsions antérieures du silence change-t-il le maintien du délai 3 ?**

## Plan avant acquisition

24 graines nouvelles 71 001–71 024, six bras appariés par graine, 144 sessions de 1 200 ticks. Unité expérimentale : la graine. Initialisation directe PASS 11, préfixe naturel commun aux ticks 1–176, même [intervention sur le canal effectif](PASS_11_RAREFACTION_PROTOCOL.md), partenaire en copie exacte à délai 3. ROM PASS 10 SHA-256 `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133`, PyBoy 2.9.0, CGB accéléré, son émulé. Émission à 84, catalogue 0–7, seuils 1 536 et 768, confirmation 16, oubli 1/128. Aucun réajustement.

Toutes les séquences imposent 16 impulsions avant la coupure, un silence de 511 ticks de 433 à 943 inclus et 16 impulsions à partir de 944 tous les 16 ticks, jusqu'à 1 184. Les autres bits valent zéro. Les 32 impulsions sont isolées, avec 32 fronts montants et 32 descendants. La dernière impulsion avant le silence tombe toujours à 432, sa copie à 435. Les 32 réponses à la séquence imposée sont reçues avant la fin. Les trois premières réponses de l'intervention issues du préfixe sont identiques au sein de chaque graine.

Dans les cinq bras principaux, placer l'impulsion d'indice i (0–15) au tick 192 + 8i, en ajoutant 120 si i ≥ k. Cela déplace un intervalle de 127 zéros parmi quatorze intervalles de sept zéros. Les deux premières et les deux dernières impulsions restent fixes (192, 200, 424, 432). La proximité désigne ici l'âge moyen des 16 impulsions au tick 432, en comptant zéro pour la dernière.

| Bras | k | Impulsions après l'intervalle de 127 zéros | Âge moyen en ticks |
|---|---:|---:|---:|
| Distant | 14 | 2 | 165 |
| D11 | 11 | 5 | 142,5 |
| Centre | 8 | 8 | 120 |
| P5 | 5 | 11 | 97,5 |
| Proche | 2 | 14 | 75 |

Témoin secondaire **régulier** : 192 + 16i, même âge moyen de 120 ticks que le centre, calendrier central de la passe précédente. Ce bras change la distribution des espacements et ne participe pas au contraste principal.

## Mesures et décision

1. Vérifier initialisation, 148 octets par tick jusqu'à la première différence programmée de chaque paire, restauration du signal, séquences effectives, intervalles, transitions, quantités et copies, [phase fixe](PASS_11_PHASE_PROTOCOL.md), parité avec le retour audio, recalcul entier des erreurs de Brier et sorties à gain ≤ 768. Dénombrer séparément les échecs historiques de cadence audio. Un défaut technique rend la confirmation incomplète. Conserver les erreurs, poursuivre les cas indépendants, aucune substitution.
2. Contraste principal **proche moins distant** sur les graines au délai 3 aux ticks 176 et 432 dans les deux bras. Moins de 20 paires éligibles donne un résultat indécis. Publier exclusions et pertes avant le silence. Une perte est une transition d'un délai actif vers 255. Les changements directs de délai sont distincts.
3. Maintien = nombre de ticks initiaux du silence restés verrouillés avant la première perte. Zéro si perte à 433, 511 avec censure si maintien complet. Calculer par graine la différence des maintiens, minimum, médiane, maximum et nombres négatifs, nuls et positifs. Retenir un effet directionnel reproductible sur ce lot si au moins 80 % des paires éligibles ont une différence strictement de même signe (égalités au dénominateur). Sinon critère non satisfait. Aucune hypothèse de signe ni de monotonie.
4. Secondaires descriptifs : profils individuels sur les cinq âges, différence appariée centre moins régulier sur les graines éligibles à cette paire, gain du délai 3 aux ticks 432, 435 et 943, pertes avant et pendant le silence, retours pendant le silence, changements de délai, état final. Si délai 3 à 432 et abstention à 943, mesurer la première récupération du délai 3 entre 944 et 1 039 (96 occasions, première = 1). Signaler les censures et comparer proche moins distant sur les paires revenues des deux côtés.
5. Le contraste porte sur l'organisation de l'histoire récente sous copie imposée. L'âge moyen, la position du petit silence et le nombre d'impulsions proches varient ensemble. Ne pas en déduire une durée universelle de mémoire ou un effet chez l'humain.
