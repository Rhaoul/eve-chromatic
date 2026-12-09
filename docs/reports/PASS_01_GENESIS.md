# E0 / PASS 01 — Le verrouillage et les conditions de récupération

10 décembre 2026 · Fondations `0bcbb2971873c26eb7bd6117a5da57f101581130` · Protocoles fixés dans `f172bfc`

Le pilote est reproduit octet pour octet. Depuis le repos, une impulsion unique de 44 suffit à verrouiller le témoin. Une impulsion de 43 s'éteint. La suppression de la charge laisse le verrou accessible. Renforcer l'inhibition conserve une propagation importante et permet un retour au repos dans les essais effectués. La réponse à une seconde impulsion dépend alors du délai et de la force de l'inhibition.

## Plan expérimental et contrôles

Le témoin utilise les fichiers d'origine `core/eve.c` et `core/eve.h`, dont les blobs sont `4ed86126786c03a2ea8745c952cd3993d4aefe50` et `2834d3c7e5b7f3d803168bd298dc916ea9263943`. Les variantes expérimentales vivent dans le banc natif. L'environnement produit le même champ numérique pour toutes les lois d'une comparaison. Ni le type de scénario, ni la graine, ni le rendu ne sont transmis au noyau.

- Campagne de 132 trajectoires de 1 024 ticks. Les six lois reçoivent chacune le silence, une initialisation haute, sept amplitudes d'impulsion isolée, deux paires d'impulsions, un train périodique et dix séquences pseudo-aléatoires suivies de silence. L'état initial est nul sauf dans le contrôle haut. Les traces comprennent toutes les entrées, les signaux et les charges. [Protocole](PASS_01_PROTOCOL.md) · [Métriques CSV](data/pass01/summary.csv) · [Traces](data/pass01/traces.bin.gz)
- Deux recensements du seul témoin couvrent tous les couples uniformes au silence et toutes les amplitudes d'une impulsion sur une cellule au repos. [Protocole](PASS_01_BASINS_PROTOCOL.md) · [États uniformes](data/basins/uniform_basins.csv) · [Impulsions](data/basins/impulse_basins.csv)
- GCC 15.2.0 sous Ubuntu WSL x86-64 et GCC 16.1.0 sous Windows x86-64 ont produit les mêmes trajectoires et métriques. Les tests de transition, les sanitizers, les valeurs du pilote et les tailles natives sont détaillés dans le rapport de reproduction. [Reproduction et tests](PASS_01_NATIVE.md)

## Verrouillage du témoin

Au silence, dès que les 16 signaux valent 255, le drive de chaque cellule est au moins `255 + 127 - 63 - 4 = 315`, quelle que soit sa charge. Les signaux restent donc à 255. La charge augmente de 23 par tick jusqu'à 255, en 12 ticks au plus à partir d'une charge nulle. Comme les entrées sont positives ou nulles, aucune entrée admise ne fait sortir de cet ensemble. Dans le pilote, les 16 signaux atteignent 255 au tick 18 et les 16 charges au tick 28.

| Amplitude unique sur la cellule 0 | Issue | Premier tick de l'état terminal |
|---|---|---:|
| 0 à 43 | Repos complet | 1 à 10 |
| 44 à 255 | Verrou complet | 26 à 42 |

Le recensement uniforme au silence trouve **38 points fixes et aucun cycle de période supérieure à 1**. Le bassin du verrou compte 46 924 couples initiaux, celui du repos 18 511. Les 36 autres points fixes se partagent les 101 couples restants. Parmi eux, `(8,0)` et `(9,0)` restent actifs sans charge, puisque `⌊x/2⌋ = 4` compense exactement la fuite. Les cardinalités portent sur les 65 536 couples uniformes.

## Ablations et réexcitation

Les mesures portent sur les états après transition. Le zéro du signal peut précéder la dissipation de toute la charge. L'écart de la seconde impulsion est la distance L1 sur les 16 signaux, au tick de l'impulsion, par rapport à la trajectoire appariée qui ne reçoit que l'impulsion initiale de 128.

| Loi | Pic de la somme des signaux | Premier signal nul | État entièrement nul | Écart L1 au tick 9 | Écart L1 au tick 65 |
|---|---:|---:|---:|---:|---:|
| Témoin `r/4` | 4 080 | — | — | 0 | 0 |
| Sans charge | 4 080 | — | — | 0 | 0 |
| Cellules isolées | 124 | 5 | 5 | 124 | 124 |
| Gain de voisinage réduit | 124 | 8 | 8 | 124 | 124 |
| Inhibition `r/2` | 4 076 | 33 | 64 | 0 | 124 |
| Inhibition `r` | 2 949 | 25 | 44 | 35 | 124 |

![Sommes des signaux et des charges pendant les 64 premiers ticks suivant une impulsion de 128, pour le témoin et les deux inhibitions renforcées](data/pass01/pulse128.png)

- **Transmission.** Supprimer la charge conserve le verrouillage des signaux au tick 18. Dans cette impulsion, la variante sans charge ne compte que trois cellules-ticks saturées de plus que le témoin (16 190 contre 16 187 sur 16 384). Isoler les cellules retire la propagation. Diviser le terme de voisinage par deux réduit fortement la réponse. Pour cette dernière loi, au silence le maximum du signal baisse d'au moins quatre par tick tant qu'il peut rester positif. Le départ au sommet revient au repos aux ticks 33 et 35 pour les contrôles isolé et à gain réduit.
- **Inhibition.** Au sommet uniforme, `r/2` et `r` donnent un drive de 251 et 123, contre 315 pour le témoin. Les deux lois quittent le sommet et atteignent le repos complet aux ticks 40 et 33 dans ce contrôle. Depuis le repos perturbé, le signal se propage largement. L'inhibition `r/2` et l'inhibition `r` comptent respectivement 154 et 55 cellules-ticks à 255. La cellule sollicitée vaut déjà 255 au tick 9 sans seconde impulsion pour le témoin, la variante sans charge et `r/2`. L'écrêtage masque donc cette impulsion dans les trois trajectoires entières. Sous `r`, elle vaut 220 et l'impulsion déplace le signal de 35. Au tick 65, les deux inhibitions renforcées ont récupéré la réponse initiale de 124.
- **Entrées répétées.** Après le train périodique et après chacune des dix séquences à graine fixée, le témoin et la variante sans charge convergent au verrou haut. Les quatre autres lois reviennent au repos complet une fois le forçage retiré. Depuis le repos et sans entrée, les six lois restent nulles. La première répétition au silence donne toujours un point fixe dans cette campagne. Aucun essai n'est censuré. Ces séquences avaient 40 à 57 impulsions sur des positions tirées pour les dix graines, contre 24 sur la seule cellule 0 dans le train périodique.

L'épreuve établit une régulation transitoire au sens où la charge rétroagit sur le signal, permet la sortie du sommet et rend de nouveau mesurable l'effet d'une entrée. Le retour au repos complet est l'issue de toutes les trajectoires des quatre variantes qui évitent le verrou dans ce plan. Les points fixes intermédiaires du témoin uniforme montrent que silence, verrou et activité constante doivent être distingués. Leur accessibilité depuis des configurations non uniformes reste à établir.

## Reproduction et intégrité des données

Depuis la racine du dépôt avec GNU Make, un compilateur C99 et Python 3, sous Linux ou WSL.

```sh
make test sanitize verify-pass01 gbc-reference
make -sB demo > build/pilot_00_replay.csv
./build/eve_runner inhibit-half pair64 1 1024 128 > build/inhibit-half_pair64.csv
```

`make verify-pass01` régénère puis compare les métriques et les deux recensements, ainsi que l'archive après décompression. Les données de campagne ont aussi été comparées à une implémentation Python indépendante des transitions et des stimuli à chacun des 135 168 pas. SHA-256 du flux décompressé `bd749f0371097a8d1d3e4cc64ff202b2a22eb656454f14480dfed4fbeee78661`. La trace locale préexistante a été laissée en place et n'entre pas dans les données de campagne versionnées. La figure peut être régénérée avec Matplotlib 3.8.4.

```sh
python3 experiments/plot_pass01.py docs/reports/data/pass01 build/pulse128.png
```

## Cible et prochaine question

Le diagnostic Game Boy Color lie le témoin, représente ses 16 cellules en tuiles et transforme un appui sur A en champ d'entrée brut. GBDK-2020 et SDCC produisent une ROM CGB de 32 Kio. PyBoy reproduit exactement les 432 octets de référence pour trois séquences. Sur 203 intervalles interactifs, la cadence mesurée atteint 9,955 ticks/s en vitesse normale et le noyau consomme au plus 42 008 T-cycles par appel sur les états exercés. La validation couvre l'émulateur. [Diagnostic Game Boy Color et budgets](PASS_01_GBC.md)

La question suivante reste en E0. Jusqu'où la rétroaction inhibitrice permet-elle de propager une perturbation, de quitter les niveaux saturés et de retrouver la sensibilité à de nouveaux stimuli quand changent la topologie spatiale des entrées et l'état initial ? Une campagne séparée pourrait faire varier un seul coefficient d'inhibition, puis mesurer les marges sur des champs et délais réservés à l'évaluation. La condition analytique au sommet est un repère local. Les mesures d'accessibilité et de récupération restent nécessaires pour chaque loi. Le corpus de référence, consulté pour le vocabulaire de régulation, n'a fourni ni stimuli ni seuils. E1 reste en attente de la revue d'E0.
