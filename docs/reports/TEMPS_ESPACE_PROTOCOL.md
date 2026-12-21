# Temps ou espace à budget égal · préenregistrement

Branche `exp/extinction-cellulaire`, base `4fb5928`. La comparaison principale oppose T1 et V1. Hypothèse directionnelle, V1 réduit strictement à la fois le minimum empirique d'erreurs par ambiguïté et le nombre de trajectoires C14 avec faux positif, par rapport à T1. Exiger aussi un rappel global et un rappel en S16 chacun au moins égal à 90 % de celui de E. Une égalité sur un critère strict ne valide pas l'hypothèse. Sans dénominateur, indécis. Aucun remplacement du contraste principal par la meilleure variante après lecture.

## Graines et tâche

Calibration sur 737001–737064 puis évaluation unique sur 738001–738064. Deux lots synthétiques disjoints et nouveaux. Garder [la tâche précédente](MEMOIRE_LOCALE_PROTOCOL.md), conversion PASS 11, C14, P4, R12, S15 et S16, toutes les impulsions d=1…32 et positions s=1…32, horizon 512. Cible au tick t=d+s si N et J ont des issues opposées et si échanger leurs lectures voisines pour ce seul tick inverse les deux issues. Pas de tolérance. N est la boucle intacte, J reçoit la bande voisine sans impulsion. Aucune sélection par issue. Aucun geste humain.

## Information et coût

Un même vecteur local à t−1 (x,q,e,r,w,g,h), un seul octet additionnel par cellule et une même table de 512 bits par variante, partagée entre cellules et fixe en évaluation. Limite de 16 octets supplémentaires pour l'anneau et 64 octets de décisions pour une variante. Un octet spatial est un cache courant, un octet temporel persiste entre pas. Aucun cumul des variantes. Il s'agit du budget logique des données, hors code et temporaires. Pas d'égalité présumée de cycles ou de coût de lecture. Les témoins historiques sont hors concours.

Poser c = ⌊(w g + (64−w) h)/64⌋, intensité pondérée des deux voisins directs avant le facteur 1/2 de diffusion. Toutes les mesures précèdent la mise à jour t. Les historiques partent à froid et sont alimentés durant la préparation, le maintien et la suite.

| Code | Octet présenté à la table |
|---|---|
| B | c courant, témoin de table sans nouvelle information |
| T1 | c précédent (t−2) |
| T2 | variation c courant moins c précédent, modulo 256 |
| T3 | huit changements successifs du bit c≥64, dernier changement au bit faible. Stocker les huit bits précédents, puis XOR avec la suite décalée incluant le bit courant |
| V1 | moyenne entière tronquée des signaux courants de rang deux, cellules 14 et 2 |
| V2 | valeur absolue de la différence de ces deux signaux |

T1 et T2 sont bijectifs conditionnellement au vecteur local. Leur ambiguïté doit donc être identique même si la lecture par table les sépare. Conserver M, Z, A, E et F de la [campagne mémoire](MEMOIRE_LOCALE.md) sans modification.

## Décisions et mesures

Même filtre F pour chaque table. Ligne 0 quand M est vrai, ligne 1 pour la branche active D de F. Aucune alerte hors F. À chaque ligne et valeur d'octet, activer la case si vue au moins une fois en calibration et si 4 × positifs ≥ occurrences. Sinon zéro, y compris les cases inédites. Seuil commun choisi avant mesure pour comparer des filtres autour de la précision antérieure de M. Aucun identifiant de préparation, graine, temps, bouton ou état contrefactuel en entrée. Figer les tables et leurs empreintes avant les prédictions d'évaluation. Aucun apprentissage pendant la prise de mesure. Restituer les cases inédites et la perte de rappel éventuelle.

Sur l'évaluation seule, calculer pour chaque représentation les vecteurs distincts et mixtes, positifs et négatifs mixtes, somme des effectifs minoritaires par vecteur, et la part des observations C14 en conflit avec des positifs sur la grille complète. Mesurer aussi l'ambiguïté des cellules de table parmi les candidats F. Séparer cette compression de la représentation complète. Publier VP, FP, VN, FN, précision, rappel, taux de FP par tick négatif et par trajectoire négative, graines touchées et premières alertes. Détail par préparation et direction. Comparaisons appariées des gains et pertes, notamment C14 et S16. Une trajectoire contient 32 ticks candidats, les préfixes et graines sont partagés.

## Intégrité

Banc C99 entier uniquement. Entrée 128, régénération +6, oubli 1/128, seuils 1 536 et 768, confirmation 16. Noyau et ROM inchangés. Doubler les calculs natifs, reconstruire en Python les variables et décisions, contrôler la séparation des flux et recalculer les étiquettes sans raccourci sur R12 pour la première graine des deux lots. Sous PyBoy 2.9.0, vérifier les 148 octets par tick de N et les octets candidats à phase fixe sur 738001, cinq préparations aux délais 1, 13 et 32, plus tous les délais C14 sur 738001, dédupliquer. Documenter les anomalies et rejouer le banc si nécessaire.
