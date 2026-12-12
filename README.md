# EVE — Chromatic Organism

*Emergent cybernetic life in an 8-bit habitat.*

> Ne pas programmer directement le comportement de l'organisme, mais programmer les conditions qui permettent à son comportement d'émerger.

EVE est un projet de jeu expérimental et de recherche en vie artificielle, destiné à la ModRetro Chromatic classique (compatibilité Game Boy Color), en C99. Le joueur découvre un organisme singulier dont l'histoire peut transformer son organisation. À terme, l'organisme pourrait distinguer une source interactive de son environnement sans recevoir d'étiquette « joueur ».

**État : E0 / Genesis — prototype témoin.** Le noyau actuel est un anneau déterministe de 16 cellules. Il propage des signaux et accumule puis dissipe une charge réfractaire. PASS 01 mesure son verrouillage et compare cinq variantes sous les mêmes entrées. [Rapport PASS 01](docs/reports/PASS_01_GENESIS.md)

## Démarrage (PC)

Sur Linux ou un environnement Make + compilateur C99 :
```sh
make test
make sanitize
make demo
```

Le dernier produit un CSV de traces sur stdout (la compilation peut afficher ses commandes). Pour un CSV seul après compilation : `./build/eve_demo > trace.csv`.

Sur Windows avec GCC ou Clang, on peut compiler directement :
```sh
gcc -std=c99 -Wall -Wextra -Werror -pedantic -Icore core/eve.c tests/test_eve.c -o test_eve.exe
./test_eve.exe
```

## Rejouer PASS 01

```sh
make verify-pass01
./build/eve_runner control pulse 1 128 128 > build/pilot_00_runner.csv
```

`make verify-pass01` requiert Python 3 et compare la campagne et les recensements aux données du dépôt. Le diagnostic utilise `make gbc` avec GBDK-2020. Les commandes de construction, la comparaison canonique et les mesures sur cible figurent dans le [rapport Game Boy Color](docs/reports/PASS_01_GBC.md).

## Documents de référence

- [Manifeste](docs/MANIFESTE.md) : axiomes et identité du jeu.
- [Architecture et habitat](docs/ARCHITECTURE.md) : contraintes, frontières et héritage.
- [Protocoles et feuille de route](docs/EXPERIMENTS.md) : E0 à E6, contrôles et critères.
- [Mission Codex PASS 01](missions/PASS_01_GENESIS.md) : caractérisation E0 et diagnostic GBC (livrée).
- [Banc E5 — La Chambre d’écho](missions/E5_CHAMBRE_ECHO.md) : instrumentation de contingence et mesures SM83 en banc isolé (hors noyau).
- [Journal](docs/JOURNAL.md) : état des preuves et décisions.
- [AGENTS.md](AGENTS.md) : règles de travail pour agents et contributeurs.

Aucun service externe, aucune édition Codex de la console, aucun firmware alternatif ne doit être nécessaire à l'exécution de la future ROM standard. Le moyen de transfert et la sauvegarde physique restent à valider.

Une ROM commune. Une mémoire singulière. Une relation dont l'histoire n'est pas écrite à l'avance.
