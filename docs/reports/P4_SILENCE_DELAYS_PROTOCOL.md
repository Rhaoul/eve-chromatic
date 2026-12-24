# P4 · Pente à plusieurs délais, préenregistrement

Base `7adfde6`. Reprendre [les critères à 16](P4_4D_SILENCE.md)
sur les 32 nouvelles graines 778001–778032. Délais d = 10, 14, 15,
17, 18, 20, 32 et témoin 16. Impulsion à d, énergie de 0 fixée à
3 ou 4 après d comme précédemment. Aucun tri sur la suite.

## Populations

Coupe principale après c = d+4. Distinguer strictement les cellules
vivantes déjà silencieuses, les actives dont on met le signal à zéro
à la coupe et les états déjà éteints dont on reconstitue la réserve.
Classer aussi en réinitialisation toute extinction dès la préparation
terminée (tick 0) et jusqu’à la coupe avant intervention, y compris
avant la fixation d’énergie à d. Si la coupe principale ne fournit
pas une cellule vivante silencieuse sans extinction préalable,
ajouter en complément la dernière coupe vivante silencieuse sans
extinction antérieure de d+1 à d+3, si elle existe. Rapporter les
effectifs et séparer les résultats. Les coupes artificielles testent
le mécanisme dans le banc et ne prouvent pas sa fréquence spontanée.

## Grille et critères

Après fixation du signal à zéro, calculer D par pondération entière
des deux voisins. Tester q = 4D, 4D+4, …, 252 puis 255 si 4D ≤ 255.
Sinon signaler la coupe non testable. Balayer E = 0 à 255 pour chaque
q, sans autre intervention jusqu’à 512. Test sur q > 4D, témoin 4D
inclus comme origine des différences. Les pas de charge échantillonnent
les quotients et ne couvrent pas chaque entier.

Extinction au premier zéro simultané de signal et énergie à partir
de la coupe modifiée. M = minimum survivant, S = nombre de ticks
silencieux de c+1 à la veille de la première émission à M.
Prévisions strictes M = 2S + 3 et ΔM = 2ΔS entre charges successives
de la grille. Séparer +1 tick, plateaux et autres pas. Garder absences
de minimum, inversions, extinctions après émission et reprises.
Compter FP et FN de survie pour E ≥ 2S + 3 et pour la même règle
avec S0, première ouverture théorique sans terme énergétique selon
les voisins du bras E = 0 (définition du protocole précédent).
Un seul écart réfute chaque prévision stricte concernée.

Calculer la diffusion avant chaque mise à jour de c+1 à la première
émission à M incluse. Baisse locale si au moins un pas strictement
négatif, baisse nette si la dernière valeur est inférieure à la
première. Distinguer les deux, signaler une couverture absente.
Attribuer les pas à la charge d’arrivée. Mesurer aussi la pente
quand les deux extrémités ont une baisse nette. Les mesures d’une
graine sont appariées.

## Contrôles

Deux flux C99 concordants, intégrité des 145 octets hors signal,
charge et énergie, contrôle des premières émissions par le calendrier
avec terme énergétique, vérification des issues et parité PyBoy des
témoins intacts de la graine 778001 aux huit délais. Suspendre les
conclusions si un contrôle échoue. Banc seul, noyau, ROM, oubli et
seuils inchangés.
