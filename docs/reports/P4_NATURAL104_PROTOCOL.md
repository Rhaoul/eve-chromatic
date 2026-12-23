# P4 · recherche passive de la configuration critique

Base `64353d3`, suite de [P4_CROSS104](P4_CROSS104.md).
Prévision avant mesure, la faible énergie et l’asymétrie ne coïncideront
pas dans le profil exact. Un seul contre-exemple suffit à rejeter cette prévision.

## Population fixe

128 nouvelles graines 767001 à 767128, préparation P4 habituelle, impulsion
unique au délai d de 1 à 32, boucle intacte N. Observer les 16 positions
avant chacun des ticks relatifs 1 à 512 inclus en utilisant l’entrée
effectivement reçue à ce tick. Aucune substitution de lecture, de poids
ou de réserve. Garder les répétitions de préfixes et les cellules éteintes.
Unité de comptage (graine, délai, tick, position). Isoler aussi le tick 23.

## Critères gelés

- Profil P avant mise à jour, signal nul, charge 103, énergie 4, réserve
  64 et entrée directe nulle. Critère principal P avec poids gauche 31 ou
  33 et couple naturel (53,51), (51,53) ou (52,52). Ventiler par orientation
  et poids. Témoin à 32. Compter aussi P avec ces poids sans exigence
  de couple et P avec toute asymétrie.
- Diagnostics prévus pour distinguer les motifs d’absence. Compter les
  poids 31/33, toute asymétrie, les trois couples naturels, les observations
  d’énergie 3 ou 4 et leur intersection avec l’asymétrie. Compter aussi
  le profil élargi de même frontière entière (signal 0, charge 100 à 103,
  énergie 3 ou 4, réserve au moins 4, entrée nulle) selon le poids et
  le couple. Rapporter les positions et graines représentées, sans
  promouvoir ce profil au rang de résultat principal.
- Archiver chaque observation de faible énergie (3 ou 4), y compris
  les voisins, la première extinction (signal et énergie nuls ensemble,
  zéro si absente à 512), le signal produit et l’absorption suivante
  si observable. Pour P et les trois couples, vérifier la prédiction
  de diffusion entière et distinguer l’extinction au tick suivant
  de la survie à 512. Une absence de cas laisse ce test indécis.

Deux passages C99 déterministes. Comparer les états complets en émulation
PyBoy pour les délais 1, 10, 22 et 32 des graines 767001, 767033, 767065,
767097. Vérifier les comptes de faible énergie depuis l’archive et la
conservation des témoins. Arrêt sur divergence. Aucune extrapolation à une
fréquence en jeu. Noyau, ROM, oubli et seuils inchangés.
