# P4 au tick 22 · signaux intacts et bande sans impulsion

**La bande sans impulsion distingue 205 paires sur 205. Après diffusion entière, le membre positif donne toujours 27 et le négatif 26.** Les lectures intactes sont identiques dans chaque paire par construction. L'écart d'une unité sur la bande est une observation sur cette cohorte sélectionnée. L'organisme intact n'a pas accès à cette bande.

[Préenregistrement 26cbae8](ABC22_TAPE_PROTOCOL.md) · [Paires](data/abc22_tape/pairs.csv) · [Observations distinctes](data/abc22_tape/changes.csv) · [Synthèse](data/abc22_tape/summary.json) · [Contrôles](data/abc22_tape/parity.json)

## Quelles lectures compare-t-on ?

Rejeu exact des [205 conflits de l'union ABC22](ABC22.md) sur 190 instants critiques et 170 négatifs distincts. Aucune nouvelle graine. Deux membres sont opposés lorsque seul l'un vérifie le critère de substitution bilatérale. Une observation peut participer à plusieurs paires.

Après la même préparation P4, N reçoit l'impulsion d'essai au délai d. La bande T provient d'une trajectoire de même graine sans cette impulsion. Les deux signaux sont ceux des cellules 15 et 1 avant la mise à jour relative 22, donc après 256 + 4 + 21 mises à jour. Dans J, la cellule 0 reçoit T tout en subissant l'impulsion. U est la trajectoire N recevant T au seul tick 22, V la trajectoire J recevant à ce tick les signaux de N.

## Comparaison entre membres de chaque paire

| Lecture | Paires distinguées | Paires encore confondues |
|---|---:|---:|
| N, gauche et droite | 0 | 205 |
| T, gauche seule prise en compte | 205 | 0 |
| T, droite seule prise en compte | 205 | 0 |
| T, couple ordonné | 205 | 0 |
| Écarts signés T − N | 205 | 0 |
| Diffusion de T dans le receveur N | 205 | 0 |

Les deux côtés diffèrent ensemble dans les 205 paires. Le positif dépasse le négatif de 1 par côté dans 157 paires, de 2 dans 46 et de 3 dans 2. Aucun écart isolé à gauche ou à droite. Comme N est commun à chaque paire, le contraste des écarts T − N redonne celui de T. Aucun des 190 positifs ni des 170 négatifs ne conserve d'opposé dans ses paires après lecture de T, y compris après diffusion.

Pour un couple (g, h), la diffusion vaut la partie entière de (w × g + (64 − w) × h + 64 × x) / 128, avec le poids gauche w et le signal x du receveur N. Sur les 360 observations, w = 32, x = 0 et les deux côtés sont égaux dans chaque source. On retrouve donc la diffusion en divisant un seul signal par deux et en tronquant. Ce calcul garde le receveur N fixe.

| Observations distinctes | Couple T | Diffusion T | Diffusion N |
|---|---|---:|---|
| 190 positives | (54, 54) × 166 ou (55, 55) × 24 | 27 | 24 à 26 |
| 170 négatives | (52, 52) × 24 ou (53, 53) × 146 | 26 | 24 à 26 |

Dans toutes les observations, la cellule 0 de la trajectoire sans impulsion s'éteint au tick 21. Les signaux T mesurés au tick 22 appartiennent à ses voisins. Dans N, la cellule 0 s'éteint au tick 23 pour les deux classes. Les issues (N, J, U, V) valent (23, 0, 0, 23) chez les positifs et (23, 23, 23, 23) chez les négatifs, zéro désignant l'absence d'extinction observée à 512 ticks.

Exemple à délai identique, d = 8 et s = 14. Les graines 760531 et 760571 ont toutes deux (49, 49) dans N, soit 24 après diffusion. Dans T, elles donnent respectivement (54, 54) et (53, 53). La substitution évite l'extinction pour 760531 seulement.

## Échecs et limites

**Détecter simplement un changement entre N et T ne suffit pas.** Les deux signaux augmentent chez les 190 positifs et chez 169 des 170 négatifs. Pour 760577 à d = 3, ils restent à (52, 52). Chez cinq autres négatifs au même délai (760018, 760157, 760344, 760411, 760821), le passage de 52 à 53 disparaît à la division entière. La diffusion augmente donc aussi chez 164 négatifs. Son augmentation de 2 unités se rencontre chez 170 positifs et 14 négatifs.

La séparation 27 contre 26 est descriptive. Les étiquettes ont elles-mêmes été obtenues en échangeant ces sources. Cette sélection, la répétition de certains membres et la symétrie des voisins limitent la portée du résultat. On ne peut conclure à un seuil général, au rôle causal d'un côté particulier ou à l'absence d'information ailleurs dans la trajectoire intacte.

La prochaine expérience pourrait imposer au seul tick 22 les couples (52, 52), (53, 53), (54, 54) et (55, 55) au même état N restauré, puis laisser reprendre la boucle jusqu'à 512. Vérifier si l'issue bascule entre 53 et 54 à état fixé, en publiant les exceptions. Cette intervention reste à préenregistrer.

## Reproduction et intégrité

Base `f33c447`, Windows, GCC MSYS2 16.1.0, C99 entier `-std=c99 -O2 -Wall -Wextra -pedantic -Werror`, Python 3.12.9 et PyBoy 2.9.0. Depuis la racine avec ROM PASS 10 et symboles de référence, choisir un dossier neuf.

```sh
python -B experiments/abc22_tape.py build/abc22_tape
python -B experiments/abc22_tape_summary.py build/abc22_tape/analysis build/abc22_tape/analysis
```

Pour recompter les [relevés bruts](data/abc22_tape/donors.csv), utiliser `python -B experiments/abc22_tape_summary.py docs/reports/data/abc22_tape build/tape-recount`. Dans changes.csv, nl/nr et tl/tr désignent les signaux N et T, dl/dr leurs écarts T − N, fn/ft les diffusions et df leur différence. Dans pairs.csv les écarts sont calculés positif moins négatif sur T. Chaque identifiant suit graine/préparation/d/s.

Les deux exécutions du [banc C99](../../experiments/abc22_tape.c) concordent. Les 360 clés et quadruplets N/J/U/V sont identiques aux archives ABC22. Les substitutions intégrales concordent avec les reprises sur état sauvegardé. Sous PyBoy à phase fixe, les 32 observations prévues donnent 32 trajectoires avec impulsion et 28 sans impulsion après déduplication, soit 46 440 ticks vérifiés. Les signaux des deux sources concordent. Le recomptage reproduit les deux CSV dérivés et le JSON à l'identique. La division directe des signaux symétriques confirme les 205 écarts de diffusion.

Aucun changement du noyau, de la ROM, de l'oubli ou des seuils. Aucune bande ajoutée à l'organisme.
