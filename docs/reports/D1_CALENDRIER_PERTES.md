# D1 — Calendrier des pertes et destination collective

31 décembre 2026. **Qualification exploratoire**, mêmes huit graines que [D1](D1_ECOLOGIE_PILOTE.md), durée 48. Pas de nouveau lot, pas de modification du noyau PASS 10 ni des critères historiques.

## Contrôle du calendrier

Le témoin M du pilote neutralisait les cellules au cut (tick 432), alors que F avait déjà récupéré 128 ticks. M finit lui aussi par se stabiliser : le contraste initial de constance n'est pas une preuve d'un effet propre à la famine. Deux nouveaux témoins, régénération constante 6 :

- R : appliquer le masque final de F en une fois **après** le tick 304 (fin de famine), puis laisser 128 ticks de relaxation. Pour les graines 1 et 2, ce masque anticipe de 1 tick la mort des sites 5 et 11 : ce n'est pas exactement le masque de F à la fin de famine.
- J : reproduire chaque perte de F au tick exact de sa première non-viabilité. Après le calcul complet du tick (y compris prédicteur), mettre à zéro le signal et l'énergie des sites concernés. Conserver tous les autres octets de l'état propre du témoin : charges, poids, réserves, prédicteur, RNG, horloge. Les masques de fin de tick sont identiques à F sur tout l'historique.

Pour chaque témoin, même âge et graine RNG, même préparation de 256 ticks. À 432, rejouer deux suites de 256 ticks : libre et impulsion de 128 au même site vivant que F, au premier tick seulement. Site 0 et site 8 non viables. Comparer les ensembles de cycles exacts des 80 octets cellules + réserves (phase indifférente), pas l'intégralité des 148 octets horloge/RNG comprise.

## Résultat

| Observable au cut | Famine F | R | J |
|---|---:|---:|---:|
| Point fixe (80 octets) dès le cut | 7/8 | 8/8 | 8/8 |
| Période 2 | 1/8 | 0/8 | 0/8 |
| Cycle tardif disjoint de F (phase indifférente) | — | 8/8 | 8/8 |

En J, distance minimale entre phases des cycles appariés : signal L1 6–24, énergie L1 96–164. La même succession de pertes suffit ici à reproduire l'immobilité, **mais pas l'état auquel mène la famine**. Ce contraste n'isole pas un mécanisme précis : les réserves, les trajectoires énergétiques avant la mort et les effets immédiats de celle-ci sont différents, notamment puisque J force la mort après le calcul du tick.

L'écart terminal entre trajectoires libre/impulsée en F dépasse celui en J sur le signal dans 7/8 cas (1 égalité); sur l'énergie, 4/8 (1 égalité). Pas de nouvelle perte sur cette fenêtre. Ces résidus à horizon fixé ne sont pas une mesure générale de résilience.

### Cas minimal : 0xD07E0003

Perte de 8 à 295; de 4,12 à 298; de 3,13 à 299; de 0,1,2,14,15 à 300.

| Site vivant | 5 | 6 | 7 | 9 | 10 | 11 |
|---|---:|---:|---:|---:|---:|---:|
| F signal | 68 | 71 | 70 | 70 | 71 | 68 |
| J signal | 70 | 71 | 60 | 60 | 71 | 70 |
| F énergie | 192 | 200 | 217 | 217 | 200 | 192 |
| J énergie | 201 | 223 | 250 | 250 | 223 | 201 |

Signal résiduel après l'impulsion : 11 dans les deux cas, malgré des destinations distinctes.

## Reproduction

```sh
python experiments/d1_ecologie.py pilot
python experiments/d1_timing.py pilot/run1.csv timing
```

[summary.csv](data/d1_timing/summary.csv), [losses.csv](data/d1_timing/losses.csv), [fixture_seed3.csv](data/d1_timing/fixture_seed3.csv), [parity.json](data/d1_timing/parity.json). GCC C99, deux exécutions identiques; empreinte du pilote épinglée, entrée et évolution RNG, horloge, réserves, masques et absence de nouvelle mort vérifiées. Les interventions sont natives, pas des événements de la ROM. Ne pas modifier le résultat du pilote ; choisir les endpoints avant de réserver un jeu indépendant.
