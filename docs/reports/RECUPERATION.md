# Fenêtre de récupération de la cellule 0

**Après la préparation P4, l'impulsion évite l'extinction aux délais 12 à 19 sur les 64 nouvelles graines.** Trop tôt, elle peut seulement retarder l'extinction. Trop tard, elle ne produit plus de signal. D'autres histoires donnent plusieurs plages séparées, voire aucune intervention efficace.

[Préenregistrement 93e59f7](RECUPERATION_PROTOCOL.md) · [Carte interactive à ouvrir localement](data/recovery/map.html) · [512 positions agrégées](data/recovery/map.csv) · [1 024 fenêtres individuelles](data/recovery/windows.csv) · [Essais compressés](data/recovery/runs.csv.gz) · [Parité](data/recovery/parity.json)

## Lire la carte

Le temps zéro est le dernier bit du maintien. Une impulsion au délai d correspond à d−1 ticks sans A, puis un seul bit reçu. Son effet sur la cellule commence à d+1. À d=1 elle prolonge le maintien. À d=13 elle suit douze ticks de repos. Un tick dure environ 100,46 ms en temps émulé. Ces délais ne mesurent pas la latence du clavier.

Chaque ligne part de l'une des [quatre histoires](EXTINCTION.md) puis d'un maintien de D ticks. C démarre à froid. S commence après 256 ticks sans A. P et R ont aussi 256 ticks d'histoire, dont 12 avec A suivis respectivement de 1 et 33 ticks de repos. Les doses entourent la première dose létale continue B de chaque histoire, avec 56 comme épreuve longue. Les témoins sans impulsion confirment les quatre frontières sur les 64 graines.

Une **prévention** exige que le témoin s'éteigne et que la branche stimulée reste viable à t=512. Un **dommage** est l'inverse. Les nombres entre parenthèses donnent les effectifs sur 64 quand le résultat varie. Toutes les positions non citées laissent l'issue finale inchangée.

| Histoire | D | Témoins éteints / 64 | Délais de prévention | Délais de dommage |
|---|---:|---:|---|---|
| C | 13 | 0 | aucun | 1 |
| C | 14 | 64 | 12–19 | aucun |
| C | 15 | 64 | aucun | aucun |
| S | 14 | 0 | aucun | 1, 2 |
| S | 15 | 64 | 12 (60), 13 (61), 14 (49), 15–18 | aucun |
| S | 16 | 64 | 14 (11), 15 (11), 16 (12) | aucun |
| P | 3 | 0 | aucun | 1 |
| P | 4 | 64 | 12–19 | aucun |
| P | 5 | 64 | 14–17 | aucun |
| R | 11 | 0 | aucun | 1, 2 (28) |
| R | 12 | 64 | voir détail ci-dessous | aucun |
| R | 13 | 64 | aucun | aucun |
| C, S, P, R séparément | 56 | 64 chacune | aucun | aucun |

R12, préventions par délai sur 64. Aucun succès en dehors des dix colonnes.

| Délai | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Préventions | 33 | 30 | 27 | 20 | 6 | 2 | 2 | 36 | 37 | 34 |

## Ce que cache la moyenne

Sur les 768 témoins éteints, 310 ont au moins une position efficace et 458 n'en ont aucune. Les 256 autres témoins survivent. Pour les 310 fenêtres non vides, 261 sont continues, 45 ont deux blocs et 4 en ont trois. La dernière impulsion efficace précède l'extinction du témoin de deux ticks pour 306 fenêtres et trois ticks pour quatre. Son effet cellulaire a lieu un tick après réception.

| Cas | Graines avec prévention | Première position | Dernière position | Largeur médiane sur 64 (plage) | Fenêtres discontinues |
|---|---:|---|---|---|---:|
| C14 | 64 | 12 | 19 | 8 (8–8) | 0 |
| S15 | 64 | 12–13 | 18 | 7 (5–7) | 16 |
| S16 | 16 | 14–16 | 15–16 | 0 (0–3) | 0 |
| P4 | 64 | 12 | 19 | 8 (8–8) | 0 |
| P5 | 64 | 14 | 17 | 4 (4–4) | 0 |
| R12 | 38 | 3–11 | 10–12 | 4,5 (0–9) | 33 |

Première et dernière positions portent sur les fenêtres non vides. La largeur compte les positions efficaces. Exemple exploratoire R12, graine 732034, témoin éteint à 14. Seuls **3, 6, 10, 11 et 12** préviennent l'extinction. À 4, 5, 7, 8 et 9, la cellule absorbe de nouveau des ressources, puis s'éteint à 18. Le contrôle complémentaire sous PyBoy reproduit cette discontinuité.

## Échecs et mécanisme

Le contraste principal P4 est confirmé à d=13 (64/64), contre 0/64 à d=1 et d=32. À d=32 le témoin s'est déjà éteint. Sur la graine 732001, sans impulsion la cellule atteint simultanément signal et énergie nuls à 21. Les valeurs d'énergie, charge et réserve sont prises au temps d, juste avant l'effet cellulaire.

| Délai | Énergie | Charge | Réserve locale | Signal à d+1 | Premier prélèvement depuis d+2 | Issue |
|---:|---:|---:|---:|---:|---:|---|
| 11 | 20 | 175 | 56 | 102 | 13 | extinction à 23 |
| 12 | 18 | 167 | 62 | 105 | 14 | survie à 512 |
| 13 | 16 | 159 | 64 | 107 | 15 | survie à 512 |
| 19 | 4 | 111 | 64 | 47 | 21 | survie à 512 |
| 20 | 2 | 103 | 64 | 0 | aucun | extinction à 21 |

La [loi de prélèvement](../../platforms/gbc/p10_main.c#L246) dépend du signal précédent. En silence, aucun apport au pas suivant. Avec au plus deux unités d'énergie, le coût basal consomme tout avant que le stimulus puisse agir. Cette borne suffit à exclure une relance immédiate dans ce cas. Une énergie supérieure à deux ne garantit pas la survie.

- Sur 16 113 impulsions en silence à énergie ≤2, 15 345 arrivent à énergie nulle et 768 à énergie 1 ou 2. Aucune reprise. Une cellule à énergie nulle et signal nul reste dans cet état par la loi actuelle.
- Les 11 307 impulsions en silence à énergie >2 redonnent un signal à d+1 et un prélèvement à d+2. **5 216** de ces trajectoires s'éteignent tout de même. Les 5 348 impulsions reçues sur signal positif présentent aussi un prélèvement à d+2, sans reprise depuis un silence. Les 1 967 préventions surviennent toutes en silence.
- Sur 32 768 branches avec impulsion, 1 967 préventions, 348 dommages, 7 844 survies communes et 22 609 extinctions communes, dont 5 920 retardées. Les 348 dommages surviennent juste sous B. Aucune autre cellule éteinte. Les deux sens d'effet s'observent entre préparations différentes. Aucun maintien donné ne montre ici à la fois dommage et prévention en changeant seulement le délai.
- Avec les 1 024 témoins, les 10 067 survivantes restent actives pendant les 64 derniers ticks. La sonde à 513 apporte exactement +128 au signal à 514 par rapport à la bifurcation sans sonde. Écart nul pour les 23 725 cellules éteintes. La sonde est postérieure à la mesure primaire.

## Contrôles et reproduction

Base `5c19926`, 64 graines synthétiques 732001–732064. Windows x86-64, GCC MSYS2 UCRT64 16.1.0, Python 3.12.9, PyBoy 2.9.0. [Banc C99](../../experiments/recovery.c) et [pilote](../../experiments/recovery.py) réutilisant l'extraction sous empreinte de PASS 10 et le pas du banc précédent. Entrée 128, régénération +6, oubli 1/128, seuils 1 536 et 768, confirmation 16. ROM PASS 10 SHA-256 `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133`. Aucune donnée humaine, aucune modification de la cible.

Deux calculs natifs identiques par lancement. Grille rejouée à l'ajout du contrôle exploratoire, mêmes CSV. Vérification du nombre de bits, du décalage d'un tick, de l'égalité de l'état local au temps d et de l'absorption. Les 36 trajectoires prévues sur 732001 donnent 26 220 états de 148 octets identiques à phase fixe. Les 14 trajectoires exploratoires sur 732034 (R12, témoin et délais 1–13) en donnent 10 948 supplémentaires. Aucun écart détecté. La bifurcation sans sonde est native. La parité en émulation ne couvre pas toute la grille ni la console physique.

Depuis la racine avec ROM et symboles de référence, choisir un dossier neuf.

```sh
python -B experiments/recovery.py build/recovery
python -B experiments/recovery_summary.py build/recovery
python -B experiments/recovery_map.py build/recovery
```

Dans runs.csv.gz, delay=0 indique le témoin. baseline_hex stocke pour lui les 32 états locaux (signal, charge, énergie, réserve). −1 indique une mesure non applicable. death et uptake valent zéro si l'événement est absent. others est le masque des 15 autres cellules. Dans windows.csv, lead est le délai restant avant extinction du témoin à la dernière position efficace. Dans map.csv, postponed est inclus dans both_dead. Les comparaisons réutilisent les mêmes graines et témoins. Le rapport décrit cette grille, sans taux de réussite extrapolé à un joueur.

**Prochaine hypothèse.** Les interruptions de fenêtre en R12 peuvent dépendre de l'apport des voisins pendant les premiers pas après le redémarrage. Sur d'autres graines, comparer les trajectoires aux frontières à partir des flux locaux, de la charge et du signal des deux voisins. Les mesures actuelles ne permettent pas d'attribuer ces interruptions à une cause unique.
