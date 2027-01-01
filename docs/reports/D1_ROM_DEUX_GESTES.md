# D1 — Deux gestes : validation au niveau de la ROM

31 décembre 2026, prolongement de [la seconde impulsion](D1_SECONDE_IMPULSION.md). Cas exploratoire 0xD07E0003, F, 48 ticks de famine, état au cut +256. ROM PASS 10 non modifiée, construite avec le Makefile d'origine, GBDK-2020 4.6.0 / SDCC 4.6.2 (#16705), PyBoy 2.9.0 en mode CGB. Pas de console physique, ni test humain.

## Méthode

Quatre trajectoires : A (aucun geste), B (premier geste seul), C (second geste seul), D (les deux). Restaurer les payloads de 148 octets synthétiques dans une SRAM EVE1 v2 en mémoire (CRC vérifié par la ROM). À chaque appel de rendu, après métabolisme et prédicteur, comparer le payload à la trace native. Examiner l'entrée au début de e2_step et les pixels RGBA du frame complet précédent à l'appel de rendu suivant. À partir du premier tick suivant la restauration, l'espacement des rendus est de six VBlanks. Le mode normal est contrôlé.

1. Injection directe au début de e2_step : même site 5 deux fois, puis variante second site 6.
2. RIGHT réel au site 6 à partir de la fixture à +256 : préparer le curseur sur 6 avec six déplacements dans une session scratch, puis restaurer intégralement le payload (car la navigation stimule). Aucun changement du payload entre restauration et geste.
3. **Séquence continue de deux gestes réels** : partir du même payload au cut. Préparer le curseur à 5 dans les deux trajectoires B/D et à 6 dans A/C. Restaurer le payload au cut une fois par trajectoire après la préparation. B/D : RIGHT tenu exactement un tick logique (site 5 puis curseur 6) au tick 1 ; C/D : RIGHT au tick 257 (site 6). Laisser les 255 ticks intermédiaires se dérouler normalement. Aucun réarrangement, réinjection mémoire ou restauration entre les deux gestes. Pas de bouton A ni de sauvegarde. Comparator A/C sans premier geste a son curseur déjà à 6, car une navigation supplémentaire serait elle-même une stimulation.

Cette préparation instrumentée ne constitue pas un parcours depuis une nouvelle partie sans intervention : la validation porte sur la dynamique et le geste naturel sur un état contrôlé.

## Validation

Les quatre trajectoires de chacun des trois premiers tests concordent sur 65 états complets (k=0..64), et celles de la séquence continue sur 321 états (cut..+320). Toutes les bandes d'entrée concordent. Les images A/B sont strictement égales sur les 65 rendus de la fenêtre finale de chaque test.

| Cas | Ticks où les images C/D diffèrent (après second geste) | Pixels différents par tick |
|---|---|---|
| Injection directe, site 5 | 4, 18, 19 | 6, 6, 6 |
| Injection directe, site 6 | 2, 6, 7 | 6, 12, 6 |
| RIGHT au site 6 (états restaurés tardifs) | 2, 6, 7 | 6, 12, 6 |
| Deux RIGHT successifs (séquence continue) | 2, 6, 7 | 6, 12, 6 |

Au second geste au site 6, à k=2, signal 98 vs 94 au site 6 (indices de tuile 4 vs 3). La trace est **réellement projetée sur le framebuffer de la ROM**, mais très brièvement et sur 6 à 12 pixels sur 160×144. Le résultat ne signifie pas qu'un joueur la remarquera. Aucune mesure de son ou de reconnaissance du joueur. Conserver le mode normal et l'extinction : pas de nouvelle jauge proposée.

## Rejouer avec Codex

Depuis la racine de la branche D1, dans une nouvelle arborescence de travail sans sauvegarde personnelle :

```sh
make gbc-p10
python -m pip install pyboy==2.9.0 pillow
python experiments/d1_ecologie.py pilot
python experiments/d1_cycles.py pilot/run1.csv cycles
python experiments/d1_rom_probe.py build/gbc/eve_p10.gbc build/gbc/eve_p10.sym pilot/run1.csv cycles/d1_cycles rom_probe
```

Sous Windows, le dernier argument runner peut être cycles/d1_cycles.exe. Utiliser GBDK_HOME ou LCC pour le compilateur si nécessaire. Le script lance PyBoy headless, fournit une SRAM synthétique explicite et clôture les instances avec save=False. Ne pas le combiner à une session personnelle ouverte. Les hooks utilisent les symboles de la ROM compilée, pas de ROM patchée. Le script produit le CSV récapitulatif, les empreintes des fichiers et huit PNG non annotés des instants 0,2,6,7 des deux branches stimulées.

[rom_summary.csv](data/d1_rom_probe/rom_summary.csv) et [rom_parity.json](data/d1_rom_probe/rom_parity.json). Pour un test perceptif ultérieur : une comparaison aveugle avec le rendu normal et une consigne identique, plutôt qu'une différence signalée à l'avance. Aucun test de cette nature effectué.

Captures brutes de la séquence : [C sans premier geste, k=2](data/d1_rom_probe/sequence_C_02.png) / [D avec premier geste, k=2](data/d1_rom_probe/sequence_D_02.png), puis [C, k=6](data/d1_rom_probe/sequence_C_06.png) / [D, k=6](data/d1_rom_probe/sequence_D_06.png). Images de l'émulateur 160×144, non retouchées. Les instants divergents sont sélectionnés rétrospectivement.

### Complément du 1er janvier 2027

[Capture PCM et analyse sonore](D1_SON.md) : même fixture et même ROM, double capture identique par bras. Le second geste produit notamment un contraste spectral transitoire aux ticks 6/7; la distinction perceptive n'a pas été testée. Les clips à gain commun sont disponibles avec les contrôles.
