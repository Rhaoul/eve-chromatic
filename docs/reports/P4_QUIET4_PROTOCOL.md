# P4 · prédire après quatre ticks sans demande, préenregistrement

Base `f220c94`, suite du [relevé d’absorption](P4_DEMAND.md).
Préparation P4 intacte, délais d de 1 à 32, observation jusqu’à 512.
Calibration 771001–771128, puis évaluation 772001–772128. Chaque graine
reste dans un seul lot. Geler et archiver les tables avant de lancer
l’évaluation. Aucun ajustement ultérieur.

## Point de prédiction et issues

Pour la cellule 0, prendre le premier tick relatif t de 4 à 512 qui
termine quatre mises à jour consécutives avec signal propre nul **avant**
chacune, donc sans demande. Lire E et Q (énergie et charge) **après** t.
Conserver ce premier repère même si le signal vient de remonter.
Écarter du score en les comptant les absences de repère et les cellules
déjà éteintes à t (premier zéro simultané de signal et énergie après
mise à jour). Aucun choix selon le futur.

Deux prédictions binaires distinctes. Cible principale R, première
absorption positive strictement après t et jusqu’à 512 inclus. Cible S,
absence d’extinction jusqu’à 512. Compter aussi les reprises suivies
d’extinction, les survies sans reprise, les dates de reprise et de décès.
Les absences d’événement sont bornées par l’horizon.

## Règles entières et échecs

Pour chaque cible comparer le témoin constant, E seul, Q seule et le
couple exact EQ. Par case observée en calibration, prédire positif si
positifs de la case × négatifs totaux > négatifs de la case × positifs
totaux. Égalité ou case inconnue donne négatif. Aucun délai, signal,
voisin ou tick fourni au prédicteur. Si une classe manque en calibration
ou en évaluation, comparaison de cette cible indécise.

Sur le lot indépendant publier vrais et faux positifs, vrais et faux
négatifs, cases inédites et exactitude équilibrée (moyenne du rappel et
de la spécificité, comparaison par produits entiers). Prévoir que EQ
dépasse strictement le témoin et chacun des deux champs isolés, pour
chaque cible. Une égalité échoue au critère strict. Compter les cases
EQ mixtes, observations concernées et erreurs minimales par vote
majoritaire a posteriori, sans en faire un score prédictif.

Ventiler les erreurs EQ selon que l’impulsion a déjà été reçue
(d + 1 ≤ t) ou reste à recevoir. Chercher aussi des issues différentes
à état complet identique (148 octets après t), pour distinguer perte
d’information locale et entrées futures différentes. Conserver les
préfixes partagés, sans assimiler les délais à des répétitions indépendantes.

## Contrôles

Deux flux C99 identiques par lot, trajectoires N conformes, vérification
du premier silence et des absorptions, recomptage des scores. PyBoy à
phase fixe sur la première graine de chaque bloc de 32, délais 1, 10,
22 et 32. Suspendre l’interprétation si un contrôle échoue. Banc seul,
aucune modification du noyau, de la ROM, de l’oubli ou des seuils.
