# P4 · croisement de la réserve énergétique et des signaux au tick 22

**Une cinquième unité d'énergie évite l'extinction avec (53,53) dans 8 774 des 8 776 états testés. Dans les deux autres, elle la retarde d'un tick.** L'hypothèse stricte du [préenregistrement eb4d25c](P4_ENERGY_PROTOCOL.md) échoue. Avec (54,54), les 8 776 états atteignent le tick 512 aux deux niveaux d'énergie.

[Profils par état](data/p4_energy/profiles.csv) · [35 104 essais](data/p4_energy/arms.csv) · [Contrastes](data/p4_energy/summary.json) · [Relevés bruts](data/p4_energy/runs.txt.xz) · [Contrôles](data/p4_energy/parity.json)

## Quatre interventions par état

Les états viennent de la [grille P4 précédente](P4_GRID.md). Avant la mise à jour relative 22, la cellule 0 a un signal nul, une charge de 105 à 107, un poids gauche de 32, une ressource de 64 et aucune entrée directe. La sélection porte sur ces valeurs et une énergie initiale de 4 ou 5. Les 8 776 états sont distincts même en ignorant l'octet d'énergie.

Pour chaque état, le banc restaure les 148 octets après 256 + 4 + 21 mises à jour. Il fixe uniquement la réserve de la cellule 0, sans compensation dans le milieu, puis remplace ses deux lectures voisines pour la seule mise à jour 22. L'énergie évolue dès cette mise à jour et les lectures naturelles reprennent à 23. Chaque trajectoire continue jusqu'à 512, même après extinction.

| Énergie imposée | Couple imposé | Extinctions | Première extinction | Sans extinction à 512 |
|---:|---|---:|---:|---:|
| 4 | (53,53) | 8 776 | 23 | 0 |
| 4 | (54,54) | 0 | — | 8 776 |
| 5 | (53,53) | 2 | 24 | 8 774 |
| 5 | (54,54) | 0 | — | 8 776 |

Les 17 552 essais à énergie d'origine reproduisent les mesures archivées. Les 17 552 autres évaluent les deux signaux après modification de la réserve.

| Énergie d'origine | États | Graines | Effet de la modification avec 53 | Effet avec 54 |
|---|---:|---:|---|---|
| 4 | 8 613 | 1 004 | Passer à 5 évite 8 611 extinctions et en retarde 2 | Survie dans les deux bras |
| 5 | 163 | 20 | Redescendre à 4 provoque 163 extinctions au tick 23 | Survie dans les deux bras |

À énergie 4, passer de 53 à 54 évite l'extinction dans tous les cas. À énergie 5, ce contraste reste décisif pour deux états. Parmi les 8 774 doubles survies à énergie 5, seuls 175 états finaux sont identiques sur les 148 octets. Dans 8 599 cas, l'issue de survie commune recouvre donc des états finaux différents.

## Les deux échecs

| Graine | Délai | Charge avant 22 | Voisins naturels lus à 23 | Extinction avec 4 et 53 | Avec 5 et 53 |
|---:|---:|---:|---|---:|---:|
| 762104 | 10 | 107 | (49,49) | 23 | 24 |
| 762873 | 10 | 107 | (49,49) | 23 | 24 |

Avec 53, le signal reste nul au tick 22. La réserve de 5 laisse 3 unités après le coût basal, contre 2 en partant de 4. Au tick 23, l'absorption est encore nulle. Partir de 5 laisse alors une unité d'énergie disponible pour produire un signal.

Dans les deux exceptions, la charge est descendue de 107 à 99. La [diffusion entière](../../platforms/gbc/p10_main.c#L240-L292) des voisins vaut 24, exactement la contribution de charge (99 div 4). Le signal reste donc nul. Au tick 24, la cellule n'absorbe rien et perd sa dernière unité. Avec 54 au tick 22, les deux mêmes états produisent immédiatement un signal de 1 et absorbent quatre unités dès 23, aux deux niveaux d'énergie.

Ce mécanisme se voit dans le calendrier des absorptions. Avec 5 et 53, les 8 774 survivants retrouvent un signal de 1 à 3 au tick 23 et absorbent pour la première fois après intervention au tick 24. Avec 54, tous les essais absorbent dès 23. Avec 4 et 53, aucun n'absorbe à partir de 22.

## Portée et prochaine hypothèse

La réserve supplémentaire donne ici un tick de plus pour retrouver un signal positif. Les deux échecs montrent la limite de cette possibilité. Les graines sont celles de la grille initiale, plusieurs délais proviennent d'une même graine et seules 20 graines contribuent aux 163 états naturellement à 5. Les proportions décrivent cette sélection. Elles ne mesurent ni une fréquence générale ni une survie au-delà de 512.

Prochaine intervention possible, restaurer les deux exceptions juste avant 23 après le bras (5,53) et comparer les lectures (49,49) et (50,50) au seul tick 23. Vérifier si une unité supplémentaire par voisin rétablit l'absorption à 24 et si la récupération tient jusqu'à 512. Test à préenregistrer.

## Reproduction et intégrité

Base `f3695f8`, Windows, GCC MSYS2 16.1.0, C99 entier `-std=c99 -O2 -Wall -Wextra -pedantic -Werror`, Python 3.12.9 et PyBoy 2.9.0. Depuis la racine avec ROM PASS 10 et symboles de référence, choisir un dossier neuf.

```sh
python -B experiments/p4_energy.py build/p4_energy
python -B experiments/p4_energy_summary.py build/p4_energy/analysis build/p4_energy/analysis
```

Pour recompter les [archives](data/p4_energy/), exécuter `python -B experiments/p4_energy_summary.py docs/reports/data/p4_energy build/energy-recount`. Les deux CSV et le JSON dérivés ont été reproduits à l'identique. Une lecture séparée des dates et charges utiles finales dans les sorties brutes confirme les deux exceptions et les 175 égalités finales.

Deux exécutions du [banc C99](../../experiments/p4_energy.c) concordent. Les états initiaux et dates d'extinction de N correspondent aux archives. La reprise sur état modifié et le rejeu depuis la fin de la préparation avec modification directe au tick 22 concordent sur les 147 autres octets avant intervention et les 148 octets à chaque mise à jour ultérieure, absorption comprise dans le contrôle séparé. Le calcul entier Python retrouve les transitions locales 22 et 23. Les 27 trajectoires intactes contrôlées sous PyBoy à phase fixe (16 lots à 4 et 11 à 5) concordent sur 20 898 ticks et sur les états de départ. Interventions sur hôte uniquement. Noyau, ROM, oubli et seuils inchangés.

Dans runs.txt.xz, chaque ligne donne graine, délai, première extinction N, état intact de 148 octets en hexadécimal puis quatre blocs dans l'ordre (4,53), (4,54), (5,53), (5,54). Chaque bloc suit les colonnes death à first_uptake de arms.csv. Les deux derniers ajoutent leur état complet à 512 en hexadécimal. Left et right sont les lectures naturelles au tick 23, a22 à a24 les absorptions. Zéro comme date désigne l'absence de l'événement jusqu'à 512. Dans profiles.csv, strict vaut 0 pour les exceptions.
