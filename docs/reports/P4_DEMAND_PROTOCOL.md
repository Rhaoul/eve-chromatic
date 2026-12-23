# P4 · demande, réserve et place disponible, préenregistrement

Base `bb59b0e`, suite du [bilan énergétique](P4_BUDGET.md).
128 nouvelles graines 770001 à 770128. Préparation P4 intacte depuis
le départ à froid, puis impulsion unique aux 32 délais, boucle N jusqu’à
512 inclus. Observer séparément 0, 1 et 15. Aucune intervention.

## Attribution avant la mise à jour

Pour le signal x, l’énergie E et la réserve R, demande D nulle si x = 0,
sinon min(12, 4 + ⌊x/16⌋). Place C = 255 − E. Absorption U = min(D,R,C).
Classer chaque tick dans une seule catégorie.

- D = 0, absence de demande. Compter aussi les cas où R et C permettraient
  tous deux d’absorber au moins 4 (minimum d’une demande positive).
- D positive servie en entier, y compris les égalités à D.
- U < D, distinguer absorption partielle et nulle. Attribuer le minimum
  strict à R ou C, et l’égalité R = C à une catégorie commune. Relever
  également les cas où les deux bornes sont sous D, même si inégales.
  Cumuler D, U et unités non servies D − U par cause limitante. Ne pas
  imputer de quantité fictive aux signaux nuls.

## Fenêtres et prévisions

Préparation 1–260 une fois par graine. Pour chaque délai, comparer
1–23 et 24–512 par issue de 0 à 512. Isoler aussi les ticks strictement
avant sa première extinction (signal et énergie nuls ensemble après
mise à jour), le tick même, les suivants et les quatre derniers ticks
jusqu’à l’extinction incluse, ou moins si nécessaire. Même calendrier
pour les voisines. Les fenêtres se recouvrent, les préfixes sont partagés.

Prévoir pour 0 que toute absorption nulle jusqu’à l’extinction incluse
provient d’un signal nul, que chaque tick d’extinction présente un
signal entrant nul malgré R et C au moins égaux à 4, et que les unités
non servies avant extinction proviennent davantage de la réserve que
du stockage (sommes strictement comparées hors égalités de bornes).
Rapporter les exceptions et les égalités, y compris l’absence de demande
insatisfaite. Sans extinction, les tests associés restent indécis.
Une attribution comptable ne prouve pas l’effet causal d’une intervention.

## Vérification

Deux flux C99 identiques, conformité de la préparation et des états N
avec le banc historique. Recalcul entier de chaque absorption, égalité
des deux voisines, tests hors simulation des catégories et recomptage
depuis l’archive. Contrôle PyBoy à phase fixe des graines 770001, 770033,
770065 et 770097 aux délais 1, 10, 22 et 32. Suspendre l’interprétation
si un contrôle échoue. Noyau, ROM, oubli et seuils inchangés.
