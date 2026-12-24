# P4 · La charge transfère-t-elle la réponse précoce ?

Complément exploratoire après la [grille initiale](P4_LATENT_PROTOCOL.md)
et ses mesures `f67ad48`. Les cas sont choisis après observation.
Aucune réplication indépendante. Sur les quatre contrastes des masques
7 et 11 aux délais 1 et 3, transférer réciproquement la charge de 10
pour 7 et de 6 pour 11. Contrôle avec la charge du site symétrique.
Comparer au témoin sans échange et à l’échange de tous les écarts.

Deux tests en 8. Sonde +4 à 513, échange après 512. Sonde +1 à 577,
échange après 512 puis, dans un autre essai repartant des états libres,
après 576. Pour chaque branche conserver un témoin sans sonde.
Prévision, les deux réponses suivent la charge dans les deux sens
au tick 518 sur le signal et au tick 592 sur le bit, respectivement.
Comparer aussi les séries exactes pendant 512 ticks après chaque sonde.
Relever les échecs et les échanges sans effet sur les octets. Vérifier
les références contre les archives, l’échange complet et le double
flux C99. Noyau, ROM, oubli et seuils inchangés.
