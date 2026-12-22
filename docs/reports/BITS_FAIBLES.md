# Cinq bits faibles ou forts avec trois bits de marge

**Les deux comparaisons échouent aux critères préenregistrés.** Les cinq bits faibles réduisent l'ambiguïté des vecteurs complets dans les deux cas. Ils laissent inchangées les 154 trajectoires C14 faussement alertées sur 2 048 (7,52 %, les 64 graines touchées). En S16 le temporel passe de 2 à 30 détections sur 37 et le spatial de 6 à 13. Il en fallait 34.

[Préenregistrement 84d52b0](BITS_FAIBLES_PROTOCOL.md) · [Scores](data/low_bits/scores.csv) · [Comparaisons appariées](data/low_bits/paired.csv) · [S16 par ligne](data/low_bits/s16.csv) · [Signaux par case](data/low_bits/signals.csv) · [Ambiguïtés](data/low_bits/ambiguity.csv) · [États mixtes](data/low_bits/conflicts.csv) · [Trajectoires](data/low_bits/trials.csv) · [Relevés](data/low_bits/runs.csv.gz) · [Calibration](data/low_bits/calibration.json) · [Parité](data/low_bits/parity.json)

## Décision sur le lot réservé

Calibration 741001–741064, gel des tables avant évaluation 742001–742064. La [tâche de substitution](TEMPS_ESPACE_PROTOCOL.md) impose une inversion des deux issues à 512 ticks par échange des lectures voisines à un seul tick précis. Cinq préparations, 32 délais et 32 positions par graine, soit 10 240 trajectoires et 327 680 observations. Les 559 cibles se répartissent sur 559 trajectoires et 60 graines. Les préfixes et graines sont partagés. E détecte tout, donc les seuils entiers de 90 % sont 504/559 et 34/37 en S16.

| Règle | Détections / 559 | FP en ticks | Rappel | Précision | C14 alertées / 2 048 | S16 VP / 37 | S16 FP en ticks |
|---|---:|---:|---:|---:|---:|---:|---:|
| VS spatial fort | 496 | 378 | 88,73 % | 56,75 % | 154 | 6 | 45 |
| VL spatial faible | 503 | 390 | 89,98 % | 56,33 % | 154 | 13 | 45 |
| TS temporel fort | 496 | 381 | 88,73 % | 56,56 % | 154 | 2 | 48 |
| TL temporel faible | 543 | 373 | 97,14 % | 59,28 % | 154 | 30 | 28 |
| MS marge seule | 499 | 381 | 89,27 % | 56,70 % | 154 | 2 | 48 |
| B courant | 306 | 406 | 54,74 % | 42,98 % | 204 | 15 | 33 |
| T1 précédent | 347 | 743 | 62,08 % | 31,83 % | 320 | 17 | 44 |
| V1 rang deux | 380 | 614 | 67,98 % | 38,23 % | 167 | 17 | 72 |
| M | 539 | 1 456 | 96,42 % | 27,02 % | 658 | 17 | 96 |
| Z | 176 | 40 | 31,48 % | 81,48 % | 0 | 1 | 12 |
| A | 535 | 1 173 | 95,71 % | 31,32 % | 470 | 17 | 73 |
| E | 559 | 1 590 | 100 % | 26,01 % | 658 | 37 | 158 |
| F | 559 | 2 418 | 100 % | 18,78 % | 850 | 37 | 241 |

**Spatial, contraste principal.** VL gagne sept détections en S16 sans en perdre. Il ajoute sept faux positifs en R12 et cinq en S15. Il manque le rappel global d'une détection. Aucune case active D de VL ou VS ne franchit le seuil de calibration. Les 20 cibles actives S16 sont toutes manquées.

**Temporel, comparaison séparée.** TL gagne 50 détections et en perd trois face à TS. Il ajoute 65 FP et en évite 73. Cette baisse nette de huit masque 19 FP supplémentaires en P4 et sept en S15, contre 14 de moins en R12 et 20 de moins en S16. En S16, TL retrouve 15/17 cibles silencieuses M avec 20 FP et 15/20 actives D avec huit FP. TS retrouve 2/17 et 0/20 avec 48 et zéro FP. Le rappel global de TL passe le seuil, celui de S16 reste à 81,08 %.

## Ambiguïtés et échecs

Pour chaque signal u, l'index vaut 32 × (m modulo 8) plus ⌊u/8⌋ pour les bits forts ou u modulo 32 pour les faibles. La [marge m](PARTAGE_BITS_PROTOCOL.md) est exacte dans chaque ligne du filtre F. Le vecteur complet combine les sept mesures locales et l'index. La table utilise uniquement la ligne et l'index. Chaque minimum additionne les effectifs minoritaires par état sur l'évaluation. Il décrit les contradictions observées, indépendamment des décisions apprises.

| Index | Minimum complet | C14 en conflit / 65 536 | Minimum table | C14 en conflit / 909 candidats F | Cases inédites, observations, cibles |
|---|---:|---:|---:|---:|---:|
| VS | 135 | 243 | 419 | 576 | 4, 5, 2 |
| VL | 111 | 58 | 359 | 372 | 12, 17, 2 |
| TS | 130 | 243 | 420 | 529 | 2, 6, 3 |
| TL | 124 | 201 | 285 | 515 | 20, 30, 6 |

Les minima complets de VL et TL égalent ceux de V1 et T1 sur ce lot. Les cases inédites restent éteintes. La diminution des conflits C14 ne change aucune alerte C14 par rapport à MS. Cette préparation à froid avec maintien de 14 ticks ne contient aucune cible.

Trois observations descriptives éclairent les limites du codage. Les numéros de case vont de 0 à 255 pour M et de 256 à 511 pour D.

- **Même signal brut.** Les 154 FP C14 de TL tombent dans la case 242, à marge −1 et T1 = 50. Cette case reçoit aussi 136 positifs avec T1 = 50, dont 133 en P4. Elle était activée par 152 positifs sur 355 en calibration. Changer les bits conservés de ce seul signal ne peut séparer ces exemples à ligne et marge identiques.
- **Signaux éloignés.** Neuf des 162 cases utilisées de TL réunissent des signaux distants d'au moins 32. Une seule mélange les étiquettes. La case 461, activée en calibration (4/12), rassemble à T1 = 45 cinq cibles et un négatif S16, et à T1 = 77 quinze négatifs P4. Aucune collision de cette amplitude dans les 125 cases VL, 43 TS ou 31 VS. Ces effectifs concernent les cases visitées du lot.
- **Cibles manquées.** Les cinq omissions actives S16 de TL tombent en case 429 avec T1 = 45. Elle reste éteinte après 4/26 en calibration et reçoit cinq positifs et 16 négatifs en évaluation. Les deux autres omissions S16 sont dans les cases 21 et 210, toutes deux déjà vues. Aucune des sept omissions S16 ne vient d'une case inédite.

Dans la case 242, 120 des 154 FP C14 ont même vecteur local complet (0, 108, 3, 64, 32, 52, 52) que deux cibles. Tout prédicteur déterministe limité à ce vecteur et à T1 doit traiter ces 122 observations de façon identique.

**Prochaine question.** À budget constant, remplacer un bit du signal temporel par un bit de perception à distance deux permettrait-il de réduire les conflits de la case 242 tout en conservant les détections actives S16 ? Il faudrait fixer les bits et les critères avant un nouveau lot. Les observations présentes ne valident aucun choix de bit.

## Reproduction et intégrité

Base `f943894`, Windows, GCC MSYS2 UCRT64 16.1.0, C99 entier `-std=c99 -O2 -Wall -Wextra -pedantic -Werror -DLOW_BITS`, Python 3.12.9 et PyBoy 2.9.0. Depuis la racine avec ROM PASS 10 et symboles de référence, choisir un dossier neuf.

```sh
python -B experiments/time_space.py build/low_bits --low
python -B experiments/time_space_summary.py build/low_bits
```

[Banc](../../experiments/time_space.c) · [Pilote](../../experiments/time_space.py) · [Analyse](../../experiments/time_space_summary.py). Format des relevés [temps et espace](TEMPS_ESPACE.md), bits 0 à 7 de choices dans l'ordre B, T1, TS, MS, V1, VS, TL, VL. Chaque case vue est activée à partir de 25 % de positifs en calibration. SHA-256 des huit tables gelées `ccfdb7124f9e9446d35a39b3cd35cd89a1f456677a9aa869747ff42fc9cce29c`.

Deux calculs natifs identiques par flux, prédictions avant étiquettes, reconstruction Python des décisions, audit R12 sans raccourci sur les deux premières graines de lot (741001 et 742001). Sous PyBoy sur 742001, 44 trajectoires intactes, 26 277 états de 148 octets et 1 408 positions de lecture conformes. Recalcul des VP, FP et trajectoires négatives alertées par les masques pour 13 règles sur l'ensemble, C14 et S16. Les cinq CSV d'analyse du lot précédent sont reproduits à l'identique depuis ses relevés.

Le banc compare les variantes en parallèle. Chacune dispose au maximum d'un octet par cellule et de 64 octets de décisions partagés, soit 80 octets pour 16 cellules, hors témoins, code et temporaires. Pas de mesure des cycles ou de la pile sur console. Seule la référence intacte est émulée. Aucun essai humain ni matériel. Noyau, ROM, oubli 1/128 et seuils inchangés.
