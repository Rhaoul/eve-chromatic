# PASS 11 — Effet de l'organisation temporelle à quantité égale

**À 32 émissions isolées sur 1 024 ticks, l'espacement suffit à changer la persistance du délai 3 sur les 24 graines testées.** Aucune rechute avec un rythme régulier. En redistribuant les mêmes impulsions autour de 511 ticks silencieux, les 24 essais décrochent puis retrouvent le délai 3. Une mesure limitée au dernier tick aurait manqué tout le contraste.

[Protocole](PASS_11_TEMPS_PROTOCOL.md) publié avant essai dans `500099f` · [banc](../../experiments/pass11_timing.py) figé dans `57a6172` · [96 sessions](data/pass11/timing.csv) · [synthèse](data/pass11/timing.json).

## Appariement

Windows x86-64, Python 3.12.9, PyBoy 2.9.0, CGB accéléré, affichage nul et audio émulé. Même ROM PASS 10, SHA-256 `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133` vérifié avant et après. Même oubli 1/128, émission à 84, délais 0–7, seuils 1 536 et 768 et 16 confirmations. Aucun changement de la simulation cible. Aucun essai humain.

Les 24 graines 51 001–51 024 sont toutes éligibles, sans remplacement. Pour chaque graine, les quatre états initiaux et les 176 premiers états successifs coïncident bit à bit. Le délai 3 est actif au tick 176. Le banc reprend l'[intervention sur le canal d'émission](PASS_11_RAREFACTION.md) en mémoire émulée. L'octet de la cellule 8 est restauré avant le calcul des prédictions. Le partenaire copie chaque bit effectif trois ticks plus tard, sans interruption du mécanisme de réponse.

Chaque bras présente exactement 32 bits actifs aux ticks 177–1 200 et reçoit les 32 copies aux ticks 180–1 200. Les trois premières réponses de l'intervention proviennent du préfixe. En les comptant, le total reçu est de 32 à 35 selon la graine, identique entre les quatre bras de chaque graine. L'égalité concerne le canal manipulé et le bouton. Le signal brut, les états internes et la dépense énergétique peuvent différer.

## Rechutes et retours

| Calendrier | Plus long silence en ticks | Rechutes | Première perte en pas depuis 176, médiane [extrêmes] | Retours après perte | Actifs au dernier tick | Ticks verrouillés / 24 576 |
|---|---:|---:|---:|---:|---:|---:|
| P · Une impulsion tous les 32 ticks | 31 | 0/24 | 24 censures | sans objet | 24/24 | 24 576 |
| A · Impulsions aléatoires isolées | 78–195 | 4/24 | 677 [572–725] | 4/4 | 24/24 | 24 050 |
| B · Huit salves de quatre ticks | 124 | 24/24 | 567 [446–571] | 0/24 | 0/24 | 13 464 |
| G · Deux groupes séparés par un silence | 511 | 24/24 | 517 [496–519] | 24/24 | 24/24 | 16 935 |

Chaque session avec perte compte une seule rechute. Aucun changement direct de délai. Toutes les premières pertes tombent entre 433 et 943 inclus. Seul G impose le silence durant toute cette période. Les temps de perte et de retour sont calculés sur les événements observés, sans attribuer un délai aux censures. Les 24 B restent en abstention jusqu'au tick 1 200. On ne connaît pas la suite.

| Paire | Aucune perte (00) | P seul (01) | Premier bras seul (10) | Les deux (11) | Écart de risque observé |
|---|---:|---:|---:|---:|---:|
| G/P | 0 | 0 | 24 | 0 | +100 points |
| A/P | 20 | 0 | 4 | 0 | +16,67 points |
| B/P | 0 | 0 | 24 | 0 | +100 points |

Le contraste principal G/P dépasse le critère préenregistré de 80 % de pertes uniquement en G et aucune uniquement en P. P et G ont les mêmes premier et dernier ticks actifs (192 et 1 184), avec 32 impulsions unitaires. Les intervalles plus courts avant et après le grand silence font aussi partie de l'intervention. Cette expérience ne permet pas de fixer une durée critique de silence.

## Pourquoi le retour commun au tick 1 010 ?

Dans G, les pertes surviennent entre les ticks 672 et 695. Les 24 essais actifs à 432 sont inactifs à 943. Le signal reprend au tick 944 et le délai 3 revient au tick 1 010 dans **24/24** cas, soit la 67ᵉ occasion selon le protocole. De la perte au retour, la médiane est de 317 ticks [315–338]. P reste verrouillé pendant toute la fenêtre, sans récupération à mesurer.

Lecture explicative après observation, sur les 24 traces G. Le gain est l'erreur moyenne du prédicteur de base moins celle du prédicteur au délai 3.

| Tick | Événement | Gain au délai 3 |
|---|---|---:|
| 944 | Première émission après le silence | 46–66 |
| 947 | Première copie reçue | 536–556 |
| 963 | Deuxième copie | 990–1 009 |
| 979 | Troisième copie | 1 395–1 409 |
| 995 | Quatrième copie, première confirmation | 1 751–1 762 |
| 1 010 | Seizième confirmation, délai 3 actif | 1 590–1 600 |

À chaque tick de 995 à 1 010, le meilleur délai est 3 et son gain atteint au moins 1 536 sur les 24 graines. Le compteur passe de 1 à 15 puis revient à zéro au verrouillage. Le calendrier identique des copies et la règle de confirmation expliquent la synchronisation observée. La valeur de 67 ticks dépend de ce calendrier.

## Limites et résultats négatifs

- **Salves.** L'égalité du nombre de bits n'assure pas celle des transitions. B produit huit débuts de salve contre 32 impulsions isolées. Les bornes et les espacements changent aussi. Le contraste B/P ne suffit pas à isoler l'effet du nombre de transitions.
- **Aléatoire.** Les quatre pertes concernent 51 001, 51 010, 51 014 et 51 015. Les retours surviennent après 66 à 176 ticks (médiane 142). Seuls deux essais sont encore inactifs à 943. Ils reviennent aux 88ᵉ et 134ᵉ occasions après 943. Un silence maximal de 183 ticks sans perte (51 008) coexiste avec une perte malgré un maximum de 120 ticks (51 015). Cette comparaison entre graines ne détermine pas un seuil individuel.
- **Portée.** Sous copie exacte, le long silence interrompt les bits actifs dans les deux sens. Aucun bouton supplémentaire ne signale la disponibilité du partenaire. Le résultat établit un effet du calendrier imposé dans la boucle synthétique, sans établir de capacité de reconnaissance humaine.
- **Prochaine question possible.** À quantité, nombre de transitions et longueur maximale de silence égaux, déplacer ce silence plus tôt ou plus tard dans la session changerait-il le risque de décrochage ?

## Intégrité et reproduction

96/96 sessions complètes, 115 200 états de 148 octets identiques entre fin audio et [phase fixe](PASS_11_PHASE.md). Les 115 104 intervalles de phase fixe valent six VBlank. L'ancien critère au retour audio échoue sur 96/96 traces (4 960 intervalles de cinq, 105 249 de six et 4 895 de sept). Aucun ajustement du critère de phase. Le recalcul entier des 1 036 800 moyennes d'erreur de Brier concorde. Les 52 sorties se produisent à un gain compris entre 762 et 768. Une seconde lecture des binaires a vérifié les calendriers, les quantités, les préfixes, les pertes et les retours.

Depuis la racine, avec les fichiers `build/gbc/eve_p10.gbc` et `.sym` de référence, un dossier neuf et Python sans optimisation, lancer les commandes suivantes.

```sh
python -B experiments/pass11_timing.py build/p11_timing_run --workers 12
python -B -c "from pathlib import Path as P; assert all((P('build/p11_timing_run')/f).read_text()==(P('docs/reports/data/pass11')/f).read_text() for f in ('timing.csv','timing.json'))"
```

Dans chaque dossier graine/bras, `channel.csv` donne les émissions naturelles et effectives, les réponses, le délai actif et le gain au délai 3. Dans `trace.bin`, lire les octets 134, 136 et 137 de chaque état (indices depuis zéro) pour le meilleur délai, le délai actif et le compteur. Le CSV versionné distingue `received` (copies de l'intervention), `received_with_prefix` (réponses aux ticks 177–1 200), `elapsed` (1 024 si censuré), `return_delay` depuis la perte et `recovery944` depuis la reprise conventionnelle. Les durées absentes restent vides. Les rapports et données précédents restent disponibles.
