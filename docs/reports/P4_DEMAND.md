# P4 · pourquoi l’absorption s’arrête

**Dans les 3 048 extinctions, la cellule 0 cesse de demander alors que
la réserve est pleine.** Sur les quatre derniers ticks, son signal
avant mise à jour est nul, elle n’absorbe rien et elle dispose de place
pour au moins quatre unités. Une autre limitation intervient plus tôt.
La réserve réduit certaines demandes positives sans jamais les annuler.

[Préenregistrement 9f335a7](P4_DEMAND_PROTOCOL.md) · [Comptes](data/p4_demand/summary.csv)
· [Extinctions](data/p4_demand/extinctions.csv) · [Traces](data/p4_demand/scan.txt.xz)
· [Contrôles](data/p4_demand/parity.json)

## Attribution

Base `bb59b0e`, 128 graines 770001–770128, préparation P4 comptée une
fois par graine, 32 délais, boucle N intacte, 512 ticks relatifs.
La [demande](../../platforms/gbc/p10_main.c#L238-L254) dépend du signal
propre x **avant** mise à jour. Elle vaut zéro si x est nul et sinon
min(12, 4 + ⌊x/16⌋). La cellule absorbe le minimum de la demande, de
la réserve locale et de la place restante (255 − énergie). Le coût
basal intervient ensuite. Une demande nulle ne crée aucune unité non servie.

| Cellule 0, fenêtre | Ticks | Sans demande | Servie en entier | Partielle par réserve | Unités non servies |
|---|---:|---:|---:|---:|---:|
| Préparation | 33 280 | 0 | 1 792 | 31 488 | 70 144 |
| Strictement avant extinction | 63 244 | 52 703 | 4 189 | 6 352 | 37 600 |
| Tick d’extinction | 3 048 | 3 048 | 0 | 0 | 0 |
| Après extinction | 1 494 284 | 1 494 284 | 0 | 0 | 0 |
| Survie à 512, ticks 1–23 | 24 104 | 17 254 | 4 754 | 2 096 | 12 576 |
| Survie à 512, ticks 24–512 | 512 472 | 112 | 62 546 | 449 814 | 899 370 |

Sur les trois cellules et toutes les fenêtres, aucune demande positive
n’est entièrement refusée. Aucun stockage limitant, aucune égalité
limitante entre réserve et place, aucun cas où ces deux bornes sont
ensemble sous la demande. Les 37 600 unités manquantes avant extinction
sont donc toutes attribuées à la réserve (98 681 demandées, 61 081 absorbées).
Les trois prévisions sont satisfaites. La régénération de 6 après
absorption et le départ à 32 garantissent d’ailleurs une réserve d’au
moins 6 avant chaque mise à jour dans ce protocole.

## Le moment de l’extinction

Sur 4 096 essais, la première extinction de 0 survient au tick 20
dans 127 cas, à 21 dans 1 652 cas, à 22 dans 127 cas et à 23 dans
1 142 cas. Dans chaque cas, la réserve vaut 64 au tick décisif.
La cellule a encore 2 unités d’énergie dans 3 046 essais, et 1 pour
la graine 770042 aux délais 1 et 2. La place vaut donc 253 ou 254.
Le coût basal consomme le reliquat. Les 1 494 284 observations ultérieures
sont séparées pour éviter de les prendre pour des signes précurseurs.

Les cellules 1 et 15 concordent à chaque tick. Sur les 12 192 observations
des quatre derniers ticks, chacune demande et reçoit intégralement
84 210 unités au total. Avant extinction, chacune perd néanmoins 15 496
unités par limitation de réserve. Le [bilan précédent](P4_BUDGET.md)
et ce relevé distinguent ainsi deux phénomènes qui peuvent coexister,
une demande positive rationnée et une absence de demande.

## Contrôle exploratoire après observation

Le [recomptage complémentaire](data/p4_demand/exploratory.json) confirme
une réserve de 64 sur chacun des quatre derniers ticks des 3 048 extinctions.
Mais les **1 048 essais avec survie** présentent eux aussi au moins une
suite de quatre signaux propres nuls avant mise à jour dans les ticks
1 à 23. Dans 440 cas, cette suite couvre même les ticks 20 à 23.
Le silence de quatre ticks seul ne distingue donc pas les issues.
Ces fenêtres ne sont pas alignées sur un même événement. Aucun effet
causal de la suppression d’une limitation précoce n’a été testé.

Prochaine question possible, à la première suite de quatre ticks sans
demande, l’énergie restante et la charge permettent-elles de distinguer
une reprise de l’absorption d’une extinction sur des graines indépendantes ?

## Reproduction

C99 hôte GCC 16.1.0 MSYS2, Python 3.12.9. Deux flux natifs identiques,
conformité avec la préparation et les états N historiques. Les 16 contrôles
PyBoy à phase fixe concordent sur 774 ticks chacun. Vérification des huit
catégories hors simulation, recalcul des absorptions et recomptage des
CSV à l’identique. Les délais partagent des préfixes. Les fenêtres du
CSV se recouvrent. Aucun changement du noyau, de la ROM ou de l’oubli.

```sh
python -B experiments/p4_demand.py build/p4_demand
python -B experiments/p4_demand_summary.py build/p4_demand/analysis build/p4_demand/analysis
python -B experiments/p4_demand_summary.py docs/reports/data/p4_demand build/p4_demand/recount
```

Dossier neuf pour la collecte. Les lignes L donnent graine, délai (0 pour
la préparation), extinction de 0 (0 si absente), puis par tick et pour
0, 1, 15 les octets hexadécimaux signal initial, énergie initiale, réserve
initiale, absorption mesurée. T conserve 513 états par contrôle. Dans le
CSV, early et late couvrent 1–23 et 24–512. before et after excluent
le tick death, last4 l’inclut. Les groupes dead et alive suivent l’issue
de 0. silent_ready exige place et réserve d’au moins 4 sans demande.
