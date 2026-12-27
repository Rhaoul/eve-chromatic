# P4 · Devenir des écarts de 601, préenregistrement

Base `61e97ad`. [Échange de X7](P4_X7_600.md), SHA-256 du flux
décompressé `1e3db9254e97355c026e140facaebebd6307ac636fd3cdd7215ff331f1bf8d59`.
Graine 779041, délais 1 et 3, masques 7 et 11, historiques X7+
et X7− comme doublons. Reprendre les états après 601 des témoins
A et B, des échanges B → A et A → B et de leurs copies sondées.
Comparer chaque échange au donneur intact, dont seuls X5 et X6
le distinguent à 601. Observer 602 à 1113 inclus, soit 512 ticks
supplémentaires. Boucle intacte, aucun nouvel échange, appui ou
sonde. La sonde historique était +1 en 8 à 577.

## Critères gelés

Hypothèse principale, la réponse de 8 (X8 sondé moins libre) reste
celle du donneur pendant 512 ticks dans les deux sens. Un seul écart
réfute cette hypothèse. Publier première et dernière discordance,
nombre de ticks discordants, écart absolu maximal et comparaison
des niveaux bruts et de la réponse binaire (seuil 84 avant soustraction).
Comparer aussi au receveur intact sans confondre les égalités communes
avec un retour spécifique à ce témoin.

Suivre séparément X5, X6 et leur couple. Dater première égalité,
réapparitions après égalité, dernier écart et nombre de ticks différents.
Mesurer le nombre d’octets différents sur 148 et dater la première
réunion complète. Une égalité locale peut être transitoire. Distinguer
extinction complète sans effet sur la réponse, persistance silencieuse
à l’horizon et modification de la réponse, avec ou sans réunion ultérieure.
Signaler les divergences encore ouvertes à 1113 sans extrapolation.

Contrôler deux exécutions natives identiques, conformité du tick 601
au témoin archivé, continuité de la reprise à 601, tirages, identité
des copies sondées et recalcul entier des 16 cellules. Suspendre les
conclusions en cas d’échec technique. Quatre paires apparentées sur
une graine. Banc seul, noyau, ROM, oubli et seuils inchangés.
