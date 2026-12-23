# P4 · intervention à état fixé au tick 22

**Pour chacun des 360 états testés, passer de (53,53) à (54,54) pendant une seule mise à jour évite l'extinction observée au tick 23. Les 360 trajectoires avec 54 atteignent le tick 512 sans extinction.** Le critère strict du [préenregistrement 360157b](ABC22_FIXED_PROTOCOL.md) est satisfait.

[Relevés par essai](data/abc22_fixed/arms.csv) · [Profils appariés](data/abc22_fixed/profiles.csv) · [Décomptes](data/abc22_fixed/summary.json) · [États et sorties brutes](data/abc22_fixed/runs.txt) · [Parité](data/abc22_fixed/parity.json)

## Quatre reprises du même état

Reprise des [205 paires ABC22](ABC22_TAPE.md), soit 360 observations distinctes issues de 263 graines, sans nouveau tirage. Les 360 états complets diffèrent entre eux. Pour chaque observation, les quatre bras repartent du même état intact N de 148 octets après la préparation P4 et 21 mises à jour relatives. Le banc remplace uniquement les signaux gauche et droit lus par la cellule 0 à la mise à jour 22. Les voisins conservent leurs états. Dès 23, chaque trajectoire suit sa propre boucle naturelle jusqu'à 512 inclus.

| Couple imposé | Extinctions au tick 23 | Autres extinctions | Sans extinction à 512 | Signal à 512 | Énergie à 512 |
|---|---:|---:|---:|---:|---:|
| (52,52) | 360 | 0 | 0 | 0 | 0 |
| (53,53) | 360 | 0 | 0 | 0 | 0 |
| (54,54) | 0 | 0 | 360 | 65–69 | 119–128 |
| (55,55) | 0 | 0 | 360 | 65–69 | 119–128 |

Le contraste 53 → 54 évite l'extinction chez les 190 anciens positifs et les 170 anciens négatifs. Aucun cas d'extinction provoquée, persistante ou absente dans les deux bras. Les deux membres des 205 paires suivent ce profil. Les anciennes classes décrivaient l'effet de la bande propre à chaque essai. Les 170 négatifs récupèrent eux aussi quand le banc leur donne 54.

## Comment une unité de signal change la suite

Les [règles entières de PASS 10](../../platforms/gbc/p10_main.c#L240-L292) permettent de reconstituer les deux mises à jour. Dans cette sélection, la cellule commence le tick 22 avec un signal nul, 4 unités d'énergie, une ressource de 64 et une charge de 105, 106 ou 107. Aucune entrée directe à ce tick. La charge divisée par 4 et tronquée vaut toujours 26.

1. Au tick 22, la cellule n'absorbe rien puisque son signal est nul. Le coût basal de 2 laisse 2 unités d'énergie. Avec deux signaux égaux à v, la diffusion vaut la partie entière de v/2. Le nouveau signal vaut donc 26 − 26 = 0 pour 52 et 53, ou 27 − 26 = 1 pour 54 et 55. Dans les deux cas, le coût d'activité est nul.
2. Au tick 23, un signal nul laisse l'absorption à zéro. Le coût basal épuise les deux dernières unités. Un signal de 1 ouvre au contraire une demande de 4 unités, toutes absorbées. La cellule termine ce tick avec 4 unités d'énergie et un signal de 2 dans 247 observations ou de 3 dans 113, pour chacun des deux bras hauts.

La différence décisive au tick 22 porte sur le signal. L'écart d'énergie apparaît un tick plus tard. Le calcul à partir des états bruts concorde avec les signaux au tick 22 et les absorptions et énergies aux ticks 22 et 23 des 1 440 essais.

## Échecs et limites

Les deux valeurs basses échouent à maintenir la cellule dans les 720 essais correspondants. Aucune différence entre 52 et 53 sur les 148 octets à chacun des 491 ticks comparés par état. Même égalité entre 54 et 55. L'augmentation d'une unité n'a donc d'effet qu'entre les deux valeurs centrales parmi les quatre testées.

L'intervention établit un effet causal dans ces états P4 sélectionnés pour leur ambiguïté. La répétition de graines et le partage d'observations entre paires empêchent de compter 205 réplications indépendantes. La charge, l'énergie et le signal de départ sont très contraints. Aucune conclusion sur un seuil universel, sur la survie au-delà de 512 ou sur la capacité de l'organisme à choisir ces signaux.

Prochaine hypothèse à préenregistrer sur une grille P4 indépendante, sans sélection par ambiguïté, mesurer la fréquence des états où le passage de 53 à 54 suffit encore et décrire les exceptions selon la charge, le signal et l'énergie disponibles avant intervention.

## Intégrité et reproduction

Base `2c55548`, Windows, GCC MSYS2 16.1.0, C99 entier `-std=c99 -O2 -Wall -Wextra -pedantic -Werror`, Python 3.12.9 et PyBoy 2.9.0. Depuis la racine avec ROM et symboles de référence PASS 10, choisir un dossier neuf.

```sh
python -B experiments/abc22_fixed.py build/abc22_fixed
```

Pour recompter les sorties archivées sans relancer les simulations, exécuter `python -B experiments/abc22_fixed.py docs/reports/data/abc22_fixed build/fixed-recount`. Les deux CSV et le JSON dérivés ont été reproduits à l'identique.

Les deux exécutions du [banc C99](../../experiments/abc22_fixed.c) concordent. Vérification des clés et des quatre issues N/J/U/V contre les archives. La lecture forcée des propres signaux de N reproduit N octet par octet. Celle de la bande sans impulsion reproduit l'issue de U. Chaque bras rejoué depuis la fin de la préparation reproduit les 148 octets de chaque état de la reprise à partir de 21, sans arrêt anticipé. Les 32 trajectoires intactes contrôlées sous PyBoy à phase fixe concordent sur 24 768 ticks, y compris les états de départ. Seul le banc hôte réalise les interventions. Noyau, ROM, oubli et seuils inchangés.

Dans runs.txt, chaque ligne donne graine, délai, extinction sans impulsion, N/J/U/V, deux signaux de bande, puis un bloc hexadécimal (148 octets de départ et neuf instantanés ABC de 13 octets). Suivent quatre blocs dans l'ordre 52 à 55, de death à e512 selon arms.csv. Death vaut zéro sans extinction observée. Divergence est renseigné pour 53 et 55 par rapport au bras précédent, zéro si identiques ou hors comparaison. Target est la classe historique. Dans profiles.csv, t52 à t55 donnent le premier tick d'extinction de chaque bras.
