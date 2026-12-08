# EVE — Chromatic Organism

*Emergent cybernetic life in an 8-bit habitat.*

> Ne pas programmer directement le comportement de l'organisme, mais programmer les conditions qui permettent à son comportement d'émerger.

EVE est un projet de jeu expérimental et de recherche en vie artificielle, destiné à la ModRetro Chromatic classique (compatibilité Game Boy Color), en C99. Le joueur découvre un organisme singulier dont l'histoire peut transformer son organisation. À terme, l'organisme pourrait distinguer une source interactive de son environnement sans recevoir d'étiquette « joueur ».

**État : E0 / Genesis — prototype témoin.** Le noyau actuel est un anneau déterministe de 16 cellules. Il propage des signaux et accumule/dissipe une charge réfractaire. Il ne possède encore ni métabolisme, ni apprentissage, ni mémoire persistante, ni autonomie démontrée. Aucune ROM n'est fournie à ce stade.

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

## Documents de référence

- [Manifeste](docs/MANIFESTE.md) : axiomes et identité du jeu.
- [Architecture et habitat](docs/ARCHITECTURE.md) : contraintes, frontières et héritage.
- [Protocoles et feuille de route](docs/EXPERIMENTS.md) : E0 à E6, contrôles et critères.
- [Mission Codex PASS 01](missions/PASS_01_GENESIS.md) : prochaine itération concrète.
- [Journal](docs/JOURNAL.md) : état des preuves et décisions.
- [AGENTS.md](AGENTS.md) : règles de travail pour agents et contributeurs.

Aucun service externe, aucune édition Codex de la console, aucun firmware alternatif ne doit être nécessaire à l'exécution de la future ROM standard. Le moyen de transfert et la sauvegarde physique restent à valider.

Une ROM commune. Une mémoire singulière. Une relation dont l'histoire n'est pas écrite à l'avance.
