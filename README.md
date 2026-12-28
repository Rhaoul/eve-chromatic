# EVE — Chromatic Organism

*Emergent cybernetic life in an 8-bit habitat.*

> Ne pas programmer directement le comportement de l'organisme, mais programmer les conditions qui permettent à son comportement d'émerger.

EVE est un projet de jeu expérimental et de recherche en vie artificielle, destiné à la ModRetro Chromatic classique (compatibilité Game Boy Color), en C99. Le joueur découvre un organisme singulier dont l'histoire peut transformer son organisation. À terme, l'organisme pourrait distinguer une source interactive de son environnement sans recevoir d'étiquette « joueur ».

**État : feuille de route E0–E6 validée en C99 natif et en émulation SM83 (PyBoy 2.9.0) — validation matérielle sur console Chromatic et cartouche de développement encore en attente.** Le témoin d'origine `core/eve.c` (E0) reste inchangé pour préserver la reproductibilité de PASS 01 ; les étapes E1 à E6 ont été conduites par campagnes pré-enregistrées avec parité bit à bit C99 / Python / SM83, contrôles, ablations et résultats négatifs conservés.

## État des passes (E0–E6)

| Étape | Passe & rapports | Résultat vérifié (natif & émulation SM83) |
|---|---|---|
| **E0 Genesis** | [PASS 01](docs/reports/PASS_01_GENESIS.md) · [PASS 01 GBC](docs/reports/PASS_01_GBC.md) · [PASS 01b](docs/reports/PASS_01B_INHIBITION.md) | Témoin 16 cellules caractérisé (verrou dès amplitude 44) ; frontière d'inhibition `k = 3 → 4` sur 280 trajectoires ; parité SM83 432 o. |
| **E1 Metabolism** | [PASS 02](docs/reports/PASS_02_METABOLISM.md) · [PASS 02b](docs/reports/PASS_02B_METABOLISM.md) · [PASS 02b GBC](docs/reports/PASS_02B_GBC.md) | Résultat négatif initial (emballement `1,5x`), puis homéostasie bornée à gain sous-critique et conservation exacte (8/8 `random-shock` vs 0/8 contrôle) ; parité SM83 816 o (`68k` T-cycles). |
| **E2 Mycelium** | [PASS 03](docs/reports/PASS_03_MYCELIUM.md) · [PASS 03 GBC](docs/reports/PASS_03_GBC.md) | Plasticité locale conservatrice `w_L + w_R = 64` (64 o/anneau), différenciation structurale et première ROM interactive en tuiles (`make gbc-e2`, 4 palettes CGB). |
| **E3 Memory** | [PASS 04](docs/reports/PASS_04_MEMORY.md) | Rétention structurale `w_L` (`88–100 %` après silence/famine/bruit) et mise en évidence d'une mémoire métabolique lente `e_i` + limite du rappel brut sous bruit. |
| **E4 Individuation** | [PASS 05](docs/reports/PASS_05_INDIVIDUATION.md) | 4 environnements stochastiques appariés (128 impulsions, 256 ticks de silence) : `sep_ratio = 2,6724` (`p = 0,000999`) et `32/32` LOO-1NN comportemental sur `D_rel` (vs `1,0313` / `13/32` en `frozen`). |
| **E5 Symbiosis** | [Chambre d'écho](missions/E5_CHAMBRE_ECHO.md) · [PASS 06](docs/reports/PASS_06_SYMBIOSIS.md) | Contrôle de rejeu exact couplé au canal moteur réel de l'anneau (`64/64` sélections `ℓ* = 3`, contraste `+0,0672`) ; coexistence SM83 complète (`eve_e5.gbc`, `38,9 %` de 6 trames à `9,955` ticks/s). |
| **E6 Embodiment** | [PASS 07](docs/reports/PASS_07_EMBODIMENT.md) | ROM MBC5 + 8 Kio SRAM (`make gbc-e6`, `6 412` o ROM banque 0, `637` o WRAM+pile), format `"EVE1"` + CRC-16 + double slot ping-pong : `176/176` coupures simulées et 3 sessions `.sav` validées sous PyBoy. |
| **PASS 08 (Boucle fermée)** | [PASS 08](docs/reports/PASS_08_CLOSED_LOOP.md) | Oubli EWMA 16 bits + abstention (`0,00 %` faux verrouillages sur 4 contrôles) + rétroaction motrice cellule `8` (`C_x8 = +1,9104`, `p = 0,000999`, réadaptation `59/64` en bascule/reconnexion) ; cible isolée SM83 `make gbc-p08` (`42,69 %` de 6 trames, `470` o WRAM+pile). |
| **PASS 09 (Expression Chromatic)** | [PASS 09](docs/reports/PASS_09_EXPRESSION.md) | Projection lecture seule en anneau CGB (bascule `SELECT`) + synthèse APU 8-bit 4 canaux (`CH1` moteur/`omega`, `CH2` `w_L`/`e`, `CH3` Wave RAM `x[0..15]`, `CH4` `r`, mute `B`) : parité `144` o invariante, signatures VRAM/APU/PCM distinctes (`reactive` / `replay` / `famine`), `make gbc-p09` (`52,20 %` de 6 trames, `[6, 6]` trames, `480` o WRAM+pile). |
| **PASS 10 (ROM unifiée v2)** | [PASS 10](docs/reports/PASS_10_UNIFIED.md) | ROM candidate **MBC5 + 8 Kio SRAM (`"EVE1"` v2, `148` o)** réunissant boucle fermée PASS 08 + APU harmonique pentatonique 4 canaux + repère `em_t` + latch joypad VBlank : `162/162` coupures natives, 3 sessions `.sav` PyBoy, appui court 2 trames capturé, `make gbc-p10` (`8 705` o ROM, `620` o WRAM+pile max, `50,51 %` de 6 trames). |

## Démarrage et vérifications (PC)

Sur Linux/MSYS2 avec GNU Make, un compilateur C99 et Python 3 :
```sh
make test
make test-storage
make sanitize
make verify-pass01 verify-pass01b verify-pass02 verify-pass02b verify-pass03 verify-pass04 verify-pass05 verify-pass06 verify-pass08
```

Sur Windows avec GCC ou Clang sans Make :
```sh
gcc -std=c99 -O2 -Wall -Wextra -Werror -pedantic -Icore core/eve.c tests/test_eve.c -o build/test_eve.exe
./build/test_eve.exe
gcc -std=c99 -O2 -Wall -Wextra -Werror -pedantic -Iplatforms/gbc platforms/gbc/storage.c tests/test_storage.c -o build/test_storage.exe
./build/test_storage.exe
```

## ROMs Game Boy Color (GBDK-2020)

Avec GBDK-2020 (`GBDK_HOME`) et PyBoy 2.9.0 :
```sh
make gbc      # ROM diagnostic témoin E0 (PASS 01)
make gbc-e2   # ROM interactive E2 en tuiles (4 palettes CGB)
make gbc-e5   # ROM coexistence E2/E4 + prédicteur E5 temps réel
make gbc-e6   # ROM candidate MBC5 + 8 Kio SRAM avec sauvegarde START (PASS 07)
make gbc-p08  # ROM isolée boucle fermée E5 → canal moteur + oubli/abstention (PASS 08)
make gbc-p09  # ROM isolée expression Chromatic : anneau tuiles + APU 4 canaux (PASS 09)
make gbc-p10  # ROM unifiée candidate MBC5+SRAM v2 + APU harmonique + latch VBlank (PASS 10)
```

## Documents de référence

- [P4 · Croisement de E4 et Q5 sur J](docs/reports/P4_J_E4_Q5.md). À état fixé, passer de 175 à 176 supprime la bascule et les 30 écarts de X8 pour Q5 = 66. À Q5 = 67, X8 reste inchangé.

- [P4 · Les 16 combinaisons à E4 = 176 sur J](docs/reports/P4_J_176_GRID.md). Passer Q5 de 66 à 67 rétablit le bit à 1491 et les 30 écarts de X8 dans les huit comparaisons à reste fixé.

- [P4 · Échange de E4 après 1146 sur J](docs/reports/P4_J_E4_1146.md). Abaisser E4 supprime la bascule à 1491. La relever seule ne la recrée pas. Les deux échanges reproduisent X8 du témoin 161.

- [P4 · Échange de X4 après 1142 sur J](docs/reports/P4_J_X4_1142.md). Le silence, l’absorption et Q5 suivent le donneur. X8 suit le receveur sur les 502 ticks.

- [P4 · Première divergence entre E4 = 161 et 162](docs/reports/P4_J_161_162.md). À 1142, la division entière de 167 et 168 par huit sépare X4. La première charge différente est Q5 à 1146.

- [P4 · Frontière énergétique de J](docs/reports/P4_J_E4_1491.md). À 1491, le bit bascule entre E4 = 161 et 162. Les niveaux 167 et 168 produisent 14 écarts précoces de X8 sans changer le bit.

- [P4 · Croisement X4, Q4 et E4 sur J](docs/reports/P4_J_XQE_1139.md). Ajouter Q4 à X4 supprime la bascule à 1491 en 6 → 7. En 7 → 6, il faut aussi E4.

- [P4 · Échange de X4 après 1139](docs/reports/P4_X4_1139.md). Transfert complet aux voisins à 1140, partiel en X8 à 1491. Les deux échanges font franchir le seuil à J.

- [P4 · Six ou sept ticks à 255](docs/reports/P4_Q34_1139.md). Les effets des charges initiales changent dès 1140. Le passage de Q4 seule à Q3 seule apparaît en X3 à 1153 et en X8 à 1478.

- [P4 · Q3 et Q4 sur 160 stimulations](docs/reports/P4_Q34_GRID.md). Parmi les 57 séparations de X8, Q4 suffit dans 22 cas, Q3 dans 21. Sept des 103 égalités masquent un effet révélé par le croisement.

- [P4 · Croisement de Q3 et Q4](docs/reports/P4_Q34_1491.md). Avec une impulsion de 4 à 1133, Q4 seule transfère les 30 écarts de X8 dans les deux sens sur la paire étudiée.

- [P4 · Stimulation commune de 4 après 1132](docs/reports/P4_CELL4_1133.md). Sur une paire, 57/160 essais séparent X8 et 45 séparent le bit à 1491. Le témoin reste égal en 8.

- [P4 · Suivi des doubles échanges à 1132](docs/reports/P4_LATE_1132.md). À X5 initial 70, les deux anneaux restent distincts pendant 467 ticks avec le même signal en 8.

- [P4 · Les 34 écarts tardifs](docs/reports/P4_LATE_770.md). Après 665, E5 + Q5 et E5 + Q6 transfèrent toute la série de X8 jusqu’à 770 dans les deux sens.

- [P4 · Trace tardive après 665](docs/reports/P4_LATE_665.md). L’énergie de 5 avec la charge de 5 ou de 6 transfère l’écart de 709 dans les deux sens.

- [P4 · X5 après 626](docs/reports/P4_X5_626.md). X8 suit le donneur aux 15 premiers écarts et le receveur aux 34 suivants.

- [P4 · Énergie de 5 après 625](docs/reports/P4_ENERGY_625.md). Après treize ticks de stimulation, cet octet seul distingue les copies. Son échange transfère les trajectoires de X5 et X8 jusqu’à 1132.

- [P4 · Stimulation de 5 dès 613](docs/reports/P4_DURATION_613.md). La trace du milieu modifie l’absorption dès dix ticks de stimulation et atteint X8 dès treize ticks, sans écart du bit.

- [P4 · Stimulation commune de 5](docs/reports/P4_POOL_612.md). La trace du milieu dure jusqu’à 44 ticks supplémentaires dans la grille principale sans réactiver de différence dans l’anneau.

- [P4 · Suivi sur 512 ticks](docs/reports/P4_FOLLOW_601.md). Après l’échange de X7, les états rejoignent le donneur à 604 ou 621. Un seul sens produit un écart de réponse à 605.

- [P4 · X7 après 600](docs/reports/P4_X7_600.md). À 601, la réponse de 8 suit le donneur dans les deux sens tandis que X5 et X6 suivent le receveur.

- [P4 · X6 après 599](docs/reports/P4_X6_599.md). X6 est le seul octet différent entre les deux états libres étudiés. Son échange inverse la réponse à 601.

- [P4 · X6 × X8 après 598](docs/reports/P4_X6_X8_598.md). À X7 = 83, seul le couple (71, 42) rétablit la réponse à 601 parmi les quatre couples testés.

- [P4 · Rétablissement de X7 à 83 après 598](docs/reports/P4_X7_598.md). La réponse à 601 est retrouvée après +1, mais reste nulle après −1.

- [P4 · Transition 596 → 597](docs/reports/P4_RELAY_597.md). Deux signaux permettent le même transfert à 596. Une unité réintroduite au premier rang après 597 ne suffit plus.

- [P4 · Croisements de 594 à 599](docs/reports/P4_CROSS_601.md). Pour transférer la réponse à 601, le minimum passe de deux à trois champs par côté de 596 à 598.

- [P4 · De 601 à 576](docs/reports/P4_CHAIN_601.md). À état identique de 8 jusqu’à 600, la charge de 6 ou 10 transmet l’écart aux coupes 580–592 quand un seul côté diffère.

- [P4 · Signal et charge de 7 et 9](docs/reports/P4_FIRST_FIELDS_576.md). Sur quatre paires, cinq champs transfèrent réciproquement la réponse de signal sur 512 ticks. Deux charges suffisent pour le bit.

- [P4, charge de 8 et voisins à 576](docs/reports/P4_NEIGHBOURS_576.md). Les deux voisins transfèrent la réponse du signal à 580. La charge et un voisin suffisent pour le bit à 592.

- [P4, charge et réserve de 8 à 576](docs/reports/P4_LOCAL_576.md). La charge de B supprime la réponse de A à 592. L’échange inverse échoue dans les quatre paires, même en ajoutant la réserve.

- [P4, trace silencieuse et réactivation](docs/reports/P4_LATENT.md). Une impulsion de +4 en cellule 8 révèle à 518 une différence qui apparaît à 529 sans sonde dans quatre des vingt paires.

- [P4, croisement du deuxième rang](docs/reports/P4_SECOND_FIELDS.md) et [réunion des états](docs/reports/P4_FIELD_REUNION.md). Aux délais 1 et 3 de 779041, transférer charges et énergies avec le premier rang suffit. Les signaux restants se confondent au plus tard à 153.
- [P4, réplication sur 128 graines](docs/reports/P4_FIELD_REPLICATION.md). Une nouvelle graine montre le transfert du bit. La grille ne fournit aucune paire complète avec énergies différentes au deuxième rang.

- [P4, charges de 6 et 10](docs/reports/P4_CHARGE_TRANSFER.md). Avec le premier rang échangé, les deux charges ensemble transfèrent la réponse du bit dans 18 cas sur 20 à 64 ticks. Les délais 1 et 3 échouent.

- [P4, échange de voisinage sur 779041](docs/reports/P4_NEIGHBOUR_TRANSFER.md). Deux rangs transfèrent la réponse sur 64 ticks aux 20 délais distinguables et créent un contraste aux 12 autres.

- [P4, sonde à état local retrouvé](docs/reports/P4_MATCHED_PROBE.md). Les 20 contrastes du bit sur 128 paires complètes se concentrent sur une graine.

- [P4, reprise après une entrée omise](docs/reports/P4_RETURN_TRACE.md). Des écarts d’émission peuvent apparaître après le retour du signal.
- [P4, silences spontanés](docs/reports/P4_NATURAL_DROPS.md). La cellule 0 reprend malgré une baisse nette de diffusion dans 67 épisodes sur 43 graines.

- [P4, coût du silence à plusieurs délais](docs/reports/P4_SILENCE_DELAYS.md). La pente de +2 tient quand la diffusion baisse. Hors témoin, les baisses nettes sur cellules déjà silencieuses et vivantes se limitent au délai 15.

- [P4, réserve au-delà de 4D](docs/reports/P4_4D_SILENCE.md). Sur les 80 états, chaque tick supplémentaire de silence coûte deux unités au seuil de survie.

- [P4, réserve minimale à charge 4D](docs/reports/P4_4D_ENERGY.md). Sur les 80 états archivés, cinq unités après 20 permettent de survivre jusqu’à 512.

- [P4, charge critique et diffusion](docs/reports/P4_4D.md). Dans les 80 états comparables, 4D prédit la coupure du signal dans 80 cas et la frontière de survie dans 47.

- [P4 au délai 16, charges 107 et 108](docs/reports/P4_D16_UNIT.md). Une unité après le tick 20 sépare les issues sur les 24 états testés.

- [Délai 16, échange de charge après 20](docs/reports/P4_D16_CHARGE.md). Sur douze graines, les 24 échanges inversent la survie de la cellule 0. La charge basse rétablit l’absorption à 22.

- [Délai 16, survie à 3 et 5 autour de 4](docs/reports/P4_D16.md). Le plafond du signal sépare les trajectoires à 17. À 21, la charge départage 3 et 4 à diffusion égale.

- [Frontière avant réception aux délais 16–32](docs/reports/P4_PRE_PULSE.md). La pente du minimum reste à −2. Au délai 16, douze graines survivent à 3 et 5 unités mais s’éteignent à 4 après la coupe 16.

- [Frontière de récupération selon le délai P4](docs/reports/P4_DELAY_SLOPE.md). La pente vaut −2 aux délais 1 à 15. Les délais 16 à 32 ne fournissent aucune coupe vivante silencieuse après réception dans la fenêtre étudiée.

- [Délai 11, frontière pendant le silence](docs/reports/P4_D11_SLOPE.md). Le minimum de survie baisse de 19 à 3 entre les coupes 14 et 22. À énergie élevée, 1 242 reprises arrivent un tick plus tôt que prévu.

- [Délai 11, frontière énergétique après 14](docs/reports/P4_D11_THRESHOLD.md). Sur les 78 graines et les deux bases, 18 unités entraînent l’extinction à 23 et 19 suffisent pour survivre jusqu’à 512.

- [Délai 11, échange d’énergie après 14](docs/reports/P4_D11_ENERGY.md). Dans les deux états de chacune des 78 graines, 18 unités entraînent l’extinction à 23 et 22 permettent la survie à 512.

- [Délai 11, substitution au tick 13](docs/reports/P4_D11_SWAP.md). Sur les 78 états archivés, (33,33) entraîne 78 extinctions à 23 et (34,34) donne 78 survies à 512.

- [Délai 11, divergence des deux survivantes](docs/reports/P4_D11.md). Au tick 13, un signal de 1 déclenche quatre unités d’absorption au tick suivant. L’écart d’énergie persiste jusqu’à 512 dans les 152 comparaisons.

- [Prédire à réception de l’impulsion P4](docs/reports/P4_RECEIVED.md). Sur 1 805 essais, l’énergie seule et le couple énergie–charge manquent les mêmes deux survies. Toutes les reprises encore attendues surviennent au tick suivant.

- [Prédire après quatre ticks sans demande](docs/reports/P4_QUIET4.md). Énergie et charge atteignent 63,61 % d’exactitude équilibrée pour la reprise et 61,81 % pour la survie. Les deux scores avoisinent 50 % si l’impulsion reste à recevoir.

- [Demande et absorption P4](docs/reports/P4_DEMAND.md). La réserve est pleine aux 3 048 extinctions. Quatre ticks sans demande apparaissent aussi chez les 1 048 survivantes.

- [Bilan énergétique P4 depuis le départ à froid](docs/reports/P4_BUDGET.md). Les cellules 1 et 15 prennent 92 à 94 unités d’avance par économie d’activité pendant la préparation. L’absorption creuse ensuite l’écart jusqu’à l’extinction de 0.

- [Invariant de réflexion P4](docs/reports/P4_MIRROR.md). La symétrie fixe les poids en 0 et 8 à 32. Le minimum d’énergie hors axe atteint 126 sur 128 nouvelles graines. Son origine reste ouverte.

- [Recherche passive sur 128 nouvelles graines P4](docs/reports/P4_NATURAL104.md). Les 3 827 observations à 3 ou 4 unités d’énergie concernent la cellule 0, toujours à poids 32. Aucun croisement critique naturel observé.

- [Poids 31, 32 et 33 sur quatre états critiques](docs/reports/P4_CROSS104.md). À somme 104, les huit extinctions surviennent quand 53 arrive du côté de poids 31. Les 28 autres essais survivent jusqu’à 512.

- [Somme 104 et poids naturellement asymétriques](docs/reports/P4_ASYM.md). Au tick 23, changer le côté qui reçoit 53 modifie le signal dans 14 846 observations asymétriques sur 28 414. Aucune date d'extinction ne change.

- [Compensation à somme 104 au tick 23](docs/reports/P4_SUM104.md). Pour chacun des quatre états testés, (53,51), (51,53) et (52,52) donnent des trajectoires identiques jusqu'à 512.

- [Échange des poids voisins après le tick 19](docs/reports/P4_WEIGHTS.md). Pour la graine 764001 au délai 1, une seule copie suffit à faire perdre la survie à 203. Les deux sont nécessaires pour sauver 204.

- [P4 · divergence entre 203 et 204](docs/reports/P4_203.md). Au tick 19, seuls les poids des deux voisins directs diffèrent encore. L'absorption et l'énergie de la cellule centrale divergent au tick 24.

- [Frontière mobile de récupération sur P4](docs/reports/P4_MOBILE.md). Sur 20 664 observations menacées, 1 205 perdent la survie à une amplitude supérieure après une première récupération. Le rapport distingue réactivation immédiate et survie à 512 ticks.

- [P4 au tick 23](docs/reports/P4_T23.md). Sur les deux exceptions du croisement énergie et signaux, remplacer (49,49) par (50,50) pendant un tick rétablit l'absorption à 24 et évite l'extinction jusqu'à 512.

- [Énergie et signaux au tick 22](docs/reports/P4_ENERGY.md). Avec (53,53), passer de 4 à 5 unités d'énergie évite 8 774 extinctions sur 8 776 états P4 sélectionnés. Les deux autres extinctions sont retardées d'un tick.

- [Frontière 53 → 54 sur P4 sans sélection](docs/reports/P4_GRID.md). Sur 32 768 essais indépendants de la sélection initiale, les 8 613 extinctions évitées correspondent exactement au profil local préenregistré.

- [Intervention à état fixé au tick 22](docs/reports/ABC22_FIXED.md). Pour les 360 états P4 sélectionnés, passer de (53,53) à (54,54) préserve une unité de signal et évite l’extinction jusqu'à 512.

- [Signaux voisins avec et sans impulsion](docs/reports/ABC22_TAPE.md). Dans les 205 paires P4 sélectionnées, les signaux sans impulsion donnent une diffusion de 27 chez les positifs et 26 chez les négatifs, à receveur intact fixé.

- [Réplication de la concentration P4 au tick 22](docs/reports/ABC22.md). Sur 1 024 nouvelles graines, les 205 paires que les trois lectures réunies ne distinguent pas sont toutes en P4 au tick 22.

- [Comparaison de A, B et C sur toute la grille](docs/reports/ABC.md). Sur 8 601 cibles, le rang 2 suivi pendant neuf instants laisse 2 015 ambiguïtés. Les trois lectures réunies en laissent 192, toutes en P4 au tick 22.

- [Distance spatiale des 22 paires P4](docs/reports/DISTANCE.md). L’historique des signaux du rang 2 distingue les 22 paires en remontant de 1 à 25 ticks. Le rang 3 avec un tick de passé suffit sur ces mêmes paires.

- [Profondeur du passé local](docs/reports/PROFONDEUR.md). Sur 1 024 nouvelles graines, trois ticks supplémentaires distinguent les fausses alertes C14 communes de tous les positifs observés. En P4, 22 paires restent indiscernables depuis le démarrage malgré des effets de substitution opposés.

- [Croisement de 32 tables gelées avec 16 lots](docs/reports/CROISEMENT.md). Sur 587 cibles S16, 17 échappent à toutes les tables. Les 2 318 fausses alertes C14 sont identiques au tick près.

- [Stabilité de TL 429 et H 461](docs/reports/STABILITE_CASES.md). Sur 16 lots disjoints de 256 graines, les cases s’activent respectivement 8 et 5 fois. Les 32 tables manquent quatre cibles communes en S16 et alertent les mêmes 151 trajectoires C14.

- [Calibrations de TL et H sur 64, 256 et 1 024 graines](docs/reports/CALIBRATION_TAILLE.md). Dès 256 graines, les deux règles détectent 38 des 39 cibles S16. Les mêmes 156 trajectoires C14 déclenchent une fausse alerte aux trois tailles.

- [Hybride 3+4+1](docs/reports/HYBRIDE.md). Le bit spatial change sept décisions face au temporel faible. Les 154 fausses alertes C14 persistent et 30 des 37 cibles S16 sont détectées.

- [Cinq bits faibles ou forts avec trois bits de marge](docs/reports/BITS_FAIBLES.md). En S16 le temporel passe de 2 à 30 détections sur 37. Les 154 fausses alertes C14 persistent.

- [Trois bits de marge et cinq de signal](docs/reports/PARTAGE_BITS.md). Les deux partages alertent les mêmes 145 trajectoires C14 que la marge seule et échouent sur S16.

- [Mémoire temporelle ou perception spatiale à budget égal](docs/reports/TEMPS_ESPACE.md). Sur le banc, la moyenne des voisins de second rang réduit les fausses alertes C14 mais manque 14 des 21 cibles S16.

- [Mémoire locale courte](docs/reports/MEMOIRE_LOCALE.md). L'extension sans mémoire retrouve les 28 cibles actives manquées. Un octet de signal précédent élimine 625 des 949 fausses alertes ajoutées. Les trois valeurs du pas précédent laissent les douze ambiguïtés locales intactes.

- [Prédiction locale des instants critiques](docs/reports/PREDICTEURS.md). Sur 64 nouvelles graines, la règle de marge détecte 483 des 509 instants critiques et émet 1 494 fausses alertes. Dix états locaux portent des étiquettes opposées selon la trajectoire.

- [Substitutions de 1, 2, 4 et 8 ticks](docs/reports/SUBSTITUTIONS.md). Sur 85 paires R12 où le rejeu seul survit, échanger les lectures voisines à un instant propre à chaque paire inverse les deux issues. L'effet des blocs longs dépend de leur position.

- [Voisins et fragmentation](docs/reports/VOISINS.md). En R12, rejouer vers la cellule 0 les signaux des voisins sans impulsion rend continues les 27 fenêtres fragmentées. En P4, ce même rejeu crée 11 fragmentations. Ablations sur hôte uniquement.

- [Fenêtre de récupération](docs/reports/RECUPERATION.md). Une impulsion prévient l'extinction en P4 aux délais 12 à 19 sur 64 nouvelles graines. Certaines histoires donnent jusqu'à trois plages séparées. [Carte interactive à ouvrir localement](docs/reports/data/recovery/map.html).

- [Extinction cellulaire sous stimulation](docs/reports/EXTINCTION.md). Sur 64 graines, la première dose létale en continu varie de 4 à 15 ticks selon l'histoire. L'alternance 1/1 préserve la cellule dans la grille testée. Certains rythmes produisent des inversions à dose croissante.

- [PASS 11 — Direct à phase fixe sous PyBoy](docs/reports/PASS_11_DIRECT.md). Trois prises synthétiques en temps réel et six rejeux reproduisent les traces de référence. Le rapport détaille la procédure de première visite libre. Cette qualification utilise exclusivement des entrées synthétiques.

- [PASS 11 — Ordre des intervalles](docs/reports/PASS_11_ORDRE.md). À quantité et âge moyen identiques, l'inversion principale raccourcit le maintien de 1 à 2 ticks sur les 24 graines. La seconde inversion laisse six paires à égalité. La récupération reste identique.

- [PASS 11 — Proximité des impulsions](docs/reports/PASS_11_PROXIMITE.md). À coupure fixe, rapprocher les impulsions prolonge le maintien de 56 ticks en médiane sur 24 paires. Les 144 essais retrouvent le délai 3 à la même occasion après la reprise.

- [PASS 11 — Position du silence](docs/reports/PASS_11_POSITION.md). À quantité et transitions constantes, déplacer le silence de 511 ticks de la 6ᵉ à la 26ᵉ impulsion réduit le maintien de 79,5 ticks en médiane appariée. Le délai 3 revient à la 67ᵉ occasion dans les 120 essais.

- [PASS 11 — Organisation temporelle à quantité égale](docs/reports/PASS_11_TEMPS.md). Avec 32 bits actifs sur 1 024, aucune perte en rythme régulier. Un silence central de 511 ticks entraîne 24 pertes puis 24 retours au délai 3. Huit salves de quatre ticks entraînent 24 pertes sans retour observé.

- [PASS 11 — Raréfaction sous copie continue](docs/reports/PASS_11_RAREFACTION.md). Sur 24 graines appariées, une émission imposée par bloc de 64 ticks entraîne 24 rechutes contre zéro à 32 émissions. Le signal constamment actif décroche aussi. L'amincissement des émissions naturelles évite sept rechutes.

- [PASS 11 — Contingence vécue](docs/reports/PASS_11_PROTOCOL.md) · [Rejeu synchronisé et jumeau](docs/reports/PASS_11_REJEU.md) · [Banc initial](docs/reports/PASS_11_BANC.md) · [Confirmation à phase fixe](docs/reports/PASS_11_PHASE.md). Sur 88 nouvelles traces synthétiques, lecture fixe conforme dans 88 cas, intervalle entre retours audio irrégulier dans les 88. Pilote humain en attente.

- [Manifeste](docs/MANIFESTE.md) : axiomes et identité du jeu.
- [Architecture et habitat](docs/ARCHITECTURE.md) : contraintes, frontières et héritage.
- [Protocoles et feuille de route](docs/EXPERIMENTS.md) : E0 à E6, contrôles et critères.
- [Mission Codex PASS 01](missions/PASS_01_GENESIS.md) : caractérisation E0 et diagnostic GBC (livrée).
- [Banc E5 — La Chambre d’écho](missions/E5_CHAMBRE_ECHO.md) : instrumentation de contingence et mesures SM83.
- [Journal](docs/JOURNAL.md) : historique chronologique complet des preuves, résultats négatifs et décisions.
- [AGENTS.md](AGENTS.md) : règles de travail pour agents et contributeurs.

Aucun service externe, aucune édition Codex de la console, aucun firmware alternatif n'est nécessaire à l'exécution des ROMs standard. Le transfert et la sauvegarde physique sur cartouche de développement MBC5+SRAM et console ModRetro Chromatic restent à valider matériellement.

Une ROM commune. Une mémoire singulière. Une relation dont l'histoire n'est pas écrite à l'avance.
