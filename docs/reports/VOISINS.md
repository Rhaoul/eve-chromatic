# Voisins et fragmentation des fenêtres de récupération

**Sur R12, le retour des voisins en réponse à l'impulsion explique les 27 fragmentations observées sur 64 graines.** En remplaçant les deux signaux entrants par ceux du témoin sans impulsion, les 27 fenêtres deviennent continues. Elles conservent leurs 185 positions efficaces et gagnent 85 positions, dont les 84 trous internes. Ce résultat ne se généralise pas à toutes les préparations. Sur P4, le même rejeu crée 11 fragmentations. Sur S16, il supprime 24 des 25 fenêtres existantes.

[Préenregistrement 92d3cb4](VOISINS_PROTOCOL.md) · [Matrices et effectifs](data/neighbours/summary.csv) · [Délais par graine](data/neighbours/windows.csv) · [Essais individuels compressés](data/neighbours/runs.csv.gz) · [Parité de la référence](data/neighbours/parity.json)

## Ce que l'intervention isole

Les 64 graines synthétiques 733001–733064 partagent les mêmes [histoires et conventions temporelles](RECUPERATION.md). Le nombre après la lettre donne la durée du maintien en ticks. C démarre à froid. S commence après 256 ticks sans A. P et R reçoivent 12 ticks de A au cours des 256 ticks de préparation puis respectivement 1 et 33 ticks de repos. À chaque délai d de 1 à 32 après le maintien, envoyer un bit unique qui agit au pas d+1. Une prévention exige que le témoin du même bras s'éteigne et que la cellule stimulée survive jusqu'à 512. Une fenêtre est fragmentée si les délais efficaces forment au moins deux blocs disjoints.

Le seul point d'intervention est la lecture des signaux 15 et 1 par la cellule 0, pour la diffusion et la mise à jour des poids. Tous les voisins continuent à évoluer. Les sorties de 0 restent connectées. N est la boucle intacte. J rejoue les deux signaux de la bande sans impulsion, au même instant de la même graine. G rejoue seulement le gauche, D seulement le droit. J désigne ici ce rejeu local. Ces trois bras reproduisent exactement les 148 octets de N sans impulsion, à chaque tick. Avec impulsion, les états sont identiques jusqu'à d inclus. On conserve ainsi la variation spontanée des voisins tout en supprimant leur retour induit sur les liaisons choisies.

## Comparaison principale R12

La matrice compte des graines. Les lignes décrivent la boucle intacte et les colonnes le rejeu des deux signaux.

| N vers J | Vide | Continue | Fragmentée |
|---|---:|---:|---:|
| Vide | 31 | 0 | 0 |
| Continue | 2 | 4 | 0 |
| Fragmentée | 0 | 27 | 0 |

Parmi les 31 fenêtres non vides dans les deux bras, 27 passent de fragmentée à continue et aucune dans l'autre sens. La prédiction principale est satisfaite. Sur ces 31 paires, 92 délais sont gagnés et un perdu. Deux autres fenêtres continues disparaissent entièrement. En incluant ces pertes, on passe de 205 à 294 préventions sur 2 048 positions. Les 31 graines sans fenêtre initiale n'en acquièrent aucune. Les délais réutilisent les mêmes graines et témoins.

| R12 · intervention | Vides | Continues | Fragmentées | Préventions / 2 048 |
|---|---:|---:|---:|---:|
| N · intact | 31 | 6 | 27 | 205 |
| J · deux côtés rejoués | 33 | 31 | 0 | 294 |
| G · gauche rejoué | 33 | 29 | 2 | 292 |
| D · droite rejouée | 33 | 29 | 2 | 292 |
| K · deux signaux à 64 | 30 | 34 | 0 | 306 |
| Z · deux signaux à zéro | 64 | 0 | 0 | 0 |
| T · deux signaux à 64 pendant 16 pas | 1 | 58 | 5 | 384 |

Chaque rejeu unilatéral rend continues 25 des 27 fenêtres fragmentées, comble 82 des 84 trous et laisse deux fenêtres fragmentées. G et D donnent les mêmes ensembles de délais pour chacune des 320 paires graine/préparation. Dans N, les signaux lus à gauche et à droite au premier pas d'effet sont égaux aux 10 240 positions contrôlées. Ces configurations symétriques ne permettent pas d'attribuer le phénomène à un côté privilégié ou d'additionner les effets des deux ablations.

## Échecs et changements de sens

| Préparation | N, vides / continues / fragmentées | J, vides / continues / fragmentées | Préventions N → J sur 2 048 |
|---|---|---|---|
| S15 | 0 / 55 / 9 | 0 / 64 / 0 | 427 → 448 |
| S16 | 39 / 25 / 0 | 63 / 1 / 0 | 53 → 1 |
| P4 | 0 / 63 / 1 | 0 / 53 / 11 | 520 → 923 |
| C14 | 0 / 64 / 0 | 0 / 64 / 0 | 512 → 512 |

- S15 confirme le sens du contraste R12. Les neuf fenêtres fragmentées deviennent continues sans perdre de succès. Les 11 trous sont comblés. S16 montre qu'une seule unité de maintien supplémentaire change fortement le résultat. Le retour des voisins y permet la plupart des récupérations.
- P4 ne reproduit pas l'uniformité de la campagne précédente. La graine 733018 est déjà fragmentée dans N. J comble ses deux trous mais crée 11 autres fenêtres fragmentées en ajoutant des succès séparés. Exemple 733002, la plage 12–19 est conservée et une plage 3–9 apparaît. La rétroaction induite par l'impulsion n'est donc pas nécessaire à toute fragmentation. J conserve les variations temporelles du témoin.
- C14 reste inchangé sous J. Sur les témoins secondaires, chaque côté seul laisse deux fragmentations en S15, cinq en P4 et quatre fenêtres continues en S16.

### Les substitutions constantes changent aussi le témoin

K et Z fixent les entrées dès le premier tick après le maintien. Aucune fenêtre fragmentée n'y subsiste. Z éteint toutes les trajectoires. K laisse déjà survivre sans impulsion toutes les graines S15, P4 et C14. Sur R12, les 27 fragmentations initiales deviennent **vides** sous K et 31 fenêtres apparaissent ailleurs. Dans ce bras 30 des 64 témoins R12 survivent et 30 interventions sur 2 048 provoquent une extinction. Sur S16, K donne 64 fenêtres continues. Ces interventions changent la trajectoire avant même l'arrivée du bit.

T ne fixe les entrées que de d+1 à d+16, y compris dans son témoin apparié. Sur R12, les 27 fenêtres fragmentées deviennent continues sans perte de succès. Cinq autres fragmentations apparaissent, dont quatre sur des fenêtres initialement vides. Le témoin survit dans 13 des 2 048 positions. Sur S15, T supprime quatre fenêtres fragmentées et en réduit cinq à un seul succès chacune. Aucun des sept trous des cinq fenêtres conservées n'est comblé. La disparition des discontinuités par rétrécissement est donc possible. Les matrices complètes donnent les témoins modifiés, dommages et survies communes par bras.

## Une bifurcation isolée après observation

[Trace détaillée](data/neighbours/detail.csv) · [Échange à un tick](data/neighbours/swap.csv). Exemple exploratoire R12, graine 733001, impulsion à d=9. N récupère à 3–8 et 10–12. J récupère à 3–12. Sans impulsion, les deux témoins s'éteignent à 14. Avec impulsion, au début du tick 17, la cellule a dans les deux cas un signal nul, une charge de 114, trois unités d'énergie, une réserve de 64 et des poids 32/32.

| Lecture au tick 17 | Signaux lus | Signal produit | Prélèvement à 18 | Issue |
|---|---|---:|---:|---|
| N intact | 57 / 57 | 0 | 0 | extinction à 18 |
| J rejoué | 61 / 61 | 2 | 4 | signal 67 à 512 |
| U intact avec seule lecture 17 de J | 61 / 61 | 2 | 4 | signal 67 à 512 |
| V rejeu avec seule lecture 17 de N | 57 / 57 | 0 | 0 | extinction à 18 |

Le [calcul entier](../../platforms/gbc/p10_main.c#L246) donne une diffusion de 28 ou 30 face à une inhibition de 28. Après coût basal, il reste une unité d'énergie. Un signal de 2 suffit pour autoriser le prélèvement suivant. Sur les 16 pas qui suivent l'impulsion, N prélève 16 unités et J en prélève 52. La substitution d'une seule lecture dans les deux sens suffit à inverser l'issue de cet exemple. Le choix du tick est postérieur à la lecture des données. La fréquence de ce mécanisme reste inconnue.

## Vérification et reproduction

Base `9e1fe3d`. Windows x86-64, GCC MSYS2 UCRT64 16.1.0, C99 entier `-O2 -Wall -Wextra -Werror -pedantic`, Python 3.12.9, PyBoy 2.9.0. [Pilote](../../experiments/neighbours.py) et [banc](../../experiments/neighbours.c). Les substitutions sont compilées dans une copie temporaire sur hôte. ROM PASS 10 SHA-256 `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133`, noyau, oubli 1/128, seuils 1 536 et 768 et confirmation 16 inchangés.

Le premier lancement s'est arrêté sur le contrôle de taille de la référence. Une substitution textuelle manquée laissait 16 préparations au lieu de cinq. Sélection déplacée à la lecture de la référence complète, puis campagne rejouée. Deux sorties C99 identiques. Pour N, concordance avec le banc antérieur sur 10 240 branches (état local avant effet, extinction, signal et énergie finaux) et 320 dates d'extinction des témoins. Parité PyBoy des 148 octets à phase fixe pour 37 298 ticks sur 49 trajectoires prévues, dont toute la grille R12 de 733001. Seul N est vérifié sous PyBoy. Aucun essai physique.

Depuis la racine, avec ROM et symboles de référence, choisir un dossier neuf.

```sh
python -B experiments/neighbours.py build/neighbours
python -B experiments/neighbours_summary.py build/neighbours
python -B experiments/neighbours_detail.py build/neighbours
```

Dans les matrices, E signifie vide, C continue et F fragmentée. FC désigne une fenêtre fragmentée devenue continue. gain, loss et holes portent uniquement sur les fenêtres communes non vides. ref_alive compte des positions et ref_mixed les graines dont le témoin change de survie selon d. Dans les 71 680 lignes individuelles, ref et death valent zéro en l'absence d'extinction. weighted est le numérateur gauche × poids gauche + droite × poids droit avant division et ajout du terme propre dans la diffusion. sum16 cumule ce numérateur, sans unité énergétique. uptake16, cost16, basal16 et e16 vérifient le bilan énergétique sur les 16 pas. L'analyse détaillée U/V est séparée des traitements préenregistrés.

**Prochaine hypothèse.** Préenregistrer une substitution d'un seul pas à chaque position autour des trous sur d'autres graines. Mesurer combien de basculements dépendent d'une lecture unique et combien exigent plusieurs pas. Le contraste actuel identifie une contribution du retour voisin dans R12 sans établir une loi générale ni séparer toutes les voies de propagation dans l'anneau.
