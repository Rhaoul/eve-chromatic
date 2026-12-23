# P4 · comment la frontière de récupération se déplace

**Quand la charge diminue, le signal nécessaire pour réactiver la cellule baisse. La survie jusqu'à 512 peut demander beaucoup plus, et un signal plus fort peut de nouveau conduire à l'extinction.** Ce dernier phénomène apparaît dans 1 205 des 20 664 observations menacées. Dans 3 062 observations, aucune amplitude ne sauve la cellule.

[Préenregistrement 87129b1](P4_MOBILE_PROTOCOL.md) · [Synthèse](data/p4_mobile/summary.csv) · [Essais et plages de survie](data/p4_mobile/trials.csv) · [Charge](data/p4_mobile/charge.csv) · [Énergie](data/p4_mobile/energy.csv) · [États croisés](data/p4_mobile/states.csv) · [Ticks](data/p4_mobile/ticks.csv) · [Temps restant](data/p4_mobile/remaining.csv)

## Lecture de la grille

128 graines indépendantes de la campagne précédente (764001–764128), 32 délais d, ticks relatifs 16 à 26. Chacune des 45 056 observations repart de la boucle intacte N, sans intervention antérieure. La cellule 0 reçoit deux lectures égales à v pendant une seule mise à jour. Toutes les valeurs de 0 à 255 sont testées, soit 11 534 336 interventions. Les voisins ne sont pas modifiés. Le banc conserve l'impulsion prévue et suit chaque issue jusqu'à 512 inclus.

D est la première extinction dans N, signal et énergie nuls ensemble. Les 3 061 trajectoires avec extinction fournissent 20 664 observations menacées (t ≤ D) et 13 007 déjà éteintes. Les 1 035 autres trajectoires fournissent 11 385 observations sans extinction naturelle à 512. Les délais et les ticks d'une même graine sont dépendants. Le temps restant D − t est une mesure rétrospective.

- **A** est la plus petite amplitude donnant un signal positif dès la mise à jour testée.
- **R** est la plus petite amplitude permettant de rester sans extinction jusqu'à 512. R indique le début de la première plage de survie. Il ne garantit rien pour les amplitudes supérieures.

![Plages de survie aux délais 1 et 3 de la graine 764001](data/p4_mobile/frontier.svg)

Exemple descriptif sur la première graine. Au délai 1, tick 16, la charge vaut 151 et l'énergie 10. A vaut 74 mais la survie n'est possible que pour **196 à 203 et 252 à 255**. Passer de 203 à 204 fait perdre la récupération. Pour la graine 764003 au même délai et au même tick, avec la même charge et la même énergie, aucune amplitude ne suffit. Au délai 3 de la première graine, A et R coïncident et le minimum passe de 76 à 54 avant de disparaître.

## Énergie, charge et temps restant

| D − t | Énergie avant mise à jour | Observations | Sans solution | R observé | Retour à l'extinction quand v augmente |
|---:|---:|---:|---:|---:|---:|
| 7 | 15–16 | 1 143 | 0 | 76–78 | 377 |
| 6 | 13–14 | 1 282 | 0 | 72–78 | 227 |
| 5 | 11–12 | 2 934 | 0 | 68–74 | 140 |
| 4 | 9–10 | 3 061 | 1 | 64–254 | 220 |
| 3 | 7–8 | 3 061 | 0 | 62–208 | 121 |
| 2 | 5–6 | 3 061 | 0 | 58–152 | 84 |
| 1 | 3–4 | 3 061 | 0 | 54–110 | 36 |
| 0 | 1–2 | 3 061 | 3 061 | — | 0 |

Les amplitudes indiquées sont les extrêmes des minima observés. Dans les 20 664 états menacés, le signal initial vaut zéro. L'énergie décroît de deux unités sans absorption. Elle est donc étroitement liée au temps restant. La grille ne permet pas de séparer leurs effets par ce seul tableau. Au tick fatal, le coût basal épuise les réserves avant toute diffusion. Les 13 007 essais déjà éteints restent également sans solution.

Pour ces états à signal nul et énergie E > 2, les [règles entières de PASS 10](../../platforms/gbc/p10_main.c#L240-L292) donnent la formule suivante, avec q la charge et I l'entrée directe.

```text
A = max(0, 2 × (q div 4 + 1 − (E − 2) div 8 − I))
```

La formule reproduit tous les minima immédiats observés. La charge descend de 8 par mise à jour tant que le signal reste nul. Dans le sous-groupe fixé (deux états consécutifs de signal nul, sans entrée, charge ≥ 8, énergie entre 3 et 9), **A baisse de 4 sur 6 136 transitions sur 6 136**. R baisse de 4 dans 5 882 cas et de 20 à 68 dans les 254 autres, tous au délai 1. La diminution de charge explique exactement le déplacement de A dans ce sous-groupe. Elle ne suffit pas à prévoir R.

Sur les [17 603 transitions consécutives](data/p4_mobile/moves.csv) entre états menacés, R diminue 14 537 fois, augmente 4 fois, apparaît une fois et disparaît 3 061 fois. Les quatre hausses concernent 764027 et 764083 au délai 2 entre 17 et 18, ainsi que 764065 et 764106 au délai 1 entre 16 et 17. Le gain unique concerne 764003 au délai 1 entre 16 et 17. [Distribution des déplacements](data/p4_mobile/shifts.csv).

## Échecs et limites de la prédiction locale

- A et R existent et coïncident dans 17 093 observations menacées. Parmi elles, 873 perdent néanmoins la survie pour au moins une valeur supérieure. Dans 509 autres observations R dépasse A. Une dernière présente un signal positif possible sans aucune survie. Les 510 écarts se concentrent aux délais 1 (508) et 2 (2).
- Dans 1 383 observations menacées, au moins une amplitude produit un signal immédiat suivi d'une extinction, soit 80 528 interventions. Aucune intervention sur ces états ne survit sans signal immédiat. Après réception stricte de l'impulsion (t > d + 1), les 10 674 observations menacées comprennent 1 399 cas sans solution et 1 194 avec retour à l'extinction.
- Chez les témoins naturellement survivants, 236 observations subissent au moins une extinction induite, soit 7 930 interventions. À l'inverse, 530 062 interventions sur 10 508 observations survivent sans signal positif immédiat. L'absence de signal immédiat a donc une portée différente selon l'issue naturelle.

### Les deux contrastes antérieurs

Au tick 22, sur 1 282 observations menacées, 1 100 passent de l'extinction avec 53 à la survie avec 54 (énergie 4, charge 105 à 107). Pour 43 autres, il faut atteindre 56 (charge 108 ou 109). Les 139 restantes sont au tick fatal.

Au tick 23, **aucune des 1 143 observations menacées ne peut être sauvée**, même à 255. Toutes ont atteint D. Les sept bascules 49 → 50 observées sur la grille complète concernent des témoins naturellement survivants. Dans ces sept essais, 49 induit une extinction et 50 préserve la survie. Les [deux exceptions antérieures](P4_T23.md) avaient reçu une unité d'énergie supplémentaire et (53,53) à 22. Cet antécédent est absent de la grille intacte. [Contrastes complets](data/p4_mobile/contrasts.csv).

Ces observations décrivent les amplitudes symétriques et les ticks testés sur cette grille. Elles ne démontrent ni une loi universelle ni une survie indéfinie. La prochaine question serait de comparer à état fixé deux amplitudes adjacentes qui font perdre la survie, en commençant par 203 et 204 sur la première graine, pour dater la première divergence d'énergie, d'absorption et de charge.

## Reproduction et intégrité

Base `ecd7a61`, Windows, GCC MSYS2 16.1.0, C99 entier `-std=c99 -O2 -Wall -Wextra -pedantic -Werror`, Python 3.12.9 et PyBoy 2.9.0. Depuis la racine avec ROM PASS 10 et symboles de référence, choisir un dossier neuf.

```sh
python -B experiments/p4_mobile.py build/p4_mobile
python -B experiments/p4_mobile_summary.py build/p4_mobile/analysis build/p4_mobile/analysis
python -B experiments/p4_mobile_plot.py build/p4_mobile/analysis
python -B experiments/p4_mobile_audit.py build/p4_mobile
```

Pour recompter depuis les [archives](data/p4_mobile/), exécuter `python -B experiments/p4_mobile_summary.py docs/reports/data/p4_mobile build/p4_recount` puis `python -B experiments/p4_mobile_plot.py build/p4_recount`. Les dix CSV et la figure ont été reproduits à l'identique.

Le [banc C99](../../experiments/p4_mobile.c) vérifie la restitution de l'état et les lectures propres de N. Pour une même observation, une suite calculée n'est réutilisée qu'après égalité intégrale des 148 octets après intervention. Les 384 rejeux prévus depuis la fin de la préparation concordent à chaque tick. Les [32 témoins PyBoy](data/p4_mobile/parity.json) concordent sur 24 768 ticks, dont les 352 états de départ testés. L'analyse Python recalcule chaque signal immédiat. Un [audit supplémentaire](../../experiments/p4_mobile_audit.c) rejoue sans réutilisation toutes les amplitudes des 1 383 courbes menacées avec au moins une réactivation transitoire et des 236 courbes avec extinction induite chez les témoins survivants. Les 414 464 signaux et dates concordent. Les interventions restent sur hôte. Aucun changement de noyau, de ROM, d'oubli ou de seuil.

Dans les huit fichiers txt.xz, chaque ligne donne graine, délai, tick, D (0 si aucune extinction), état initial en hexadécimal, puis 256 blocs hexadécimaux ordonnés par amplitude (deux chiffres de signal et trois de date d'extinction, 000 si absente). Dans trials.csv, une case vide pour A ou R indique l'absence de solution, spans donne les intervalles inclusifs et reversal une perte de survie quand l'amplitude augmente. Les tableaux par charge, énergie, temps restant, état et tick concernent les observations menacées.
