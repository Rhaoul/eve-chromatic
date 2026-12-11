# E5 — Une décision C99 répartie sur 256 ticks

## Plan avant mesure

Reprendre l’[essai fixe](E5_FENETRE_3072.md#parité-du-c99-et-mesure-sm83) au commit `fc3ed1c`. Conserver la graine 1 473, la copie faible au délai 6, les 4 096 mises à jour d’apprentissage, les 256 réponses d’évaluation, les seuils et le format canonique. Le banc fractionne l’apprentissage en 256 appels de 16 mises à jour. Le premier initialise les tables et le dernier choisit le délai et décide de l’abstention. L’état d’apprentissage persiste entre appels.

- Comparer chaque sortie de tranche C99 native à l’état JavaScript au tick d’apprentissage correspondant. Comparer aussi la décision et chaque somme d’évaluation avec le même encodage. En émulation, vérifier les états de tranche et la décision finale.
- En mode CGB à vitesse normale, lancer une tranche toutes les six trames sur un binaire de banc indépendant. Garder les interruptions VBlank actives. Mesurer chaque coût de l’entrée de la fonction au retour à l’appelant et la latence du premier appel à la décision et à sa publication. Consigner les intervalles réels entre appels et le pire coût sur les 256 tranches. Comparer au budget de six trames, soit 421 344 T-cycles, et préciser les travaux hors mesure.

Ce résultat porte sur un seul cas et un ordonnancement de banc. Les entrées restent en ROM de banc. Le noyau et la ROM E0 restent indépendants de ce travail.

## Résultats

Plan fixé dans `37c56ce8ffc9af04f109bf07ab90635a4790d048`. Le C99 natif (GCC MSYS2 16.1.0, options strictes) et le JavaScript (Node.js 24.18.0) produisent les mêmes **19 970 octets**. Après chaque tranche, la comparaison porte sur les 34 probabilités en octets et les neuf sommes d’erreur entières en ordre petit-boutiste. Les deux versions choisissent le délai 6 et s’abstiennent. Les deux sommes d’erreur cumulées concordent après chacun des 256 ticks d’évaluation. La trace C99 non fractionnée précédente reste identique octet pour octet.

La ROM de banc séparée est compilée avec GBDK-2020 4.6.0 et SDCC 4.6.2. PyBoy 2.9.0 en mode CGB à vitesse normale retrouve **les 256 états après tranche** et les 72 octets finaux, décision comprise. Une interruption VBlank fait avancer un compteur de trames. Le planificateur utilise ce compteur pour conserver le pas de six trames même quand une tranche occupe une partie du créneau. Aucun intervalle n’a dépassé six VBlank. Les 255 intervalles entre entrées vont de 421 344 à 421 404 T-cycles, selon la phase de retour de l’interruption.

| Mesure en émulation | Résultat |
|---|---:|
| Coût d’une tranche, retour compris | 337 232 à **343 824 T-cycles** |
| Pire tranche, la 256e, avec choix et abstention | **81,97 ms**, 81,60 % des six trames |
| Somme des coûts des 256 tranches, hors attente | 86 524 620 T-cycles, **20,63 s** |
| Latence du premier appel au retour de la dernière tranche | 107 786 604 T-cycles, **25,698 s** |
| Latence du premier appel à la publication du résultat | 107 835 348 T-cycles, **25,710 s** |
| Dernier tick, de l’entrée de la tranche à la publication | 392 568 T-cycles, **93,60 ms** |
| Pile écrite depuis le sommet initial | 46 octets |
| Carte de liens | 2 757 octets utilisés en ROM banque 0 et 166 octets en WRAM fixe, hors 160 octets d’OAM ombre |

Le budget nominal de six trames est de 421 344 T-cycles, soit 100,46 ms à 4 194 304 T-cycles/s. Le dernier tick conserve 28 776 T-cycles de ce budget après la publication de la capture. Les appels bornent la durée d’un bloc de calcul. La décision complète arrive plus tard que dans le [banc monolithique](E5_FENETRE_3072.md#parité-du-c99-et-mesure-sm83), car le planificateur attend la prochaine échéance entre les tranches. Le temps CPU cumulé augmente aussi légèrement. L’essai couvre une seule bande compilée en ROM, sans acquisition en direct ni rendu. Le maximum observé décrit ces 256 tranches et ne constitue pas une borne pour toutes les entrées ou une validation de coexistence avec E0.

**Instrumentation.** La sonde identifie l’adresse de retour dans la pile à l’entrée de `e5_slice` et compare les données en WRAM au retour, sans ajouter d’encodage ROM par tranche. Les interruptions survenues pendant une tranche sont incluses. La fin de publication est mesurée à l’instruction qui suit l’écriture de l’indicateur de disponibilité. Les deux sentinelles de pile `55` et `AA` donnent les mêmes mesures. Le fichier contient toutes les durées, tous les intervalles et les empreintes des binaires. [Trace de mesure](data/e5-delay/sliced_probe.json)

## Reproduction

```sh
node experiments/e5_fixed_fixture.js build/e5-fixed
gcc -std=c99 -O2 -Wall -Wextra -Werror -pedantic -DE5_SLICED -Ibuild/e5-fixed experiments/e5_fixed_bench.c -o build/e5-fixed/native-sliced
./build/e5-fixed/native-sliced build/e5-fixed/c-sliced.bin
cmp build/e5-fixed/js-sliced.bin build/e5-fixed/c-sliced.bin
lcc -msm83:gb -debug -Wl-m -Wm-yS -Wm-yC -Wm-yo2 -Wm-yt0 -Wf--std-c99 -DE5_GBC -DE5_SLICED -Ibuild/e5-fixed -o build/e5-fixed/e5-sliced.gbc experiments/e5_fixed_bench.c
python experiments/e5_sliced_probe.py build/e5-fixed/e5-sliced.gbc build/e5-fixed/js-sliced.bin build/e5-fixed/sliced-probe.json
cmp build/e5-fixed/sliced-probe.json docs/reports/data/e5-delay/sliced_probe.json
```

Le SHA-256 de la trace JS et C99 fractionnée est `106a8e5eaa3c2d2f5d370ca88d3a22f5e51174fc5d388d22991a7d7568fba027`. Celui du binaire pris en mesure est `ca9f2ade916ef404123c16170fa711bbeab29b33f3264a93ec3460ea54d4127f`. [C99](../../experiments/e5_fixed_bench.c) · [Sonde PyBoy](../../experiments/e5_sliced_probe.py)
