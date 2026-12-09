# Architecture et habitat

## Deux lignées, une inspiration

Le laboratoire Cyber Gemini explore des boucles réflexives, des opérateurs et des représentations latentes. EVE Chromatic ne porte pas directement son runtime flottant ou ses réseaux de perception : il s'agit d'une lignée native 8 bits, indépendante. Les principes d'intégrité (égo comptable), de charge réfractaire (circuit impédant), de surprise Ω, de révision B → B′, des quatre opérateurs ADD/SUB/MUL/DIV et des deux temporalités DX/LV sont des pistes à réintroduire par expériences séparées. Pas d'obligation de les intégrer toutes ni de prétendre à une équivalence avec les matrices Spiraton.

Boucle cible : A (état/intention) → B (action) → Ω (écart observé) → A′ (état révisé), éventuellement B′ = g(B) (loi révisée). E0 ne réalise pas encore cette boucle complète. Ne pas confondre un changement d'état avec une modification de loi.

## Cible matérielle

Chromatic classique en mode Game Boy Color : écran 160×144, CPU SM83 à environ 4,19 MHz (8,39 MHz en mode double vitesse), 32 Kio de WRAM bancarisée, 16 Kio de VRAM bancarisée. La RAM totale n'est pas un bloc contigu. La VRAM n'est pas la mémoire générale et ses accès sont contraints.

Budget initial volontaire : ROM 32 Kio, noyau et buffers ≤ 4 Kio en WRAM (mesurer séparément la pile et le total de l'application), 16 cellules. Ce sont des objectifs à vérifier avec le linker et l'émulateur ; ajuster avec justification si nécessaire. Commencer en vitesse normale ; cadence de simulation indépendante du rendu (proposition 10 ticks/s, à mesurer).

GBDK-2020 / SDCC envisagés pour la ROM .gbc ; GCC/Clang pour les tests natifs. Références : https://gbdk.org/docs/api/ et https://gbdev.io/pandocs/. Ne pas supposer que toutes les extensions C99 sont supportées sur cible ; compiler effectivement. Aucune dépendance à ESP32, microSD, Wi-Fi ou mode développeur Codex.

## Frontières

- core/ : état, transitions déterministes, entrées/sorties numériques bornées. Aucun accès aux boutons, à l'horloge, au rendu ou au type de source.
- environments/ (futur) : ressources, perturbations et agents externes ; mêmes canaux d'entrée pour toutes les sources.
- platforms/native/ : traces, stimuli et lois expérimentales du banc, recensements et contrôles.
- platforms/gbc/ : diagnostic du témoin, horloge VBlank, impulsion brute du joypad, rendu en tuiles et captures canoniques.
- tests/ : invariants, cas limites, parité interplateforme.
- docs/ et missions/ : hypothèses, décisions, rapports et passes.

## E0 : témoin minimal, pas organisme complet

Anneau de 16 cellules ; chaque cellule possède un signal x et une charge r, entiers 0..255. Mise à jour synchrone depuis l'ancien état, avec stimulus u (0..255, silence=0) :

x' = clip8(floor((x_gauche+x_droite)/2) + floor(x/2) + u - floor(r/4) - 4)
r' = clip8(r - 8 + floor(x'/8))

La charge réfractaire inhibe le signal et se dissipe. Le réseau est fixe, la propagation locale est volontairement codée, pas découverte. La stabilité, l'oscillation et la réponse aux entrées ne sont pas garanties. L'état zéro est absorbant sans stimulus ; ce n'est pas une preuve d'autonomie. Le compteur tick modulo 2^32 sert au diagnostic, pas à l'organisme. Ces constantes sont un témoin arbitraire, pas une dérivation du Logos.

Les cellules contiennent nominalement 32 octets de données, le compteur 4 octets et le tableau temporaire 32 octets. L'alignement, la pile totale et le coût de cycles dépendent du compilateur et restent à mesurer sur cible.

## Temps, persistance, expression

Séparer le temps simulé et le temps réel. Sans RTC compatible, le temps hors tension n'est pas observable : conserver l'état et reprendre au même tick, sans simuler arbitrairement l'absence. Une sauvegarde cartouche future nécessite mapper et mémoire non volatile compatibles, format explicite versionné, CRC, deux slots avec compteur et procédure robuste aux coupures ; jamais sérialiser une struct brute ni écrire à chaque frame.

Le coût énergétique simulé n'est pas une mesure de la consommation réelle. Instrumenter les cycles ou latences séparément ; tester le lien entre coût logique et coût matériel avant toute interprétation métabolique.

Rendu et son : transformations documentées des états, avec visualisation minimale et diagnostic optionnel. Pas de framebuffer plein écran si évitable ; cartographie en tuiles. Aucun mot ou émotion prédéfinie dans le noyau. Distinguer écran joueur et interface sensorielle interne.
