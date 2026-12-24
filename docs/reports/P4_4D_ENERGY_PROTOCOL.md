# P4 · Réserve minimale à charge 4D, préenregistrement

Base `cf541c2`. Reprendre exactement les 80 lignes de domaine 1
de [P4_4D](P4_4D.md), délai 16, après le tick 20. SHA-256 du flux
décompressé `728a5adc7e1ad5260052b56a5a17043e60145e8a719349161cebf4cdabffaa9f`.
Recalculer D sur chaque état, fixer la charge à 4D, puis varier
seulement l’énergie E de la cellule 0 de 0 à 255 inclus. Aucune
intervention de 21 à 512. Ne retirer aucun essai.

## Hypothèses et critères

Mesurer par état le plus petit E survivant et le plus petit E à
partir duquel toutes les valeurs survivent. Consigner les inversions
survie → extinction en augmentant E, les profils constants et les
écarts par D et base. Une seule inversion réfute la monotonie.
Survie = aucun zéro simultané de signal et énergie jusqu’à 512
inclus, dès la coupe modifiée (E = 0 déjà éteint). Dater première
émission, première absorption, extinction et éventuelle reprise.

Prévision stricte, survie si et seulement si E ≥ 5 dans les 80 états.
À 4D, la réserve après coût basal à 21 vaut A = max(0, E − 2).
Il faut encore payer deux unités à 22 pour pouvoir émettre si 21
reste silencieux. Prévoir une émission à 22 puis une absorption à
23 au minimum proposé. Distinguer les valeurs E ≥ 10 où le terme
entier A / 8 peut déjà rouvrir le signal à 21. Compter faux positifs
et faux négatifs, y compris séparément pour E < 10. Un seul écart
réfute la prévision correspondante. Aucune extrapolation à de
nouvelles graines ou à un autre délai.

## Contrôles

Vérifier la sélection et les 147 octets hors énergie après fixation
de la charge, comparer restauration et reconstruction continue,
deux flux C99, recalcul indépendant des deux premiers ticks et
reproduction des 80 lignes historiques à charge 4D et énergie
d’origine (dates à partir de 21 et issue finale). Suspendre
l’interprétation si un contrôle échoue. Banc seul, noyau, ROM,
oubli et seuils inchangés.
