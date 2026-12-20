# PASS 11 — Validation synthétique du banc d'enregistrement

**Verdict technique défavorable au lancement humain en l'état.** Les cinq conditions ont été exercées avec des sources synthétiques. Les entrées, les états, la coupure et la reprise sont reproductibles. Les **11 traces sur 11** échouent à l'exigence de six VBlank entre deux lectures au retour de `p10_audio_step`. Les mesures ci-dessous sont des diagnostics de banc. Aucune personne n'a participé.

[Protocole inchangé](PASS_11_PROTOCOL.md) · [Observation préalable](PASS_11_REJEU.md) · [Banc](../../experiments/pass11.py) · [Tests négatifs](../../experiments/pass11_checks.py) · [Résultats et empreintes](data/pass11/synthetic.json)

## Périmètre

Banc `8698d34` sur `exp/pass-11-contingence-vecue`, Windows x86-64, Python 3.12.9, PyBoy 2.9.0, CGB, audio émulé, affichage nul en accéléré. ROM PASS 10 du témoin `4f9a24b` et symboles vérifiés avant et après. SHA-256 ROM `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133`. Délai 0–7, seuil d'émission 84, oubli 1/128, entrée 1 536, sortie 768 et 16 confirmations conservés. Le cas 801 a d'abord reproduit le JSON archivé. Aucune nouvelle calibration.

Chaque démarrage utilise une SRAM volatile vierge. Au retour du chargement, le banc initialise seulement le générateur en WRAM émulée suivant les deux formules du protocole. Les graines 21 001–21 005 sont réservées ici aux essais techniques. Les graines du pilote humain restent disponibles.

- **L, 21 001** — bande prédéterminée indépendante des émissions. Cent impulsions de deux trames, une tous les douze ticks avec décalage d'une phase à chaque fois. Cette entrée exerce le canal libre sans modéliser un humain.
- **R, 21 002** — A reproduit exactement l'émission trois ticks plus tôt, avec zéro initial. Le banc connaît les émissions pour générer cette source. Aucun marquage n'est transmis à EVE.
- **I, 21 003** — même règle que R avec A physique simulé forcé à 1 aux ticks 479–482 et 719–722 pour éprouver les frontières. Le filtre coupe la transmission de 481 à 720 inclus. R et I ont des graines et des entrées différentes, leur contraste ne mesure pas à lui seul l'effet causal de la coupure.
- **S et J** — chaque bande L, R et I est rejouée aux mêmes trames, sans calcul de réponse. S conserve la graine interne, J reçoit la séquence distincte de type PASS 08. Aucun préambule ajouté.
- Deux essais supplémentaires contrôlent A relâché (21 004) et maintenu (21 005) pendant toute la fenêtre.

## Entrées, états et persistance

Les 11 exécutions couvrent chacune 7 200 VBlank et 1 200 ticks sans trou. Le premier tick échantillonne la première trame après initialisation. Pour le tick n ≥ 2, le bit reçu est le OU des six trames d'indices 6(n−1)−5 à 6(n−1), origine zéro. Les cinq dernières trames permettent de terminer le calcul du tick 1 200. Le filtre et les 13 200 bits consommés concordent avec ce modèle.

- A relâché donne 0/1 200 et A maintenu 1 200/1 200. En L, les six phases comptent respectivement 17, 17, 17, 17, 16 et 16 départs. Les 16 impulsions qui franchissent la frontière activent deux ticks. On obtient **116 ticks avec A pour 100 appuis**.
- I bloque 720 trames où A aurait été actif sur les 1 440 trames coupées. Les bits reçus aux ticks 480, 481, 720, 721 valent 1, 0, 0, 1. Les 240 bits de la coupure valent zéro. L'entrée sensorielle utilise encore le bit précédent au premier pas de coupure.
- Les trois S reproduisent les 148 octets canoniques à chaque tick, soit **532 800 octets** comparés directement. Les trois J reçoivent les mêmes bits que leurs directs. Les 144 octets initiaux hors générateur sont identiques dans chaque paire.
- **11/11 reprises conformes**. START hors fenêtre, sauvegarde effective au tick 1 200, SRAM v2 de 8 192 octets. L'état rechargé puis chacune des 16 étapes silencieuses correspondent à la continuation ayant subi START. Aucune graine injectée au redémarrage. Cette vérification porte sur une SRAM émulée.

## Verrouillage observé

| Bande | A reçu | Premier verrouillage | Ticks actifs direct = S | Phases 480 / 240 / 480 | Rechutes | Entrées en J | Ticks actifs J |
|---|---:|---:|---:|---:|---:|---:|---:|
| L | 116 | censuré à 1 200 | 0 | 0 / 0 / 0 | 0 | 0 | 0 |
| R | 259 | 42 | 876 | 439 / 240 / 197 | 1 | 0 | 0 |
| I | 466 | 43 | 1 158 | 438 / 240 / 480 | 0 | 0 | 0 |

R et I sélectionnent uniquement le délai 3 lorsqu'ils sont actifs. R perd le verrouillage au tick 918 malgré le maintien de la règle de copie. Au tick 917, ω vaut déjà zéro mais le délai reste actif. Compter le halo aurait changé la mesure.

**I ne décroche jamais pendant la coupure.** ω passe de 255 au tick 480 à 87 au tick 720. La perte est censurée à 240 ticks. La récupération est inéligible, sans délai estimable. La reconnexion des entrées a bien eu lieu. Le maintien indique que ce silence n'a pas suffi à faire franchir le seuil de sortie dans cet essai.

Pour chaque bande, 0/1 session J avec déclenchement, 0/1 200 ticks actifs, plus longue séquence nulle. Ces trois contrôles uniques ne permettent pas d'estimer un risque humain. Distances absolues cumulées des poids direct/J à 480, 720 et 1 200 ticks, respectivement L (2, 8, 2), R (94, 214, 210), I (88, 98, 142). La séquence endogène différente peut elle-même produire des écarts.

## Échec de cadence et diagnostic

| Point de mesure | 5 VBlank | 6 VBlank | 7 VBlank |
|---|---:|---:|---:|
| Entrée de `e2_step` après lecture du bouton | 0 | 13 189 | 0 |
| Retour de `p10_audio_step` | 791 | 11 613 | 785 |

Le compteur VBlank 8 bits est lu modulo 256. Exemple I, ticks 4, 5 et 6, l'entrée de calcul tombe à 19, 25, 31 et la fin audio à 22, 27, 34. La durée du calcul varie assez pour déplacer sa fin par rapport au VBlank. Les intervalles irréguliers concernent l'instant de lecture en fin audio. Ils ne démontrent ni perte de tick ni anomalie sonore audible.

Contrôle diagnostique supplémentaire effectué à la fin de chaque groupe de six trames, cinq VBlank après l'entrée de calcul. **13 200/13 200** états identiques à la lecture audio correspondante. Ce second point de mesure ne remplace pas le critère préenregistré. Le JSON conserve le premier tick fautif et la distribution par trace. Le programme termine avec un code non nul.

**Prochaine hypothèse à préenregistrer** — fixer la comparaison temporelle à une phase constante du tick, conserver la lecture audio et exiger l'égalité des deux états ainsi que le respect de l'échéance. Vérifier ensuite sur d'autres bandes avant collecte humaine. Aucun changement de seuil ni du protocole historique dans cette passe.

## Incidents du banc

- En fin de trame de sauvegarde, le premier tirage suivant pouvait déjà avoir eu lieu. Quatre octets différaient. La capture s'effectue désormais au retour de la fonction de sauvegarde.
- Une adresse de retour audio traversée sans appel pendant START a créé un faux doublon et une divergence à +1. Le banc arme chaque lecture à l'entrée de sa fonction et la désarme au retour.
- SDL factice a émis des pertes et reprises de focus pendant la création de fenêtre. Seule la toute première file avant démarrage accepte une reprise immédiate. En cours de session une perte interrompt la collecte. Le premier test de relâchement lisait trop tôt. Une pression de six trames à cheval sur deux ticks donne ici 1, 1, 0.
- Les essais négatifs rejettent une altération d'état ou de bit reçu au tick 481, un faux jumeau à graine commune, une trace modifiée et une trace tronquée. Le clavier simulé vérifie A, le filtrage d'Entrée, Échap et la perte de focus. Aucun test de confort, de latence physique ou de session humaine sur poste réel.

## Reproduire depuis la racine

Disposer des fichiers `build/gbc/eve_p10.gbc` et `.sym` du témoin, avec PyBoy 2.9.0 et PySDL2. Utiliser des dossiers de sortie neufs. Exécuter séparément les commandes suivantes. La première et la troisième écrivent les résultats puis sortent avec le code **1** et le message `FAIL: audio cadence`. Une exception ou une synthèse manquante constitue un autre échec.

```sh
python -B experiments/pass11.py build/p11_run
python -B experiments/pass11_checks.py build/p11_run
python -B experiments/pass11.py build/p11_replay --replay build/p11_run/I
python -B -c "import json,pathlib; load=lambda p:json.loads(pathlib.Path(p).read_bytes()); assert load('build/p11_run/summary.json')==load('docs/reports/data/pass11/synthetic.json')"
```

Le rejeu hors ligne de I a reproduit les synthèses direct/S/J. Pour isoler une bande utiliser `--case L`, `R`, `I`, `off` ou `on`. En rejeu, `--arm S` ou `--arm J` permet une reprise séparée. Le mode `--record VISITE CONDITION` (1–8, L/R/I) ouvre SDL2 à vitesse réelle, lit seulement A et s'interrompt avec Échap. Il reste expérimental. Le consentement, les pauses et l'ordre des visites relèvent du protocole. Aucun lancement humain ici.

Les dossiers contiennent les entrées avant/après filtre et l'horodatage monotone relatif par trame, les relevés par tick, les états binaires, les sauvegardes isolées et les synthèses. Les durées hôte ne participent pas aux empreintes déterministes. Conserver toute donnée humaine hors du dépôt public. Seule la synthèse synthétique est versionnée.
