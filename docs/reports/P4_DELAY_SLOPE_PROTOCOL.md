# P4 · pente et délai de stimulation, préenregistrement

Base `4802c7f`, suite de [P4_D11_SLOPE](P4_D11_SLOPE.md).
64 nouvelles graines 775001–775064, délais d de 1 à 32, préparation
P4 habituelle et boucle N intacte, sans substitution de lectures.
Le délai 11 sert de repère interne. L’analyse principale porte sur les
31 autres délais, sans sélection sur la survie ou la pente.

## Définition des coupes

Pour chaque référence suivie jusqu’à 512, examiner les 32 états après
les ticks c de r = d+1 (réception incluse) à r+31. Retenir chaque état
avec signal central nul et énergie strictement positive. Comparer
uniquement les coupes consécutives retenues de la même référence.
Ne pas franchir un tick actif ou une extinction. Compter les références
sans coupe, sans paire, éteintes avant ou à réception et les délais
non évaluables. Conserver les coupes isolées pour les minima.

Pour chaque coupe, restaurer les 148 octets et fixer la seule énergie
de 0 à chaque entier de 1 à 64 sans compensation. Suivre la boucle
naturelle de c+1 à 512 inclus, même après extinction (premier zéro
simultané du signal et de l’énergie). Relever premier signal positif,
première absorption, extinction, réactivation et état central final.

## Tests gelés

- Minimum M(c) permettant la survie à 512. Prévoir M(c+1) − M(c) = −2
  pour chaque paire. Publier les exceptions par graine et délai, les
  profils non monotones, les désaccords de survie entre E à c et E−2
  à c+1 pour E de 3 à 64, et les égalités des 148 octets à c+1.
  Si aucune énergie ne survit, minimum censuré, intervalle indécis.
- Hypothèse complémentaire, F premier tick après c où une unité
  disponible suffirait à émettre sous silence maintenu. Sur la branche
  E = 1 (épuisement immédiat), observer avant chaque mise à jour la
  diffusion entière des voisins moins la charge divisée par quatre,
  avec arrondis inférieurs. F est le premier résultat strictement positif
  (entrée directe nulle). Prévoir M(c) = 2 × (F − c) + 1. Compter
  séparément valeurs hors grille et absences de F. Distinguer pente
  correcte et niveau correct. Relever les reprises plus précoces,
  les reprises suivies d’extinction et les différences de date.
- Ventiler par délai et rapporter les dénominateurs. Les branches et
  préfixes partagés ne sont pas indépendants. Une absence de paire
  n’est pas une confirmation.

## Contrôles

Deux collectes natives C99 concordantes. Vérifier les 147 octets
conservés, les bilans entiers, les références N et les coupes,
rejouer sans restauration les extrémités 1 et 64 pour la première
graine de chaque bloc de 16. PyBoy à phase fixe sur ces graines aux
délais 1, 11, 22 et 32. Recompter depuis les archives. Suspendre
l’interprétation si un contrôle échoue. Banc seul, noyau, ROM, oubli
et seuils inchangés.
