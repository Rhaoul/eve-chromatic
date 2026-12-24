# P4 · Pourquoi la réponse de 8 diverge à 601

[Préenregistrement](P4_CHAIN_601_PROTOCOL.md) `9126e78`, base `4f0fd28`.
L’hypothèse locale échoue. **Les quatre octets de 8 et sa réserve
sont identiques jusqu’à 600 inclus** entre chaque transfert incomplet
et le transfert complet des cinq champs, à condition de sonde égale.
La première divergence calculée est le signal de 6 ou 10 à 577.
À 601, seule la trajectoire libre change. La sonde révèle donc une
différence de réponse par le déplacement du niveau de référence libre.

## Remonter de la sortie aux entrées

Même receveur B, donneur A, graine 779041, délais 1 et 3, masques
historiques 7 et 11. Les quatre paires donnent les mêmes mesures
ci-dessous. X signal, Q charge. À 576, tous les bras reçoivent Q7,
Q8 et Q9. Le bras 21 s’arrête là, 23 ajoute X7, 29 ajoute X9 et
31 ajoute les deux. Sonde +1 en 8 à 577 seulement. La réponse est
X8 sondé moins X8 libre. Les comparaisons portent sur les bras
du [banc précédent](P4_FIRST_FIELDS_576.md), sans retourner le sens A → B.

| Bras | X7, X9 libres à 600 | Numérateur à 601 | Diffusion libre | X8 libre / sondé | Réponse |
|---|---|---:|---:|---|---:|
| 21 | 56, 56 | 5376 | 42 | 23 / 23 | 0 |
| 23 | 58, 56 | 5440 | 42 | 23 / 23 | 0 |
| 29 | 56, 58 | 5440 | 42 | 23 / 23 | 0 |
| 31 | 58, 58 | 5504 | 43 | 24 / 23 | −1 |

À 601, la diffusion est la partie entière de
`(32 × X7 + 32 × X9 + 64 × 28) / 128`. Avec sonde, les deux voisins
valent 57 dans tous les bras, soit 42 après division. Le stimulus est
nul et la commande vaut diffusion − 7 − 43 + 31. Le passage de 23 à 24
fait aussi passer Q8 de 166 à 167 en libre dans 31. Ce dernier écart
est une conséquence du calcul de X8 au même tick.

Voici le parcours libre du côté 7–6, valeurs du bras 29 puis de 31.
Le côté 9–10 du bras 23 suit le même parcours par réflexion. Le bras
21 présente les deux écarts.

| Tick | Observation |
|---|---|
| 600 | X7 vaut 56 contre 58. Deux termes contribuent, diffusion 52 contre 53 et coût de charge 48 divisé par 4 contre 47 divisé par 4, soit 12 contre 11. |
| 599 | X7 vaut 63 dans les deux cas, mais Q7 vaut 48 contre 47 et X6 vaut 76 contre 78. |
| 595 | X7 vaut 96 contre 95. Le numérateur 12288 contre 12280 franchit une division entière par 128. Q7 vaut 46 contre 45. |
| 594 | X6 vaut 72 contre 71. |
| 593 | X6 vaut 59 contre 60. À diffusion égale (55), la charge précédente 48 contre 47 change le coût d’une unité. |
| 580–592 | Q6 garde une unité de plus. À 580, X6 vaut 64 contre 63, donc le terme entier X6 divisé par 8 vaut 8 contre 7. |
| 577–579 | X6 vaut successivement 82, 70, 74 contre 81, 69, 73. Dès 577, les numérateurs 10672 et 10616 donnent 83 et 82. |
| 576 | Seule différence imposée pour 29 face à 31, X7 vaut 90 contre 89. |

Les signaux voisins lus par 8 diffèrent à 577, 581, 596, 597 et
601 en libre, à 577 seulement avec sonde. À 577, même les extrêmes
8704 et 8768 donnent 68 après division entière. La première différence
de diffusion en 8, de signal brut, de charge et de réponse arrive à
601 en libre. Aucun écart de stimulus, énergie, poids ou réserve de 8
jusque-là. À 580 et 592, les couples libre/sondé restent respectivement
13/12 et 82/84. Voir les [termes](data/p4_chain_601/terms.csv) et
[différences d’état](data/p4_chain_601/differences.csv).

## Ce que les interventions établissent

Après chaque tick, sur copies fraîches, échange d’un champ entre le
bras incomplet et 31, dans les deux orientations, libre avec libre et
sondé avec sondé. Succès réciproque si chacun reproduit à 601 la
réponse de l’autre. Voici **tous** les succès à un octet sur les
quatre paires. Chaque ligne désigne des interventions ponctuelles
indépendantes, sans maintien de la valeur.

| Coupe après | 21 ↔ 31 | 23 ↔ 31 | 29 ↔ 31 |
|---|---|---|---|
| 576 | aucun | X9 | X7 |
| 577–579 | aucun | X10 | X6 |
| 580–592 | aucun | Q10 | Q6 |
| 593 | aucun | X10 | X6 |
| 594–599 | aucun | aucun | aucun |
| 600 | aucun | X9 | X7 |

Sur 21, les deux signaux X7 et X9 ensemble réussissent à 576 et 600
seulement, comme sur les deux autres bras. À 600, corriger un seul
côté de 21 laisse la diffusion à 42. Dans l’autre orientation, dégrader
un seul côté de 31 suffit à la faire tomber de 43 à 42. L’échange
local de 8 avec sa réserve ne change rien aux 300 coupes comparées.
Les 80 octets ensemble réussissent aux 300 coupes.

Sur 3 536 [tests appariés](data/p4_chain_601/swaps.csv), témoins inclus,
476 transfèrent dans les deux orientations, avec égalité des niveaux
bruts, 376 uniquement de l’incomplet vers 31 et 2 684 dans aucune.
Aucune réponse tierce. Les 300 témoins sans échange sont inclus.
Les champs égaux dans les deux conditions ne sont pas retestés
individuellement, leur substitution est identique au témoin.

La chronologie identifie un relais causal au second rang pour les
bras à un seul côté différent. Elle laisse ouverte la combinaison
qui suffit de 594 à 599, et celle qui suffirait pour 21 entre 577 et
599. Aucun chemin unique n’est démontré. Une graine, quatre paires
apparentées. Prochaine expérience proposée, croiser X6, Q6 et Q7
(et leurs homologues 10, 10 et 9) aux six coupes 594–599 pour tester
si deux champs suffisent à rétablir le transfert réciproque.

## Reproduction

[Pilote C99](../../experiments/p4_chain_601.c) et
[analyse](../../experiments/p4_chain_601.py), GCC MSYS2 16.1.0 -O2,
Python 3.12.9. Lors de la mise au point, l’inclusion de deux fonctions
main a échoué à la compilation. Le pilote reprend désormais la fonction
de sonde historique seule avec son en-tête, avant toute mesure native.
Banc hôte uniquement. Noyau, ROM, oubli et seuils préservés.

```sh
python -B experiments/p4_chain_601.py build/chain_new
python -B experiments/p4_chain_601.py docs/reports/data/p4_chain_601 build/chain_recount
```

Deux exécutions identiques de 2 736 reprises distinctes après
déduplication des états, coupes et sondes encore à appliquer.
494 144 transitions cellulaires recalculées sur les reprises.
États restaurés, substitutions et tirages vérifiés, témoins sans
échange identiques aux archives sur toute la suite. Les trois CSV
se reproduisent octet par octet. [Flux](data/p4_chain_601/runs.xz)
et [empreinte décompressée](data/p4_chain_601/sha256.txt), dans
l’ordre de première apparition de chaque reprise dans design,
180 octets par tick suivant la coupe jusqu’à 601 inclus.
Dans swaps, fix copie depuis 31 et reverse vers 31. E désigne
l’énergie, W le poids et P la réserve du milieu.
