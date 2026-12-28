# P4 · Durée de stimulation de 5 dès 613, préenregistrement

Base `6690db6`, [grille initiale](P4_POOL_612.md), flux décompressé
`1cb079bd3db5ea8ff0bf0b720ed0fe25944881c237d995f5653ce8600f9e1ce1`.
Graine 779041, délais 1 et 3, masques 7 et 11, historiques X7+
et X7−. Dédupliquer les états identiques comme précédemment.
À la fin de 612, les copies A et A → B diffèrent uniquement par
la réserve de 5 (63 et 64). Garder la boucle, les tirages et la
recharge de 6. Aucune autre sonde.

Repartir des mêmes états pour chaque durée entière de 0 à 520
ticks. Pour D positif, entrée commune de 255 en cellule 5 de 613
à 612 + D inclus, puis arrêt. Suivre jusqu’à 1132 inclus ou réunion
complète des 148 octets. Dès que cette réunion est observée sous
stimulation encore active, les durées supérieures ont le même
préfixe et ne peuvent plus diverger. On peut alors arrêter le
balayage et distinguer les durées déduites des durées exécutées.

Critère principal, première durée qui sépare les absorptions de 5,
et premier tick correspondant. Tester si le stock inférieur passe
strictement sous la demande commune. Distinguer phase active et
après arrêt. Dater aussi la première divergence d’énergie en 5,
de X5, X6, X7, X8 et du bit de 8 (seuil 84). Compter les ticks
discordants et le maximum absolu des écarts. Conserver les échecs,
les éventuelles pertes d’effet à durée supérieure et les cas encore
distincts à l’horizon. Une différence d’absorption n’implique pas
une propagation jusqu’à 8. Distinguer la première durée efficace
du tick le plus précoce toutes durées confondues.

Contrôler deux flux natifs identiques, les préfixes communs avant
arrêt, les restaurations, entrées et tirages, les 16 transitions
cellulaires et la reproduction complète des témoins D = 0 à 8.
Suspendre les conclusions en cas d’échec technique. Une graine,
aucune inférence hors protocole. Banc seul, noyau, ROM, oubli et
seuils inchangés.
