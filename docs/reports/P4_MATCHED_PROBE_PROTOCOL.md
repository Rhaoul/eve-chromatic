# P4 · Sonde à état local retrouvé, préenregistrement

Base `a3952bc`. Suite secondaire de [P4_RETURN_TRACE](P4_RETURN_TRACE.md).
Retenir les 160 paires avec appui, cellule 8 identique à t+64 et
anneau différent. Ajouter comme contrôles négatifs toutes les paires
avec appui dont l’état complet est identique à t+64. Aucune sélection
sur la suite. Signaler toute coupe à 512, sans tick pour sonder.

## Quatre branches

Après t+64, dupliquer séparément chaque histoire (intacte I ou
omission O). Dans une copie de chacune, ajouter 64 unités à l’entrée
de 8 au seul tick t+65, après le tirage normal, sans remplacer la
contribution endogène. Vérifier la borne de l’octet. Les deux autres
copies restent libres. Rejouer les quatre branches jusqu’à 512.
Vérifier l’égalité du tirage et relever tout écart de l’entrée de
base à la sonde ou de la réserve locale du milieu à la coupe.

## Test

Pour chaque histoire et chaque tick, réponse = valeur avec sonde
moins valeur sans sonde. Contraste = réponse O moins réponse I.
Critère principal, au moins un contraste non nul sur le bit
d’émission de 8 (seuil gelé 84) pendant les 64 ticks suivant la
coupe, sonde incluse. Séparer les suivis incomplets. Relever aussi
le contraste immédiat, la première divergence, les résultats sur le
signal entier, les nombres de graines et les résultats nuls. Une
différence entre histoires sans contraste ne suffit pas. Comparer
les deux trajectoires libres aux traces précédentes à chaque tick.
Double flux C99. Les contrôles négatifs doivent avoir un contraste
nul partout. Ne rien inférer sur un apprentissage ni sur un joueur.
Banc seul, noyau, ROM, oubli et seuils inchangés.
