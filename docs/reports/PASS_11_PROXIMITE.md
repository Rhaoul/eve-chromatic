# PASS 11 — Proximité des impulsions à coupure fixe

**Rapprocher les impulsions de la coupure prolonge le maintien du délai 3 de 56 ticks en médiane appariée.** L'effet a le même signe sur les 24 graines, avec une augmentation à chacun des quatre déplacements. Le maintien supplémentaire retarde la perte sans l'empêcher. Les 144 essais retrouvent le délai 3 au même tick.

[Préenregistrement](PASS_11_PROXIMITE_PROTOCOL.md) publié dans `2844bff` avant acquisition · [banc](../../experiments/pass11_recency.py) figé dans `bd21fa3` · [mesures par graine](data/pass11/recency.csv) · [synthèse](data/pass11/recency.json).

## Comparaison

Les 24 graines 71 001 à 71 024 fournissent chacune six sessions. Les 176 premiers ticks restent naturels et identiques. Dans les cinq bras principaux, on déplace un intervalle de 127 zéros parmi quatorze intervalles de sept zéros. On conserve les deux premières impulsions (192 et 200) et les deux dernières (424 et 432). L'âge d'une impulsion vaut 432 moins son tick d'apparition. Plus l'âge moyen est faible, plus les impulsions sont proches de la coupure.

Dans les six bras, les 16 impulsions précédant le silence et les 16 suivantes sont isolées. Les 32 fronts montants et 32 descendants sont vérifiés après le préfixe. Le silence du canal émis couvre les ticks 433 à 943. Le partenaire continue de copier à délai 3. La dernière réponse au groupe précédent arrive donc à 435. Les 32 copies des impulsions imposées sont reçues, avec les mêmes réponses résiduelles du préfixe au sein de chaque graine. Les 16 impulsions de reprise commencent à 944 et se succèdent tous les 16 ticks.

![Calendriers des 16 impulsions avant le silence et durées de maintien mesurées](data/pass11/recency.svg)

Le maintien compte les ticks de silence encore verrouillés avant la première perte. Les gains sont les médianes de la différence entre les erreurs moyennes de base et au délai 3. Les extrêmes portent sur les 24 graines de chaque ligne.

| Calendrier | Âge moyen (ticks) | Gain à 432 | Gain à 435 | Gain à 943 | Maintien médian [min–max], ticks |
|---|---:|---:|---:|---:|---:|
| Distant, k = 14 | 165 | 4 044 | 4 402 | 36 | 226 [185–231] |
| k = 11 | 142,5 | 4 819 | 5 137 | 53,5 | 246,5 [212–251] |
| Centre, k = 8 | 120 | 5 456 | 5 759 | 66,5 | 261,5 [231–266] |
| k = 5 | 97,5 | 5 994 | 6 284,5 | 76,5 | 273 [246–278] |
| Proche, k = 2 | 75 | 6 462,5 | 6 742 | 84,5 | 282 [258–287] |
| Témoin régulier | 120 | 5 321 | 5 682,5 | 64 | 258,5 [227–264] |

**Contraste principal proche moins distant.** Les 24 paires sont éligibles, avec 24 différences positives, aucune nulle ou négative. Le critère de 80 % est satisfait. La médiane des différences est de +56 ticks, avec +55 pour la graine 71 015 et +73 pour 71 002 aux extrêmes. La progression strictement croissante sur les cinq positions pour chaque graine est un constat secondaire.

**Centre moins régulier.** Les deux calendriers ont le même âge moyen de 120 ticks. Le centre tient de 2 à 4 ticks de plus chez chacune des 24 graines, avec une médiane de +3. Cette petite différence reproductible indique que la moyenne seule ne décrit pas complètement l'effet des espacements.

## Pertes et reprises

Les 144 trajectoires sont au délai 3 à 176 et à 432. Aucune perte avant le silence, une seule perte pendant celui-ci par session et aucune réactivation avant la reprise. Aucun changement direct de délai. Les gains de sortie vont de 763 à 768. Aucune censure ni exclusion.

Au tick 943, toutes les trajectoires sont en abstention. Toutes retrouvent le délai 3 au tick 1 010, à la 67ᵉ occasion de la fenêtre commune de 96 ticks. Les 24 différences appariées de récupération sont nulles. Le délai 3 reste actif en fin de session. La quatrième réponse de reprise, au tick 995, fait passer le gain de 1 245–1 302 au tick précédent à 1 720–1 777. Le délai 3 reste ensuite le meilleur avec un gain ≥ 1 536 pendant les 16 confirmations, comme dans la [passe précédente](PASS_11_POSITION.md).

## Lecture complémentaire des erreurs

Après examen des résultats, les deux termes du gain ont été comparés séparément au tick 432. Entre les bras proche et distant, l'erreur entière de base augmente de 2 363 à 2 559 unités par paire (médiane +2 423). L'erreur du prédicteur au délai 3 augmente de 0 à 3 unités (médiane 0). L'avantage relatif supérieur du délai 3 vient donc presque entièrement de la difficulté accrue du prédicteur de base, qui n'utilise que la réponse précédente.

Cette décomposition est descriptive. Elle ne démontre pas à elle seule que la différence de gain initial explique chaque tick de maintien. La position de l'intervalle de 127 zéros, le nombre d'impulsions récentes et l'âge moyen changent ensemble. Le témoin régulier change aussi les espacements. Aucune durée universelle de mémoire ni capacité de reconnaissance humaine n'est déduite de ce lot.

Prochaine hypothèse possible : deux historiques ayant les mêmes intervalles, le même âge moyen et des ordres différents conservent-ils un écart de maintien ? Permuter plusieurs intervalles en conservant la somme des dates permettrait de contrôler le facteur supplémentaire qui distingue ici centre et régulier.

## Intégrité, limites et reproduction

- Windows x86-64, Python 3.12.9, PyBoy 2.9.0, CGB accéléré, son émulé. Même [intervention temporaire en WRAM émulée](PASS_11_RAREFACTION.md), avec restauration du signal de la cellule 8 avant la prédiction. Aucun changement de la ROM, du noyau, de l'oubli 1/128, de l'émission à 84, des seuils 1 536 et 768 ou des 16 confirmations. Empreinte SHA-256 PASS 10 vérifiée avant et après, `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133`.
- 144/144 sessions complètes. Les états initiaux et les préfixes avant la première différence d'émission sont égaux pour les 360 comparaisons entre bras. Le recalcul entier des 1 555 200 moyennes d'erreur de Brier concorde. Une seconde lecture des traces binaires vérifie les calendriers, les réponses, les empreintes, les gains et les durées appariées.
- 172 800 états de 148 octets identiques entre fin audio et [phase fixe](PASS_11_PHASE.md), 172 656 intervalles fixes conformes à six VBlank. L'exigence historique de cadence en fin audio échoue sur 144/144 traces (5 808 intervalles de cinq, 161 139 de six et 5 709 de sept). Aucun test humain ou matériel.
- Le calendrier régulier a été vérifié sur l'ancienne trace centrale 61 001 avant la campagne. Cette trace est exclue des résultats.

Depuis la racine, avec les fichiers `build/gbc/eve_p10.gbc` et `.sym` de référence, utiliser un dossier neuf et Python sans optimisation.

```sh
python -B experiments/pass11_recency.py build/p11_recency_run --workers 12
python -B -c "from pathlib import Path as P; assert all((P('build/p11_recency_run')/f).read_text()==(P('docs/reports/data/pass11')/f).read_text() for f in ('recency.csv','recency.json'))"
```

Dans le CSV, `k` indique le nombre d'impulsions précédant l'intervalle de 127 zéros (0 par convention pour le témoin régulier), `m` vaut toujours 16, `held` donne le maintien et `recovery96` l'occasion du retour. Dans le JSON, les triplets donnent minimum, médiane et maximum. La figure utilise les calendriers et les valeurs de `held`. Pour décomposer le gain, lire dans `trace.bin` l'état de 148 octets du tick 432 à partir de 431 × 148, puis les entiers non signés petit-boutistes de 16 bits aux décalages 114 (base) et 122 (délai 3).
