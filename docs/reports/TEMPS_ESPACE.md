# Un octet pour le passé ou pour les voisins de second rang ?

**Le critère principal échoue.** Sur les nouvelles graines, la moyenne spatiale V1 abaisse le minimum empirique d'erreurs de 133 à 108 par rapport au signal temporel T1. En C14 elle ramène les trajectoires faussement alertées de 315 à 7 sur 2 048. Mais V1 ne détecte que 262 des 546 cibles et 7 des 21 cibles en S16. Le [protocole 811094f](TEMPS_ESPACE_PROTOCOL.md) exigeait au moins 90 % du rappel de E dans les deux cas, soit au moins 492 et 19 détections. Aucune variante à un octet ne franchit les deux seuils de rappel.

[Scores détaillés](data/time_space/scores.csv) · [Comparaisons appariées](data/time_space/paired.csv) · [Ambiguïtés](data/time_space/ambiguity.csv) · [Conflits](data/time_space/conflicts.csv) · [Trajectoires](data/time_space/trials.csv) · [Relevés compressés](data/time_space/runs.csv.gz) · [Calibration](data/time_space/calibration.json) · [Contrôles](data/time_space/parity.json)

## Comparaison fixée avant mesure

Les six variantes ont accès au [vecteur local](MEMOIRE_LOCALE.md) à la fin de t−1, soit signal, charge, énergie, ressource, poids gauche et signaux des voisins immédiats. Chacune dispose d'un octet supplémentaire par cellule et de 64 octets de décisions partagés. Pour 16 cellules, cela représente 16 octets de données et 64 octets de table par variante, hors code et temporaires. La mémoire temporelle persiste, la mesure spatiale peut être recalculée. Les lectures, cycles et coûts de pile ne sont pas supposés identiques. Les témoins historiques sont hors budget comparatif.

- B utilise le signal courant des deux voisins immédiats, pondéré par leurs poids et divisé par 64. Cette valeur est déjà calculable depuis le vecteur local.
- T1 conserve sa valeur au pas précédent. T2 représente sa variation modulo 256. T3 code huit changements successifs de côté du seuil 64, à partir de huit bits mémorisés.
- V1 lit la moyenne entière des signaux des cellules 14 et 2, à deux liaisons de la cellule 0. V2 lit leur différence absolue.

Chaque table contient deux lignes de 256 bits. Le filtre F laisse passer les candidats silencieux de M ou les candidats à faible activité de la branche D. La branche choisit la ligne, l'octet la colonne. Le reste du vecteur local n'est plus disponible à cette étape. En calibration, une case observée est activée si au moins un quart de ses occurrences est positif. Une case inédite reste éteinte. Calibration sur 737001–737064, gel des six tables avant le lot 738001–738064. Aucune retouche.

La cible est l'[instant critique de substitution](SUBSTITUTIONS.md). La boucle intacte N et le rejeu J des signaux voisins sans impulsion doivent avoir des issues opposées à 512 ticks et l'échange des lectures à ce seul instant doit inverser les deux issues. Chaque combinaison graine, préparation et délai d'impulsion fournit 32 ticks candidats. Aucun accès du prédicteur au geste, au temps absolu, à la graine ou au rejeu. Sur 327 680 ticks d'évaluation, 546 cibles réparties sur 60 graines, une par trajectoire positive. Les 9 694 autres trajectoires sont sans cible. Les graines et préfixes se répètent.

## C14 et rappels

C14 correspond à un départ à froid suivi de 14 ticks de maintien. Aucune des 2 048 trajectoires C14 ne contient de cible. Chaque alerte y est donc fausse. Les taux ci-dessous portent sur des trajectoires de 32 ticks, sans extrapolation à une visite humaine. S16 est le cas difficile après 256 ticks sans A et 16 ticks de maintien.

| Règle | C14, ticks FP | C14, trajectoires alertées | C14, graines touchées / 64 | S16, détectés / 21 | Rappel global | Précision globale |
|---|---:|---:|---:|---:|---:|---:|
| B · courant | 475 | 475 (23,19 %) | 64 | 7 | 83,15 % | 36,70 % |
| T1 · précédent | 315 | 315 (15,38 %) | 64 | 14 | 61,54 % | 36,88 % |
| T2 · variation | 388 | 388 (18,95 %) | 64 | 12 | 76,92 % | 32,84 % |
| T3 · huit changements | 552 | 552 (26,95 %) | 64 | 7 | 95,05 % | 29,71 % |
| V1 · moyenne à distance deux | 7 | 7 (0,34 %) | 3 | 7 | 47,99 % | 51,37 % |
| V2 · asymétrie | 661 | 661 (32,28 %) | 64 | 7 | 97,44 % | 27,12 % |
| M · marge ±2 | 661 | 661 (32,28 %) | 64 | 7 | 97,44 % | 27,12 % |
| Z · marge nulle | 0 | 0 (0 %) | 0 | 0 | 36,26 % | 84,26 % |
| A · anticipation | 479 | 479 (23,39 %) | 64 | 7 | 97,07 % | 31,68 % |
| E · trois valeurs précédentes | 661 | 661 (32,28 %) | 64 | 21 | 100 % | 26,04 % |
| F · filtre seul | 908 | 853 (41,65 %) | 64 | 21 | 100 % | 18,92 % |

En C14, V1 retire 308 alertes à T1 sans en créer. Les sept restantes se concentrent sur 738005 (d=3, 4, 7), 738017 et 738040 (d=4, 7). Face à M, V1 retire 654 des 661 fausses alertes. Z n'en émet aucune sur C14 mais manque toutes les cibles S16.

Sur toute la grille, passer de T1 à V1 ajoute 84 détections et en perd 158. V1 retire 485 FP et en introduit 158. Le bénéfice C14 ne vaut donc pas pour toutes les préparations. Sur S15, V1 retrouve 1/34 contre 34/34 pour T1. Sur S16, V1 perd sept détections de T1, et donne 50 FP contre 23. Le détail global suit.

| Règle | VP | FP | VN | FN | Trajectoires sans cible alertées sur 9 694 |
|---|---:|---:|---:|---:|---:|
| B | 454 | 783 | 326 351 | 92 | 783 |
| T1 | 336 | 575 | 326 559 | 210 | 575 |
| T2 | 420 | 859 | 326 275 | 126 | 848 |
| T3 | 519 | 1 228 | 325 906 | 27 | 1 220 |
| V1 | 262 | 248 | 326 886 | 284 | 247 |
| V2 | 532 | 1 430 | 325 704 | 14 | 1 422 |
| M | 532 | 1 430 | 325 704 | 14 | 1 422 |
| Z | 198 | 37 | 327 097 | 348 | 37 |
| A | 530 | 1 143 | 325 991 | 16 | 1 130 |
| E | 546 | 1 551 | 325 583 | 0 | 1 514 |
| F | 546 | 2 340 | 324 794 | 0 | 1 987 |

Toutes les détections des six tables sont leur première alerte sur la trajectoire. Trois détections de E et 36 de F sont précédées d'une erreur. Sur les survies communes et les extinctions communes respectivement, V1 donne 119 et 126 FP, T1 en donne 148 et 425. Les autres FP apparaissent au mauvais tick d'une trajectoire positive.

## Information disponible et information conservée

Une ambiguïté désigne un même vecteur observé avec les deux étiquettes. Le minimum empirique additionne le nombre d'occurrences minoritaires par vecteur. Cette borne descriptive se calcule après observation. Elle ne constitue pas un score prédictif hors échantillon.

| Octet | Vecteurs complets distincts | Mixtes | Positifs mixtes | Négatifs mixtes | Minimum d'erreurs complet | Minimum après compression dans la table | C14 en case mixte / 908 candidats |
|---|---:|---:|---:|---:|---:|---:|---:|
| B | 15 935 | 12 | 369 | 138 | 137 | 518 | 661 |
| T1 | 21 714 | 16 | 314 | 137 | 133 | 515 | 650 |
| T2 | 21 714 | 16 | 314 | 137 | 133 | 546 | 725 |
| T3 | 19 231 | 11 | 358 | 137 | 136 | 518 | 680 |
| V1 | 29 630 | 23 | 271 | 136 | 108 | 513 | 691 |
| V2 | 15 935 | 12 | 369 | 138 | 137 | 546 | 908 |

Avec le vecteur complet, V1 abaisse le minimum d'erreurs de 25 par rapport à T1, bien que les conflits se répartissent sur davantage de vecteurs. Après compression, cet avantage tombe à deux erreurs. T1 et T2 sont équivalents quand la valeur courante est connue, car la différence modulo 256 est inversible. Ils aboutissent à des décisions différentes lorsque seule la variation ou la valeur précédente indexe la table.

**Aucune des 65 536 observations C14 ne partage son vecteur local complet avec un positif**, même sans information nouvelle. En revanche, la compression regroupe 691 des 908 candidats C14 de V1 avec au moins un positif. Les sept FP finaux dépendent aussi du seuil de calibration. L'absence de conflit exact n'établit pas qu'une règle apprise sur d'autres graines puisse reconnaître tous ces vecteurs.

### Échecs à conserver

- En calibration, les trois cases de V1 contenant des positifs sur la branche active ont respectivement 9/156, 7/115 et 7/62 positifs. Aucune n'atteint 25 %. V1 rejette donc tous les candidats actifs, dont 14 cibles S16. Les deux observations d'évaluation dans une case V1 inédite sont négatives. T1 et T2 ont chacun une observation inédite, également négative.
- V2 vaut zéro aux 327 680 positions de ce banc symétrique. La table reproduit M à chaque tick. Impossible de conclure sur l'utilité de l'asymétrie dans un environnement qui en produirait.
- T3 conserve beaucoup de cibles globalement, notamment 401/401 en P4, qui représente 401 des 546 cibles. Il manque 14/21 cibles S16. Le rappel agrégé masque cette faiblesse.

Prochaine hypothèse, à tester sur de nouvelles graines. À budget de table inchangé, partager les huit bits d'index entre une marge locale quantifiée et une mesure voisine quantifiée, avec la même répartition pour les variantes temporelle et spatiale. Conserver les exigences C14 et S16. Aucun seuil n'a été modifié ici.

## Intégrité et reproduction

Base `4fb5928`, Windows x86-64, Python 3.12.9, GCC MSYS2 UCRT64 16.1.0, C99 entier `-O2 -Wall -Wextra -Werror -pedantic`, PyBoy 2.9.0. [Banc C99](../../experiments/time_space.c) · [pilote et calibration](../../experiments/time_space.py) · [mesures](../../experiments/time_space_summary.py).

Deux exécutions natives identiques par flux. Les alertes précèdent le calcul des étiquettes. Tables gelées sous SHA-256 `108a941912bba56fdd970b49981fc81e96eca6bac463edd52a6f3223c34ea41b`. Vérification indépendante en Python des octets, décisions, témoins et seuils. Recalcul sans raccourci de 2 048 substitutions R12 par lot. Sur 738001, 44 trajectoires intactes dont les 32 délais C14, 26 277 états de 148 octets à phase fixe et 1 408 positions de lecture conformes sous PyBoy. Aucun écart technique. Seule la référence intacte est émulée. Aucun essai humain ni matériel. ROM PASS 10 SHA-256 `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133`, noyau, régénération +6, oubli 1/128, seuils 1 536 et 768 et confirmation 16 inchangés.

Depuis la racine avec ROM et symboles de référence, choisir un dossier neuf.

```sh
python -B experiments/time_space.py build/time_space
python -B experiments/time_space_summary.py build/time_space
```

Dans calibration.json, counts contient les paires [négatifs, positifs] pour les 256 cases silencieuses puis les 256 actives. Les tables hexadécimales utilisent le bit faible en premier. Dans runs.csv.gz, controls utilise les bits 0,1,2,3,6 pour M,Z,A,F,E. choices utilise les bits 0 à 5 pour B,T1,T2,T3,V1,V2. Les champs préfixés par p sont les mesures précédentes. N,J,U,V donnent le tick d'extinction ou 0 en cas de survie. Dans trials.csv, le bit faible désigne s=1. Les groupes de scores se recouvrent, X signifie extinction et A survie dans l'ordre N puis J.
