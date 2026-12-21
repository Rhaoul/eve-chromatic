# Mémoire locale courte et prédiction des instants critiques

**Les 28 cibles manquées par M sont retrouvées dès que la règle accepte certaines cellules encore actives, même sans mémoire. Le passé sert surtout à filtrer les fausses alertes de cette extension.** Un octet de signal précédent en retire 625 sur les 949 ajoutées, sans perdre de détection. Le critère principal du [préenregistrement f2229df](MEMOIRE_LOCALE_PROTOCOL.md) est satisfait. Avec trois octets, la règle E retire 822 de ces 949 erreurs. Elle reste plus bruyante que M.

[Scores par préparation, direction et graine](data/memory/scores.csv) · [Comparaisons appariées](data/memory/paired.csv) · [Alertes individuelles](data/memory/trials.csv) · [Ambiguïtés](data/memory/ambiguity.csv) · [Vecteurs en conflit](data/memory/conflicts.csv) · [Relevés complets](data/memory/runs.csv.gz) · [Parité](data/memory/parity.json)

## Mesure et témoins

Tâche identique à [l'étude initiale](PREDICTEURS.md). N est la boucle intacte avec impulsion. J reçoit l'impulsion avec les lectures voisines du témoin sans impulsion. La cible exige que N et J aient des issues opposées à 512 ticks et que l'échange des lectures à ce tick précis inverse les deux issues. Aucune tolérance ni suppression d'alertes répétées. La cible porte sur la sensibilité à cet échange. Une extinction seule ne suffit pas.

64 nouvelles graines techniques 736001 à 736064. C démarre à froid, S après 256 ticks sans A, P et R après douze ticks de stimulation puis respectivement 1 et 33 ticks de repos sur 256. Le nombre indique le maintien qui suit. Pour chacune des cinq préparations et chaque graine, 32 délais d'une impulsion et 32 ticks candidats par délai. Sur 327 680 ticks, 559 cibles sur 62 graines. Une seule cible par trajectoire positive. Les 9 681 autres trajectoires sont sans cible. Les graines et préfixes sont réutilisés, les lignes ne sont pas indépendantes.

Les règles sont figées, sans apprentissage. M cherche une cellule silencieuse avec 3 ou 4 unités d'énergie et une marge entre −2 et 2. La marge est la contribution pondérée des voisins moins l'inhibition réfractaire, aux divisions entières de PASS 10. Z exige une marge nulle. A anticipe d'un pas supplémentaire. Toutes les autres règles lisent la fin de t−1 pour alerter sur t. F ajoute à M la branche active (signal 1–15, énergie 3–12, marge −6 à 0). X exige en plus dans cette branche un signal précédent ≥64, Q une chute de charge ≥7, E une énergie précédente nulle, de façon cumulative. H accepte un signal ≥64 sur l'un des huit pas antérieurs. S conserve la branche active de X et ne garde M que si les huit bits sont nuls.

## Résultats sur la grille complète

| Règle | VP | FP | VN | FN | Rappel | Précision | FP par tick négatif | Trajectoires sans cible alertées sur 9 681 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| M · marge ±2 | 531 | 1 452 | 325 669 | 28 | 94,99 % | 26,78 % | 0,444 % | 1 437 (14,84 %) |
| Z · marge nulle | 184 | 37 | 327 084 | 375 | 32,92 % | 83,26 % | 0,011 % | 37 (0,38 %) |
| A · anticipation | 528 | 1 194 | 325 927 | 31 | 94,45 % | 30,66 % | 0,365 % | 1 169 (12,08 %) |
| F · branche active sans mémoire | 559 | 2 401 | 324 720 | 0 | 100 % | 18,89 % | 0,734 % | 2 004 (20,70 %) |
| X · signal, 1 octet | 559 | 1 776 | 325 345 | 0 | 100 % | 23,94 % | 0,543 % | 1 680 (17,35 %) |
| Q · signal et charge, 2 octets | 559 | 1 776 | 325 345 | 0 | 100 % | 23,94 % | 0,543 % | 1 680 (17,35 %) |
| E · signal, charge et énergie, 3 octets | 559 | 1 579 | 325 542 | 0 | 100 % | 26,15 % | 0,483 % | 1 526 (15,76 %) |
| H · historique binaire, 1 octet | 559 | 2 261 | 324 860 | 0 | 100 % | 19,82 % | 0,691 % | 1 979 (20,44 %) |
| S · silence filtré, 1 octet | 466 | 1 570 | 325 551 | 93 | 83,36 % | 22,89 % | 0,480 % | 1 544 (15,95 %) |

Les FP par tick ont pour dénominateur 327 121 positions négatives. La dernière colonne porte sur 32 ticks par trajectoire, environ 3,2 secondes en temps émulé. Elle ne mesure pas un taux par visite humaine.

- **Contraste principal X contre F.** Conservation de 28/28 vrais positifs ajoutés à M, au-dessus des 90 % demandés. Élimination de 625/949 FP ajoutés (65,86 %), au-dessus des 50 % demandés. X laisse 324 FP supplémentaires par rapport à M. Q donne exactement les mêmes alertes que X.
- E conserve les 28 gains et ajoute 127 FP par rapport à M. Face à A, E retrouve 31 cibles, ajoute 530 FP et en retire 145, soit 385 de plus au total. Face à Z, E retrouve 375 cibles et ajoute 1 542 FP. Parmi les règles de rappel complet, E émet le moins de fausses alertes. Sa précision reste de 26,15 %.
- Un premier signalement est déjà faux avant une détection correcte dans 40 trajectoires pour F, 26 pour X, Q et H, 11 pour E, zéro pour M, Z, A et S. E trouve donc 548 des 559 cibles dès sa première alerte. Sur les 10 240 trajectoires, 1 552 connaissent au moins un FP avec E, dont 1 526 sans cible.
- L'historique H ne retire que 140 FP à F. En filtrant aussi les phases silencieuses, S récupère les 28 cibles actives mais perd 93 détections de M. Sur R12, S ne conserve que 22 cibles sur 100. Un octet peut donc produire des résultats très différents suivant l'information retenue et sa règle d'utilisation.

## Origine des gains et des erreurs

| Préparation | Cibles | VP de M → E | FP de M → E |
|---|---:|---:|---:|
| R12 | 100 | 100 → 100 | 169 → 243 |
| S15 | 35 | 35 → 35 | 248 → 248 |
| S16 | 44 | 16 → 44 | 96 → 149 |
| P4 | 380 | 380 → 380 | 283 → 283 |
| C14 | 0 | 0 → 0 | 656 → 656 |

Les gains se concentrent en S16. Les 74 erreurs supplémentaires en R12 n'apportent aucune cible. Sur C14, les 656 trajectoires alertées à tort par M le sont toujours par E. Aucun prédicteur à mémoire testé ne résout ce problème de fond.

Quand N s'éteint et J survit, E et M trouvent les 518 cibles. E ajoute 11 fausses alertes. Dans le sens opposé, E trouve 41/41 contre 13/41 pour M, avec 15 FP pour chacune. Lorsque les deux survivent, E donne 517 FP sur 515 des 1 671 trajectoires. Lorsque les deux s'éteignent, E donne 1 036 FP sur 1 011 des 8 010 trajectoires. Ces sous-groupes sont connus après étiquetage seulement.

## La mémoire distingue-t-elle les états ambigus ?

On compare le vecteur courant de sept valeurs (signal, charge, énergie, ressource, poids, signaux gauche et droit) et ses enrichissements. Un conflit existe quand un même vecteur porte les deux étiquettes. Le minimum empirique additionne les effectifs minoritaires de chaque vecteur. C'est une borne descriptive sur ces données, pas la performance d'un prédicteur validé.

| Information ajoutée | Vecteurs distincts | Ambigus | Positifs ambigus | Négatifs ambigus | Erreurs minimales |
|---|---:|---:|---:|---:|---:|
| Aucune | 15 764 | 12 | 356 | 474 | 165 |
| Signal précédent | 17 309 | 12 | 356 | 474 | 165 |
| Signal et charge | 17 388 | 12 | 356 | 474 | 165 |
| Signal, charge et énergie | 17 591 | 12 | 356 | 474 | 165 |
| Huit bits | 16 978 | 10 | 352 | 288 | 161 |

**Les trois valeurs précédentes ne lèvent aucun des douze conflits.** Sur ces vecteurs, le signal précédent est déjà nul, la charge précédente vaut la charge courante plus huit, et l'énergie précédente vaut l'énergie courante plus deux. Dans cette portion du silence, le pas antérieur est donc redondant. Exemple, le vecteur courant (0, 105, 4, 64, 32, 51, 51) et son passé (0, 113, 6) correspondent à 63 positifs et 21 négatifs. Les huit bits sont également nuls dans cet exemple.

L'historique binaire réduit le minimum observé de quatre erreurs, tout en donnant des alertes moins précises avec H qu'avec X. Une représentation plus discriminante sur certains cas ne garantit pas une meilleure règle. Prochaine question proposée, comparer à budget d'un octet une mémoire de l'évolution de la contribution voisine et une mesure spatiale des voisins de second rang, face à M et E. Tester sur d'autres graines la réduction des conflits silencieux et des FP C14 sans perdre la détection des transitions actives. Aucun changement de cible à ce stade.

## Reproduction et intégrité

Base `963ffcf`, Windows x86-64, Python 3.12.9, GCC MSYS2 UCRT64 16.1.0, C99 entier `-O2 -Wall -Wextra -Werror -pedantic`, PyBoy 2.9.0. [Banc C99](../../experiments/local_memory.c), [pilote](../../experiments/local_memory.py), [analyse](../../experiments/local_memory_summary.py). La première compilation a échoué avant mesure, deux points d'entrée se chevauchaient. Le pilote renomme l'entrée du témoin dans une copie temporaire. Aucun changement de règle ni de source antérieure.

Deux exécutions natives identiques par flux. Empreinte des alertes avant calcul des étiquettes. Reconstruction indépendante en Python depuis les signaux et vérification des règles et des deux vecteurs locaux sur 327 680 ticks. Audit sans raccourci de 2 048 substitutions R12 sur 736001. Parité PyBoy des 148 octets sur 36 117 ticks de 47 trajectoires intactes (736001 et 736006). Accord des deux vecteurs et de l'historique sur 1 504 positions contrôlées. Seule la référence intacte est émulée. ROM PASS 10 SHA-256 `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133`, noyau, oubli 1/128, seuils 1 536 et 768 et confirmation 16 inchangés. Les octets annoncés décrivent l'état persistant théorique par cellule. Aucun budget de code, de pile ou de cycles mesuré sur console.

Depuis la racine, avec ROM et symboles de référence, choisir un dossier neuf.

```sh
python -B experiments/local_memory.py build/memory
python -B experiments/local_memory_summary.py build/memory
```

Dans runs.csv.gz, mask suit M Z A F X Q E H S du bit faible au bit fort. bits code les huit signaux ≥64, le plus récent au bit faible. Les variables préfixées par p sont celles de t−2. N, J, U et V indiquent le premier tick d'extinction ou 0 pour survie. Dans trials.csv, le bit faible désigne s=1. Dans scores.csv, X désigne extinction et A survie dans les codes d'issue N puis J. Les groupes se recouvrent. Les comparaisons sont faites sur les mêmes ticks, sans extrapolation à des personnes ni à une durée de jeu.
