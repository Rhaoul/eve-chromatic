# P4 · délai 16, la charge seule inverse les 24 issues

**Après le tick 20, substituer la charge de la cellule 0 suffit à inverser
l’issue dans les deux sens sur chacune des douze graines.** La charge
basse permet une émission à 21 puis une absorption à 22. Sous la charge
haute, la cellule s’éteint à 22. Les deux prévisions, immédiate et
durable, tiennent sans exception dans cette cohorte.

[Préenregistrement 316475d](P4_D16_CHARGE_PROTOCOL.md) ·
[Issues par graine](data/p4_d16_charge/outcomes.csv) ·
[Chaque tick](data/p4_d16_charge/ticks.csv) ·
[Comparaisons à charge égale](data/p4_d16_charge/pairs.csv)

## Intervention

Base `8caf4b4`. B3 et B4 désignent les trajectoires de [P4_D16](P4_D16.md)
dont l’énergie centrale a été fixée à 3 ou 4 après 16. Pour chaque graine,
on reprend les 148 octets après 20. Q3 et Q4 sont les charges mesurées
à cet instant dans B3 et B4. Chaque receveur garde ses 147 autres octets,
dont son énergie, sa réserve et les états des voisins. Aucune autre
intervention de 21 à 512 inclus.

| Receveur | Charge après 20 | Statut | Extinctions à 22 | Survies à 512 |
|---|---|---|---:|---:|
| B3 | Q3 | Témoin | 0 | 12 |
| B3 | Q4 | Échange | 12 | 0 |
| B4 | Q3 | Échange | 0 | 12 |
| B4 | Q4 | Témoin | 12 | 0 |

Les 12 extinctions historiques sont évitées et 12 extinctions sont
provoquées. Aucune inversion manquée, aucune reprise suivie d’extinction,
aucune réactivation après le premier zéro simultané du signal et de
l’énergie. Les 48 branches partagent douze histoires initiales.

## Comment deux unités de charge changent l’issue

Les graines 776004, 776026, 776047 et 776064 donnent Q3 = 106 et
Q4 = 108. Les huit autres donnent 107 et 109. L’échange réel vaut
donc toujours deux unités. La [division entière](../../platforms/gbc/p10_main.c#L249-L296)
par quatre transforme ces deux couples en 26 et 27.

À 21, les quatre bras ont un signal initial nul, une diffusion de 27
et une entrée directe nulle. Il reste 1 unité disponible dans B3 et
2 dans B4 après le coût basal. Ces deux valeurs donnent la même
contribution entière nulle à la commande.

| Charge | Commande à 21 | Signal à 21 | Absorption à 22 | Énergie après 22 dans B3 / B4 |
|---|---:|---:|---:|---:|
| Q3 | 27 − 26 = 1 | 1 | 4 | 3 / 4 |
| Q4 | 27 − 27 = 0 | 0 | 0 | 0 / 0 |

Sous Q3, la première absorption après la coupe survient toujours à 22.
Sous Q4, elle ne survient jamais. L’énergie initialement plus élevée
de B4 ne compense donc pas la perte d’une émission dans cette situation.

## Limites et prochaine question

À charge haute égale, les quatre champs centraux des deux bases diffèrent
à 21 et coïncident ensuite de 22 à 512. À charge basse égale, les deux
bases survivent, mais les champs centraux diffèrent encore à 512 dans
sept paires sur douze. L’énergie finale des survivantes va de 121 à 127.
L’échange fixe l’issue observée sans imposer une trajectoire unique.

Les douze graines ont été sélectionnées pour la survie à 3 et 5 autour
de l’extinction à 4. L’intervention établit un effet causal local dans
les deux premières branches étudiées ici, B3 et B4. Elle ne mesure ni
sa fréquence générale ni le mécanisme de survie de B5. Une expérience
à état fixé avec 107 et 108 sur chaque receveur permettrait de tester
si une seule unité suffit à franchir la frontière jusqu’à 512.

## Contrôles et reproduction

Deux flux C99 concordent (GCC 16.1.0 MSYS2). Les 147 octets conservés
sont vérifiés après chaque affectation. Le rejeu continu depuis P4
reproduit les restaurations. Les 24 témoins concordent octet par octet
avec les trajectoires archivées. Python 3.12.9 recalcule les 377 856
transitions cellulaires. Les douze contrôles PyBoy à phase fixe portent
sur N intacte, 774 ticks par graine. Le recomptage reproduit les trois
CSV à l’identique. Noyau, ROM, oubli et seuils inchangés.

```sh
python -B experiments/p4_d16_charge.py build/p4_d16_charge
python -B experiments/p4_d16_charge_summary.py build/p4_d16_charge/analysis build/p4_d16_charge/analysis
python -B experiments/p4_d16_charge_summary.py docs/reports/data/p4_d16_charge build/p4_d16_charge/recount
```

Dossier neuf pour la collecte. [Traces](data/p4_d16_charge/runs.bin.xz)
dans l’ordre des graines et des couples (receveur, donneur) du
[JSON](data/p4_d16_charge/parity.json), puis ticks 21 à 512. Chaque
ligne binaire contient 148 octets d’état, 16 entrées et 16 absorptions.
Dates nulles si événement absent. Les comparaisons portent sur le
signal, la charge, l’énergie et le poids central.
