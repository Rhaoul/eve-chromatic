# Quatre couples à état fixé · préenregistrement

Branche `exp/extinction-cellulaire`, base `2c55548`. Le passage de (53,53) à (54,54) au seul tick 22 suffit-il à prévenir l'extinction jusqu'à 512 pour chacun des états intacts de [la comparaison des bandes](ABC22_TAPE.md) ?

## Population et intervention

Conserver exactement les 360 observations distinctes des [205 paires](data/abc22/union.csv) (190 positives, 170 négatives selon la substitution antérieure). Même ordre, mêmes identifiants, aucune nouvelle graine ou sélection sur l'issue. L'unité principale est l'observation identifiée par graine, préparation P4, délai d et position s, comptée une seule fois même si plusieurs opposés existent.

Rejouer N avec l'impulsion d'origine. Pour chaque observation, restaurer avant chaque bras le même état complet de 148 octets après 256 + 4 + 21 mises à jour. Pour la mise à jour relative t = 22 uniquement, remplacer les deux signaux lus par la cellule 0 par (v,v), v = 52, 53, 54, 55. Ne rien écrire dans les cellules voisines. Dès 23, reprendre les lectures naturelles de la trajectoire obtenue. Conserver les entrées et la séquence endogène initiale. Suivre tous les bras jusqu'à 512 inclus même après extinction.

## Critères et échecs

Extinction au premier tick où signal et énergie de la cellule 0 sont simultanément nuls. Zéro dans les relevés signifie aucune extinction observée à 512. Contraste principal apparié 53 → 54, compter extinction évitée, provoquée, persistante ou absente dans les deux bras. Hypothèse stricte si les 360 transitions évitent l'extinction. Publier chaque exception, les issues et temps par valeur et ancienne classe, les profils sur quatre bras et le nombre de paires dont les deux membres satisfont le contraste.

Vérifier séparément si 52 et 53 donnent des trajectoires identiques, de même pour 54 et 55. Comparer les 148 octets à chaque tick 22 à 512, relever la première divergence. Documenter signal, énergie et absorption aux ticks 22 et 23 ainsi que signal et énergie à 512. Distinguer une survie à horizon fixé d'une survie indéfinie.

## Témoins et intégrité

Deux flux C99 identiques exigés. Vérifier les clés et issues N/J/U/V archivées. Contrôler une substitution des propres lectures de N, puis celle des lectures T sans impulsion contre U. Rejouer chaque bras depuis la préparation, sans reprise au tick 21, et comparer les états à chaque tick. Sur les deux premières observations de chacun des 16 lots triées par graine et délai, vérifier N sous PyBoy à phase fixe et l'état de départ des bras. Arrêter en cas de divergence des contrôles. Les interventions restent dans le banc hôte. Aucun changement de noyau, de ROM, d'oubli ou de seuil.
