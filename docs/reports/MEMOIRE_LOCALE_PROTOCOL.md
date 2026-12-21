# Mémoire locale courte · préenregistrement

Sur `exp/extinction-cellulaire`, base `963ffcf`. Une mémoire du passé de la cellule 0 améliore-t-elle la prédiction exacte des [instants critiques](PREDICTEURS_PROTOCOL.md) ? La campagne antérieure a montré deux limites distinctes, les transitions encore actives manquées en S16 et les états silencieux ambigus. Les règles ci-dessous sont motivées par ces observations déjà publiées. Aucun apprentissage ni ajustement sur les nouvelles graines.

## Cible et mesures

Graines techniques nouvelles 736001 à 736064, conversion PASS 11. Reprendre C14, P4, R12, S15 et S16, les 32 délais d et les 32 débuts s, t=d+s, horizon 512. Une cible exige des issues opposées entre boucle intacte N et rejeu J des deux voisins sans impulsion, inversées toutes deux en échangeant les lectures au seul tick t (U et V). Une alerte à tout autre tick compte comme fausse. Pas de filtrage des trajectoires ni de temporisation. Les 10 240 trajectoires et leurs préfixes ne sont pas indépendants.

Contraste principal X contre F sur toute la grille. Prédiction conjointe, X conserve au moins 90 % des vrais positifs supplémentaires de F par rapport à M et élimine au moins la moitié des faux positifs supplémentaires de F par rapport à M. Si dénominateur nul, composante indécise. Publier aussi les différences absolues face à M, Z et A, même en cas d'échec. Ne pas confondre l'effet d'ajouter une règle active et celui d'accéder au passé.

## Règles entières gelées avant calcul

Lecture de N avant la mise à jour t. Vecteur courant à t−1 = signal x, charge q, énergie e, ressource r, poids gauche w et signaux des voisins g,h. Marge m = ⌊(wg+(64−w)h)/128⌋−⌊q/4⌋. Aucun accès au bouton, au temps absolu, à la graine ou au rejeu. Les primes désignent t−2. Reprendre à l'identique M (x nul, e de 3 à 4 et |m|≤2), Z (idem, m=0), A (à t−2 seulement, x′ nul, e′ de 5 à 6 et marge projetée avec charge max(0,q′−8) dans ±2).

Branche active D fixée à 1≤x≤15, 3≤e≤12 et −6≤m≤0, afin de couvrir le régime à faible signal sous inhibition. Toutes les bornes sont inclusives.

- F sans mémoire, M ou D.
- X, un octet, M ou (D et x′≥64).
- Q, deux octets, M ou (D et x′≥64 et q′−q≥7).
- E, trois octets, M ou (D et x′≥64 et q′−q≥7 et e′=0).
- H, un octet d'historique, M ou (D et au moins un signal ≥64 sur les huit observations passées t−9…t−2). Un bit par pas, bit faible le plus récent. Initialiser à zéro avant le départ à froid, alimenter pendant la préparation et le maintien, sans réinitialiser à l'impulsion.
- S, autre usage du même octet, (M et historique H nul) ou (D et bit faible de H à 1). Règle de filtrage du silence distincte du contraste principal.

Budget de mémoire persistante logique supplémentaire, hors registres et code. H et S partagent la même représentation, X et S ont la même branche active. Aucun portage sur console.

## Contrôles et restitution

Rapporter VP, FP, VN, FN, rappel, précision, FP par tick négatif, trajectoires négatives alertées, premières alertes, directions, préparations, graines, gains et pertes appariés par rapport aux témoins. Distinguer les FP quand les deux références survivent ou s'éteignent. Mesurer les conflits d'étiquettes pour chaque représentation courante seule, augmentée de x′, puis q′, puis e′, ou des huit bits. Compter séparément les positifs ambigus et les erreurs minimales empiriques (somme des effectifs minoritaires par vecteur). Aucun ajustement à partir des conflits.

Deux exécutions natives identiques. Produire et empreinter les prédictions avant étiquetage. Recalcul indépendant des règles et des historiques, vérification des témoins antérieurs et audit des substitutions sans raccourci sur R12 graine 736001, les 32 × 32 positions dans les deux sens. Sous PyBoy 2.9.0, phase fixe sur 736001 aux délais 1, 13 et 32 de chaque préparation, plus tous les délais de la première graine S16 avec positif manqué par M, dédupliquer. Vérifier les 148 octets par tick, les observations et l'historique. Documenter les anomalies et rejouer après correction du banc. PASS 10 entier, entrée 128, régénération +6, oubli 1/128, seuils 1536 et 768, confirmation 16. Banc synthétique hôte uniquement.
