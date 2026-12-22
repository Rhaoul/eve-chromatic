# Trois bits de marge, cinq bits de signal

**Échec du contraste préenregistré.** Les index spatial VS et temporel TS ont le même minimum empirique de 159 erreurs sur les vecteurs complets et alertent les mêmes 145 trajectoires C14. Les deux baisses strictes exigées sont absentes. Le témoin E retrouve les 548 cibles, dont les 36 de S16. À 90 % de son rappel il faut donc au moins 494 et 33 détections. VS atteint 493 et 5, TS atteint 486 et 1. Arrondir 89,9635 % à 90 % ferait accepter à tort le premier rappel de VS.

[Préenregistrement 866fba3](PARTAGE_BITS_PROTOCOL.md) · [Scores](data/split_bits/scores.csv) · [Différences appariées](data/split_bits/paired.csv) · [Ambiguïtés](data/split_bits/ambiguity.csv) · [États mixtes](data/split_bits/conflicts.csv) · [Masques par trajectoire](data/split_bits/trials.csv) · [Relevés](data/split_bits/runs.csv.gz) · [Calibration](data/split_bits/calibration.json) · [Parité](data/split_bits/parity.json)

## Mesure

Calibration sur 739001–739064, tables figées avant évaluation sur 740001–740064. Même [tâche de substitution](TEMPS_ESPACE_PROTOCOL.md), 5 préparations × 32 délais × 64 graines, 32 positions par trajectoire. Les 327 680 observations partagent des graines et des préfixes. Les 548 cibles sur 58 graines correspondent chacune à une trajectoire distincte. La cible exige que l'échange des lectures voisines à ce tick inverse dans les deux sens les issues opposées à horizon 512.

Chaque variante dispose au maximum d'un octet par cellule et de 64 octets de décisions partagés, soit 80 octets pour 16 cellules, hors code et temporaires. Pas de mesure des cycles ou de la pile sur console. Les témoins historiques sont hors concours. Dans les deux lignes du filtre F, la marge modulo 8 distingue toutes les marges admises. TS et VS y ajoutent les cinq bits forts de T1 (intensité précédente) ou V1 (moyenne courante à distance deux). MS garde la marge seule. Activation dès 25 % de positifs en calibration sur case vue. Aucun réajustement.

| Règle | VP | FP en ticks | Rappel | Précision | C14 alertées / 2 048 | S16 VP / 36 | S16 FP en ticks |
|---|---:|---:|---:|---:|---:|---:|---:|
| B courant | 320 | 447 | 58,39 % | 41,72 % | 230 | 21 | 44 |
| T1 | 330 | 601 | 60,22 % | 35,45 % | 322 | 23 | 36 |
| TS | 486 | 392 | 88,69 % | 55,35 % | 145 | 1 | 48 |
| MS | 489 | 407 | 89,23 % | 54,58 % | 145 | 1 | 48 |
| V1 | 254 | 239 | 46,35 % | 51,52 % | 4 | 14 | 47 |
| VS | 493 | 406 | 89,96 % | 54,84 % | 145 | 5 | 48 |
| M | 527 | 1 448 | 96,17 % | 26,68 % | 661 | 16 | 96 |
| Z | 194 | 32 | 35,40 % | 85,84 % | 0 | 0 | 10 |
| A | 524 | 1 199 | 95,62 % | 30,41 % | 483 | 14 | 73 |
| E | 548 | 1 582 | 100 % | 25,73 % | 661 | 36 | 160 |
| F | 548 | 2 414 | 100 % | 18,50 % | 853 | 36 | 241 |

C14 (départ à froid, maintien 14 ticks) ne contient aucune cible. TS retire 177 fausses alertes à T1 sans en ajouter. VS en retire une à V1 et en ajoute 142. Les 145 alertes communes à TS, MS et VS (7,08 %, 64 graines touchées) surviennent à marge −1. Aucun partage ne remplit les critères face à son témoin.

Sur toute la grille, VS gagne sept détections sur TS sans perte, ajoute 15 FP et en retire un. Face à MS, VS gagne quatre détections S16 et supprime un FP global. TS perd trois détections et évite 15 FP face à MS. TS et VS réussissent tous deux S15 (23/23, zéro FP). P4 pèse 387/548 cibles et masque en partie l'échec S16.

## Où l'information se perd

Le minimum empirique additionne les effectifs minoritaires dans chaque état mixte de l'évaluation. C'est une borne descriptive calculée avec les étiquettes. Les décisions réelles utilisent les tables gelées. Le vecteur complet inclut les sept mesures locales et l'index. La table voit seulement la ligne du filtre et l'index.

| Index | Minimum complet | C14 en conflit / 65 536 | Minimum table | C14 en conflit parmi 913 candidats F |
|---|---:|---:|---:|---:|
| B | 159 | 248 | 514 | 661 |
| T1 | 150 | 44 | 495 | 661 |
| TS | 159 | 248 | 385 | 534 |
| MS | 159 | 248 | 386 | 598 |
| V1 | 126 | 0 | 524 | 721 |
| VS | 159 | 248 | 380 | 585 |

Le partage réduit l'ambiguïté de la table face aux index bruts, mais efface des distinctions présentes dans les vecteurs complets. L'absence de conflit C14 pour B au [lot précédent](TEMPS_ESPACE.md) ne se reproduit pas. Les 248 conflits actuels se concentrent sur deux états qui coïncident avec deux cibles S16 de la graine 740014. Les autres composantes communes sont x=0, e=3, r=64, w=32 et g=h=c.

| d, s en S16 | q | c | V1 cible | V1 en C14 | Index VS | Décision VS |
|---|---:|---:|---:|---|---:|---|
| 12, 10 | 108 | 52 | 67 | 68–70, 116 occurrences | 232 | Une cible retrouvée et 116 FP |
| 13, 9 | 109 | 51 | 67 | 68–69, 132 occurrences | 200 | Une cible manquée et 0 FP |

Dans ces deux cas, 67 et 68–70 donnent tous 8 après division entière par 8. V1 brut distingue ces observations, sans garantie qu'une table entraînée les classe correctement. Cette analyse est descriptive après mesure.

Autre échec en S16 (256 ticks sans A puis maintien 16 ticks). Aucune case active D de TS, MS ou VS ne franchit 25 % sur le lot de calibration, malgré 20 positifs dans cette ligne. Les trois règles manquent donc les 20 cibles actives du test. Sur les 16 silencieuses, VS en récupère cinq et TS une. TS rencontre trois cases inédites (quatre observations dont une positive), VS une (un négatif). L'échec dépasse les seules cases inédites.

## Reproduction

Base `2a5e689`. Windows, GCC MSYS2 UCRT64 16.1.0, C99 entier, options `-O2 -Wall -Wextra -pedantic -Werror -DSPLIT_INDEX`, Python 3.12.9, PyBoy 2.9.0. Depuis la racine avec ROM PASS 10 et symboles de référence, choisir un dossier neuf.

```sh
python -B experiments/time_space.py build/split_bits --split
python -B experiments/time_space_summary.py build/split_bits
```

[Banc](../../experiments/time_space.c) · [Pilote](../../experiments/time_space.py) · [Analyse](../../experiments/time_space_summary.py). Format des données identique au rapport précédent avec les bits 0 à 5 de choices dans l'ordre B, T1, TS, MS, V1, VS. SHA-256 des six tables `74d24d6fee3c976d5e7e0e2de9805cb6e519acdb9fa12fb07af618af1903d27d`. Flux natifs doublés, prédictions avant étiquettes, audit R12 sans raccourci sur la première graine de chaque lot, reconstruction Python des décisions. Les 44 trajectoires intactes contrôlées sur 740001 concordent sous PyBoy, soit 26 277 états de 148 octets et 1 408 positions de lecture. Les cinq CSV d'analyse de la campagne antérieure sont reproduits à l'identique depuis ses relevés. Noyau, ROM PASS 10, oubli 1/128, régénération +6, seuils et confirmation inchangés. Aucun essai humain ni matériel.

**Question suivante.** À budget constant, conserver les cinq bits faibles du signal au lieu des cinq forts permettrait-il de séparer les valeurs proches sans créer trop de collisions entre valeurs éloignées ? L'effet sur la branche active reste à établir sur de nouvelles graines.
