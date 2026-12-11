# E1b / PASS 02b — Validation cible SM83 (Game Boy Color)

11 décembre 2026 · Branche `exp/pass-02-metabolism` · Protocole figé dans `f797e10`

La loi métabolique `regulated-inhibit` retenue en [PASS 02b](PASS_02B_METABOLISM.md), compilée pour SM83 en mode CGB vitesse normale (GBDK-2020 4.6.0 / SDCC 4.6.2 #16705), reproduit **octet pour octet les 816 octets de référence** (natif GCC 16.1.0 et recalcul Python 3.12.9) dans PyBoy 2.9.0. Sur 64 ticks cadencés, elle tient exactement **6 trames par tick (9,95454 ticks/s)** en consommant au plus **68 108 T-cycles** par appel `e1b_step` (**16,16 %** du budget de six trames) et **95 octets de pile**.

## Parité canonique (natif / Python / SM83)

La suite de parité exerce trois régimes (`steady-tight`, `famine-recovery`, `shock-wrap` avec rebouclage de `tick` modulo `2³²`), soit 12 captures canoniques de 68 octets (`48` octets `(x, r, e)` + `16` octets `pool` + `4` octets `tick` petit-boutiste) = **816 octets**.

- Empreinte SHA-256 commune (GCC 16.1.0 natif, Python 3.12.9, PyBoy 2.9.0 SM83) : `1926f9bfeff922d657d7db7b58e5198c279673ca979e9c85961571ab711a4054`.
- Empreinte SHA-256 de la ROM `e1b.gbc` (32 Kio, en-tête CGB seul sans mapper ni RAM) : `9dff8602b4c8329b2b1e656d695522dfe70f6208d58cb9201e40206394ec7546`.

## Mesures SM83 (CGB vitesse normale, 4,194304 MHz)

| Ressource / Mesure | E1b (`regulated-inhibit`) | Repère E0 ([PASS 01 GBC](PASS_01_GBC.md)) |
|---|---:|---:|
| ROM banque 0 (`romusage`) | **2 256 octets** (14 % de 16 Kio) | 2 240 octets |
| WRAM basse utilisée (`WRAM_LO`) | **936 octets** (dont 816 o de tampon de parité) | 663 octets (dont 485 o de diagnostic) |
| Fin statique (`s__HEAP_END`) | `0xC448` | `0xC297` |
| Pile écrite sous `SP = 0xE000` (sentinelles `0x55` et `0xAA`) | **95 octets** (point bas `0xDFA1`) | 94 octets (point bas `0xDFA2`) |
| `e1b_step` (64 appels, T-cycles, retour inclus) | **66 204 à 68 108** (moy. 66 627,5 ; **16,24 ms** max) | 40 728 à 42 008 |
| `e1b_env_apply` (64 appels, T-cycles, retour inclus) | **6 732 à 7 996** (moy. 7 976,2) | — |
| Intervalles réels (63 intervalles) | **6 trames exactes**, `420 260..422 428` T-cycles | 6 trames, `421 308..421 380` |
| Cadence effective | **9,95454 ticks/s** | 9,95458 ticks/s |

- **Marge budgétaire pour E2 (Mycelium)** : `e1b_step` + `e1b_env_apply` consomment au total ~`74 600` T-cycles par tick (~`17,7 %` du budget de 6 trames de `421 344` T-cycles), laissant plus de **345 000 T-cycles** par tick pour le rendu en tuiles (~`16 448` T-cycles mesurés en PASS 01) et la plasticité des couplages d'E2.
- **Note sur les interruptions VBlank** : `e1b_step` dure ~`66 628` T-cycles (juste sous une trame de `70 224` T-cycles) ; l'interruption VBlank survient donc presque toujours pendant `e1b_env_apply` (63/64 appels, 1/64 pendant `e1b_step`), ce qui est inclus dans les mesures ci-dessus.
- **Limites** : essai sur ROM de banc isolée (sans rendu VRAM), en émulation PyBoy 2.9.0 ; pas de test sur console Chromatic physique dans cette passe.

## Reproduction

```sh
gcc -std=c99 -O2 -Wall -Wextra -Werror -pedantic experiments/e1b_gbc_bench.c -o build/e1b-gbc/native
./build/e1b-gbc/native build/e1b-gbc/native.bin
./build/gbc-sdk/gbdk/bin/lcc -msm83:gb -debug -Wl-m -Wm-yS -Wm-yC -Wm-yo2 -Wm-yt0 -Wf--std-c99 -DE1B_GBC -o build/e1b-gbc/e1b.gbc experiments/e1b_gbc_bench.c
./build/gbc-sdk/gbdk/bin/romusage build/e1b-gbc/e1b.noi -g
python experiments/e1b_gbc_probe.py build/e1b-gbc/e1b.gbc build/e1b-gbc/native.bin build/e1b-gbc/sm83_probe.json
cmp build/e1b-gbc/sm83_probe.json docs/reports/data/pass02b/sm83_probe.json
```

[Source C99/SM83](../../experiments/e1b_gbc_bench.c) · [Sonde PyBoy](../../experiments/e1b_gbc_probe.py) · [Mesure JSON](data/pass02b/sm83_probe.json)
