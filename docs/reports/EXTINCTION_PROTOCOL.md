# Extinction cellulaire · préenregistrement

Base PASS 11 `bca4c13`, ROM PASS 10, branche `exp/extinction-cellulaire`. Une question quantitative. Quand la stimulation de la cellule 0 conduit-elle à une extinction locale selon sa durée, sa répartition et l'histoire de départ ? Hypothèse issue d'une observation exploratoire antérieure. Aucune bande humaine dans cette campagne. Nous attendons que le fractionnement protège, et qu'une sollicitation récente fragilise. Consigner aussi les égalités, inversions et absences d'effet.

## Plan gelé avant simulation

64 nouvelles graines techniques consécutives 731001 à 731064, conversion PASS 11, appariées entre tous les traitements. Exécuter le code entier C99 de PASS 10 sur hôte, environnement +6, entrée 128 sur cellule 0 au tick suivant le bit A, générateur et boucle complète, oubli 1/128, seuils 1536 et 768, K=16. Ni patch ni recompilation de la ROM. Ne jamais injecter de ressources ou de valeurs cellulaires.

- Histoires de départ, avec 0 pour A relâché et 1 pour A reçu. C à froid, S après 256 zéros, P après 243 zéros puis 12 uns et un zéro, R après 211 zéros puis 12 uns et 33 zéros. S, P et R ont le même âge. C change aussi la phase du générateur. Relever signal, charge, énergie et réserve à la frontière. Signaler toute extinction préalable.
- Pour chaque histoire et graine, balayer chaque dose entière de 1 à 96 ticks de A reçu. M maintien continu, puis motifs répétés 1/1, 4/4, 12/12 et 4/12 (actifs/repos). Tronquer au dernier 1. Ajouter un unique témoin dose nulle par paire graine/histoire. Les trois premiers rythmes ont le même rapport nominal, les durées calendaires varient. Comparer 4/4 à 4/12 pour allonger le repos. Aucun ajustement après lecture.
- Relâcher jusqu'au tick relatif 512 inclus (au moins 128 ticks après la dernière entrée). Envoyer un 1 à 513 puis 31 zéros. Suivre la cellule 0 et les 15 autres jusqu'à 544. Vérifier la réponse à 514 par comparaison avec une continuation sans sonde depuis 512, même générateur. Aucun résultat de sonde ne redéfinit l'issue à 512.

## Critères et contrôles

Extinction primaire au premier état simultané signal = énergie = 0 à 512 ou avant. Vérifier l'absorption de cet état dans le code et sur toute la suite. Distinguer première énergie nulle, premier signal nul, extinctions avant ou après le dernier bit, énergie nulle sans extinction, autres cellules atteintes, signal à la sonde supérieur ou non au témoin. Une non-extinction à l'horizon ne garantit aucune durée de vie ultérieure.

Rapporter effectifs par dose sur 64, première dose létale par graine (censure au-delà de 96), plage, médiane des cas observés, retours à la survie à dose supérieure, contrastes appariés avec M et avec S, résultats à 24, 48, 56, 96. Conserver les lignes individuelles et les échecs. Les répétitions ne sont pas indépendantes. Pas de test de population ni de réglage de jeu.

Validation préalable à toute interprétation par comparaison des 148 octets après chaque tick à phase fixe sous PyBoy 2.9.0. Pour 731001, vérifier C, S, P, R en M à 56, S à 56 pour les quatre rythmes, et S à dose nulle. Pour chaque histoire M, ajouter la première dose létale de cette graine et sa précédente si disponibles, dédupliquer. Arrêter l'interprétation en cas d'écart, documenter toute correction puis rejouer. Vérifier aussi les doses, le décalage d'entrée, l'absence de réanimation, la reproductibilité et les empreintes des témoins. Sans conclusion sur la perception, le matériel physique ou l'interaction entre machines.
