# D1 — L'Écologie de la crise : premier pilote natif

**Une famine de 48 ticks produit sept anneaux immobiles sur huit, contre aucun des huit témoins portant exactement le même masque de survivants. Les huit restent réactifs. Aucun ne retrouve exactement sa trajectoire libre après la sonde, pas même dans les témoins normaux de cette durée.** Le résultat sépare stabilité apparente et capacité de récupération ; il ne démontre pas une meilleure résilience.

[Protocole prospectif](../../missions/D1_ECOLOGIE_CRISE.md) (`85ee415`) · [Pilote C99](../../experiments/d1_ecologie.c) · [Analyse et contrôles](../../experiments/d1_ecologie.py) · [96 lignes de synthèse](data/d1_ecologie/summary.csv) · [Empreintes et environnement](data/d1_ecologie/parity.json).

## Périmètre

Huit graines pilotes `0xD07E0001`–`0xD07E0008`. Convention explicite : ces nombres sont les états initiaux du xorshift32, non les identifiants transformés employés dans certains autres bancs. Une seule injection au départ. Leur réutilisation éventuelle dans tous les historiques n'a pas été vérifiée : il s'agit d'une mise au point, non d'une confirmation. Aucun lot réservé à la confirmation consommé.

Préparation froide commune de 256 ticks, quatre durées de famine (16, 32, 48, 96), reprise de la régénération nominale pendant 128 ticks. N reste alimenté en permanence. F subit l'arrêt du renouvellement, pas une suppression instantanée des ressources. M est créé à la coupe en neutralisant dans N (X=E=0) les sites perdus dans F. Les autres octets de N sont conservés. Une intervention directe hôte à 128, unique et de même site dans les trois bras éligibles, est comparée à la continuation libre sur 256 ticks. La ROM, les seuils et le noyau n'ont pas changé.

## 1. Trajectoires libres

| Famine (ticks) | Sites viables de F à la coupe | F constant sur ses 80 octets organisme+milieu | M constant | Triplets éligibles à la sonde |
|---:|---|---:|---:|---:|
| 16 | 16 (8/8) | 0/8 | 0/8 | 8/8 |
| 32 | 16 (5/8), 15 (3/8) | 3/8 | 0/8 | 8/8 |
| 48 | 6 (6/8), 4 (2/8) | 7/8 | 0/8 | 8/8 |
| 96 | 0 (8/8) | 8/8 | 0/8 | 0/8 |

N garde 16 sites viables à toutes les coupes, et n'est jamais constant sur ces fenêtres. Le masque M est identique à F dans les 32 comparaisons. Un site est viable si son couple (signal, énergie) est différent de (0,0). Tous les sites nuls restent nuls. À 32 ticks, les trois cas réduits perdent le site 8 ; dans la graine 6 il s'éteint seulement pendant la reprise. À 48, les sites 0 et 8 sont perdus dans les huit cas. À 96, toutes les cellules de F sont déjà éteintes à la fin de la famine. Il faut distinguer cette immobilité de la stabilité d'un organisme encore viable.

À 48 ticks, les 8 valeurs de variation cumulée L1 du signal sont moindres dans F que dans M. Les sept anneaux fixes ont une variation nulle ; la graine 6 alterne d'une unité à deux sites (variation cumulée 512). M varie de 244 à 752. La projection analytique directe du rendu PASS 10 (tuiles, poids, palettes, halo et bit) ne varie dans aucun des huit F, y compris le cas oscillant. Ce calcul ne constitue pas une capture de l'écran. Les 8 sorties motrices à seuil 84 sont constamment muettes dans F et M. Aucun son ni PCM n'a été mesuré.

### Un état de référence : graine 0xD07E0003 × 48

À la coupe (tick 432), F et M conservent les sites 5, 6, 7, 9, 10, 11 (masque 0x0EE0, deux segments de trois).

Pour F, les six signaux valent `68 71 70 | 70 71 68` ; énergies `192 200 217 | 217 200 192`. Ces valeurs et les autres octets organisme+milieu restent identiques durant les 256 ticks libres. Le xorshift continue d'évoluer. Sa cible motrice 8 est déjà éteinte ; cette boucle ne signifie donc pas arrêt du temps.

M possède le même masque mais son signal varie (L1 cumulée : 306). La suppression des mêmes sites à la coupe n'a pas reproduit le même état stationnaire. La comparaison ne fixe pas les énergies, réserves, charges, poids des survivants ni le moment de leur extinction. Elle ne localise pas la cause du régime.

## 2. Réponse et retour

Les 24 triplets éligibles (72 paires sonde/libre) produisent tous une réponse non nulle dans les huit premiers ticks ; aucune nouvelle extinction après la coupe, avec ou sans sonde. **0/72 retours exacts** selon l'égalité des couples X/E pendant les 32 derniers ticks. Ce critère du protocole est conservé. Le résultat nul dans tous les bras interdit d'ordonner leur résilience sur ce seul critère.

Résidus L1 à 256 ticks, pour les huit graines à durée 48 :

| Bras | Signal min–max (médiane) | Énergie min–max (médiane) |
|---|---:|---:|
| N | 0–14 (0,5) | 2–15 (6,5) |
| F | 7–16 (11,5) | 5–9 (6,5) |
| M | 1–9 (4,5) | 0–6 (1,5) |

Dans sept comparaisons sur huit, le résidu de signal de F est plus grand que celui de M. Dans six sur huit, le résidu d'énergie de F est plus grand (un égal, un plus petit). Ces résultats continus sont descriptifs, au-delà de l'endpoint exact identiquement nul. Le régime plus calme n'est pas celui qui revient le mieux à sa trajectoire libre dans ce pilote.

Graine 3 × 48 : la sonde en 5 produit un écart de signal de 128 au premier tick, en N, F et M. À 256, les résidus signal/énergie sont 0/2, 11/5 et 4/6, respectivement. F conserve une réponse distincte et un anneau viable. Réactivité n'est pas retour, et retour n'est pas nécessairement adaptation.

## Intégrité et reproduction

Banc hôte GCC 14.2.0, Python 3.12.16 sous Linux ; C99 entier `-std=c99 -O2 -Wall -Wextra -pedantic -Werror`. Le pilote extrait sans réécriture les fonctions de transition, d'environnement, de prédiction, d'encodage et de restauration de `platforms/gbc/p10_main.c` à la base `67b3b71` ; la portion matérielle est exclue. La boucle native reproduit l'ordre de la boucle ROM (un tirage, fabrication des entrées, mise à jour des cellules, milieu, prédicteur) avec régénération paramétrée ; l'entrée de sonde fixe le site à 128. Empreinte de la source normalisée LF contrôlée par le script.

Deux exécutions reproduisent exactement les 70 888 lignes de données (avec 148 octets canoniques, 16 entrées, 16 absorptions par ligne ; les états de coupe sont inclus). Une compilation séparée à -O1 avec UndefinedBehaviorSanitizer, sans récupération sur erreur, reproduit aussi la trace. Python vérifie l'alignement RNG/tick, le préfixe commun, l'égalité des forks initiaux, le calendrier des entrées, le bilan du milieu et les masques absorbants. Une seconde exécution du script reproduit la synthèse et les empreintes. Le flux complet est régénérable ; seule la synthèse et les empreintes sont versionnées (pas le CSV brut d'environ 27 Mo). La vérification est native seulement : le ROM binaire de référence et PyBoy n'ont pas été disponibles dans l'environnement de ce pilote. Aucune parité émulateur revendiquée, aucune validation de joueur ni de console.

Depuis la racine, dans un répertoire de sortie neuf :

```sh
python -B experiments/d1_ecologie.py build/d1_pilot
```

Le script produit les traces `run1.csv` et `run2.csv`, les 96 lignes de `summary.csv` et `parity.json`. Les champs `phase` H/L/P désignent l'histoire jusqu'à la coupe, la suite libre et la suite sondée ; `k` est relatif à la phase. Les champs non applicables à une sonde sont vides et ne comptent pas comme zéro. La projection est calculée depuis les états, pas à partir d'une capture vidéo. Les entrées et les tirages futurs sont contrôlés, non forcés ; des comparaisons ne deviennent pas indépendantes parce qu'elles fournissent de nombreux ticks.

## Décision

Le pilote démontre la possibilité d'un état collectif fixe mais réactif du témoin et un contraste face à une neutralisation appariée. Le mécanisme de production de cet état et son éventuelle utilité restent ouverts. Le nombre de cellules et le signal moteur ne suffisent pas à caractériser ce phénomène. Il ne reproduit ni un cas personnel particulier ni une perception acoustique.

Prochaine passe : obtenir la parité des trajectoires natives sélectionnées sous la ROM PASS 10, notamment 3 × 48, 6 × 48 et 1 × 96 ; définir prospectivement un endpoint continu / éventuellement phase-aware et un critère d'incertitude avant le lot disjoint de confirmation. Ne pas remplacer rétroactivement l'endpoint exact ni transformer ses échecs en succès. Ne pas automatiser la survie, ni changer l'interface ou le pilote humain PASS 11.

### Complément du 29 décembre 2026

La [réanalyse des cycles](D1_ECOLOGIE_CYCLES.md) montre que tous les M à durée 48 finissent eux aussi par atteindre un régime de période 1 ou 2, au plus tard 63 ticks après la coupe. Le constat 7/8 contre 0/8 concerne la constance dès le début de la fenêtre. Les destinations tardives restent distinctes. Les résultats historiques ci-dessus sont conservés sans changement.

### Complément du 31 décembre 2026

[Contrôle du calendrier des pertes](D1_CALENDRIER_PERTES.md) : même masque de fin de tick que F, mais régénération normale, suffit à reproduire la constance dès le cut, pas le même cycle collectif. Résultats natifs sur les mêmes huit graines, pas validation indépendante.
