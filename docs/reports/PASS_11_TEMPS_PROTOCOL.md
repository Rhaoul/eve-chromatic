# PASS 11 — Préenregistrement de l'organisation temporelle à quantité égale

Base `167c3ee`. La [raréfaction](PASS_11_RAREFACTION.md) a fait varier ensemble quantité et espacement. Question unique : à nombre fixé de bits actifs et sous copie continue, une redistribution ménageant un long silence central provoque-t-elle davantage de rechutes qu'une émission régulière ?

## Plan fermé avant acquisition

24 graines nouvelles 51 001 à 51 024 incluses, quatre bras appariés par graine, 96 sessions de 1 200 ticks. Unité de comparaison : la graine, jamais le tick. Effectif technique identique à la passe précédente, sans extrapolation à l'humain. Préfixe naturel commun de 176 ticks puis 1 024 ticks d'intervention. Même ROM PASS 10 SHA-256 `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133`, PyBoy 2.9.0, CGB, affichage nul et audio émulé. Conserver les [règles d'intervention du banc](PASS_11_RAREFACTION_PROTOCOL.md), l'initialisation directe, l'émission à 84, les délais 0–7, l'oubli 1/128, les seuils 1 536 et 768 et les 16 confirmations. Aucun ajustement ultérieur.

**32 bits actifs sur 1 024** dans chaque bras, soit 3,125 %, entre les densités imposées 1/64 et 32/64 déjà testées. Les indices j ci-dessous commencent à zéro au tick 177. Les positions non citées valent zéro.

| Bras | Positions actives |
|---|---|
| P · Périodique | 15 + 32k pour k de 0 à 31 |
| A · Aléatoire isolé | 15 et 1 007, plus 30 positions intérieures selon la procédure ci-dessous |
| B · Salves | 8 salves de quatre ticks, indices 62 + 128k + h pour k de 0 à 7 et h de 0 à 3 |
| G · Grand silence | 15 + 16k et 767 + 16k pour k de 0 à 15 |

Pour A, partir de `s XOR 0x511AC0DE`, produire 960 valeurs xorshift32 (13, 17, 5) comme dans la sonde, trier les indices 0–959 par valeur puis indice. Prendre les 30 premiers et les retrier par indice croissant. Au rang i de 0 à 29, placer le bit à 17 + indice + i. Ce tirage sans remise interdit les bits adjacents.

P, A et G ont 32 impulsions isolées avec les mêmes extrémités. G comporte 511 zéros consécutifs (indices 256–766, ticks 433–943 inclus), contre 31 entre impulsions dans P. B conserve les 32 bits mais réduit à huit le nombre de salves et déplace les extrémités. Ce contrôle secondaire ne sépare pas tous ces effets.

Le prédicteur et le partenaire observent le même bit effectif, distinct du bit naturel si nécessaire. A(t) au bouton est la copie exacte du bit effectif à t−3, zéro pour les trois premiers ticks. Les trois derniers bits émis sont nuls dans les quatre bras. Ainsi les 32 réponses à la séquence imposée sont toutes reçues aux ticks 180–1 200. Les trois réponses de début d'intervention issues du préfixe doivent aussi être identiques par graine. Les quantités égalisées portent sur le canal effectif et le bouton, sans contraindre le signal cellulaire brut ni l'énergie.

## Critères

1. Vérifier les états initiaux et les 148 octets sur chaque tick du préfixe, la restauration du signal, la séquence effective intégrale, les quantités émises et reçues, le nombre de salves, la copie exacte, la [phase fixe](PASS_11_PHASE_PROTOCOL.md), la parité avec la fin audio et le gain ≤ 768 à chaque perte. Recalculer les erreurs entières de Brier. Dénombrer séparément les échecs de cadence audio historiques. Une erreur technique rend la confirmation incomplète. Conserver les incidents, continuer les autres cas et ne remplacer aucune graine.
2. Inclure dans le contraste les graines au délai actif 3 au tick 176. Moins de 20 éligibles donne un résultat indécis. Une rechute est une transition d'un délai actif vers 255 entre 177 et 1 200, même si elle est suivie d'un retour. Un changement direct de délai est compté séparément. Temps de première perte en pas depuis 176, censure à 1 024. Compter aussi les retours, leur délai depuis la première perte, les ticks actifs et l'état final.
3. **Contraste principal G/P** : effet directionnel fort retenu si au moins 80 % des paires éligibles décrochent uniquement en G et aucune uniquement en P. Choix prospectif d'une réplication sur une large majorité du lot, sans test de population. Sinon critère non satisfait. Publier les quatre effectifs appariés et l'écart de proportions, y compris en cas d'échec.
4. Secondaires descriptifs A/P et B/P selon la même grille, sans substitution au contraste principal. Rapporter le plus long silence et les premières pertes par rapport aux ticks 433–943 pour G et P. Parmi les essais actifs à 432 puis inactifs à 943, mesurer la première réactivation à partir de 944 (première occasion = 1, censure à 257). Un maintien continu ne compte pas comme récupération. Ne pas déduire d'un contraste positif un seuil universel de durée du silence, ni une reconnaissance de joueur.
