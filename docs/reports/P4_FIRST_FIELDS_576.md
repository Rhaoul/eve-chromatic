# P4 · Cinq octets pour le signal, deux pour le bit

[Préenregistrement](P4_FIRST_FIELDS_576_PROTOCOL.md) `4f01a13` sur
`d078e8a`. **Seul le transfert des cinq champs reproduit dans les deux
sens la réponse de signal de 8 pendant les 512 ticks.** L’hypothèse
Q8 + X7 + X9 échoue dès 580 dans les deux sens. Les quatre paires donnent
les mêmes classements, premiers écarts et nombres de ticks discordants.

## Plan et résultats

Graine 779041, délais 1 et 3, masque historique 7 ou 11 pour A et 15 pour B.
Après 576, on remplace chez le receveur les octets indiqués par ceux du
donneur. X désigne le signal et Q la charge. En A, chaque voisin a
(X,Q) = (89,65) et Q8 vaut 214. En B, ces valeurs sont (90,64) et 215.
Les réserves restent celles du receveur. Deux copies par état, une libre
et une avec +1 en 8 à 577. Réponse = sondée moins libre, de 577 à 1088.
Pour le bit, appliquer le seuil 84 avant soustraction.

Chaque case donne tous les minima par inclusion puis le nombre de
combinaisons réussies sur 32. « Cinq » réunit Q8, X7, Q7, X9 et Q9.
Une flèche va du donneur au receveur.

| Critère en 8 | B → A | A → B | Réciproque |
|---|---|---|---|
| Réponse de signal, 512 ticks | Q7+Q9 (8) | Cinq (1) | Cinq (1) |
| Deux signaux bruts, 512 ticks | Q7+Q8+Q9 (4) | Cinq (1) | Cinq (1) |
| Réponse de bit, 512 ticks | Q8 ou Q7+Q9 (20) | Q8+Q7 ou Q8+Q9 (12) | Q8+Q7 ou Q8+Q9 (12) |
| Réponse de signal à 580 | Q7+Q9 (8) | Q7 ou Q9 (24) | Q7+Q9 (8) |
| Réponse de bit à 592 | Q8 ou Q7+Q9 (20) | Q8+Q7 ou Q8+Q9 (12) | Q8+Q7 ou Q8+Q9 (12) |

Aucun surensemble d’un succès n’échoue ici. Sur les 256 comparaisons
directionnelles hors témoin complet, 36 séries de réponse de signal
reproduisent le donneur, 36 le receveur et 184 diffèrent des deux.
Pour le bit, 128 reproduisent le donneur et 128 le receveur.
Tout échec du bit porte sur le seul tick 592. Le critère binaire
discrimine donc très peu les trajectoires de ce lot.

## Ce que les deux instants laissent passer

- Q8 + X7 + X9 (masque 11) laisse à 580 la réponse initiale de chaque
  receveur. Sur 512 ticks, 37 écarts au donneur en B → A et 29 en A → B.
- Q7 + Q9 (20) transfère la réponse de signal dans les deux sens à 580.
  En A → B, le premier écart apparaît à 586. En B → A, la différence
  sondée moins libre reste exacte même si les niveaux bruts divergent.
- Les trois charges (21) transfèrent les deux mesures ponctuelles.
  En A → B, les signaux libre/sondé valent 13/12 à 580 et 82/84 à 592,
  comme en A. À **601**, A donne 24/23 (−1) et B modifié 23/23 (0).
  On compte 17 ticks discordants. Ajouter uniquement X7 (23) ou X9 (29)
  conserve ce premier écart et porte le total à 18. Ajouter les deux
  (31) supprime tous les écarts. En B → A, les trois charges suffisent
  déjà pour les deux traces brutes.

Le minimum dépend du sens et de la grandeur observée. Ces substitutions
uniques testent cinq différences données, sur une graine et deux paires
à réflexion près. Elles ne mesurent ni un budget minimal de mémoire ni
une identité de l’état complet. Prochaine question, en A → B, à quel
tick les trajectoires 21, 23 et 29 se séparent-elles de 31 dans les
entrées de 8 qui précèdent l’écart de réponse à 601 ?

## Reproduction

[Banc Python](../../experiments/p4_first_fields_576.py), pilote
[C99](../../experiments/p4_local_576.c) inchangé, GCC MSYS2 16.1.0
-O2, Python 3.12.9. Utiliser un dossier neuf pour la collecte.

```sh
python -B experiments/p4_first_fields_576.py build/p4_first_fields_576
python -B experiments/p4_first_fields_576.py docs/reports/data/p4_first_fields_576 build/p4_first_fields_576/recount
```

528 trajectoires, deux exécutions concordantes, octets échangés,
sonde et tirages vérifiés, 144 trajectoires historiques identiques
octet par octet, 4 325 376 transitions cellulaires recalculées.
Les deux CSV sont identiques après relecture. Banc natif seul,
sans nouvelle émulation. Noyau, ROM, oubli et seuils inchangés.

[Flux](data/p4_first_fields_576/runs.xz) et [SHA-256 décompressé](data/p4_first_fields_576/sha256.txt).
Ordre délai, masque historique, échange 0 à 31 (poids 1, 2, 4, 8, 16
pour Q8, X7, Q7, X9, Q9), puis 32 pour le témoin intégral, receveur A
puis B, libre puis sondé. Chaque tick contient 148 octets d’état,
16 entrées et 16 absorptions.
[Écarts](data/p4_first_fields_576/outcomes.csv) avec première date vide
si égalité et [minima](data/p4_first_fields_576/subsets.csv) par paire
et pour leur intersection.
