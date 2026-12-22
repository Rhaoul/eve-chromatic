# Taille de calibration de TL et H · préenregistrement

Branche `exp/extinction-cellulaire`, base `38e940b`. Une calibration élargie réduit-elle les omissions dues aux cases inédites et améliore-t-elle les décisions sur un même lot réservé ?

## Plan fixé

Trois préfixes imbriqués du même lot synthétique neuf, 745001–745064, 745001–745256 et 745001–746024. Accumuler les effectifs par blocs disjoints de 64. Figer toutes les tables et leurs empreintes avant un seul passage d'évaluation commun sur 747001–747064, sans recouvrement. Aucun choix de taille après mesure. Les comparaisons sont appariées, les préfixes et trajectoires sont dépendants.

Garder [TL et H](HYBRIDE_PROTOCOL.md), leurs lignes M et D du filtre F, la marge et les bits inchangés. Pour chaque case vue, activer si 4 × positifs ≥ occurrences. Toute case inédite reste éteinte. Au maximum 16 octets par anneau et 64 octets de décisions par variante, hors témoins, temporaires et code. Ordre des décisions B et T1 (témoins calibrés sur 64), puis TL et H pour 64, 256, 1 024. Conserver M, Z, A, E et F.

## Décisions

Contrastes principaux 1 024 contre 64 séparément pour TL et H. Pour conclure à une amélioration opérationnelle, exiger strictement moins de trajectoires négatives C14 alertées et au moins 90 % du rappel de E globalement et séparément en S16. Décrire aussi les deux étapes 64 → 256 et 256 → 1 024 selon les mêmes critères. À chaque taille, conserver le contraste H contre TL avec en plus une baisse stricte du minimum empirique d'erreurs sur les vecteurs complets augmentés de l'index. Ce minimum est invariant avec la taille pour un encodage fixé. Comparaisons entières, égalité insuffisante pour les baisses, dénominateur manquant indécis.

Mesurer séparément la couverture des cases, les observations et cibles inédites, le devenir de ces cibles, les bascules de décision sur cases déjà vues ou nouvellement couvertes, les gains et pertes appariés, les FP et les détections S16 par ligne. Reprendre [les mesures et contrôles](TEMPS_ESPACE_PROTOCOL.md), cinq préparations, 32 délais, 32 positions, substitution bilatérale exacte à horizon 512. Doubler les flux natifs, reconstruire en Python, audit R12 sur la première graine de chaque bloc et du test, parité PyBoy sur 747001. Aucun changement de noyau, ROM, oubli ou seuil.
