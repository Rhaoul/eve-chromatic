# Jusqu’où remonter dans le passé local pour distinguer un instant critique ?

**Trois ticks supplémentaires suffisent pour la paire médiane avec les neuf valeurs courantes du banc. Ils ne suffisent pas pour distinguer chaque cible de tous ses opposés.** À huit ticks, 95,03 % des paires initialement en conflit sont séparées, mais seulement 65,53 % des cibles sont distinguées de tous les négatifs, en incluant les cibles sans conflit initial. Pour 22 paires, même les 281 ticks disponibles jusqu'au démarrage ne révèlent aucune différence locale.

[Préenregistrement b08aeca](PROFONDEUR_PROTOCOL.md) · [Synthèse](data/depth/summary.csv) · [Horizons](data/depth/horizons.csv) · [Paires](data/depth/pairs.csv) · [Observations](data/depth/observations.csv) · [Conflits](data/depth/conflicts.csv) · [Exemples](data/depth/examples.csv) · [Historiques identiques K7](data/depth/identical_K7.csv) et [K9](data/depth/identical_K9.csv) · [Rejeu complémentaire](data/depth/replay.csv) · [Relevés et contrôles](data/depth/)

## Ce qui est mesuré

Les 16 lots disjoints de 64 graines (756001–757024) couvrent cinq préparations, 32 délais d et 32 positions s. Sur 5 242 880 observations, on dénombre 8 969 positifs et 5 233 911 négatifs. Toutes les comparaisons portent sur les états de la boucle intacte avant la mise à jour t = d + s. Les 32 [tables gelées](CROISEMENT.md) servent uniquement de témoins. Aucun apprentissage ni intervention sur l'organisme.

Un positif est un [instant critique de substitution](SUBSTITUTIONS.md). Les issues de N (boucle intacte) et J (lectures voisines issues d'un essai sans impulsion) doivent différer à horizon 512. Échanger ces lectures pendant le seul tick t doit inverser les deux issues dans U et V. Un négatif ne remplit pas ce critère. **Deux étiquettes opposées peuvent donc correspondre à la même extinction dans N.**

- K7 contient signal, charge, énergie, ressource, poids gauche et signaux des deux voisins directs.
- K9 ajoute T1, intensité pondérée précédente, et V1, moyenne spatiale courante à deux liaisons. Au niveau zéro, K9 dispose donc déjà d'une information temporelle.
- À chaque profondeur supplémentaire, ajouter les sept mesures locales du tick précédent. Les valeurs anciennes de V1, l'entrée A, la graine et le temps absolu sont absents. Aucune valeur fictive avant le démarrage.

Pour chaque paire de même clé et d'étiquettes opposées, chercher le premier tick différent. Pour chaque observation, retenir le maximum des profondeurs face à tous ses opposés, zéro sans conflit et indéterminé si une paire reste identique au bout de son historique commun. Ce calcul compare des relevés exacts. Il ne chiffre ni un taux de réussite hors échantillon ni une taille de mémoire nécessaire en octets.

## À quelle distance apparaît la première différence ?

| Clé | Paires au départ | Médiane | 90e centile | Profondeur maximale résolue | Non séparées |
|---|---:|---:|---:|---:|---:|
| K7 | 1 400 461 | 3 | 6 | 267 | 58 |
| K9 | 432 671 | 3 | 7 | 267 | 22 |

Les quantiles portent sur les paires résolues, au rang supérieur. K9 élimine d'emblée 69,11 % des paires K7. Les quantiles restants décrivent donc des populations différentes. Exclure les paires de même graine enlève 33 paires K7 et neuf K9, sans modifier les quantiles, maxima ou censures. Les paires ont des observations en commun et ne sont pas indépendantes.

| Ticks ajoutés | Paires K7 encore identiques | Paires K9 encore identiques | Cibles K9 distinguées de tous les négatifs / 8 969 |
|---:|---:|---:|---:|
| 0 | 1 400 461 | 432 671 | 2 501 |
| 1 | 1 208 844 | 432 583 | 2 589 |
| 2 | 705 160 | 251 492 | 2 991 |
| 4 | 274 596 | 103 594 | 3 787 |
| 8 | 50 670 | 21 519 | 5 877 |
| 16 | 20 165 | 9 311 | 7 459 |
| 32 | 5 789 | 2 786 | 8 271 |

Aucune paire en conflit ne manque d'historique à ces horizons. Pour K9, après 32 ticks, 698 cibles restent ambiguës. Parmi elles, 83 se séparent entre 33 et 38 ticks, 593 entre 235 et 267 ticks, et 22 restent indéterminées. Les 593 et les 22 proviennent toutes de P4. Les longues profondeurs coïncident avec la préparation de 256 ticks. Cette distribution dépend du protocole.

## Deux sous-groupes du croisement

Profondeur suffisante contre tous les opposés de la grille, en nombre d'observations. Les mêmes effectifs pour ces deux sous-groupes sont obtenus après exclusion des paires de même graine avec K9.

| Sous-groupe | Clé | Déjà distinct | +1 | +2 | +3 | +4 | Au-delà ou censuré |
|---|---|---:|---:|---:|---:|---:|---:|
| FP C14 communs aux 32 tables | K7 | 410 | 0 | 0 | 1 849 | 0 | 0 |
| FP C14 communs aux 32 tables | K9 | 438 | 0 | 715 | 1 106 | 0 | 0 |
| Cibles S16 manquées par toutes | K7 | 8 | 1 | 0 | 6 | 2 | 0 |
| Cibles S16 manquées par toutes | K9 | 9 | 0 | 1 | 5 | 2 | 0 |

Les 2 259 fausses alertes C14 sont toutes distinguables en trois ticks supplémentaires et les 17 omissions S16 en quatre. Les tables continuent à commettre ces erreurs. Aucun mécanisme ne lit ces historiques dans le noyau.

## Les 22 paires K9 identiques depuis le démarrage

Le contrôle par regroupement des historiques complets confirme l'égalité des longueurs. Toutes ces paires concernent P4 au tick 22, avec même délai et même position dans chaque paire, sur 16 couples de graines distincts. Les 281 vecteurs passés coïncident, ainsi que l'état présent et T1 et V1 à l'instant étudié. Cela ne démontre pas une égalité de tout l'anneau ni des anciens V1.

### Rejeu descriptif après mesure

Sur les 58 paires K7, dont les 22 K9, les deux essais intacts s'éteignent toujours au tick 23. Le rejeu complet des substitutions sur les 108 observations distinctes confirme les issues archivées. Dans 21 paires K9, les deux signaux de remplacement du positif dépassent chacun d'une unité ceux du négatif. L'écart est de deux unités dans la dernière paire.

Exemple P4, d = 8, s = 14. Les nombres N, J, U, V indiquent le tick d'extinction, « survie » signifie aucune extinction à 512 ticks.

| Graine | Voisins lus dans N | Voisins de remplacement | N | J | U | V |
|---|---|---|---|---|---|---|
| 756110 | 50, 50 | 54, 54 | 23 | survie | survie | 23 |
| 756053 | 50, 50 | 53, 53 | 23 | 23 | 23 | 23 |

La différence porte sur la réponse à une intervention. La bande sans impulsion n'est jamais une entrée de la mesure locale. Aucune fonction déterministe de l'historique mesuré ne peut attribuer les deux bonnes étiquettes à ces deux essais. Ce constat est limité aux variables retenues et à cette cible expérimentale.

Le premier lancement du contrôle complémentaire a été interrompu par une assertion car son pilote n'avait pas généré la bande sans impulsion. Le pilote corrigé régénère cette bande et vérifie son rejeu avant chaque essai, comme le banc initial. Le calcul principal incluait déjà cette étape. Aucune modification des critères ou des observations.

**Prochaine question.** Les historiques des signaux à deux liaisons divergent-ils avant t dans les paires qui résistent à toute la mémoire locale ? Mesurer sur de nouvelles graines la première différence spatiale disponible dans N, sans exposer la bande sans impulsion au prédicteur.

## Reproduction et intégrité

Base `35ca9c6`, Windows, GCC MSYS2 UCRT64 16.1.0, C99 entier `-std=c99 -O2 -Wall -Wextra -pedantic -Werror -DSTABILITY -DCROSSED -DDEPTH`, Python 3.12.9 et PyBoy 2.9.0. Depuis la racine avec ROM PASS 10 et symboles de référence, choisir un dossier neuf.

```sh
python -B experiments/crossed.py build/depth --depth
python -B experiments/depth_pack.py build/depth
python -B experiments/depth_summary.py build/depth/analysis
python -B experiments/depth_check.py build/depth/analysis --replay
```

[Banc](../../experiments/time_space.c) · [Collecte](../../experiments/time_space.py) · [Pilote](../../experiments/crossed.py) · [Archivage](../../experiments/depth_pack.py) · [Mesures](../../experiments/depth_summary.py) · [Contrôle](../../experiments/depth_check.py) · [Rejeu complémentaire](../../experiments/depth_replay.c). Pour l'analyse seule, copier les 16 fichiers NN.bin.xz et parity.json dans build/depth/analysis et lancer les deux dernières commandes sans --replay. Ce rejeu ne refait ni l'émulation ni les substitutions.

Les fichiers compressés suivent l'ordre graine, préparation (R12, S15, S16, P4, C14), délai. Chaque trajectoire commence par 7 octets par état depuis l'initial sur préfixe + maintien + d positions, puis 32 enregistrements au format Python struct `<7sBBI4H` (état local, V1, témoins, masque des 32 décisions, N, J, U, V). Les champs state codent en hexadécimal K9 dans l'ordre x, q, e, r, w, g, h, T1, V1. Le suffixe _other exclut les paires de même graine.

SHA-256 des tables avant et après `9879c844b357a3b398e09df33b727d6e9318d7fd50220b682c042368512b33c6`. Flux natifs doublés, prédictions avant étiquettes, audit R12 sur la première graine des 16 lots, contrôles Python du raccord des historiques et des décisions. Sous PyBoy, 59 trajectoires intactes, 38 067 états de 148 octets et 10 536 lectures locales vérifiées, préfixes inclus. Contrôle indépendant des profondeurs aux horizons déclarés par regroupement des historiques, avec et sans paires de même graine.

Historiques conservés uniquement sur hôte. Aucun changement du noyau, de la ROM, de l'oubli, des seuils ou du budget des témoins. Aucune mesure de coût sur console, aucun essai humain.
