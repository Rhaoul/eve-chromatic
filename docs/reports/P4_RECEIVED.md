# P4 · prédire juste après réception de l’impulsion

**La survie à 512 est beaucoup mieux prédite à réception que lors du
premier silence sur les mêmes 1 805 essais.** L’exactitude équilibrée
du couple énergie–charge passe de 57,06 % à 99,90 %. L’énergie seule
donne exactement les mêmes décisions à réception. La prévision de
supériorité stricte du couple échoue. Pour la reprise, le test est
indécis faute de cas négatifs.

[Protocole b962c14](P4_RECEIVED_PROTOCOL.md) ·
[Tables gelées dans 3fa2f05](data/p4_received/train/tables.json) ·
[Scores](data/p4_received/test/scores.csv) · [Conflits](data/p4_received/test/conflicts.csv) ·
[Essais individuels](data/p4_received/test/cases.csv)

## Qui a déjà repris ?

Base `c782b8c`. Graines de calibration 773001–773128 puis évaluation
774001–774128 après publication des tables. Pour chaque graine, 32
délais d’une impulsion unique, boucle N intacte. La cellule 0 reçoit
128 à r = d + 1. Les mesures suivent immédiatement cette mise à jour.
Le premier silence finit à t après quatre ticks sans demande. Une
reprise exige une absorption positive strictement après t.

| Situation à r | Calibration | Évaluation | Survie à 512 en évaluation |
|---|---:|---:|---:|
| Éteinte avant r | 1 523 | 1 524 | 0 |
| Éteinte à r | 127 | 127 | 0 |
| Vivante, premier silence inachevé | 640 | 640 | 3 |
| Reprise déjà observée | 12 | 12 | 12 |
| Aucune reprise, signal encore nul | 0 | 0 | 0 |
| Aucune reprise, signal redevenu positif | 1 794 | 1 793 | 1 033 |

Les 1 651 cellules éteintes à réception n’avaient connu aucune reprise.
Les 12 reprises déjà observées en évaluation viennent toutes de la
graine 774043, délais 21 à 32. L’absorption reprend à 22, une fois au
tick de réception et onze fois avant. Ces douze délais partagent leur
histoire avant l’appui. Les 640 essais où le premier silence reste à
achever participent uniquement au test complémentaire de survie.

## Reprise future R · une seule classe

Dans les deux lots, chaque cellule vivante ayant terminé le silence
sans encore reprendre absorbe à r + 1. La [demande](../../platforms/gbc/p10_main.c#L238-L255)
dépend du signal avant la mise à jour. Le signal positif observé après
r permet donc une demande au tick suivant. Aucune cellule de ce groupe
ne reste silencieuse après réception. Les 1 793 reprises d’évaluation
comprennent **760 extinctions au tick 23**.

Sans négatif de calibration, la règle de vote strict donne mécaniquement
zéro partout. Les 1 793 faux négatifs affichés pour R à réception
traduisent cette dégénérescence. L’ancienne table donne 1 778 vrais
positifs et 15 omissions. Aucune spécificité ne peut être mesurée.
Les 43 couples observés ne présentent aucun conflit pour R.

## Survie S · évaluation appariée

Population vivante ayant terminé le premier silence à r, reprise déjà
survenue ou encore attendue. 1 045 survies et 760 extinctions. L’ancienne
table EQ est celle de [P4_QUIET4](P4_QUIET4.md), appliquée à t. Les autres
tables lisent l’état à r. Même vote entier équilibré, égalité ou case
inédite classée négative. Aucun délai ni signal fourni aux tables.

| Mesure | VP | FP | VN | FN | Exactitude équilibrée |
|---|---:|---:|---:|---:|---:|
| Couple à t | 1 018 | 633 | 127 | 27 | 57,06 % |
| Constant négatif | 0 | 0 | 760 | 1 045 | 50,00 % |
| Énergie à r | 1 043 | 0 | 760 | 2 | 99,90 % |
| Charge à r | 1 037 | 0 | 760 | 8 | 99,62 % |
| Couple à r | 1 043 | 0 | 760 | 2 | 99,90 % |

Les 12 reprises déjà observées sont toutes classées en survie. Les deux
omissions sont dans le groupe qui attend encore sa première absorption.
Aucune case inédite à réception. Les deux cases inédites de l’ancienne
table couvrent 27 essais. Le sous-ensemble est sélectionné à r. Cette
comparaison associe un changement de moment et de calibration. Elle
ne mesure pas la performance prospective sur toute la grille à t.

### Les deux erreurs

Sur 55 couples à r, seul **E = 12, Q = 179** est mixte. Les 103 essais
correspondants ont d = 11. Parmi eux, 101 s’éteignent à 23. Les graines
774052 et 774117 reprennent à 13 et survivent à 512. Deux erreurs sont
le minimum descriptif pour toute décision déterministe sur ce couple.
Observation exploratoire, leur signal vaut 102 à r comme dans 76 des
101 extinctions. Ajouter ce signal seul ne lèverait donc pas le conflit.

### Toutes les vivantes

Sur 2 445 essais, la table complémentaire EQ obtient 1 046 VP, 0 FP,
1 397 VN et 2 FN (99,90 %). Elle classe correctement les 640 cas précoces.
L’énergie seule manque quatre survies (99,81 %) et la charge onze
(99,48 %), sans FP. Le même couple mixte subsiste parmi 69 couples.
La prise en compte des 640 cas précoces change donc la comparaison avec
l’énergie seule. Les résultats restent propres aux entrées P4.

## Reproduction

C99 hôte GCC 16.1.0 MSYS2, Python 3.12.9. Deux flux natifs identiques
par lot, entrée contrôlée à chaque tick, états conformes à N, premier
silence et absorptions recalculés. Les 32 contrôles PyBoy à phase fixe
concordent sur 774 ticks chacun ([calibration](data/p4_received/train/parity.json),
[évaluation](data/p4_received/test/parity.json)). Le recomptage des CSV
est identique. Noyau, ROM, oubli et seuils inchangés.

```sh
python -B experiments/p4_received.py build/received/train train
python -B experiments/p4_received_score.py build/received/train/analysis build/received/fit
python -B experiments/p4_received.py build/received/test test
python -B experiments/p4_received_score.py build/received/test/analysis build/received/score build/received/fit/tables.json
python -B experiments/p4_received_score.py docs/reports/data/p4_received/test build/received/recount docs/reports/data/p4_received/train/tables.json
```

Dossiers neufs pour les collectes. Archives au format P4_QUIET4. Dans
cases.csv, status et received décrivent le repère t, group et already
décrivent r. E, Q et X sont lus à r, oldEQ à t. Dates nulles si événement
absent à 512, prédictions vides hors cohorte. Dans scores.csv, both_train
indique la présence des deux classes à la calibration, den nul indique
une exactitude équilibrée indéfinie.

Prochaine question possible, à délai 11 et couple (12,179) identiques,
quand les trajectoires des deux survivantes divergent-elles de celles
des 76 cellules de même signal qui s’éteignent ?
