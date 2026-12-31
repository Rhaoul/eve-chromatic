# D1 — La seconde impulsion : une trace révélée par une interaction

30 décembre 2026. **Exploratoire**, sur les mêmes huit graines que le [pilote](D1_ECOLOGIE_PILOTE.md) et la [qualification des cycles](D1_ECOLOGIE_CYCLES.md), sans nouveau lot de validation. Noyau PASS 10 inchangé (source C99 épinglée dans le script). Résultat hôte natif, pas encore une expérience de perception sur Chromatic.

## Question

Deux états ayant la même projection visible au repos peuvent-ils répondre différemment à une même interaction, en raison de leur histoire ? La cellule n'a pas besoin de stocker une étiquette « joueur » : l'histoire peut rester inscrite dans sa dynamique. Ne pas confondre cette dépendance à l'histoire avec de la reconnaissance, une mémoire sémantique ou un apprentissage adaptatif démontré.

## Protocole à quatre trajectoires

Pour chaque paire F (famine de 48 ticks puis 128 de récupération) et M (témoin au masque apparié, extinction forcée au cut), reprendre les états L (libre) et P (première impulsion de 128 au premier tick après cut) du pilote, à cut +256. Rejouer chaque état complet (148 octets) dans deux conditions : sans stimulation supplémentaire et avec la même affectation de 128 au site de première impulsion, au tick 1 seulement. Suivre 64 ticks après le second cut; répéter en décalant le second cut de +1 tick (continuation libre de chaque histoire individuelle). Régénération 6, entrée y_bit=0, bruit endogène et boucle interne originaux, même horloge et même état RNG pour les quatre trajectoires, masques vivants identiques et stables pendant la fenêtre. La seconde impulsion est une intervention directe sur l'entrée de la cellule, pas un bouton A.

Comparer A (L libre), B (P libre), C (L stimulé), D (P stimulé). L'observable de contraste est ||(X_C-X_A)-(X_D-X_B)||_1, où X est le vecteur des 16 signaux. Comparer aussi la projection analytique de p10_render en mode normal (tuiles, arêtes, palettes, halo, bit moteur). Les compteurs de divergence portent sur 65 échantillons, de k=0 à k=64 inclus. Les cas à projection de base différente ne sont pas des révélations d'une trace cachée.

## Résultat

| Bras | Même projection A/B toute la fenêtre | Parmi ceux-ci, projection C/D différente après le geste |
|---|---:|---:|
| F | 7/8 | 7/7 |
| M | 3/8 | 3/3 |

Mêmes ensembles aux deux décalages. Pour F, premières divergences à k=2–5 et contraste maximal sur k=1–8 de 3 à 11 unités; à +257 il reste de 3 à 11. Les divergences peuvent n'occuper que quelques ticks. Il n'y a pas de nouvelle mort pendant les 64 ticks observés. Chez M, la perte artificielle s'est elle-même stabilisée avant le second cut : ce résultat n'est donc ni une propriété exclusive de la famine, ni une preuve de résilience supérieure.

### Fixture minimale : graine 0xD07E0003, F, site 5 deux fois, attente 256

| k (après seconde intervention) | X5 A | X5 B | X5 C | X5 D | tuiles C/D |
|---:|---:|---:|---:|---:|---|
| 0 | 68 | 64 | 68 | 64 | 3/3 |
| 4 | 68 | 64 | 64 | 62 | 3/2 |
| 18 | 68 | 64 | 64 | 63 | 3/2 |
| 19 | 68 | 64 | 64 | 63 | 3/2 |

Le mode normal analytique est égal entre A et B pendant toute la fenêtre. La différence de signal à k=4 ne vaut que deux unités, mais franchit le seuil de quantification 64. Les trois divergences C/D sont aux ticks 4, 18 et 19. En mode diagnostic, l'état peut déjà se distinguer avant le geste. Ni l'audio, ni le framebuffer, ni la perception humaine ne sont ici mesurés.

Variante spatiale exploratoire sur ce seul cas à +256 : seconde intervention aux sites 6 et 7 également révélatrice; sites 9, 10 et 11 de l'autre segment vivant (masque 0x0EE0), aucune divergence projetée et contraste de réponse X nul sur la fenêtre. Cela indique une trace localement accessible dans cette fixture, pas une loi générale.

## Reproduction et suite

Depuis la racine du dépôt avec GCC et Python :

```sh
python experiments/d1_ecologie.py pilot
python experiments/d1_second_probe.py pilot/run1.csv second_probe
```

[summary.csv](data/d1_second_probe/summary.csv) couvre toutes les paires et la variante spatiale. [fixture_seed3.csv](data/d1_second_probe/fixture_seed3.csv) donne les quatre trajectoires du cas minimal aux deux décalages et aux 65 échantillons; payload complet aux ticks 0, 4, 18 et 19. [parity.json](data/d1_second_probe/parity.json) conserve les empreintes; chaque replay C99 a été exécuté deux fois identiquement, chaque bande d'entrées, chaque horloge et chaque budget de ressources vérifiés; le chemin libre décalé à +257 recoupe exactement la continuation +256. Le runner réutilise les fonctions source de PASS 10 et l'ordre du pilote, sans exécuter la ROM.

**Prochaine validation** : ROM PASS 10 + symboles de compilation + PyBoy (non disponibles sur la machine de ce run). Rejouer les quatre états à k=0 en injectant l'entrée directe au même point de boucle, comparer le payload après prédicteur et les captures de chaque rendu pendant 64 ticks, notamment k=4,18,19. Puis vérifier séparément une action LEFT/RIGHT avec le curseur prépositionné sur site 5 : ce curseur n'est pas sérialisé par le payload, et le geste déplace aussi le curseur. Contrôler le cadenceur VBlank, le mode normal et l'absence de sauvegarde ou de mutation de la ROM. Ne pas annoncer une différence perceptible avant observation réelle; le test n'a pas touché une sauvegarde personnelle.

Le contrôle du calendrier des pertes cellulaires reste un chantier causal distinct (M forcé au cut n'a pas eu le même temps de relaxation que F). Un lot de nouvelles graines devra être réservé et ses critères fixés avant mesure pour qualifier la reproductibilité hors de ces huit cas.

**Direction de jeu :** au lieu de créer une jauge de mémoire, tester si le joueur peut découvrir la différence par une interaction. Garder la mortalité et l'absence de retour garanti. Ce n'est pas encore la capacité de l'organisme à reconnaître le joueur.

### Complément du 31 décembre 2026

[Validation ROM de la fixture seed 3](D1_ROM_DEUX_GESTES.md) : parité complète du payload et des entrées sous PyBoy 2.9.0, y compris deux gestes RIGHT successifs. Les divergences prédites sont bien présentes dans les pixels du framebuffer, mais limitées à 6–12 pixels pendant quelques ticks. Pas de preuve de perception humaine ou de validation physique. Le reste de la cohorte n'a pas fait l'objet de cette validation ROM.
