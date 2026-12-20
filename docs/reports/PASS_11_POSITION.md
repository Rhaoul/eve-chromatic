# PASS 11 — Effet de la position du silence

**Plus le silence commence tard dans la séquence testée, moins le délai 3 reste verrouillé pendant ce silence.** La durée de maintien diminue à chacune des quatre étapes chez les 24 graines. Entre les deux positions extrêmes, la réduction médiane appariée atteint 79,5 ticks. La récupération suit le même calendrier dans les 120 essais.

[Préenregistrement initial](https://github.com/Rhaoul/eve-chromatic/blob/36834fc/docs/reports/PASS_11_POSITION_PROTOCOL.md) puis [correction avant acquisition](PASS_11_POSITION_PROTOCOL.md) dans `2dd3c4a` · [banc](../../experiments/pass11_position.py) figé dans `e7c1d2f` · [mesures par graine](data/pass11/position.csv) · [synthèse](data/pass11/position.json).

## Ce qui varie

Chaque graine de 61 001 à 61 024 fournit cinq trajectoires avec 176 ticks naturels identiques, puis 1 024 ticks d'intervention sur le canal effectif. Dans chaque séquence, 32 impulsions unitaires produisent 32 fronts montants et 32 descendants. La première arrive au tick 192, la dernière au tick 1 184. Entre les impulsions, on compte trente silences de 15 ticks et un silence de 511 ticks. Seul le rang de ce dernier change. Le partenaire continue de recopier chaque bit trois ticks plus tard. Les 32 copies sont toutes reçues, en plus des réponses issues du préfixe, identiques au sein de chaque groupe.

La fenêtre de reprise retenue avant les essais est de **96 ticks**. Le premier texte indiquait 97. La 97ᵉ occasion apporte une septième impulsion dans quatre positions seulement. Les 96 premières contiennent exactement les mêmes six impulsions et six copies pour chaque position. La correction ne change pas le critère principal.

## Maintien et récupération

Le maintien compte les ticks de silence encore verrouillés **avant** la première perte. Si la perte survient à la première occasion, le maintien vaut zéro. Le gain est la différence entière entre les moyennes d'erreur du prédicteur de base et du prédicteur au délai 3. Les gains sont relevés à la dernière impulsion avant le silence et au dernier tick silencieux.

| Impulsions avant le silence | Silence inclusif | Gain médian avant | Maintien médian [min–max], ticks | Gain médian en fin de silence | Retour au délai 3, tick absolu |
|---:|---:|---:|---:|---:|---:|
| 6 | 273–783 | 8 250 | 310,5 [266–319] | 135,5 | 850 |
| 11 | 353–863 | 6 329 | 277,5 [251–284] | 91,5 | 930 |
| 16 | 433–943 | 5 280 | 258 [241–262] | 63 | 1 010 |
| 21 | 513–1 023 | 4 710,5 | 243 [234–245] | 45 | 1 090 |
| 26 | 593–1 103 | 4 402 | 231 [227–233] | 34 | 1 170 |

**Contraste principal, tardif moins précoce.** Les 24 paires sont éligibles. Les 24 différences sont négatives, aucune n'est nulle ou positive. Médiane −79,5 ticks, extrêmes −86 (61 018) et −39 (61 021). Le critère de 80 % de différences de même signe est satisfait. Le calcul porte sur les différences au sein des graines. La décroissance stricte sur les cinq positions est une observation secondaire.

**Pertes et retours.** Dans chaque position, 24/24 essais conservent le délai 3 jusqu'au silence, le perdent une fois pendant les 511 ticks et restent en abstention jusqu'à la reprise. Aucune perte préalable, aucun changement direct de délai, aucune censure. Les médianes de première perte, en numérotant le premier tick silencieux 1, valent 311,5, 278,5, 259, 244 et 232. Tous les essais retrouvent le délai 3 à la 67ᵉ occasion, puis le gardent jusqu'à la fin. Les 24 différences appariées de récupération valent zéro. Le maintien varie donc sans différence observée de fréquence des pertes ni de vitesse de reprise.

## Lecture des erreurs de prédiction

La marge prédictive à l'entrée du silence décroît elle aussi à chaque déplacement chez les 24 graines. Les deux erreurs diminuent. Entre les positions 6 et 26, l'erreur médiane de base passe de 10 497 à 4 600,5 et celle du délai 3 de 2 248,5 à 199. Le prédicteur au délai 3 gagne en précision absolue, mais son avantage sur la base se réduit. Les 120 pertes se produisent à un gain de 762 à 768, conforme au seuil de sortie.

L'inspection complémentaire des 120 traces explique pourquoi la reprise reste synchronisée malgré les marges différentes. À la 51ᵉ occasion après le silence, les gains vont de 1 257 à 1 419, tous sous 1 536. À la 52ᵉ, la quatrième copie reçue fait passer les gains entre 1 732 et 1 893. Le délai 3 est alors le meilleur pendant 16 ticks consécutifs, avec un gain supérieur ou égal à 1 536. À la 67ᵉ occasion, le compteur de confirmation revient à zéro et le délai 3 devient actif dans chaque essai.

Le déplacement modifie aussi le nombre de réponses avant le silence et la durée écoulée depuis le préfixe naturel. Cette expérience établit l'effet du calendrier imposé dans la boucle synthétique. Elle ne permet pas d'isoler un effet du temps écoulé seul, de conclure à une fatigue ni de généraliser la valeur de 67 à d'autres rythmes. Une prochaine comparaison pourrait garder le départ du silence fixe et déplacer les impulsions antérieures pour tester le rôle de leur proximité avec la coupure.

## Contrôles et échecs

- 120/120 sessions complètes, sans graine remplacée. Le banc a vérifié l'initialisation, les 176 états communs, puis chaque paire jusqu'à la première divergence programmée des émissions. Les cinq calendriers de chaque graine ont respecté les quantités, les transitions, les durées, la copie exacte et le rétablissement du signal naturel avant le calcul des prédictions.
- 144 000 états de 148 octets identiques entre fin audio et [phase fixe](PASS_11_PHASE.md), 143 880 intervalles fixes conformes à six VBlank. L'exigence historique entre retours audio échoue sur 120/120 traces, avec 3 875 intervalles de cinq, 136 207 de six et 3 798 de sept. Le verdict temporel préenregistré reste celui de la phase fixe.
- Les 1 296 000 moyennes entières d'erreur de Brier concordent au recalcul. Une seconde lecture des binaires a vérifié les calendriers, les réponses, les empreintes, les délais individuels et la différence médiane. Aucun essai humain. La console physique et le mode interactif ne sont pas évalués ici.

## Reproduction

Windows x86-64, Python 3.12.9, PyBoy 2.9.0, CGB accéléré, affichage nul, son émulé. Même [intervention en WRAM émulée](PASS_11_RAREFACTION.md). La ROM PASS 10 garde le SHA-256 `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133` avant et après. Émission à 84, catalogue 0–7, seuils 1 536 et 768, 16 confirmations, oubli 1/128. Aucun changement de code cible.

Depuis la racine, avec la ROM et les symboles de référence dans `build/gbc`, utiliser un dossier neuf et Python sans optimisation.

```sh
python -B experiments/pass11_position.py build/p11_position_run --workers 12
python -B -c "from pathlib import Path as P; assert all((P('build/p11_position_run')/f).read_text()==(P('docs/reports/data/pass11')/f).read_text() for f in ('position.csv','position.json'))"
```

Le CSV fournit notamment `m` (nombre d'impulsions avant le silence), `held` (maintien), `loss_latency` (première occasion de perte), `recovery96` (occasion du retour depuis la reprise) et `return_delay` (temps depuis la perte). Dans le JSON, les triplets donnent minimum, médiane et maximum. Pour contrôler le mécanisme de reprise dans `trace.bin`, lire aux indices 114 et 122 les deux erreurs sur 16 bits petit-boutistes, puis aux indices 134, 136 et 137 le meilleur délai, le délai actif et le compteur, dans chaque état de 148 octets.
