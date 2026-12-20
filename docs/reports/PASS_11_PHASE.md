# PASS 11 — Confirmation de la lecture à phase fixe

**La nouvelle mesure satisfait les critères sur 88/88 traces synthétiques.** La lecture à la fin de chaque groupe de six VBlank restitue exactement l'état observé au retour audio. L'ancienne exigence d'un intervalle constant entre les retours audio échoue sur 88/88 traces. La régularité de la lecture est obtenue dans le banc, sans changement de la simulation.

[Préenregistrement](PASS_11_PHASE_PROTOCOL.md) publié dans `b313fa8` avant les essais · [instrumentation](../../experiments/pass11_phase.py) figée dans `2783974` · [mesures par trace](data/pass11/phase.json) · [première campagne](PASS_11_BANC.md).

## Exécution

Windows x86-64, Python 3.12.9, PyBoy 2.9.0, CGB accéléré sans affichage avec audio émulé. Même ROM PASS 10, SHA-256 `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133` vérifié avant et après. Même oubli 1/128, mêmes seuils 1 536 et 768, confirmation à 16 choix, émission à 84, catalogue 0–7. Aucun changement de code cible. Aucun essai humain.

Huit blocs de cinq graines 31 001–31 040. Dans chaque bloc, trois bandes L (impulsions), R (copie à délai 3) et I (copie avec coupure), chacune en direct, en copie synchronisée S et sur jumeau J à séquence endogène distincte, puis deux entrées constantes. Les 40 cas ont abouti sans exclusion ni remplacement. Les 24 copies S contrôlent le déterminisme et ne constituent pas des répétitions indépendantes.

## Verdict temporel

| Mesure | 5 VBlank | 6 VBlank | 7 VBlank | Traces conformes |
|---|---:|---:|---:|---:|
| Entrée de calcul | 0 | 105 512 | 0 | 88/88 |
| Retour audio historique | 5 620 | 94 328 | 5 564 | 0/88 |
| Lecture fixe | 0 | 105 512 | 0 | 88/88 |

Pour le tick n, le compteur à l'entrée vaut 6n−5 et celui lu en fin de trame vaut 6n, modulo 256. Sur les 633 600 trames, aucun saut du compteur. Au moment de chaque lecture fixe, le banc avait reçu exactement n entrées et n retours audio. Le retour précédait la lecture de deux incréments du compteur dans 59 291 cas et de trois dans 46 309 cas. Ce sont des différences de compteur, sans mesure du temps CPU libre.

- **105 600/105 600 états** égaux octet par octet entre les deux lectures, soit 15 628 800 octets. Aucun retard ni état incomplet. Les premiers écarts de cadence historique apparaissent entre les ticks 4 et 734 selon la trace. Ils ne correspondent à aucune perte de tick.
- **24/24 S** identiques au direct sur la totalité des états. **24/24 J** reçoivent la bande exacte avec un générateur initial distinct. Les contrôles A maintenu, A relâché, impulsions aux six phases et filtrage des 240 ticks de coupure réussissent dans chaque bloc.
- **88/88 reprises** au tick 1 200, avec égalité des 148 octets au redémarrage et à chacun des 16 pas silencieux suivants.
- Les trois anomalies injectées hors campagne sont refusées (phase décalée, retour tardif, état altéré). Une relecture séparée des CSV et binaires a retrouvé les distributions ci-dessus, les empreintes des deux lectures et la parité des bandes.

## Résultats descriptifs et échecs de comportement

| Direct | Ticks verrouillés / 9 600 | Sessions avec rechute | Sessions J avec déclenchement |
|---|---:|---:|---:|
| L | 0 | 0/8 | 0/8 |
| R | 6 317 | 6/8 | 0/8 |
| I | 6 835 | 5/8 | 0/8 |

Aucun déclenchement sur les 28 800 ticks des jumeaux ni sur les entrées constantes. Ces bandes synthétiques ne donnent pas un taux de faux positifs en usage humain.

Sur I, sept directs sont verrouillés au tick 480. Six le restent pendant toute la coupure. Seule la graine 31 023 décroche pendant celle-ci, au tick 654 (174ᵉ pas de coupure). Elle ne se reverrouille pas dans les 480 ticks suivant la reconnexion. La graine 31 038 décroche dès le tick 480 et reste hors du dénominateur de récupération. On observe donc **0 reprise sur un seul cas éligible**. Dans la même fenêtre sans coupure, quatre des huit R décrochent. Les graines R et I diffèrent, ces chiffres ne permettent pas d'attribuer le décrochage à la coupure.

### Observation exploratoire après lecture des résultats

Les [16 directs R et I](data/pass11/phase_tail.csv) montrent un point commun aux 11 rechutes. Dans ces 11 essais, aucun bit d'émission actif n'apparaît entre 721 et 1 200. Pour les six R concernés, le dernier bit actif précède la perte du délai de 377 à 397 ticks. La loi de copie reste en place, mais la bande reçue finit par être entièrement nulle. Cela concerne le franchissement du seuil par la cellule 8, sans démonstration d'un arrêt de l'organisme.

Calcul sur les fichiers `ticks.csv` des directs, avec le dernier tick où `em = 1`, la première transition d'un délai actif vers 255, puis les sommes de `em` et `y` sur 721–1 200 inclus. Ces mesures ont été choisies après observation et ne participent pas au verdict. Prochaine question possible à seuils constants : la raréfaction des émissions suffit-elle à expliquer les rechutes sous copie continue ? Une intervention appariée serait nécessaire pour tester cette hypothèse.

## Reproduire

Depuis la racine, avec les fichiers `build/gbc/eve_p10.gbc` et `.sym` de référence, un dossier de sortie neuf et les dépendances du [banc initial](PASS_11_BANC.md), lancer les commandes suivantes.

```sh
python -B experiments/pass11_phase.py build/p11_phase --workers 12
python -B -c "import json,pathlib; load=lambda p:json.loads(pathlib.Path(p).read_bytes()); assert load('build/p11_phase/phase.json')==load('docs/reports/data/pass11/phase.json')"
```

La commande de confirmation renvoie zéro si les critères préenregistrés de phase et d'intégrité sont satisfaits. Le nombre d'échecs historiques est affiché séparément. Chaque sous-dossier de trace fournit notamment `phase.csv`, `fixed.bin`, `ticks.csv` et `trace.bin`. Dans le JSON, `audio_sha256` désigne l'état capturé au retour audio et non le signal sonore. Les horodatages hôte restent locaux.

Le mode historique de `pass11.py`, y compris l'enregistrement interactif, garde son ancien verdict. La confirmation concerne le nouveau banc synthétique. Le transfert de cette mesure en temps réel, la latence clavier et la console physique restent à vérifier séparément.
