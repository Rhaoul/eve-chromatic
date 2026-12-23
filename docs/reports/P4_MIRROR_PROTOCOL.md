# P4 · symétrie et faible énergie, préenregistrement

Base `aeb2258`, suite du [balayage passif](P4_NATURAL104.md).
Distinguer trois propositions avant observation.

1. Sous la réflexion R(i) = (16 − i) modulo 16, les signaux, charges,
   énergies et réserves sont égaux, les poids gauches ont pour somme 64.
   Entrées et absorptions sont égales par réflexion. En particulier
   les poids en 0 et 8 valent 32. Vérifier la récurrence dans le code.
2. Sur la nouvelle grille, les énergies 3 ou 4 resteront confinées à 0.
   Toute occurrence ailleurs réfute cette prévision. Toute coïncidence
   avec un poids différent de 32 réfute la séparation observée.
3. La réflexion seule ne devrait pas interdire une faible énergie avec
   poids asymétrique hors axe. Chercher un contre-exemple logique dans
   l’espace des configurations symétriques, sans le faire évoluer ni
   le compter comme état atteint par P4.

## Plan gelé

128 graines 768001 à 768128, départ à froid, préparation P4 de 260 ticks
puis 32 délais de l’impulsion unique, 512 ticks relatifs. Aucune intervention
sur les lectures, les poids ou les entrées habituelles. Vérifier le départ
et chaque état après transition (préparation une fois par graine), y
compris 512. Relever les défauts par champ et le premier écart localisé.
Contrôle de sensibilité sur copies hors simulation, perturber séparément
chaque champ comparé et un poids sur l’axe. Un écart réel réfute
l’invariant proposé ou oblige à revoir sa mise en œuvre.

Pour comparer au balayage précédent, compter **avant** les mises à jour
1 à 512, par position, les observations à énergie 3 ou 4, à poids gauche
différent de 32 et leur intersection, les graines concernées et les
minima d’énergie, également sous asymétrie. Isoler le tick 23.
Les préfixes partagés restent comptés. Distinguer une borne observée
d’une preuve valable pour d’autres graines ou durées.

Exiger deux flux C99 identiques, la concordance avec la préparation et la
référence N historiques, puis PyBoy à phase fixe sur les graines 768001,
768033, 768065 et 768097 aux délais 1, 10, 22 et 32. Recompter depuis
l’archive. Un échec de contrôle suspend l’interprétation. Banc uniquement,
sans changement du noyau, de la ROM, de l’oubli ou des seuils.
