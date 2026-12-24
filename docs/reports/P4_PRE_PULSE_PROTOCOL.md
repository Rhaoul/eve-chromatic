# P4 · frontière avant réception, préenregistrement

Base `8d56af0`, suite de [P4_DELAY_SLOPE](P4_DELAY_SLOPE.md).
64 nouvelles graines 776001 à 776064, préparation P4 habituelle,
délais d de 16 à 32, entrée de 128 en 0 à r = d+1. Référence intacte N.
Témoin apparié sans impulsion supplémentaire, calculé une fois par graine.

## Grille

Pour chaque délai, retenir toutes les coupes après c de 1 à d inclus
où N présente en 0 un signal nul et une énergie positive. Aucune
sélection par issue. Vérifier l’égalité physique avec le témoin jusqu’à
d inclus. À c = d l’appui est déjà mémorisé par le prédicteur et
l’entrée reste à recevoir. Chaque bras repart donc de sa propre référence.
Distinguer ce cas des coupes strictement avant appui.

Fixer une fois la seule énergie centrale à chaque entier de 1 à 64.
Respecter l’appui à d si encore à venir. Laisser évoluer jusqu’à 512
même après extinction (premier zéro simultané de signal et énergie).
Relever première émission positive, première absorption, extinction,
réactivation et état central final. Compter aussi les références sans
coupe ou sans paire, les extinctions avant, à ou après réception et les
survies naturelles. Le témoin sans impulsion couvre c de 1 à 32.

## Prévisions gelées

- Mesurer séparément le minimum pour reprendre l’absorption et le
  minimum M pour survivre à 512. Sur la branche E = 1, calculer F,
  premier tick après c où diffusion entière + entrée effectivement
  reçue − partie entière de charge/4 est strictement positif. La cellule
  reste silencieuse après épuisement immédiat. Prévoir pour les deux
  minima 2 × (F − c) + 1, et F = min(F sans impulsion, r).
- Prévoir M(c+1) − M(c) = −2 sur chaque paire consécutive admissible.
  Compter profils non monotones, défauts de pente et de niveau, cases
  censurées sans minimum, reprises suivies d’extinction et réactivations.
  Comparer aussi les dates et issues à énergie décalée de deux.
- Face au témoin à même graine, coupe et énergie, compter les survies
  gagnées et perdues. Prévoir que le seuil de survie baisse quand r
  précède F sans impulsion et reste égal sinon. Ventiler par délai et
  conserver les exceptions. Sans seuil mesurable ou sans paire, laisser
  le test correspondant indécis. Préfixes et témoins partagés.

## Contrôles

Deux flux C99 concordants, relecture des références, vérification des
147 octets conservés, de l’entrée reçue et du bilan énergétique à chaque
tick. Rejeu continu à 1 et 64 pour la première graine de chaque bloc de
16. PyBoy à phase fixe sur ces graines aux délais 16, 20, 23 et 32.
Recompter les résultats depuis les archives. Suspendre l’interprétation
si un contrôle échoue. Banc seul, noyau, ROM, oubli et seuils inchangés.
