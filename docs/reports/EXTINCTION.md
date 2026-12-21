# Extinction cellulaire sous stimulation · PASS 10

**Le maintien continu éteint la cellule 0 à partir de 4 à 15 ticks selon son histoire. L'alternance 1/1 ne l'éteint jamais dans les 96 doses testées.** Pour certains autres rythmes, une stimulation supplémentaire avant l'extinction permet à la cellule de rester active. Une fois signal et énergie simultanément nuls, aucune stimulation ne la réactive avec cette loi.

[Préenregistrement 02bdb01](EXTINCTION_PROTOCOL.md) sur la base `bca4c13` · [Toutes les doses](data/extinction/doses.csv) · [Lignes individuelles compressées](data/extinction/runs.csv.gz) · [Contrôles prévus](data/extinction/parity.json) · [Contrôles exploratoires](data/extinction/extra.json).

## Ce qui varie

64 graines nouvelles 731001–731064, 4 histoires, 5 rythmes, 96 doses positives et un témoin sans nouvelle stimulation par histoire et graine. Soit 122 880 essais stimulés et 256 témoins. Tout est synthétique. Chaque dose repart du même état pour une paire graine/histoire. Un tick de A reçu agit au pas suivant. Un tick vaut environ 100,46 ms en temps émulé. Une dose est un nombre de ticks reçus, indépendamment du nombre de gestes physiques. Les essais appariés ne sont pas indépendants.

| Histoire avant essai | Signal | Charge | Énergie | Réserve locale | Première dose létale continue, 64/64 |
|---|---:|---:|---:|---:|---:|
| C · à froid | 64 | 0 | 128 | 32 | 14 |
| S · 256 ticks sans A | 67–68 | 9–11 | 154 | 6 | 15 |
| P · 12 ticks de A puis 1 relâché après 243 sans A | 176–178 | 234–236 | 44 | 6 | 4 |
| R · mêmes 12 ticks puis 33 relâchés après 211 sans A | 44–46 | 26–29 | 44–48 | 64 | 12 |

P et R ont le même âge et la même dose antérieure. Les 32 ticks de repos supplémentaires déplacent la première dose létale continue de 4 à 12 chez les 64 paires. La réserve est reconstituée, la charge est moindre et l'énergie reste voisine. Plusieurs variables évoluent ensemble. On ne peut attribuer l'écart à la charge seule. C change aussi la phase du générateur. Aucune extinction préalable ni extinction parmi les 256 témoins, même si les 64 témoins P connaissent un signal nul transitoire.

## Première dose létale et inversions

Chaque case donne la médiane de la première dose létale parmi les 64 graines, avec la plage si elle varie. « >96 » signifie 64 censures sur 64. Partout ailleurs les 64 graines ont rencontré au moins une dose létale. Le premier nombre d'un rythme indique les ticks avec A, le second les ticks sans A. Couper au dernier 1.

| Histoire | Continu | 1/1 | 4/4 | 12/12 | 4/12 |
|---|---:|---:|---:|---:|---:|
| C | 14 | >96 | >96 | 22 | >96 |
| S | 15 | >96 | >96 | 22 [22–23] | >96 |
| P | 4 | >96 | 4 | 4 | 4 |
| R | 12 | >96 | 32 [28–32] | 12 | >96 |

Sur S en 12/12, 62 premières extinctions à 22 et deux à 23. Sur R en 4/4, 26 à 28, une à 29 et 37 à 32. Seul le maintien donne ici une frontière monotone dans les quatre histoires. **Une première dose létale ne prédit pas nécessairement les suivantes.**

Nombre de graines éteintes sur 64 à chacune des doses **24 / 48 / 56 / 96**.

| Histoire | Continu | 1/1 | 4/4 | 12/12 | 4/12 |
|---|---|---|---|---|---|
| C | 64/64/64/64 | 0/0/0/0 | 0/0/0/0 | 64/64/64/64 | 0/0/0/0 |
| S | 64/64/64/64 | 0/0/0/0 | 0/0/0/0 | 64/64/64/64 | 0/0/0/0 |
| P | 64/64/64/64 | 0/0/0/0 | 0/0/0/0 | 64/64/64/64 | 0/0/0/0 |
| R | 64/64/64/64 | 0/0/0/0 | 0/64/64/2 | 64/64/64/64 | 0/0/0/0 |

- Sur 98 304 comparaisons rythme intermittent / maintien à dose positive égale, 64 084 évitent l'extinction et aucune ne l'ajoute. Les autres sont à égalité. La durée calendaire augmente avec les pauses. Même rapport nominal de 50 % pour 1/1, 4/4 et 12/12, issues différentes.
- Par rapport à S, sur 30 720 paires par histoire, C ajoute 101 extinctions, P en ajoute 2 124 et R en ajoute 3 407. Aucune paire en sens inverse. L'avantage de R sur P en continu ne se généralise donc pas à tous les rythmes.
- On compte chaque passage extinction à dose d vers survie à d+1, entre simulations distinctes. S en 12/12 en compte 34, P en 4/4 et 4/12 respectivement 64 et 70, R en 4/4 en compte 675. Zéro ailleurs. Sur P en 4/12, seules les doses 4 (64/64) et 8 (6/64) tuent. Sur R, étendre les pauses de 4 à 12 supprime les 2 538 extinctions du 4/4 dans la grille.

## Pourquoi le relâchement compte

Le [calcul de la cellule](../../platforms/gbc/p10_main.c#L234) commande un prélèvement seulement si le signal précédent est positif. À signal et énergie nuls, prélèvement et énergie disponible sont donc nuls. Le code force alors le signal suivant à zéro, même avec stimulation et voisins actifs. L'état local reste ainsi absorbant par récurrence. Cette propriété ne dépend ni de la couleur ni de la mesure de verrouillage.

- Sur 122 880 essais stimulés, 45 676 extinctions à 512, aucune nouvelle à 544, aucune autre cellule éteinte. Parmi les extinctions, 19 095 arrivent au plus tard au dernier bit actif et 26 581 après, jusqu'à 22 ticks plus tard. En continu, **les 21 952 extinctions surviennent après le dernier bit**. L'entrée agit encore un pas après sa réception.
- 5 667 essais passent par une énergie nulle sans extinction, 53 215 par un signal nul sans extinction. Ces catégories peuvent se recouvrir. En comptant les témoins, la sonde à 513 augmente le signal à 514 de 128 dans les 77 460 trajectoires survivantes et de zéro dans les 45 676 éteintes, relativement à leur propre continuation sans sonde.

### Vérification exploratoire d'une inversion

Graine 731001, P, 4/12. Jusqu'au tick 16 les deux expériences sont identiques. Au tick 17, la réserve atteint 64, le signal est nul mais il reste 16 unités d'énergie. Avec seulement quatre ticks actifs, la cellule paie deux unités par tick et s'éteint à 25. Avec un cinquième bit au tick 17, le signal monte à 107 au tick 18. Le prélèvement reprend au tick 19. Au tick 512 le signal vaut 67 et l'énergie 123. Le cinquième bit **prévient** l'extinction avant épuisement. Il ne ressuscite aucune cellule. Autre inversion vérifiée sur R en 4/4, dose 33 éteinte à 80, dose 34 survivante.

## Vérification et reproduction

Windows x86-64, Python 3.12.9, GCC MSYS2 UCRT64 16.1.0, PyBoy 2.9.0. [Pilote](../../experiments/extinction.py) et [instrumentation C99](../../experiments/extinction.c). Extraction sous empreinte des fonctions PASS 10 dans un en-tête temporaire, enveloppe hôte pour la boucle et les mesures. Compilation avec `-std=c99 -O2 -Wall -Wextra -Werror -pedantic`. Aucun changement du code cible ou de ses budgets, de l'oubli 1/128, des seuils 1 536 et 768 ou de la confirmation 16. ROM PASS 10 inchangée, SHA-256 `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133`.

Premier essai technique rejeté au tick 1, le lecteur comptait le démarrage avant le premier VBlank utile. Synchronisation reprise de PASS 11, contrôle de chaque index VBlank, campagne entière rejouée. Aucune modification du plan. Deux exécutions natives identiques. Sous PyBoy, parité des 148 octets à phase fixe pour 12 832 ticks sur 17 trajectoires prévues, puis 3 200 ticks sur quatre trajectoires choisies après observation. La parité porte sur la trajectoire principale incluant la sonde et l'historique, sur une graine. La bifurcation sans sonde est native.

Depuis la racine, avec ROM et symboles de référence déjà présents, choisir un dossier neuf.

```sh
python -B experiments/extinction.py build/extinction
python -B experiments/extinction_summary.py build/extinction
python -B experiments/extinction_extra.py build/extinction
```

Le CSV individuel compressé utilise des ticks relatifs à la fin de l'histoire. Zéro signifie événement absent pour e0, x0, dead512 et dead544. others est un masque des cellules 1 à 15. probe et control sont les signaux à 514. Dans doses.csv, saved et lost comptent les paires discordantes avec le témoin indiqué. Les lignes dose zéro réutilisent le même témoin par histoire. L'empreinte du CSV décompressé figure dans parity.json.

## Limites et prochaine question

Le balayage fixe la dose reçue et laisse varier la durée. Les histoires restent peu diverses, l'horizon borné, la stimulation limitée à la cellule 0. La survie sous 1/1 ne prouve aucune innocuité à long terme. Une extinction locale ne décrit ni la viabilité globale ni ce qu'une personne peut percevoir.

Prochain test proposé sur banc, déplacer une impulsion unique pendant le silence à dose fixe, sur de nouvelles graines. Déterminer si la dernière occasion de prévenir l'extinction est prédite par l'énergie résiduelle et la charge. L'étude de la lisibilité pourrait ensuite comparer deux rendus des mêmes états pendant deux minutes en mesurant la distinction entre silence réversible et extinction. Le câble Link relève d'une expérience distincte. Aucune modification visuelle, métabolique ou de communication dans cette campagne.
