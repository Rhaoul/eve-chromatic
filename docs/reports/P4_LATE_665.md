# P4 · Après 665, quels champs transfèrent l’écart de 709 ?

[Préenregistrement](P4_LATE_665_PROTOCOL.md) `246d4a2` sur `4dce86a`.
**Deux combinaisons minimales fonctionnent dans les quatre comparaisons**
en copiant l’énergie de 5 avec la charge de 5, ou l’énergie de 5
avec la charge de 6. Aucun champ isolé ne réussit partout.
Quand X5 initial vaut 69, les deux charges sont déjà égales entre
les témoins et seule l’énergie de 5 doit changer.

## Origine et critère

Graine 779041, délais 1 et 3. Dans le [croisement après 626](P4_X5_626.md),
fixer X5 à 69 puis 70 et opposer à chaque fois les deux énergies
initiales de 5, L = 163 et H = 164. À 665, ces énergies valent
respectivement 208 et 209 dans les quatre comparaisons. Les noms
L et H désignent les historiques, même quand les signaux s’inversent.

Après 665, chaque essai copie une seule fois les champs sélectionnés
du donneur vers le receveur, sans autre apport jusqu’à 709.
Transfert réciproque si X8 passe de 44 à 43 vers L et de 43 à 44
vers H. X désigne le signal, Q la charge, E l’énergie et W le poids
gauche. Les chiffres indiquent les cellules.

## Localisation après 665

| Délai | X5 à 626 | Tous les champs différents à 665 | Minima réciproques | Succès / combinaisons |
|---|---:|---|---|---:|
| 1 | 69 | X4, E5 | E5 | 2/4 |
| 3 | 69 | X3, X4, Q4, W4, E5 | E5 | 16/32 |
| 1 | 70 | X1, X2, Q2, W2, W3, X5, Q5, E5, Q6 | E5 + Q5 ou E5 + Q6 | 192/512 |
| 3 | 70 | Q1, E3, W3, Q4, X5, Q5, E5, Q6 | E5 + Q5, E5 + Q6 ou Q5 + Q6 | 128/256 |

Les minima par taille et par inclusion coïncident. Aucun ajout
de champ ne fait perdre un succès réciproque. Les minima du tableau
laissent les états complets différents du donneur, à la coupe et
à 709. Les 32 768 sélections sur l’union des 15 positions ont été
évaluées par projection sur les champs différents de chaque paire.
12 288 satisfont les quatre comparaisons. Ces projections ne sont
pas des essais supplémentaires.

## Échecs et asymétrie

À X5 initial égal à 70, Q5 vaut 62 chez L et 64 chez H, Q6 vaut
57 chez L et 56 chez H. Les résultats des 1 608 orientations
d’échange vérifient les règles suivantes pour X8 à 709.

- Au délai 1, vers L, E5 seul ou le couple Q5 + Q6 suffit. Vers H,
  E5 doit être accompagné d’au moins une des deux charges.
  L’énergie seule donne donc 43 dans les deux orientations.
- Au délai 3, n’importe quels deux de ces trois champs suffisent.
  E5 seul échoue dans les deux sens. Les charges ensemble peuvent
  transmettre l’écart tout en conservant l’énergie du receveur.
- Pour X5 initial égal à 69, aux deux délais, toutes les sélections
  contenant E5 réussissent et toutes celles qui l’omettent échouent.

Sur 804 sous-ensembles appariés, 338 succès réciproques, 128 succès
uniquement vers L et 338 échecs dans les deux sens. Aucune valeur
tierce. Les 43 ticks de 666 à 708 restent identiques aux témoins
pour X8 dans les 1 608 trajectoires. Aucun changement de bit au
seuil 84, y compris à 709. Les deux critères donnent les mêmes minima.

## Pendant les 43 ticks d’égalité de X8

Dans les témoins à X5 initial égal à 69, les premiers écarts observés
à partir de 665 sont en X5 à 667, X6 à 683 et X7 à 706. À X5 initial
égal à 70, X5 diffère déjà à 665, X6 à 667 et X7 à 670. Les deux
délais donnent ces mêmes dates.

À 708, dans **toutes les branches**, X8 vaut 105, X9 vaut 61 et
le poids gauche de 8 vaut 32. X7 vaut 61 ou 60. Le numérateur de
diffusion en 8 vaut donc 10 624 ou 10 592. La division entière par
128 donne 83 ou 82 et X8 vaut respectivement 44 ou 43 à 709.

Les minima caractérisent cette échéance et les valeurs effectivement
échangées sur une graine. Ils ne démontrent ni un support permanent
de la trace ni le transfert des 33 écarts suivants. La prochaine
question est de vérifier si E5 + Q5 et E5 + Q6, équivalents à 709,
reproduisent les mêmes dates de divergence jusqu’à 770, sans créer
de nouveaux écarts.

## Reproduction

[Pilote C99](../../experiments/p4_late_665.c) et
[analyse](../../experiments/p4_late_665.py), GCC MSYS2 16.1.0 -O2,
Python 3.12.9. Deux flux concordants, 16 témoins sans échange ou
d’échange complet identiques aux archives. Restaurations, sélections
d’octets, entrées et tirages vérifiés, 1 132 032 transitions
cellulaires recalculées. Les quatre CSV se reproduisent octet par
octet. Banc natif seul, noyau, ROM, oubli et seuils préservés.

```sh
python -B experiments/p4_late_665.py build/late665_new
python -B experiments/p4_late_665.py docs/reports/data/p4_late_665 build/late665_check
```

[Différences naturelles](data/p4_late_665/natural.csv),
[issues](data/p4_late_665/outcomes.csv), [minima](data/p4_late_665/minima.csv),
[synthèse](data/p4_late_665/summary.csv), [flux](data/p4_late_665/runs.xz)
et [empreinte](data/p4_late_665/sha256.txt). job indexe les blocs
de 44 ticks de 180 octets depuis zéro. after et final comptent
les octets différents du donneur après la copie et à 709.
Dans la synthèse, all indique l’intersection des succès par projection.
