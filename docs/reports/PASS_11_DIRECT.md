# PASS 11 — Direct à phase fixe sous PyBoy

**Les trois sessions synthétiques en temps réel et leurs six rejeux satisfont le protocole technique.** Le banc interactif est prêt pour un premier essai libre encadré. Aucune visite humaine n'a été lancée. Les périphériques SDL simulés ne permettent pas de vérifier la latence du clavier physique, l'affichage sur le moniteur ou le son perçu.

[Protocole publié avant qualification](PASS_11_DIRECT_PROTOCOL.md) dans `420b62b` · [banc interactif](../../experiments/pass11.py) et [horloge](../../experiments/pass11_live.py) figés dans `813c11f` · [mesures et empreintes](data/pass11/live.json) · [procédure de première visite](#première-visite-libre).

## Deux horloges

- Dans la simulation, la lecture canonique a lieu à 6n VBlank pour le tick n. Le banc vérifie l'entrée à 6n−5, le retour audio avant l'échéance et l'égalité directe des 148 octets. L'ancien contrôle d'intervalle entre retours audio est conservé séparément.
- Sur le PC, un court essai préalable en mode 1× PyBoy avec SDL factice a donné 16,36 ms en moyenne par trame. Le limiteur dépend du remplissage de la file audio. Le banc le désactive et attend chaque échéance absolue depuis une origine monotone, à raison de 70 224 / 4 194 304 seconde par trame. Il ne supprime aucune trame et mesure la cadence obtenue. Les rejeux hors ligne restent accélérés.

Windows x86-64, Python 3.12.9, PyBoy 2.9.0, CGB avec rendu et synthèse sonore activés. Trois processus en parallèle, un par condition L, R et I, avec pilotes vidéo et audio SDL factices. Le banc injecte des événements de touche A dans la file SDL. Les graines 21 001–21 003 sont celles du [banc de référence](PASS_11_BANC.md), pour permettre une comparaison exacte. Leurs entrées sont entièrement synthétiques, y compris L. Aucune graine réservée au pilote humain n'est consommée.

## Cadence du poste

Entre le premier et le dernier des 1 200 relevés fixes, il y a 1 199 intervalles, soit environ 120,447 s attendues. La session complète de 7 200 trames occupe environ 120,55 s hors démarrage et reprise. Toutes les valeurs d'intervalle du tableau sont en millisecondes.

| Direct | Durée entre relevés (s) | Min | Médiane | P99 | Max | Hors tolérance |
|---|---:|---:|---:|---:|---:|---:|
| L · impulsions | 120,447067 | 99,013 | 100,464 | 100,938 | 101,714 | 0/1 199 |
| R · copie | 120,447072 | 99,711 | 100,460 | 100,961 | 101,308 | 0/1 199 |
| I · interruption | 120,446711 | 99,669 | 100,463 | 100,912 | 101,145 | 0/1 199 |

Les trois durées respectent la marge de 1 %. Les 3 597 intervalles fixes satisfont la tolérance d'une trame, pour un minimum demandé de 99 %. Les 21 597 intervalles entre lectures d'entrée sont strictement positifs.

| Lecture d'entrée par trame (ms) | Min | Médiane | P99 | Max | Hors tolérance |
|---|---:|---:|---:|---:|---:|
| L | 15,245 | 16,705 | 17,224 | 18,145 | 0/7 199 |
| R | 15,950 | 16,703 | 17,232 | 17,648 | 0/7 199 |
| I | 15,893 | 16,704 | 17,223 | 17,694 | 0/7 199 |

Les trois directs ont produit des pixels non uniformes et des échantillons PCM non nuls. Ces constats portent sur les tampons de l'émulateur. Les durées hôte dépendent du poste et de sa charge. Elles doivent être contrôlées à chaque prise réelle.

## Parité et échecs conservés

- Les 100 impulsions de L durent deux trames et couvrent les six phases. Elles donnent 116 ticks actifs sur A. R copie exactement l'émission avec trois ticks de retard. Dans I, la transmission est nulle de 481 à 720 inclus et les bits aux ticks 480, 481, 720, 721 valent 1, 0, 0, 1.
- Les 10 800 relevés fixes sont égaux aux états de fin audio. Les 10 791 intervalles fixes valent six VBlank. Les trois copies S reproduisent chaque état du direct, les trois jumeaux J reçoivent les mêmes bits avec un autre générateur. Les neuf empreintes de traces et de sauvegardes correspondent aux [références archivées](data/pass11/synthetic.json). Les neuf reprises au tick 1 200 et après 16 pas silencieux concordent.
- La règle historique de cadence en fin audio échoue encore sur 9/9 traces, avec 587 intervalles de cinq, 9 623 de six et 581 de sept VBlank. Le champ `strict_pass` désigne uniquement ce diagnostic historique. La validation du direct utilise la phase fixe et `host.passed`.
- Après interruption de la conversation, les neuf traces complètes ont été retrouvées sur disque. Leurs états, bandes, sauvegardes, phases et horodatages ont été revérifiés sans présumer du code de sortie des processus initiaux. Le rejeu par la commande opérateur sur L a reproduit la synthèse complète. Aucun résultat de verrouillage ne décide de la réussite technique.
- Les contrôles négatifs rejettent notamment une dérive de durée, une cadence irrégulière, un fichier tronqué, une trace modifiée, un faux jumeau et une phase altérée. Échap interrompt une prise de test après trois états fixes. Le dossier incomplet reste identifié et le rejeu le refuse. Une perte de focus est également détectée. Entrée ne déclenche pas de sauvegarde pendant l'acquisition.
- Empreinte de la ROM PASS 10 inchangée, `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133`. Oubli 1/128, seuils 1 536 et 768 et confirmation à 16 inchangés. Aucun test sur console.

## Reproduire sans participant

Utiliser la racine du dépôt, un dossier neuf, Python sans optimisation, la ROM et les symboles de référence dans `build/gbc`. Les trois premières commandes sont indépendantes et peuvent tourner en parallèle. Le [test SDL](../../experiments/pass11_live_check.py) active ses pilotes factices uniquement dans son processus.

```sh
python -B experiments/pass11_live_check.py build/p11_verify L
python -B experiments/pass11_live_check.py build/p11_verify R
python -B experiments/pass11_live_check.py build/p11_verify I
python -B experiments/pass11_checks.py build/p11_verify
python -B experiments/pass11.py build/p11_verify/offline --replay build/p11_verify/L
```

Le test vérifie les empreintes déterministes et les critères de durée. Les statistiques hôte en nanosecondes sont dans chaque `summary.json`. Le mode historique sans `--record` ni `--replay` conserve son ancien verdict.

## Première visite libre

Procédure opérateur pour le [pilote humain](PASS_11_PROTOCOL.md). À effectuer quand la personne est disponible, après accord. Noter localement toute connaissance préalable de l'expérience. Vérifier le son, l'écran et la touche A sur le poste, sans donner d'indice sur le rythme ni afficher de score. Ne pas utiliser les pilotes factices pour cette prise.

> Observez et écoutez. Vous pouvez utiliser A comme vous le souhaitez, ou simplement regarder. Échap permet d'arrêter à tout moment.

Pour la première visite, dans un terminal ouvert à la racine du dépôt, la commande suivante lance effectivement la prise. La fenêtre doit conserver le focus. Seule la touche A est transmise. L'enregistrement cesse automatiquement après 1 200 ticks, puis le banc vérifie la sauvegarde et la reprise.

```sh
python -B experiments/pass11.py build/p11_visits/01/L --record 1 L
```

Après la prise, demander « Qu'avez-vous remarqué ? » et conserver toute réponse facultative séparément. Respecter les 60 secondes de pause et l'ordre du protocole si la visite continue. En cas d'arrêt ou de défaut, conserver le statut incomplet et ne pas recommencer pour obtenir un meilleur résultat. Hors présence de la personne, lancer les deux rejeux dans un dossier distinct.

```sh
python -B experiments/pass11.py build/p11_visits/01/L_replays --replay build/p11_visits/01/L
```

Les dossiers doivent être neufs. Les événements A, horodatages relatifs, états et sauvegardes restent localement dans `build/`, ignoré par Git. Aucune vidéo, voix ou image du participant n'est enregistrée. Ne publier aucune donnée individuelle. La suppression des données en cas de retrait relève de l'opérateur.
