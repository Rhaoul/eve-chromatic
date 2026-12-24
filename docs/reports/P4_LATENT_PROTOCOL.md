# P4 · Trace silencieuse, localisation et réactivation, préenregistrement

Base `4823b6c`. Conserver les 20 paires de [P4_FIELD_REUNION](P4_FIELD_REUNION.md)
sans réunion ni écart du signal de 8 jusqu’à 512. Flux décompressé
`27303e798f33a77902ae49b707b717c998ec2c71843785e2ca23272ddd06993b`.
Une graine 779041, délais 1 et 3, receveur O avec sonde à 151.
A = masque incomplet, B = cible avec les deux signaux. Décompter
aussi les doublons d’états et les symétries. Aucune nouvelle sélection.

## 1 · Accessibilité à 512

Après 512, repartir des deux états complets. Dans chaque histoire
comparer une copie libre et une copie avec une entrée additionnelle
de 64 en 8 au tick 513 seulement. Aucun nouvel appui. Critère principal
sur 513–576, secondaire jusqu’à 1024. Réponse = valeur sondée moins
valeur libre. Tester un contraste non nul entre réponses B et A sur
le signal entier en 8 et séparément sur le bit au seuil 84. Dater
aussi la divergence spontanée des sorties libres et la réunion des
états complets. Distinguer une première divergence sous sonde
précédant toute divergence libre d’un contraste après cette dernière.

## 2 · Localisation

Cartographier les 148 octets différents au tick 512 par cellule,
champ et compartiment et leur persistance sans intervention jusqu’à
1536. À 512, transférer réciproquement chaque champ sur tout
l’anneau (signal, charge, énergie, poids), chaque cellule entière,
les réserves du milieu puis le bloc prédicteur. Échanger aussi
chaque octet différent des cellules ou du milieu isolément. Garder
horloge et générateur alignés. Témoin positif, transfert de tous
les écarts. Comparer les séries exactes de réponses des deux sens
aux donneurs sur 512 ticks. Ne créditer un transfert que si les
réponses de référence sont distinctes. Si la sonde principale est
muette, rapporter aussi les réponses nouvelles créées par échange.

## 3 · Réactivation

Tester sur chaque cellule des impulsions uniques de 1, 2, 4, 8, 16,
32 et 64, après 0, 64, 256 ou 512 ticks libres depuis la coupe.
Chaque essai repart de son propre témoin, avec 512 ticks de suivi
sonde comprise. Relever première et dernière différence de réponse,
nombre de ticks différents, minimum testé efficace et dernière
attente efficace par paire. Distinguer les intensités faibles (1 à 8),
les sites 0 et 8 des interventions internes, et les effets avant
divergence libre. Ne pas extrapoler aux intervalles non testés.

Pour localiser aussi une réponse accessible hors sonde principale,
répéter les échanges à 512 avec la première sonde discriminante
sans attente, choisie par amplitude puis indice de cellule croissants,
séparément pour chaque mesure. Ce diagnostic sélectionné sur résultat
est exploratoire. En l’absence de contraste, ne pas inventer de cible.

## Contrôles

Double flux C99 concordant, vérification des archives et des octets
échangés, tirages identiques, ajout sans saturation à entrée normale,
témoin d’amplitude nulle conforme à la boucle intacte. Contrôles
négatifs à états identiques. Suspendre les conclusions en cas
d’échec technique. Aucun changement de noyau, ROM, oubli ou seuil.
Ces paires apparentées ne sont pas des répétitions indépendantes.
Une sensibilité différentielle ne démontre pas un apprentissage.
