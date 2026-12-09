# E0 / PASS 01 — protocole avant campagne

Figé le 10 décembre 2026 avant la première exécution de cette campagne. Base des fondations `0bcbb2971873c26eb7bd6117a5da57f101581130`. Le pilote 00, déjà connu, motive les contrastes. Cette étude détermine quelles interventions laissent le verrou accessible et lesquelles permettent une réponse après retrait puis réémission du stimulus. Aucune sélection de loi par le rendu.

## Comparaisons à un facteur

Toutes les transitions sont synchrones et entières. Même anneau, clips, fuite 4, dissipation 8 et alimentation de la charge par `x'/8` que le témoin. Une ligne modifiée à la fois par rapport à `control`.

| Variante | Différence de loi |
|---|---|
| `control` | Appel direct à `eve_step`. |
| `no-charge` | Supprimer le terme inhibiteur et imposer `r'=0` à chaque cellule. |
| `isolated` | Mettre à zéro le terme venant des deux voisins. |
| `low-gain` | Diviser la somme des deux voisins par 4 au lieu de 2. |
| `inhibit-half` | Soustraire `r/2` au lieu de `r/4`. |
| `inhibit-full` | Soustraire `r` au lieu de `r/4`. |

Prédictions déduites des lois. En silence, au sommet uniforme chargé, le drive du témoin vaut 315. Avec une inhibition divisée par 2 il vaut 251, avec inhibition entière 123. Les deux renforcements doivent donc quitter le sommet au premier pas. Cela ne prédit pas leur attracteur depuis un repos perturbé. Pour le gain réduit, le maximum des signaux décroît d'au moins quatre par pas de silence tant qu'il est positif (ou atteint zéro). Cette loi sert de contrôle d'extinction. Tester également une excitation renouvelée dans chaque variante.

## Entrées et états initiaux

1024 ticks par essai. Numérotation à partir de 1 pour la première transition. Sauf `high`, toutes les cellules démarrent à zéro. Sauf indication, amplitude 128 et graine conventionnelle 1. Les scénarios déterministes n'utilisent aucun tirage. Chaque variante reçoit exactement les mêmes champs, dans le même ordre.

| Scénario | Conditions prévues |
|---|---|
| `silence` | Aucune entrée. |
| `high` | Initialiser tous les signaux et charges à 255 puis silence. Même état initial dans l'ablation sans charge, qui l'efface au premier pas. |
| `pulse` | Impulsion sur cellule 0 au tick 1. Amplitudes 4, 8, 16, 32, 64, 128, 255. |
| `pair8`, `pair64` | Impulsions identiques sur cellule 0 aux ticks 1 et 9 ou 65. Contrefactuel apparié par variante, `pulse` amplitude 128 sans la seconde impulsion. |
| `periodic` | Cellule 0 aux ticks 1, 33, ... 737, silence ensuite. |
| `random` | Graines entières 1 à 10. Un xorshift32 non nul par tick jusqu'à 768 inclus (XOR gauche 13, droite 17, gauche 5, modulo 2³²). Impulsion si les 4 bits bas sont nuls, cellule indiquée par les bits 4 à 7. Puis silence. Même amplitude que le train périodique. Les nombres et positions des émissions peuvent différer. |

Soit 22 trajectoires par variante, 132 au total. Aucun changement de coefficient, d'amplitude, de graine, de durée ou de critère après observation. Tout nouveau balayage formera une expérience séparée.

## Mesures

- À chaque tick conserver les 16 entrées et les 16 couples signal/charge. Sur les ticks 1 à 1024, publier sommes cumulées du signal et de la charge, plus grande somme instantanée du signal et maximum individuel. La fraction saturée est le nombre de cellules-ticks à signal 255 divisé par 16384. Relever le premier tick observé avec tous les signaux à 255, puis tous les signaux *et* toutes les charges à 255.
- Compter les états distincts et les retours à un état déjà vu, y compris l'état initial, comparaison exacte sur les 32 octets cellulaires sans le tick. Une égalité entre deux états durant le forçage ne garantit aucune période future.
- Calculer une corrélation des voisins sur l'anneau avec centrage spatial à chaque tick. Numérateur cumulé `Σ_t [16 Σ_i x_i x_(i+1) − (Σ_i x_i)²]`, dénominateur `Σ_t [16 Σ_i x_i² − (Σ_i x_i)²]`. Conserver les deux entiers. Un dénominateur nul signifie que la corrélation est indéfinie.
- Après la dernière entrée non nulle, délai jusqu'au premier signal uniformément nul, dernier tick d'entrée compris. Case vide si non atteint dans la fenêtre ou si aucune entrée. Compter aussi les ticks avec au moins une cellule active. Pour les deux paires, mesurer la distance L1 sur les 16 signaux contre la trajectoire contrefactuelle au tick de la seconde impulsion, son maximum et son cumul depuis ce tick jusqu'à la fin. Une distance nulle signifie une réponse du signal indétectable à cette épreuve.
- Dans le segment sans entrée future (depuis l'état juste après la dernière émission, ou l'état initial en l'absence d'émission), rechercher la **première répétition exacte**. Publier le début de l'orbite et sa période. Période 1 avec cellules toutes nulles = repos, avec signaux tous à 255 = verrou haut, sinon autre point fixe. Période supérieure à 1 = cycle. Sans répétition, issue censurée au tick 1024. Une répétition en silence établit la suite pour cette loi déterministe et cet état. Les saturations partielles ou transitoires restent mesurées sans les classer comme verrou.
- Décrire la régulation par le profil mesuré (sortie du sommet, récupération, réponse appariée, éventuel cycle). Aucune de ces valeurs ne constitue un score de viabilité, de préférence ni d'autonomie.

## Format de conservation

`summary.csv` conserve une ligne par trajectoire dans l'ordre de `traces.bin.gz`. Décompresser ce dernier comme une seule suite d'octets. Pour chaque ligne, lire 1024 enregistrements de 48 octets (16 entrées par indice croissant, puis 16 paires signal, charge). L'état initial découle du scénario. L'empreinte SHA-256 de chaque bloc de trajectoire et celle des entrées seules permettent les comparaisons entre outils et entre variantes. Le runner fournit également le CSV long `tick,cell,input,signal,charge` d'une trajectoire.
