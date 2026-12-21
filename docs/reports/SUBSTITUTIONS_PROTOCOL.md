# Substitutions temporelles des voisins · préenregistrement

Base `e99920f`, branche `exp/extinction-cellulaire`. L'[échange exploratoire au tick 17](VOISINS.md) motive une confirmation indépendante. Question unique. Quand les deux références ont des issues opposées, une même plage courte de lectures des deux voisins suffit-elle à inverser ces issues dans les deux sens ?

## Plan avant données

- 64 nouvelles graines techniques 734001 à 734064 converties comme PASS 11. Reprendre [les cinq préparations](VOISINS_PROTOCOL.md), R12 principale, S15, S16, P4 et C14 secondaires, 32 délais d de l'impulsion reçue après maintien, effet au tick d+1, horizon relatif 512. Aucun geste humain. Mêmes lois entières PASS 10, environnement +6, oubli 1/128, seuils 1 536 et 768, confirmation 16.
- N suit la boucle intacte avec impulsion. J lit aux deux entrées de 0 la bande intacte sans impulsion aux instants correspondants, tout en recevant l'impulsion. Les témoins sans impulsion doivent être identiques. Pour chaque graine, préparation et d, conserver également la bande N avec impulsion, sans la recalculer depuis une trajectoire perturbée.
- Pour chaque longueur L de 1, 2, 4 et 8 ticks, déplacer le début s de 1 à 32 inclus, pas unitaire. Remplacer les deux lectures de 0, diffusion et poids compris, aux ticks absolus d+s à d+s+L−1. U part de N, lit la bande J (voisins du témoin sans impulsion) sur le bloc puis retrouve ses voisins réels. V part de J, lit la bande N avec impulsion sur le bloc puis reprend le rejeu J. Hors bloc, U évolue librement, V reste en rejeu. Aucun autre changement. Les débuts sont communs, les fins peuvent atteindre d+39.
- Éteinte si signal et énergie simultanément nuls à 512, état absorbant. Un simple décalage d'extinction ne compte pas comme basculement. Une paire est un triplet graine, préparation, d. Inclure toutes les paires et tous les débuts, y compris les lectures identiques et après extinction.

## Critères gelés

Critère principal parmi les R12 où N s'éteint et J survit, fraction avec au moins un début s commun tel que U survive et V s'éteigne pour L=1. Prédiction descriptive, au moins la moitié. Sans paire éligible, indécis. Ne pas déplacer le seuil ni réduire le dénominateur aux seuls trous. Distinguer les trous internes de la fenêtre N (d entre deux succès de N) des extensions et rapporter le nombre de graines représentées.

Par préparation, sens de discordance et longueur, compter les paires avec basculement U, V, les deux à des débuts éventuellement différents, les deux au même début, et les absences. Rapporter aussi les nombres de positions efficaces, la distribution de la plus courte longueur testée efficace au même début dans les deux sens, les inversions perdues en allongeant à début fixe et les effets sur références concordantes. Conserver les échecs et les temps d'extinction. Aucune présomption de monotonie ou d'indépendance des délais. Un échec sur la grille n'exclut ni d'autres durées ni d'autres débuts.

## Contrôles

Banc hôte C99 uniquement pour les substitutions. Comparer N et J au banc précédent sur les nouvelles graines, vérifier l'alignement d'un pas, la reprise des états, les lectures et la reproductibilité sur deux calculs natifs. Autoriser la réutilisation exacte des préfixes, des trajectoires identiques et l'arrêt au premier état absorbant. Vérifier également par un second calcul sans raccourci sur la première graine R12 pour les 32 délais, les quatre durées et les deux sens aux débuts 1, 8 et 32. Sous PyBoy 2.9.0, vérifier les 148 octets par tick à phase fixe de N sur 734001 pour chaque préparation, témoin et délais 1, 13, 32, plus tous les délais de la première graine R12 présentant une discordance principale, si elle existe. Dédupliquer. Corriger le banc et rejouer en cas d'écart avant interprétation. Ne modifier ni le noyau, ni la ROM, ni l'oubli.
