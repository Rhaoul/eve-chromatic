# PASS 01 — Diagnostic Game Boy Color du témoin E0

Le 10 décembre 2026, le témoin E0 compilé pour SM83 a reproduit dans PyBoy les 432 octets de référence native. Sur 204 ticks interactifs, la ROM tient une cadence de 9,955 ticks/s en vitesse normale. L'essai porte sur une Game Boy Color émulée. La Chromatic physique reste à vérifier.

## Ce que montre le diagnostic

La cible lie directement `core/eve.c` des fondations `0bcbb29`. Au démarrage, elle demande la vitesse normale et exécute la suite de parité. Elle réinitialise ensuite l'état et les entrées avant d'accepter les boutons. Un front montant de A, échantillonné à chaque VBlank, envoie 128 sur la cellule 0 au prochain tick et zéro ailleurs. Plusieurs fronts dans le même intervalle donnent une seule impulsion. Un maintien ne la répète pas.

L'écran représente les cellules 0 à 15 de gauche à droite. La ligne supérieure montre le signal, la ligne inférieure la charge. La hauteur au-dessus du trait de base vaut `valeur >> 5` (0 à 7 pixels). Le rendu transfère 32 identifiants de tuiles par tick. La quantification peut masquer de petites variations, les mesures scientifiques utilisent les octets complets. [Source du diagnostic](../../platforms/gbc/main.c)

## Référence native et parité à reproduire

Les trois cas commencent avec 16 cellules nulles. Chaque case du tableau donne le numéro du pas, la cellule et l'amplitude. Le champ vaut zéro partout ailleurs. La suite capture les pas 1, 2, 8 et 28 après transition.

| Cas | Compteur initial | Entrées |
|---|---:|---|
| Silence | 0 | Champ nul aux 28 pas |
| Pilote | 0 | Au pas 1, cellule 0 à 128 |
| Spatial et rebouclage | 4 294 967 294 | Au pas 1, cellules 15 à 8, 0 à 17 et 7 à 12. Puis cellule 6 à 64 au pas 2, cellule 2 à 32 au pas 8, cellule 9 à 255 au pas 27. |

Chaque état occupe 36 octets canoniques. Les 16 couples (signal, charge) précèdent les 4 octets du compteur, de poids faible à poids fort. Le fichier contient les quatre états du silence, puis ceux du pilote, puis ceux du cas spatial. Dans le dernier cas, le compteur revient à zéro au pas 2. [Encodage et suite d'entrées](../../platforms/gbc/parity.c)

GCC 15.2.0 (Ubuntu WSL x86-64, GNU Make 4.4.1) et GCC 16.1.0 (MSYS2 UCRT64, x86-64) produisent les mêmes 432 octets en C99, avec `-O2 -Wall -Wextra -Werror -pedantic`. Un recalcul indépendant en arithmétique entière Python concorde aux douze points. Les quatre captures du deuxième cas concordent aussi avec les états de la trace locale du pilote. L'empreinte native SHA-256 est `8cb3997343b11da57df917b9bcc08963e1d7d95a40055cc07edcee5695f5109c`.

## Environnement et reproduction

Le premier essai sous Ubuntu WSL s'est arrêté sur `lcc: not found` (127). La compilation a ensuite abouti sous Windows x86-64 avec GNU Make MSYS2 et l'archive portable officielle GBDK-2020 4.6.0 Win64. Son SHA-256 `be247b674b81d990fdf50d1017c86c691833d80f539493b44c6b61af1ad21383` concorde avec le digest de la release. Le SDCC inclus s'identifie comme **4.6.2 #16705 (MINGW64)**. Ses avertissements C99 sur les structures anonymes et les constantes binaires proviennent des en-têtes et macros GBDK de l'adaptateur GBC. Le noyau et la suite de parité compilent en mode C99 sans diagnostic. [Archive GBDK](https://github.com/gbdk-2020/gbdk-2020/releases/tag/4.6.0) · [Recettes Make](../../platforms/gbc/gbc.mk)

Depuis la racine du dépôt, extraire l'archive de son hôte dans `build/gbc-sdk` pour obtenir le dossier `gbdk/bin`. Commandes pour un shell POSIX, dont MSYS2 sous Windows avec GCC et Python sur le PATH. Remplacer `python` par `python3` si nécessaire.

```sh
export GBDK_HOME=build/gbc-sdk/gbdk
"$GBDK_HOME/bin/sdcc" --version
make gbc gbc-reference CC=gcc
"$GBDK_HOME/bin/romusage" build/gbc/eve.noi -g
python -m pip install --only-binary=:all: --target build/gbc-emulator pyboy==2.9.0
export PYTHONPATH=build/gbc-emulator
python platforms/gbc/verify_emulator.py
make gbc-compare PYTHON=python
python platforms/gbc/stack_probe.py build/gbc/eve.gbc
```

Le test utilise PyBoy 2.9.0 (wheel Windows x86-64, CPython 3.12.9), sans interface graphique, en mode CGB à vitesse normale. L'assertion de parité extrait `_diagnostic_snapshots` une fois `_diagnostic_ready` à 1. Le dump `build/gbc-parity/emulator.bin` concorde octet par octet avec `native.bin`. La ROM `build/gbc/eve.gbc` a pour SHA-256 `ebc599e76ea8c802b6c5147be109def4a3c240e6e661ed5a5c349e5c8b33a8c0`. La map, les symboles et les listings sont générés à côté. [Émulateur utilisé](https://pypi.org/project/pyboy/2.9.0/) · [Vérification automatisée](../../platforms/gbc/verify_emulator.py)

## Mesures SM83

| Ressource | Mesure |
|---|---|
| ROM | 32 768 octets. L'en-tête déclare CGB seul, cartouche sans mapper ni RAM. Les sommes de contrôle d'en-tête et globale concordent. `romusage` attribue 2 240 octets à la banque 0. La banque 1 ne contient que le remplissage FF. |
| WRAM statique | La map donne 502 octets de données et 1 octet initialisé de C0A0 à C296 inclus. Ils comprennent 485 octets de diagnostic et 18 du runtime. Avec les 160 octets de l'OAM ombre en C000–C09F, l'application réserve 663 octets en WRAM basse et 19 octets séparés en HRAM. |
| Pile | SP initial E000. Profondeurs écrites observées en octets, depuis le démarrage du runtime (21), sur les trois cas silence (94), impulsion (92), spatial (94), puis initialisation écran (63) et boucle interactive (67). Le point bas DFA2 laisse 4 002 octets intacts en dessous dans la banque 1. |
| VRAM | 9 motifs de 16 octets chargés au démarrage. Sur chacun des 204 ticks, les 32 entrées de la carte de tuiles concordent avec les signaux et charges quantifiés. |

La sonde de pile remplit la mémoire libre sous SP au début de chaque phase, en deux exécutions séparées avec 55 puis AA hexadécimal. Les deux motifs donnent les mêmes profondeurs et la même empreinte canonique. Ils détectent les écritures et échantillonnent SP aux frontières de phase. Une réservation intermédiaire qui ne touche aucune case peut leur échapper. Même en cumulant les 663 octets de WRAM fixe et le maximum écrit observé de 94 octets, l'occupation mesurée reste dans le budget de 4 Kio. [Sonde et scénario de pile](../../platforms/gbc/stack_probe.py)

| Régime à l'entrée de la fonction | Appels noyau | `eve_step`, T-cycles | Appels rendu | `render`, T-cycles |
|---|---:|---:|---:|---:|
| Silence | 101 | 40 728 | 101 | 16 096 |
| Transitoire après impulsion | 28 | 40 808–42 008 | 27 | 16 064–16 448 |
| Verrouillage complet | 75 | 42 008 | 76 | 16 160–16 192 |

L'émulateur a relevé 203 intervalles consécutifs de 6 trames, soit 85 532 848 T-cycles et **9,95458 ticks/s**. Chaque intervalle mesure 421 308 à 421 380 T-cycles. A a été maintenu pendant quatre ticks puis relâché et pressé de nouveau. Seuls les ticks 102 et 203 ont reçu le champ de 128 attendu. Le second appui arrive dans l'état verrouillé.

Le profil compte les T-cycles de l'entrée jusqu'à la fin du RET de chaque fonction, hors CALL de l'appelant. Aucun VBlank n'a interrompu ces appels. Le classement du rendu utilise l'état après le tick, d'où les effectifs différents pour le premier rendu saturé. Le maximum du noyau correspond à 10,02 ms au débit nominal de 4 194 304 T-cycles/s, soit environ 60 % des 70 224 T-cycles d'une trame. La cadence, les cycles et la pile dépendent de ce binaire et des chemins exercés. La vérification visuelle automatisée porte sur la carte de tuiles en VRAM. [Chronométrage vidéo](https://mgba-emu.github.io/gbdoc/) · [Interprétation de romusage](https://gbdk.org/docs/api/docs_toolchain.html)
