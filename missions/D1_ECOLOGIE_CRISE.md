# L'Écologie de la crise — programme indépendant

Base de départ : `67b3b713ca35025fc709524ef8728ba5fb5d4fde` sur `exp/extinction-cellulaire`. Cette branche conserve le témoin PASS 10, les rapports P4 et PASS 11 sans les modifier. Aucun résultat nouveau n'est annoncé ici.

## Question

**Quand un organisme simplifie son activité sous contrainte, conserve-t-il sa capacité à répondre et à retrouver un régime viable, ou ne fait-il que perdre des degrés de liberté ?**

Les travaux P4 ont isolé des seuils de récupération, des relais causaux et des différences qui persistent hors de la sortie de référence. Voir [ABC](../docs/reports/ABC.md), [P4_LATE_1132](../docs/reports/P4_LATE_1132.md), [P4_CELL4_1133](../docs/reports/P4_CELL4_1133.md), [P4_J_E4_Q5](../docs/reports/P4_J_E4_Q5.md). Leur précision est une force. Ils ne répondent pas encore à une question distincte : à l'échelle de l'anneau, la faible activité est-elle compatible avec une résilience accrue après une privation de ressources ?

Il existe au moins trois mécanismes concurrents :
- H1 : un régime collectif post-crise conserve une réponse mesurable et une capacité de retour après perturbation.
- H2 : l'apparente régularité ne résulte que de la réduction du nombre de cellules viables et de leur localisation (notamment les sites 0 et 8).
- H3 : le rendu ou la quantification du signal masquent une dynamique interne qui continue.

Ces mécanismes peuvent coexister. La survie seule, l'égalité d'un bit, un signal plus fort ou une variation plus faible ne démontrent ni apprentissage, ni avantage fonctionnel, ni conscience. Ne jamais programmer la « volonté de survivre » pour satisfaire l'hypothèse.

## Passe D1 — carte de la crise, puis épreuve appariée

**Statut : protocole prospectif, non exécuté.** Une seule question : effets de la famine sur le régime collectif et la réponse à une perturbation après retour des ressources. Les passes suivantes ne commencent qu'après lecture des résultats D1.

### D1a — matrice et intégrité

- Utiliser la transition entière PASS 10, le prédicteur et l'environnement réels. Compiler un pilote hôte indépendant ; reprendre les extracteurs de `experiments/` et le format canonique de 148 octets. Vérifier la ROM / symboles de référence, compiler C99 strict, exécuter deux fois à mêmes graines et entrées. Contrôler une petite sélection de trajectoires sous PyBoy à phase fixe si l'outillage est disponible ; sinon ne pas revendiquer de parité.
- Graines de pilote réservées : `0xD07E0001`–`0xD07E0008`. Vérifier l'absence de réutilisation dans l'historique. Préparation 256 ticks, sans saisie externe, régénération nominale 6. Pour chaque graine : trajectoire témoin normale jusqu'au même âge ; famine (régénération 0, aucune stimulation additionnelle) pendant 16, 32, 48 ou 96 ticks. Reprendre la régénération 6 pendant 128 ticks. Reproduire les appels au modèle tels que dans le vrai PASS 10 (une avancée RNG par tick, pas d'injection de graine après le départ).
- Relever les états après chaque mise à jour et l'état complet à la fin de la famine puis après 128 ticks de reprise. Maintenir une branche libre supplémentaire de 256 ticks. Le témoin à chaque âge utilise les mêmes conditions externes hors famine.
- Viabilité structurelle : site actif/viable si le couple (signal, énergie) n'est pas (0,0). Ce n'est pas synonyme de signal non nul. Contrôler explicitement que le couple nul demeure absorbant. Relever le masque des 16 sites, états de 0 et 8, nombre et longueurs des composantes contiguës sur l'anneau, énergie et ressources par site. Les secteurs nuls ne sont pas un échec logiciel.
- Sur les 256 ticks libres : variation L1 des signaux, des charges, des énergies, des poids et des ressources **séparément**, émissions au seuil 84, activité moyenne et périodicité éventuelle. Distinguer égalité du signal, égalité des 80 octets organisme+milieu et état intégral ; exclure tick/RNG des métriques d'immobilité, mais les archiver. Un silence sans boutons n'est pas un arrêt du temps.

### D1b — comparer la réponse à une même épreuve

À la coupe après les 128 ticks de reprise, former trois bras appariés par graine et durée :
1. **N** : état du témoin à âge égal, sans famine.
2. **F** : état post-famine intact.
3. **M** : copie de N, neutraliser uniquement chaque site absent du masque de F en fixant son signal et son énergie à zéro. Conserver intégralement les autres variables, poids, réserves et prédicteur. C'est une intervention hôte artificielle et non une action du joueur. Vérifier le masque, les octets modifiés et la non-réactivation des sites neutralisés.

Les trois bras ne prétendent pas différer uniquement par une variable : F−N mesure l'effet de l'histoire de famine ; F−M compare au même masque de survivants sous une autre histoire. Si des masques ne peuvent être appariés, les rapporter comme non éligibles. Ne pas régler l'énergie totale ni la réserve pour rendre les comparaisons favorables. Une expérience ultérieure pourra comparer les mêmes ressources par site ; ne pas confondre ces interventions.

Pour chacun, bifurquer l'état canonique restauré en deux copies, continuation libre et impulsion de 128 pendant un seul tick au même site viable dans les trois bras : choisir le site viable de plus petit indice hors 0 et 8. La sonde hôte fixe l'entrée à 128, ne l'additionne pas, puis rend la boucle inchangée. Si aucun site commun, rapporter l'inéligibilité ; ne pas remplacer l'épreuve après lecture des résultats. L'impulsion est de magnitude légale mais n'est pas la preuve d'une interaction jouable. Couvrir 256 ticks après la coupe, avec aucune autre intervention et régénération 6.

Conserver RNG et prédicteur à la coupe ; vérifier les tirages identiques entre forks. Le même bit endogène ne garantit pas la même intensité endogène, qui dépend du prédicteur. Les entrées produites sont donc aussi enregistrées. Ne pas forcer une bande d'émissions dans cette passe.

### Mesures et décision

Pour chaque paire sondée/libre :
- réponse locale et globale (premier écart et pic L1 du signal dans les 8 premiers ticks) ; une réponse nulle n'est pas un retour réussi ;
- nombre de nouvelles extinctions et différence de masque à 256 ;
- résidu L1 des signaux et de l'énergie à 32, 128, 256 ticks ; rapporter en plus les distances de charge, poids et milieu ;
- retour exact : égalité des 16 couples signal/énergie pendant les 32 derniers ticks, après réponse non nulle ; distinguer cet événement d'une égalité intégrale des états. Les cas oscillants ou absences de retour sont conservés sans requalification.

Le critère primaire est la fraction de paires réactives qui retrouvent ce régime sans aucune nouvelle extinction dans le bras sondé ; publier aussi le dénominateur, les non-réponses et inéligibilités par bras. Comparer F−N et F−M par graine et durée, pas par nombre de ticks. Les mesures continues permettent de décrire un retour partiel. Un F très régulier mais peu réactif ne soutient pas H1. Un retour comparable de F et M est compatible avec H2 sans prouver que le masque explique tout. L'égalité d'une projection d'écran malgré un état variant soutient H3 sur ce canal et non une perception humaine.

Le pilote est destiné à vérifier l'intégrité, le coût et l'éligibilité. Avant une confirmation, geler le pilote et le protocole ; utiliser un lot disjoint de 64 graines `0xD07E0101`–`0xD07E0140` après audit de leur nouveauté. Rapporter tous les résultats, y compris si aucun état viable ou aucun régime stationnaire n'apparaît. Ne pas choisir le régime qui met EVE en valeur. Toute modification du plan après pilote est un nouveau préenregistrement.

## Après D1 : l'accès opérationnel, pas une jauge

Si des états identiques dans un canal visible ont des réponses différentes à une même action, la prochaine passe choisira quelques paires gelées pour mesurer ce que le joueur peut réellement distinguer. Distinguer états canoniques, signaux bruts, bit émis, pixels et PCM alignés. Par exemple 34 et 35 donnent la même tuile et le même indice de hauteur directe dans PASS 10 ; cela ne suffit pas à établir l'égalité du rendu intégral. Éprouver des entrées effectivement échantillonnées dans PyBoy, vérifier d'abord la répétabilité à partir du même état complet. Réserver la validation de perception à une étude séparée.

## Frontières et livraison

Rapport D1 séparé, avec état du code, versions, graines et commandes, tableaux appariés, traces/empreintes et échecs. Aucun changement de ROM, noyau, seuil, oubli, sauvegarde, interface ou protocole humain PASS 11. Ne pas toucher à une sauvegarde personnelle, ni publier de traces de joueurs, ni travailler sur la console. L'extinction irréversible reste une propriété du témoin. Aucune fusion automatique.

La question de cette branche n'est pas de fabriquer un organisme qui ne meurt jamais, mais de distinguer **activité, stabilité et résilience** sans les confondre.
