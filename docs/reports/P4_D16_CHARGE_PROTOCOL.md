# P4 · échange de charge après 20, préenregistrement

Base `8caf4b4`. Conserver les douze graines de [P4_D16](P4_D16.md)
dans l’ordre archivé. SHA-256 décompressé
`d4f31351c0ed13209acd925bf17ba8948dfb348126d16a971a762eb57dc7011d`.

## Intervention appariée

B3 et B4 désignent les trajectoires dont l’énergie centrale a été fixée
à 3 et 4 après 16 au délai 16. Q3 et Q4 sont leurs charges réelles
après 20. Pour chaque graine, restaurer chaque état après 20 et lui
affecter une seule fois Q3 puis Q4 de la même graine. Conserver les
147 autres octets du receveur, sans compensation. B3/Q3 et B4/Q4 sont
les témoins historiques. B3/Q4 et B4/Q3 sont les deux échanges.
Aucune intervention de 21 à 512 inclus, même après extinction.

## Critères gelés

Prévision immédiate dans les deux bases, diffusion 27 à 21, signal 1
sous Q3 et 0 sous Q4, puis absorption 4 sous Q3 et 0 sous Q4 à 22.
Prévision durable séparée, survie à 512 sous Q3 et extinction à 22
sous Q4. Une seule exception réfute le profil strict correspondant.
Compter par sens les extinctions provoquées et évitées, les absences
d’inversion et les changements de date. Extinction = premier zéro
simultané du signal et de l’énergie après mise à jour. Signaler toute
réactivation et toute reprise d’absorption suivie d’extinction.

Publier les charges exactes, lectures, commande, signal, coûts,
absorption, énergie et réserve par tick. Relever première absorption
après 20 et état final. Distinguer égalité d’issue et égalité des
trajectoires centrales à charge donnée. Conserver les échecs par graine.
Aucune généralisation hors de cette cohorte sélectionnée.

## Contrôles

Deux flux C99 identiques, conformité des coupes et des 147 octets
conservés, rejeu continu depuis P4, égalité intégrale des 24 témoins
avec l’archive, recalcul entier des 16 cellules, recomptage des résultats.
PyBoy à phase fixe sur les douze références intactes N. Suspendre
l’interprétation si un contrôle échoue. Banc hôte uniquement, sans
modification du noyau, de la ROM, de l’oubli ou des seuils.
