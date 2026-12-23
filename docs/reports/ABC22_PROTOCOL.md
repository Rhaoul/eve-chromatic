# Réplication de la concentration P4 à t = 22

Branche `exp/extinction-cellulaire`, base `a647a8f`. Dans [ABC](ABC.md), les 217 paires encore ambiguës avec les trois lectures réunies avaient leurs deux membres en P4 à t = 22. Vérifier cette observation exploratoire sur une grille indépendante de même taille.

## Plan gelé

16 lots de 64 nouvelles graines, 760001 à 761024 inclus. Reprendre [ABC](ABC_PROTOCOL.md) sans autre changement. Cinq préparations, 32 délais d, 32 positions s, horizon 512, cible bilatérale N/J/U/V. Aucune sélection par préparation, délai, réponse, table ou graine. Réunir les 16 lots entre eux, sans y ajouter les données antérieures. Comparer chaque positif à chaque négatif de même clé, répétitions comprises.

Dans N avant la mise à jour t, conserver K7 présent et les signaux ordonnés du rang 2 aux retards 0 à 8, du rang 3 aux retards 0 et 1 et du rang 4 au présent. L'union exige la même paire dans A, B et C. Aucun temps ou identifiant dans les 31 octets distincts.

## Décision

Compter toutes les paires et celles dont **les deux membres** sont en P4 au tick relatif t = d + s = 22, calculé séparément de chaque côté. Réplication stricte si au moins une paire existe et toutes satisfont cette condition. Un seul contre-exemple réfute l'exclusivité sur la grille. Zéro paire donne un résultat indéterminé. Publier chaque paire, les effectifs par préparation et tick des deux côtés, les positifs et négatifs distincts, le nombre de clés mixtes, les paires de même délai et la sensibilité à l'exclusion de la même graine. Aucun seuil sur le nombre de paires attendu.

Reprendre les contrôles ABC, dont les 32 tables gelées sans réapprentissage, les doubles flux C99, l'audit R12 et les 59 trajectoires sous PyBoy à phase fixe. Vérifier la liste de paires par une seconde extraction des clés depuis les archives. Aucun changement de noyau, ROM, oubli ou seuil.
