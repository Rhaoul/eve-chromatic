# D1 — Ce que le son conserve de la crise et du geste

1er janvier 2027. Extension exploratoire de [D1](D1_ECOLOGIE_PILOTE.md), des [contrôles du calendrier](D1_CALENDRIER_PERTES.md) et de la [fixture ROM des deux gestes](D1_ROM_DEUX_GESTES.md). Aucune modification du jeu, ni mesure sur console ou sauvegarde personnelle. La régularité du son et sa puissance perçue sont des questions distinctes.

## 1. Projection des quatre canaux de PASS 10

Mêmes huit graines, durée 48, 128 ticks de reprise, puis 256 ticks libres. Tables et paramètres dérivés des états natifs exacts (voir [parameters.csv](data/d1_sound_probe/parameters.csv)). F = famine, N = normal, J = régénération normale et calendrier des pertes apparié.

| Observable | N | F | J |
|---|---:|---:|---:|
| Tables CH3 distinctes | 64–91 | 1 | 1 |
| Tables CH3 distinctes après quantification volume | 38–48 | 1 | 1 |
| Indices de hauteur CH3 distincts | 2–3 | 1 | 1 |
| Nouveaux triggers moteur CH1 / 256 ticks | 101–116 | 0 | 0 |
| Demandes de trigger bruit CH4 / 256 | 256 | 0 | 0 |
| Niveau pad CH2 au cut | 5 | 1–2 | 1–2 |
| Niveau CH3 au cut | moitié | quart | quart |

Même la graine 6, périodique dans les variables internes, devient stationnaire dans ces paramètres musicaux du jeu. Rappel : les triggers sont des demandes par tick, pas des mesures de volume ni de la queue d'enveloppe d'un canal déjà actif. Pour six graines, F/J ont les mêmes paramètres de pad et table effective ; les deux autres (3 et 4) diffèrent sur les sites 7/9, dont la valeur CH3 tombe à 0 en J plutôt qu'à 1 en F, même après quantification au quart.

## 2. PCM de la ROM, cas 0xD07E0003

GBDK-2020 4.6.0 / SDCC 4.6.2, ROM épinglée, PyBoy 2.9.0, CGB, 48 kHz, deux canaux. Capture valide signée int8 à chaque frame (sans padding), hooks de rendu et d'entrée pour la parité complète du payload et de la bande avec le natif. L'entrée du hook audio pointe sur le même état après prédicteur et permet de relever le cache précédant la réécriture de la table. Chaque simulation PCM a été répétée à l'identique, octet pour octet. Aucun mixage ajouté.

Comparaison de démarrages synthétiques à partir des états au cut, après 16 ticks laissés à l'APU pour s'établir. Fenêtres de cinq frames entières strictement entre mises à jour successives (pas la frame qui contient l'appel audio). RMS AC = écart RMS autour de la moyenne de chaque canal, en unités int8, et flux spectral = distance L1 entre spectres normalisés successifs (Hann, 3900 échantillons, somme des magnitudes des deux canaux). Résultats sur 112 fenêtres et 111 transitions :

| Bras | RMS AC moyen | Écart-type RMS | Flux spectral moyen |
|---|---:|---:|---:|
| N | 3,524 | 0,634 | 0,448 |
| F | 1,110 | 0,016 | 0,122 |
| J | 1,089 | 0,021 | 0,128 |

Le signal synthétique post-famine est plus régulier, mais plus faible dans cette mesure de l'APU mixé (environ -10 dB RMS AC contre N). Le témoin J produit une régularité comparable. Ce n'est pas une mesure de sonie humaine, et la restauration au cut ne reproduit pas l'historique analogique d'une partie continue.

**Écouter à gain commun** : [N](data/d1_sound_probe/rest_N.flac), [F](data/d1_sound_probe/rest_F.flac), [J](data/d1_sound_probe/rest_J.flac). 4,018 s de PCM contigu chacune, mêmes paramètres d'écoute, aucune normalisation par clip, sans musique ajoutée. Les FLAC sont vérifiés décodage PCM16 exact (mise à l'échelle commune int8 × 256).

## 3. La seconde impulsion peut apparaître dans le son

Reprise strictement de la séquence à quatre bras de la fixture ROM (A = aucun geste, B = premier seul, C = second seul, D = les deux). Deux RIGHT réels à 1 et 257 dans D, curseurs préparés avant le cut. Tous les états (321 par bras) et entrées concordent avec les trajectoires natives. La partie audio est conservée tout le long de la simulation après préparation, donc les phases d'oscillateurs peuvent diverger même si les paramètres courants se rejoignent.

| Tick après second geste | Table CH3 effective C/D | Réécriture CH3 C/D | Distance spectrale C/D | A/B au même tick |
|---:|---|---|---:|---:|
| 2 | égale | oui/oui | 0,179 | 0,138 |
| 6 | différente | non/oui | 0,300 | 0,137 |
| 7 | différente | oui/oui | 0,286 | 0,151 |
| 8 | égale | oui/non | 0,119 | 0,118 |

A/B ont des tables effectives identiques sur les 65 fenêtres, mais le PCM brut n'est pas identique (phase/historique APU). La distance spectrale A/B varie de 0,101 à 0,151. C/D dépassent ce maximum aux ticks 1, 2, 6 et 7. Les deux différences de table effective à 6/7 et les réécritures asymétriques à 6/8 sont confirmées. La divergence de pixels à 2 correspond à un changement de table brute, mais est quantifiée à la même valeur de sortie CH3. Éviter d'attribuer toute différence PCM à ce seul canal : les phases et l'historique des réécritures diffèrent.

Le PCM total montre un contraste spectral transitoire, sans démonstration de détection par un auditeur. [C (sans premier geste)](data/d1_sound_probe/sequence_C.flac) / [D (avec premier geste)](data/d1_sound_probe/sequence_D.flac), [A](data/d1_sound_probe/sequence_A.flac) / [B](data/d1_sound_probe/sequence_B.flac) contrôles libres. Les clips contigus incluent la frame des mises à jour, commencent huit ticks avant le cut tardif (tick 248), se terminent avant tick 288, et ne sont pas normalisés.

## Reproduction (checkout scratch, aucune sauvegarde personnelle)

```sh
make gbc-p10
python -m pip install pyboy==2.9.0 pillow
python experiments/d1_ecologie.py pilot
python experiments/d1_cycles.py pilot/run1.csv cycles
python experiments/d1_timing.py pilot/run1.csv timing
python experiments/d1_sound_probe.py build/gbc/eve_p10.gbc build/gbc/eve_p10.sym pilot/run1.csv cycles/d1_cycles timing/trace.csv sound_probe
```

Sous Windows, le runner peut être cycles/d1_cycles.exe. Les WAV générés contiennent le PCM brut transposé en 16 bits à gain commun. Les FLAC de ce rapport sont des compressions sans perte de ces WAV (par exemple `ffmpeg -i sound_probe/rest_F.wav -c:a flac sound_probe/rest_F.flac`). [sequence_metrics.csv](data/d1_sound_probe/sequence_metrics.csv), [rest_metrics.csv](data/d1_sound_probe/rest_metrics.csv), [parity.json](data/d1_sound_probe/parity.json). Les empreintes WAV et du PCM décodé sont conservées.

**Suite** : ne pas inventer un son ou une jauge pour rendre le résultat plus spectaculaire. Tester en aveugle les clips et le geste (même gain, même consigne), puis définir un lot de graines indépendant pour la robustesse, avant une conclusion perceptive.
