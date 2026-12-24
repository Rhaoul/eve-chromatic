# P4 · Réplication indépendante des transferts, préenregistrement

Base `89f3250`. Graines P4 780001–780128, délais 1 à 32, sans
ajout de graines après lecture. Appliquer les critères de
[P4_RETURN_TRACE](P4_RETURN_TRACE.md) et [P4_MATCHED_PROBE](P4_MATCHED_PROBE.md).
En 8, retenir une fois chaque épisode vivant silencieux suivi d’un
retour à t avec baisse nette sur au moins une coupe c ≥ d+1.
Omettre l’entrée de 8 au seul tick t dans O, conserver I intacte,
même tirage. Après t+64, exiger les quatre octets de 8 identiques
et un anneau différent. Conserver les états complets identiques en
contrôles négatifs. Compter les exclusions et les suivis incomplets.
Exiger t+128 ≤ 512 pour le critère principal.

Comparer les réponses signées avec et sans +64 en 8 à t+65 sur
les 64 ticks à partir de la sonde. Mesurer d’abord, sans échange,
les contrastes du bit (seuil 84) et du signal entier. Pour toutes
les paires admissibles, transférer dans les deux sens à t+64
le premier rang seul, puis avec les deux charges, avec les deux
charges et énergies et enfin avec le deuxième rang complet.
Aucun autre transfert. Rejouer jusqu’à 512. Compter par graine et
par paire les transferts réciproques exacts du bit sur les références
distinguables, les contrastes créés sur les autres, et les égalités
à R2. Même analyse secondaire du signal. Publier les exceptions,
les écarts de réserves et d’entrée et les échecs de couverture.
La réussite sur une seule graine ne suffit pas à généraliser.

Double flux natif C99, vérification des octets, des tirages et de
la branche libre intacte. Aucune réponse différente sur les témoins
identiques. Les contrôles techniques doivent passer avant conclusion.
Banc seul, noyau, ROM, oubli et seuils inchangés.
