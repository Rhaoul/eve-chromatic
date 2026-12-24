# P4 · Une unité de charge après le tick 20, délai 16

Sur les 24 états appariés, **107 permet la reprise et 108 mène à
l’extinction au tick 22**. Les deux prévisions du [protocole gelé](P4_D16_UNIT_PROTOCOL.md)
(`b0ac18e`) tiennent sans exception jusqu’au tick 512.

## Comparaison à état fixé

Les 12 graines de [l’échange précédent](P4_D16_CHARGE.md) avaient été
retenues pour leur réponse non monotone aux énergies 3, 4 et 5.
B3 et B4 désignent l’énergie imposée après le tick 16. Pour chacune
des deux trajectoires de chaque graine, le banc restaure l’état après
20, fixe une fois la charge centrale et conserve les 147 autres octets.
Les 492 mises à jour suivantes sont libres, y compris après extinction.

| Base | Charge après 20 | Signal à 21 | Absorption à 22 | Énergie après 22 | Extinctions à 22 | Survies à 512 |
|---|---:|---:|---:|---:|---:|---:|
| B3 | 107 | 1 | 4 | 3 | 0/12 | 12/12 |
| B3 | 108 | 0 | 0 | 0 | 12/12 | 0/12 |
| B4 | 107 | 1 | 4 | 4 | 0/12 | 12/12 |
| B4 | 108 | 0 | 0 | 0 | 12/12 | 0/12 |

Le tick 21 explique le basculement. Sans stimulation directe, la
diffusion vaut 27 dans les 48 essais. Après le coût basal de 2, il
reste 1 ou 2 unités d’énergie. La division entière de la charge par
4 retire 26 à la diffusion pour 107 et 27 pour 108. Le signal résiduel
de 1 suffit à ouvrir l’absorption au tick suivant. Avec un signal nul,
le coût basal suivant épuise les deux réserves.

Aucune inversion sur 24 paires, aucune absorption suivie d’extinction
et aucune reprise après le premier zéro simultané du signal et de
l’énergie. À 512, les survivantes ont un signal de 65 à 68 et une
énergie de 121 à 127.

## Ce qui reste différent

À charge égale, les quatre champs centraux (signal, charge, énergie,
poids) diffèrent entre B3 et B4 dès 21. Avec 108, ils coïncident de
22 à 512 sur les 12 graines. Avec 107, six paires diffèrent encore à
512. Pour les six autres, la dernière différence tombe à 83 (deux
graines), 85, 93, 95 ou 396. La même issue peut donc recouvrir des
trajectoires distinctes.

Les 24 bras déjà disponibles sont identiques octet par octet aux
archives (16 à 107, 8 à 108). Pour les 24 combinaisons nouvelles,
la comparaison au même quotient initial donne deux résultats.

- Sur 16 comparaisons de 108 à 109, seul le champ de charge centrale
  peut différer. Les 148 octets coïncident à 512.
- Sur 8 comparaisons de 107 à 106, le signal diverge pour la première
  fois à 25 dans les huit cas. Les charges entrantes valent alors 76
  et 75, de part et d’autre d’un autre multiple de quatre. Toutes
  survivent, mais les états complets diffèrent encore à 512 pour
  776026 et 776064 en B3.

L’égalité du quotient initial échoue donc à prédire l’identité de
toute la trajectoire. La frontière 107–108 est établie sur ces états
sélectionnés, avec une diffusion commune de 27. Sur un lot indépendant,
il resterait à vérifier si la frontière du signal à quatre fois la
diffusion prédit aussi l’issue quand la diffusion varie.

## Contrôles et reproduction

Deux exécutions C99 concordent. Le rejeu continu depuis P4 et la
restauration concordent également. Le recalcul entier couvre 377 856
transitions cellulaires. PyBoy vérifie les 12 références intactes
sur 774 ticks chacune. Les interventions sont exécutées sur le banc
natif. Noyau, ROM, oubli et seuils inchangés.

Depuis la racine avec un répertoire de collecte neuf, GCC, Python
et PyBoy disponibles, exécuter les deux premières commandes. La
troisième reconstruit les trois CSV depuis les archives publiées.
Le recomptage a reproduit chaque CSV octet par octet.

```sh
python -B experiments/p4_d16_unit.py build/p4_d16_unit
python -B experiments/p4_d16_unit_summary.py build/p4_d16_unit/analysis build/p4_d16_unit/analysis
python -B experiments/p4_d16_unit_summary.py docs/reports/data/p4_d16_unit build/p4_d16_unit/recount
```

[Archives](data/p4_d16_unit/) · `parity.json` donne les empreintes et
l’ordre des graines puis des bras (B3/107, B3/108, B4/107, B4/108).
Dans `runs.bin.xz`, chaque tick de 21 à 512 contient 148 octets d’état,
16 entrées et 16 absorptions. `ticks.csv` détaille la cellule 0,
`outcomes.csv` les issues et écarts historiques, `pairs.csv` les
écarts entre bases à charge égale. Une date nulle indique un événement
absent de la période observée.
