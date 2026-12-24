# P4 · croisement de l’énergie après 14, préenregistrement

Base `044e373`. Reprendre les 78 graines de [P4_D11_SWAP](P4_D11_SWAP.md)
dans l’ordre archivé, sans exclusion. SHA-256 décompressé
`d304d72f9401e5d7bdeaccd8347261817e2862a92ce1a7ccfd94beb619fcae38`.

## Quatre bras par graine

Après le tick relatif 14, prendre les états issus des lectures (33,33)
et (34,34) au seul tick 13, notés B33 et B34. Pour chacun, conserver les
147 octets autres que l’énergie centrale, y compris réserve locale,
voisins, prédicteur et générateur. Fixer une seule fois l’octet 2
(indexé depuis zéro) à 18 ou 22. Aucune compensation dans la réserve.
B33/18 et B34/22 sont les témoins historiques. B33/22 et B34/18 sont
les échanges. Boucle naturelle de 15 à 512 inclus même après extinction.

## Critères gelés

Prévision stricte par graine, extinction de 0 à 23 dans les deux bras
à 18 et aucune extinction jusqu’à 512 dans les deux bras à 22.
Extinction = premier zéro simultané du signal et de l’énergie après
mise à jour. Compter les profils, les extinctions provoquées et évitées
par les échanges, les divergences de date ou d’issue à énergie égale,
les reprises après extinction et les exceptions par graine. Distinguer
les deux survivantes naturelles 774052 et 774117.

Relever les octets qui diffèrent entre les deux bases après retrait
de l’énergie, puis à énergie égale comparer les trajectoires complètes
et les quatre champs centraux (premier écart, dernier écart, égalité à
512). Rapporter lectures, absorption, signal, réserve et énergie à
15 et 22–24, première absorption après 14 et état final. Une issue
commune ne suffit pas à établir l’identité des trajectoires. Une
différence entre bases ne sera pas attribuée aux seuls voisins.

## Contrôles

Deux flux C99 concordants, vérification des 147 octets conservés et
reconstruction continue depuis P4, égalité intégrale des 156 témoins
avec les traces historiques, recalcul entier des 16 cellules et
recomptage. Contrôle PyBoy à phase fixe de N intacte sur 774052,
774117, 774001 et 774128. Suspendre l’interprétation en cas d’échec
de contrôle. Banc hôte uniquement. Noyau, ROM, oubli et seuils inchangés.
