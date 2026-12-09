# PASS 01 — Reproduction native du pilote et tests du témoin

Le 10 décembre 2026, une reconstruction du témoin a reproduit la trace locale du pilote, octet pour octet. Au tick 18, les seize signaux atteignent 255. Au tick 28, les seize charges atteignent aussi 255. L'impulsion unique et le silence qui suit sont les conditions de cette observation.

## Code, entrées et reproduction

La branche de fondation était à `0bcbb2971873c26eb7bd6117a5da57f101581130`. Les fichiers du noyau, son en-tête, la démo, les tests et le Makefile étaient identiques à ceux de la référence du pilote `05cf02311bd1e499f3ff89256c3e4bed84f6c1f4`. La vérification a précédé l'extension des tests.

```sh
git diff --exit-code 05cf02311bd1e499f3ff89256c3e4bed84f6c1f4 0bcbb2971873c26eb7bd6117a5da57f101581130 -- core/eve.c core/eve.h platforms/native/demo.c tests/test_eve.c Makefile
make -B test
make sanitize
make -sB demo > build/pilot_00_replay.csv
sha256sum build/pilot_00_replay.csv
```

Le runner historique initialise les 16 cellules à zéro et fournit 128 à la cellule 0 au premier tick. Les autres entrées valent zéro sur les 128 ticks. Il n'y a pas de tirage ni de graine. Le fichier produit contient l'en-tête et 2 048 lignes de cellules, soit 31 191 octets avec des fins de ligne LF. SHA-256 obtenu sous Linux `78779b6c40e2735a79e66a9cec97ccbdf99bd83faa8801a75a880b318a2ef2f0`. Sur cette copie de travail, `cmp build/pilot_00_replay.csv trace.csv` a réussi. Le fichier local préexistant a été conservé.

| Tick | Somme des signaux | Maximum |
|---:|---:|---:|
| 1 | 124 | 124 |
| 2 | 173 | 58 |
| 3 | 237 | 81 |
| 8 | 1 231 | 243 |
| 16 | 3 672 | 255 |
| 32 | 4 080 | 255 |
| 64 | 4 080 | 255 |
| 128 | 4 080 | 255 |

Les huit points de mesure et les deux premiers ticks de saturation concordent avec le [rapport pilote](E0_PILOT_00.md).

## Tests des transitions

Les tests historiques puis la suite étendue ont réussi sous Linux x86_64, noyau WSL2 6.18.58.1, GCC Ubuntu 15.2.0-16ubuntu1 et GNU Make 4.4.1. La cible `test` compile en C99 avec `-O2 -Wall -Wextra -Werror -pedantic`. La cible `sanitize` a exécuté les tests avec AddressSanitizer et UndefinedBehaviorSanitizer sans diagnostic. La démo reconstruite après l'extension des tests conserve le même SHA-256.

| Contrôle | Critère vérifié |
|---|---|
| Repos | Après initialisation d'une structure préremplie, chaque cellule reste à zéro pendant 128 ticks. Un champ nul et un pointeur NULL donnent le même état. |
| Bornes | 15 cas tabulés vérifient les deux écrêtages, la dissipation de la charge, les divisions entières et le cumul maximal d'un signal, de deux voisins et d'une entrée à 255. |
| Propagation synchrone | Une impulsion isolée donne les valeurs attendues de signal et de charge pour les 16 cellules aux trois premiers ticks, de part et d'autre de la jonction 15–0. |
| Symétrie de l'anneau | Les 16 rotations d'un état hétérogène et de ses entrées produisent, à chacun des huit pas vérifiés, la rotation de l'état attendu. |
| Intégrité de l'entrée | Les 16 octets du champ d'entrée sont comparés avant et après l'appel sur chaque essai de rotation. |
| Saturation | À partir de l'état saturé uniforme, seize pas alternant silence et champ spatial positif ou nul conservent les 32 valeurs. |
| Rebouclement | Le compteur passe par 4 294 967 295, 0 puis 1 pendant la propagation d'une impulsion. Les cellules suivent la même trajectoire qu'avec un compteur initial nul. |
| Déterminisme | Deux copies recevant le même champ variable restent égales pendant 10 000 ticks. |

Une seconde compilation sous Windows x86_64, GCC 16.1.0 Rev5 du projet MSYS2 UCRT64, a également exécuté la suite étendue.

```sh
gcc -std=c99 -O2 -pedantic -Wall -Wextra -Werror -Icore core/eve.c tests/test_eve.c -o build/test_eve_win64.exe
./build/test_eve_win64.exe
```

## Taille et portée

Les deux compilateurs natifs donnent `sizeof(EveCell) == 2` et `sizeof(EveState) == 36` octets. Sous Linux, la commande suivante a produit une estimation statique de pile par fonction de 8 octets pour `eve_init` et de 64 octets pour `eve_step`. Cette estimation dépend de l'ABI x86_64, de l'optimisation et du compilateur. Les mesures de la pile complète, des cycles et de la mémoire sur SM83 relèvent du diagnostic GBC.

```sh
cc -std=c99 -O2 -Wall -Wextra -Werror -pedantic -Icore -fstack-usage -c core/eve.c -o build/native_stack.o
cat build/native_stack.su
```
