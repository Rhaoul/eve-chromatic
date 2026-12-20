# PASS 11 — Ordre des intervalles à quantité et âge moyen identiques

**Inverser la séquence A raccourcit le maintien du délai 3 de 1 à 2 ticks sur les 24 graines.** Le critère principal de direction est satisfait. L'effet médian reste faible, un tick sur environ 258. Une autre inversion laisse six paires à égalité. Aucune des permutations ne change l'instant de reprise du verrouillage.

[Préenregistrement](PASS_11_ORDRE_PROTOCOL.md) publié avant acquisition dans `387a94f` · [banc](../../experiments/pass11_order.py) figé dans `7c387c8` · [détail par session](data/pass11/order.csv) · [synthèse](data/pass11/order.json).

## Comparaisons appariées

Les 24 graines 81 001–81 024 sont toutes éligibles. Pour chacune, les six trajectoires commencent par 176 ticks naturels identiques. Avant le silence, les 16 impulsions imposées occupent les ticks 192 à 432. Elles sont séparées par douze intervalles de 8 ticks et trois de 48. Les dates ont toujours pour somme 4 992, soit un âge moyen de 120 ticks à la coupure. Les deux premières et les deux dernières dates restent 192, 200, 424 et 432.

B inverse les intervalles de A et D ceux de C. Chaque inversion conserve la variance des dates et toutes les distances entre paires d'impulsions. Les deux calendriers symétriques E et F répartissent ou regroupent les trois intervalles longs. Ils ont des dispersions différentes. Le silence couvre les ticks 433 à 943. Le partenaire copie sans interruption au délai 3. La dernière impulsion antérieure est reçue à 435. Les 16 suivantes commencent à 944, tous les 16 ticks.

![Dates des impulsions et écarts de maintien par graine](data/pass11/order.svg)

Le maintien compte les ticks de silence encore verrouillés avant la première perte. Les écarts sont calculés **au sein de chaque graine** avant de prendre la médiane. La distribution de chaque contraste est donnée en entier.

| Contraste | Écarts observés en ticks | Médiane | Graines de signe strictement majoritaire |
|---|---|---:|---:|
| B − A, principal | 16 × (−1), 8 × (−2) | −1 | 24/24 |
| D − C, secondaire | 6 × 0, 16 × (−1), 2 × (−2) | −1 | 18/24 |
| F − E, secondaire | 14 × (+7), 10 × (+8) | +7 | 24/24 |

Le seuil préenregistré de 80 % s'applique à B − A. La différence des médianes de groupe, 256 − 258, donne −2 et ne mesure pas la médiane des différences appariées. D − C atteint 75 % de différences négatives. Les graines 81 009, 81 011, 81 012, 81 014, 81 015 et 81 024 ne changent pas de tick de perte. Le contraste F − E est plus grand, mais il fait aussi varier la dispersion. Il ne remplace pas le test principal.

## État prédictif et retour

Les rangs sont numérotés de 1 à 15. Le gain est l'erreur moyenne de la prédiction de base moins celle du prédicteur de délai 3. Le tableau donne les médianes sur les 24 graines et les extrêmes du maintien.

| Bras | Rangs des trois intervalles longs | Gain à 432 | Gain à 435 | Gain à 943 | Maintien [min–max], ticks |
|---|---|---:|---:|---:|---:|
| A | 2, 10, 12 | 5 266 | 5 576 | 63 | 258 [239–260] |
| B | 4, 6, 14 | 5 211 | 5 542 | 62 | 256 [238–259] |
| C | 3, 10, 11 | 5 328 | 5 634 | 64 | 259 [241–261] |
| D | 5, 6, 13 | 5 291 | 5 605 | 63 | 258 [240–261] |
| E | 2, 8, 14 | 5 169 | 5 500 | 61 | 255 [237–258] |
| F | 7, 8, 9 | 5 484 | 5 787 | 67 | 262 [245–265] |

Lecture complémentaire des deux erreurs à 432 : dans B par rapport à A, l'erreur de base diminue de 50 à 63 unités par paire (médiane 56). L'erreur au délai 3 varie de 0 à +1. Le gain diminue donc surtout par amélioration de la base. Pour D − C, le gain diminue de 30 à 40 unités à 432, y compris dans les six paires où la perte finit par tomber au même tick. Un écart de score ne garantit pas un écart de temps de franchissement.

Les 144 trajectoires conservent le délai 3 jusqu'à la coupure. Une seule perte par essai, toutes pendant le silence, avec un gain de sortie de 763 à 768. Aucun changement direct de délai, aucune reprise pendant le silence. Les 144 trajectoires retrouvent le délai 3 à la 67ᵉ occasion de la fenêtre commune de 96 ticks, au tick 1 010. Elles restent verrouillées jusqu'à la fin. Les trois différences appariées de récupération sont nulles sur chaque graine. Aucune censure.

## Portée et échecs techniques

- Le résultat établit une sensibilité à l'ordre dans ces séquences synthétiques. Le déplacement des intervalles par rapport à la coupure peut agir sur les moyennes à oubli. L'expérience ne démontre ni mémorisation explicite de la séquence ni effet perceptible chez un humain.
- 144/144 sessions complètes, sans substitution. Les états initiaux et les préfixes avant la première divergence programmée concordent sur 360 paires. Les 32 émissions et 32 copies, les 32 fronts de chaque sens, les calendriers et la restauration du signal ont été vérifiés. Les réponses issues du préfixe sont communes par graine.
- 172 800 états de 148 octets identiques entre fin audio et [phase fixe](PASS_11_PHASE.md), 172 656 intervalles fixes conformes à six VBlank. L'exigence historique de cadence en fin audio échoue sur 144/144 traces : 5 351 intervalles de cinq, 162 055 de six et 5 250 de sept. Le recalcul entier des 1 555 200 moyennes de Brier concorde. Une seconde lecture des binaires a contrôlé dates, copies, états, empreintes, gains, maintiens et reprises.
- Une prochaine hypothèse serait de comparer, hors organisme, le score de base après permutation avec celui obtenu en conservant la même suite de prédictions mais en permutant les contributions à la moyenne. Cela aiderait à séparer la pondération temporelle de l'adaptation des probabilités. Aucun ajustement de l'oubli dans cette campagne.

## Reproduction

Windows x86-64, Python 3.12.9, PyBoy 2.9.0, CGB accéléré et son émulé. Même [intervention temporaire en WRAM émulée](PASS_11_RAREFACTION.md). La ROM PASS 10 garde le SHA-256 `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133` avant et après. Émission à 84, catalogue 0–7, seuils 1 536 et 768, confirmation à 16, oubli 1/128. Aucun changement de code cible. Aucun test humain ou matériel.

Depuis la racine, avec les fichiers `build/gbc/eve_p10.gbc` et `.sym` de référence, utiliser un dossier neuf et Python sans optimisation.

```sh
python -B experiments/pass11_order.py build/p11_order_run --workers 12
python -B -c "from pathlib import Path as P; assert all((P('build/p11_order_run')/f).read_text()==(P('docs/reports/data/pass11')/f).read_text() for f in ('order.csv','order.json'))"
```

Le CSV fournit `held` (maintien), `loss_latency` (première occasion de perte), `ss` (somme des carrés des écarts au tick 312), `recovery96` (occasion du retour) et les empreintes des bandes et des états. Les triplets du JSON donnent minimum, médiane et maximum. La figure utilise les dates de la bande effective et les différences appariées de `held`. Pour décomposer le gain, lire à partir de 431 × 148 dans chaque `trace.bin` les deux entiers non signés de 16 bits petit-boutistes aux décalages 114 et 122.
