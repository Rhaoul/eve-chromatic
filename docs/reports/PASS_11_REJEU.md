# PASS 11 — Ce que contrôle le rejeu synchronisé

Observation exploratoire antérieure au [protocole humain](PASS_11_PROTOCOL.md). Une seule bande synthétique, graine 801, sans participant. Aucun changement de la ROM, des sources ou du rapport de PASS 10.

## Trois comparaisons pour une même bande

La [sonde PASS 10](../../experiments/e6_pass10_probe.py#L412) appelle `replay-exact` une copie des commandes A précédée de **17 ticks** sans appui. L'organisme démarre avec la même graine et avance pendant ce préambule. Le [protocole PASS 10](PASS_10_PROTOCOL.md) ne précisait pas ce décalage. Le contraste publié est reproductible dans ces conditions. Il ne décrit pas un rejeu à phase identique.

| Exécution PyBoy | Ticks exécutés | Ticks verrouillés sur 220 | Délai final | ω moyen | Halo moyen | RMS PCM |
|---|---:|---:|---:|---:|---:|---:|
| Partenaire synthétique réactif d3 | 220 | 137 | 3 | 79,09 | 2,97 | 4,887 |
| Copie décalée de 17 ticks (PASS 10) | 237 | 0 | abstention | 0 | 0 | 5,868 |
| Copie synchronisée, même état initial | 220 | 137 | 3 | 79,09 | 2,97 | 4,887 |
| Copie synchronisée, jumeau à séquence distincte | 220 | 0 | abstention | 0 | 0 | 5,644 |

Verrouillage si `active_lag != 255`. On retire les 17 premiers ticks du seul bras décalé pour ce décompte. Les moyennes de ω et du halo portent sur les 32 derniers ticks. Le RMS reprend l'échantillonnage par trame de la sonde historique.

La sonde produit la commande suivante après le calcul du tick. La dernière commande générée sort donc de la fenêtre. On vérifie séparément les bits **effectivement consommés** (`prev_y`) sur les 220 ticks comparés, identiques dans les quatre cas. Le rejeu synchronisé à graine commune reproduit aussi les **148 octets canoniques à chacun des 220 ticks**, soit 32 560 octets comparés directement. Cette égalité concerne l'état sérialisable de la simulation, pas toute la console.

## Faisabilité du jumeau

Au retour de `_p10_load_state` sur SRAM vierge, avant le premier tirage, vérifier le tick zéro et le générateur initial. Pour le seul jumeau, remplacer en WRAM émulée les quatre octets de `_p10_rng_endo` en petit-boutiste. Vérifier les 144 autres octets inchangés. Attendre la lecture de `p10_ready` en fin de trame serait trop tard pour garantir ce point d'injection, comme l'a montré l'échec du premier contrôle de graine.

La paire reprend les deux formules du [runner PASS 08](../../platforms/native/pass08_runner.c#L324) avec s = 801. Les horizons et les entrées restent ceux de PASS 10. C'est une intervention sur la séquence pseudo-aléatoire, sans preuve d'indépendance statistique sur ce seul exemple. Aucun coût supplémentaire sur cartouche n'a été testé.

À état initial et entrées identiques, le déterminisme rend indiscernables la réponse en direct et sa copie. Le jumeau permet d'éprouver la spécificité du couplage à la trajectoire présente. Un seul jumeau silencieux ne donne aucune garantie sur les faux déclenchements en session humaine.

## Reproduction isolée

Référence `4f9a24bdd8877c0497513bc98971af9a3ef854af`, Windows, Python 3.12.9, PyBoy 2.9.0, CGB avec audio, SRAM volatile de 8 Kio à 0xFF par exécution. Utiliser la [ROM PASS 10](PASS_10_UNIFIED.md) et ses symboles existants. La modification de sonde s'applique uniquement à une copie de travail dans un dossier neuf. Depuis la racine, avec Python sans optimisation et Git, exécuter les commandes suivantes.

```sh
python -c "from pathlib import Path as P; d=P('build/p11_sync'); d.mkdir(); (d/'probe.py').write_bytes(P('experiments/e6_pass10_probe.py').read_text(encoding='utf8').encode())"
git apply --directory=build/p11_sync docs/reports/data/pass11/sync.patch
python -B -c "from build.p11_sync.probe import *; r=run_regime_signatures(Path('build/gbc/eve_p10.gbc')); assert r==json.loads(Path('docs/reports/data/pass11/sync.json').read_text()); print('OK')"
```

[Diff de la sonde](data/pass11/sync.patch) · [Mesures et empreintes des bandes et traces](data/pass11/sync.json). Les empreintes de traces incluent le préambule éventuel. Le champ `y_sha256` porte sur les 220 bits consommés encodés chacun sur un octet.
