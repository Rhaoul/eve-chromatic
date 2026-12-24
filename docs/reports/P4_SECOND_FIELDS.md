# P4 · Aux délais 1 et 3, les deux charges et les deux énergies suffisent

Sur 779041, avec les cellules 7 et 9 déjà échangées, **le seul
ensemble minimal qui transfère la réponse du bit dans les deux sens
est Q6, Q10, E6 et E10**. Ajouter les signaux X6 et X10 aux deux
charges ne corrige aucun des deux échecs. Les deux délais ont donné
les mêmes classifications et dates. Ils ne constituent pas deux
réplications indépendantes.

[Préenregistrement 61b5397](P4_SECOND_FIELDS_PROTOCOL.md) ·
[Résultats complets](data/p4_second_fields/pairs.csv) ·
[Minima](data/p4_second_fields/minimal.csv)

## Intervention

Base `b42f0fe`. L’histoire I conserve l’entrée endogène du tick 86,
O l’omet. Après 150, on échange les cellules 7 et 9 puis on choisit
indépendamment, pour chaque champ X, Q et E de 6 et de 10, de garder
la valeur du receveur ou de prendre celle du donneur. Les poids sont
identiques. Les 64 choix incluent donc les deux rangs complets R2.
Le milieu, la cellule 8 et les autres octets restent au receveur.
Pour chaque sens, la réponse est la série signée avec sonde moins
sans sonde en 8, +64 au seul tick 151. Le bit vaut 1 dès 84.

## Réponse du bit de 151 à 214 inclus

Nombre de délais dont la séquence complète reproduit celle du donneur
sans échange. Les champs indiqués sont ceux du deuxième rang.

| Champs transférés | I vers O | O vers I | Réciproque |
|---|---:|---:|---:|
| Q | 2/2 | 0/2 | 0/2 |
| Q et X | 2/2 | 0/2 | 0/2 |
| Q et E | 2/2 | 2/2 | 2/2 |
| Q, X et E | 2/2 | 2/2 | 2/2 |

Le gain porte sur O vers I. Au tick 196, la réponse du bit dans
ce sens passe de 0 à −1 lorsque les deux énergies accompagnent les
charges. Le signal entier révèle deux dates distinctes de première
divergence par rapport à R2 pour Q et pour Q avec X.

| Sens | Premier écart du signal | Réponse à 174, Q / R2 | Réponse à 196, Q / R2 |
|---|---:|---:|---:|
| I vers O | 174 | −2 / −1 | 0 / 0 |
| O vers I | 184 | −2 / −2 | 0 / −1 |

Les écarts à 174 et 196 concernent donc des sens différents.
Avec Q et E, aucun écart de réponse à R2 dans les deux sens.

## Ce que montre le croisement complet

À chaque délai, 4 des 64 masques réussissent le transfert réciproque
du bit à 64 et 362 ticks. Ce sont les quatre combinaisons de signaux
possibles lorsque les deux charges et les deux énergies sont échangées.
Aucun sous-ensemble des quatre champs requis ne suffit sur la grille.
Même résultat pour le signal entier à 64 ticks. À 362 ticks, ces
quatre masques reproduisent la paire de réponses de R2 sur le signal
entier, mais aucun des 64 ne reproduit les deux réponses entières
des donneurs sans échange. Reproduire R2 et transférer l’histoire
complète sont deux critères distincts.

L’expérience isole une combinaison suffisante sur ces états. Elle
ne dit pas si les signaux initiaux différents convergent ensuite
vers le même état, ni si cette combinaison fonctionne ailleurs.

## Reproduction

GCC MSYS2 16.1.0, C99 -O2, Python 3.12.9. 512 trajectoires natives
jusqu’à 512. Double exécution concordante, octets transférés,
tirages et entrées contrôlés. Les cinq témoins historiques concordent
octet par octet. CSV recomptés à l’identique. Noyau, ROM, oubli et
seuils inchangés.

```sh
python -B experiments/p4_second_fields.py build/p4_second_fields
python -B experiments/p4_second_fields.py docs/reports/data/p4_second_fields build/p4_second_fields/recount
```

Dossier neuf pour la collecte. [Flux](data/p4_second_fields/runs.xz)
par délai, masque croissant puis receveur I et O. Bits du masque de
poids faible à fort Q6, Q10, X6, X10, E6, E10. Chaque bloc contient
148 octets à la coupe puis 362 paires signal et entrée de 8 sans
sonde, puis autant avec sonde. Les dates vides indiquent une égalité
sur la fenêtre. La minimalité teste l’inclusion parmi les 64 masques.
