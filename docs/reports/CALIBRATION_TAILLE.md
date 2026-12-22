# Taille de calibration de TL et H

**Le rappel S16 franchit le seuil dès 256 graines pour les deux règles. Le critère C14 échoue à toutes les tailles.** Les six configurations alertent les mêmes 156 trajectoires C14 sur 2 048 (7,62 %, 64 graines touchées). À 1 024 graines, TL et H retrouvent les mêmes 515 cibles sur 518. H émet trois faux positifs de moins au total. Aucun contraste ne satisfait toutes les exigences du [préenregistrement 164d2a8](CALIBRATION_TAILLE_PROTOCOL.md).

[Scores](data/calibration_sizes/scores.csv) · [Comparaisons appariées](data/calibration_sizes/paired.csv) · [S16 par ligne](data/calibration_sizes/s16.csv) · [Changements par case](data/calibration_sizes/changes.csv) · [Ambiguïtés](data/calibration_sizes/ambiguity.csv) · [Conflits](data/calibration_sizes/conflicts.csv) · [Signaux](data/calibration_sizes/signals.csv) · [Masques](data/calibration_sizes/trials.csv) · [Relevés](data/calibration_sizes/runs.csv.gz) · [Blocs](data/calibration_sizes/blocks.json) · [Tables](data/calibration_sizes/calibration.json) · [Parité](data/calibration_sizes/parity.json)

## Mesure appariée

Les calibrations commencent toutes à 745001 et finissent respectivement à 745064, 745256 et 746024. Les 16 blocs de 64 graines apportent au total 5 242 880 observations candidates avant filtrage. Les tables sont figées avant le lot commun 747001–747064. Aucun ajustement sur ce lot. Les préfixes sont imbriqués et les observations partagent des graines. Il s'agit d'une seule série de calibrations, sans estimation de la variabilité entre séries.

Même [cible bilatérale exacte](TEMPS_ESPACE_PROTOCOL.md) à horizon 512, cinq préparations, 32 délais et 32 positions. Les 327 680 observations du test donnent 518 cibles sur 518 trajectoires distinctes et 60 graines. Les 9 722 autres trajectoires sont négatives. E retrouve toutes les cibles dont les 39 en S16. À 90 % de son rappel, il faut au moins 467 détections globales et 36 en S16. Chaque comparaison exige aussi une baisse stricte des trajectoires négatives C14 alertées.

TL garde les cinq bits faibles de l'intensité précédente et H remplace le cinquième par le bit de poids 4 de la moyenne spatiale à distance deux. Les deux gardent [les trois bits de marge](HYBRIDE_PROTOCOL.md), les lignes M et D du filtre F et le même seuil. Activer une case vue si au moins un quart de ses observations sont positives. Les cases inédites restent éteintes.

| Règle | Graines | VP / 518 | Rappel | FP en ticks | Précision | C14 alertées | S16 VP / 39 | S16 FP en ticks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| TL | 64 | 507 | 97,88 % | 409 | 55,35 % | 156 | 33 | 29 |
| TL | 256 | 514 | 99,23 % | 434 | 54,22 % | 156 | 38 | 52 |
| TL | 1 024 | 515 | 99,42 % | 431 | 54,44 % | 156 | 38 | 51 |
| H | 64 | 502 | 96,91 % | 419 | 54,51 % | 156 | 32 | 45 |
| H | 256 | 511 | 98,65 % | 430 | 54,30 % | 156 | 38 | 47 |
| H | 1 024 | 515 | 99,42 % | 428 | 54,61 % | 156 | 38 | 48 |
| E | témoin | 518 | 100 % | 1 653 | 23,86 % | 664 | 39 | 165 |

De 64 à 1 024, TL gagne huit détections sans perte et ajoute 24 FP en retirant deux. H gagne treize détections sans perte et ajoute dix FP en retirant un. De 256 à 1 024, TL retrouve une cible supplémentaire et H quatre, sans gain de rappel S16. À 1 024, passer de TL à H ajoute deux FP et en retire cinq. Le rappel élevé coexiste avec une précision proche de 55 %.

## S16 dépend de deux cases déjà connues

Après 256 ticks sans A et 16 de maintien, les six variantes détectent 14 des 15 cibles silencieuses M. Sur la ligne active D, TL passe de 19 à 24/24 et H de 18 à 24/24. Chaque gain provient d'une seule case par règle. Les fractions donnent les positifs sur les observations de calibration.

| Case active | 64 | 256 | 1 024 | Cibles S16 gagnées entre 64 et 1 024 |
|---|---:|---:|---:|---:|
| TL 429 | 6/25 | 24/90 | 94/375 (25,07 %) | 5 |
| H 461 | 3/13 | 14/51 | 51/202 (25,25 %) | 6 |

À 1 024, un seul positif reclassé négatif à effectif constant suffirait à éteindre chacune de ces cases. Ce calcul de sensibilité ne change aucune étiquette. Le franchissement observé ne démontre donc pas une stabilisation. Sur S16, les cinq gains nets de TL coûtent 22 FP supplémentaires et les six de H en coûtent trois.

## Ce que résout la couverture

| Règle | Graines | Cases vues en calibration / 512 | Activées | Cases inédites au test | Observations inédites | Cibles inédites |
|---|---:|---:|---:|---:|---:|---:|
| TL | 64 | 144 | 18 | 16 | 26 | 3 |
| TL | 256 | 179 | 21 | 1 | 1 | 0 |
| TL | 1 024 | 208 | 25 | 0 | 0 | 0 |
| H | 64 | 174 | 24 | 24 | 37 | 4 |
| H | 256 | 239 | 37 | 3 | 3 | 0 |
| H | 1 024 | 288 | 47 | 1 | 1 | 0 |

À 256, toutes les cibles initialement inédites ont une case connue. TL en détecte deux sur trois et H trois sur quatre. À 1 024, toutes sont détectées. Sur les cases déjà vues à 64, TL gagne cinq détections et H neuf. Des 11 cases TL et 25 cases H dont la décision change entre les extrêmes, seulement six et huit respectivement sont utilisées au test.

Les trois omissions à 1 024 sont communes aux deux règles et toutes dans des cases connues.

| Graine | Cas | d, s | TL, case et positifs / total | H, case et positifs / total |
|---|---|---|---|---|
| 747037 | R12 | 10, 6 | 26 · 6/255 | 10 · 4/247 |
| 747043 | S15 | 10, 12 | 243 · 16/426 | 243 · 16/426 |
| 747043 | S16 | 13, 9 | 210 · 3/3 534 | 210 · 3/3 533 |

## C14 et ambiguïtés

Le départ à froid avec maintien de 14 ticks ne contient aucune cible. Toutes les fausses alertes C14 viennent de la case 242, activée aux trois tailles pour les deux règles. À 1 024 elle contient 2 350 positifs sur 5 453 pour TL et 2 347 sur 5 450 pour H en calibration. Dans le test, cette même case réunit pour les deux règles 156 négatifs C14, 141 positifs P4, un positif S15 et un positif S16, ainsi que 68 autres négatifs. L'éteindre sacrifierait donc 143 détections sur ce lot. Aucune intervention effectuée.

Les minima empiriques d'erreurs additionnent les effectifs minoritaires par état sur le test. Ils restent identiques aux trois tailles, comme prévu. H abaisse le minimum sur vecteur local complet augmenté de l'index de 131 à 129 et celui de la table de 310 à 308. Les deux encodages ont chacun 210 observations C14 en conflit avec un positif sur vecteur complet et 283 parmi les 917 candidats F au niveau de la table. Le petit avantage d'ambiguïté de H ne réduit pas les alertes C14.

**Prochaine question.** À taille constante et seuil gelé, quelle proportion de lots de calibration indépendants active les cases 429 de TL et 461 de H ? Tester la variabilité du rappel et des FP S16 sur un nouveau lot commun. Le recouvrement C14 en case 242 reste une limite distincte.

## Intégrité et reproduction

Base `38e940b`, Windows, GCC MSYS2 UCRT64 16.1.0, C99 entier `-std=c99 -O2 -Wall -Wextra -pedantic -Werror -DSIZE_SERIES`, Python 3.12.9 et PyBoy 2.9.0. Depuis la racine avec ROM PASS 10 et symboles de référence, choisir un dossier neuf.

```sh
python -B experiments/calibration_sizes.py build/calibration_sizes
python -B experiments/time_space_summary.py build/calibration_sizes
```

[Banc](../../experiments/time_space.c) · [Pilote](../../experiments/time_space.py) · [Agrégation](../../experiments/calibration_sizes.py) · [Analyse](../../experiments/time_space_summary.py). Format des relevés [temps et espace](TEMPS_ESPACE.md). Ordre des bits de choices et des tables B, T1, TL64, H64, TL256, H256, TL1024, H1024. B et T1 utilisent 64 graines. Dans blocks.json chaque bloc contient les effectifs [négatifs, positifs] pour B, T1, TL et H. Les numéros de case vont de 0 à 255 pour M et de 256 à 511 pour D. SHA-256 des tables gelées `6f528d55f05296308921940b4decea26f13d53068b71623cab39b71b181e7d29`.

Flux natifs doublés, prédictions avant étiquettes, audit R12 sans raccourci sur la première graine des 17 blocs, reconstruction Python des décisions et des sommes cumulées. Contrôle des transitions de table contre les différences appariées. Sur 747001 sous PyBoy, 44 trajectoires intactes, 26 277 états de 148 octets et 1 408 positions de lecture conformes. Recalcul des VP, FP et trajectoires négatives alertées par les masques pour 13 règles sur l'ensemble, C14 et S16. Les huit CSV d'analyse de la campagne précédente sont reproduits à l'identique depuis ses relevés.

Budget inchangé par variante, 16 octets au maximum pour 16 cellules et 64 octets de décisions partagés. Les tables sont comparées ensemble dans le banc hôte. Aucun essai matériel ou humain, aucun coût de pile ou de cycles mesuré sur console. Seule la référence intacte est émulée. Noyau, ROM, oubli 1/128 et seuils inchangés.
