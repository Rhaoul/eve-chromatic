# E6 / PASS 07 — Embodiment : persistance MBC5+SRAM et validation émulateur

13 décembre 2026 · Branche `exp/pass-07-embodiment` issue de `main` (`284b7b5`) · Protocole figé dans `a39caae`

## Question et verdict

Dernière étape de la feuille de route ([EXPERIMENTS.md](../EXPERIMENTS.md)) : **l'organisme complet E2/E4 + prédicteur E5 + rendu 64 tuiles s'exécute-t-il en ROM CGB standard MBC5+SRAM avec une sauvegarde explicite versionnée (CRC-16, double slot ping-pong, compteur monotone), résiste-t-il à une coupure d'alimentation à n'importe quel octet d'écriture, et reprend-il exactement au même tick sans simuler le temps hors tension ?**

**Verdict : validé en C99 natif et en émulation SM83 (PyBoy 2.9.0).** Les tests natifs passent **176 / 176 coupures simulées**, et la ROM `eve_e6.gbc` (32 Kio, MBC5 + 8 Kio SRAM + Battery) réussit les **3 sessions PyBoy** (boot à froid + double sauvegarde ping-pong, redémarrage à chaud identique bit à bit à une exécution continue, et repli automatique sur Slot A après corruption du Slot B dans `.sav`). Aucune écriture sur cartouche physique ni modification de firmware n'a été effectuée.

## 1. Validation native C99 (`tests/test_storage.c`)

Compilé avec `gcc.exe (Rev5, Built by MSYS2 project) 16.1.0` (`-std=c99 -O2 -Wall -Wextra -Werror -pedantic`) sur [storage.c](../../platforms/gbc/storage.c) et [test_storage.c](../../tests/test_storage.c) :

- Vecteur standard **CRC-16/CCITT-FALSE** (`"123456789"` → `0x29B1`) : **OK**.
- Initialisation à froid sur SRAM vierge (`0xFF`) : **OK** (`COLD_INIT`).
- Alternance ping-pong Slot A (`seq = 1`) → Slot B (`seq = 2`) → Slot A (`seq = 3`) et round-trip bit à bit des `162` octets de payload : **OK**.
- Corruption 1 bit du slot le plus récent → repli exact sur l'ancien slot (`LOADED_FALLBACK`) : **OK**.
- **Simulation de coupure d'alimentation à chacun des 176 offsets d'écriture (`0..175`)** avant validation finale de l'octet `0` : **176 / 176 récupérations exactes** sur le slot précédent.
- Double corruption (A et B) → repli propre sur `COLD_INIT` ; rejet d'une version inconnue (`version = 2`) même avec CRC valide : **OK**.

## 2. Validation émulateur SM83 / MBC5+SRAM (PyBoy 2.9.0)

ROM `eve_e6.gbc` ([e6_main.c](../../platforms/gbc/e6_main.c) + [storage.c](../../platforms/gbc/storage.c), cible `make gbc-e6`) compilée avec GBDK-2020 4.6.0 / SDCC 4.6.2 #16705 (`-Wm-yC -Wm-yo2 -Wm-yt0x1B -Wm-ya1`).

- **En-tête vérifié** : `32 768` octets, CGB seul (`0xC0`), MBC5+RAM+BATTERY (`0x1B`), ROM `32 Kio` (`0x00`), SRAM `8 Kio` (`0x02`).
- **SHA-256 ROM `eve_e6.gbc`** : `1b2dca636cf71db717afe77a79471a33fcd83636c0dac36f82984c51b9c0ea55`.
- **SHA-256 SRAM `.sav` (8 192 o)** : `9359452ad94f167cc224fdab916ff3178d8121c02cac177ee5b421992edd451f`.

| Session PyBoy | Scénario | Résultat vérifié |
|---|---|---|
| **Session 1** | Boot à froid (`0xFF`) → 32 ticks (`DROITE+A`) → **START** (Slot A, `seq = 1`) → 16 ticks → **START** (Slot B, `seq = 2`) → export `.sav` + 16 ticks continus | `COLD_INIT` (`0`), `save1` au tick `32`, `save2` au tick `48`, `.sav` identique sous sentinelles `0x55` et `0xAA` |
| **Session 2** | Nouvelle instance PyBoy chargée avec `.sav` → reprise → 16 ticks sans arrêt | `LOADED_LATEST` (`2`), `seq = 2`, `tick = 48`, **parité exacte** des `162` o au boot et **parité exacte** après +16 ticks avec l'exécution continue sans arrêt |
| **Session 3** | Corruption volontaire d'1 octet dans Slot B (`offset 256 + 40`) de `.sav` → nouvelle instance PyBoy | `LOADED_FALLBACK` (`1`), `seq = 1`, `tick = 32`, **récupération bit à bit exacte** de l'état de la première sauvegarde |

### Budgets SM83 complets (E0–E6 réunis)

| Ressource / Mesure SM83 | Mesure `eve_e6.gbc` | Budget / Repère |
|---|---:|---:|
| ROM banque 0 (`romusage`) | **6 412 o** (39 % de 16 Kio) | 16 384 o |
| WRAM basse (`WRAM_LO`, fin `0xC21E`) | **382 o** (9 % de 4 Kio) | ≤ 4 096 o |
| Pile écrite (sentinelles `0x55`/`0xAA`) | **255 o** (tampon de 176 o sur pile pendant `save`) | total WRAM+pile = **637 o** (15,6 % de 4 Kio) |
| `e6_load_state` (boot uniquement) | `8 996` (froid) / `673 672` (~160 ms, chaud/repli) | exécuté une seule fois au boot |
| `e6_save_state` (sur appui **START** uniquement) | `530 816..532 416` (~127 ms) | jamais à chaque frame |
| Boucle normale (`e2_step` + `e5_online_step` + `e2_render`) | `≤ 91 980 + 22 872 + 42 732` (~38 % de 6 trames) | `421 344` T-cycles (6 trames) |
| Contrôles VRAM | **63/63** (Session 1) + **15/15** (Session 2) | 100 % conformes |

## 3. Niveaux de preuve et check-list avant essai matériel

- **Conçu, compilé, simulé et émulé** : C99 natif (`test_storage`, 176/176 coupures) + SM83 émulé (PyBoy 2.9.0, 3 sessions `.sav` MBC5+SRAM).
- **Non encore vérifié physiquement** : exécution sur console ModRetro Chromatic réelle et cartouche de développement MBC5+SRAM/FRAM.
- **Check-list matérielle (avant tout flashage autorisé)** :
  1. Utiliser exclusivement une **cartouche de développement réinscriptible** compatible **MBC5 + RAM 8 Kio + batterie/FRAM** (ne jamais écrire sur une cartouche commerciale ou de valeur).
  2. Ne pas modifier le firmware de la console ; vérifier la somme de contrôle d'en-tête et globale de `eve_e6.gbc`.
  3. Tester sur matériel : boot à froid → stimuli (`DROITE`, `A`) → appui **START** (vérifier le témoin vert bref en haut à droite) → coupure d'alimentation complète → rallumage → vérifier la conservation de l'état et de la polarisation du mycélium au même tick.

## Reproduction

```sh
# Tests unitaires natifs (176 coupures simulées)
gcc -std=c99 -O2 -Wall -Wextra -Werror -pedantic -Iplatforms/gbc platforms/gbc/storage.c tests/test_storage.c -o build/test_storage
./build/test_storage

# ROM MBC5+SRAM et validation 3 sessions PyBoy
./build/gbc-sdk/gbdk/bin/lcc -msm83:gb -debug -Wl-m -Wm-yS -Wm-yC -Wm-yo2 -Wm-yt0x1B -Wm-ya1 -Wf--std-c99 -Iplatforms/gbc -o build/e6-gbc/eve_e6.gbc platforms/gbc/e6_main.c platforms/gbc/storage.c
./build/gbc-sdk/gbdk/bin/romusage build/e6-gbc/eve_e6.noi -g
python experiments/e6_embodiment_probe.py build/e6-gbc/eve_e6.gbc build/e6-gbc build/e6-gbc/sm83_probe.json
cmp build/e6-gbc/sm83_probe.json docs/reports/data/pass07/sm83_probe.json
```

Sous Make : `make test-storage` et `make gbc-e6`.

[Protocole](PASS_07_PROTOCOL.md) · [Module stockage](../../platforms/gbc/storage.c) · [Tests natifs](../../tests/test_storage.c) · [ROM E6](../../platforms/gbc/e6_main.c) · [Sonde PyBoy](../../experiments/e6_embodiment_probe.py) · [Mesure JSON](data/pass07/sm83_probe.json)
