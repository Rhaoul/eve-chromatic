# PASS 11 — Rechutes sous copie continue

**Une émission imposée par bloc de 64 ticks suffit à provoquer une rechute dans les 24 paires testées.** Aux mêmes départs, 32 émissions par bloc maintiennent le verrouillage dans les 24 cas. Le partenaire continue de copier à délai 3 dans chaque bras. Ce résultat porte sur le canal manipulé et la fenêtre observée. La faible fréquence des « 1 » n'est pas nécessaire pour décrocher. Le contrôle constamment actif décroche lui aussi 24 fois sur 24.

[Préenregistrement](PASS_11_RAREFACTION_PROTOCOL.md) publié avant les essais dans `670c17f` · [banc](../../experiments/pass11_rare.py) figé dans `f8d5461` · [détail par session](data/pass11/rare.csv) · [synthèse](data/pass11/rare.json) · [vérification indépendante des erreurs](../../experiments/pass11_rare_check.py).

## Intervention et contrôles

Windows x86-64, Python 3.12.9, PyBoy 2.9.0 en CGB accéléré avec audio émulé. ROM PASS 10 vérifiée avant et après, SHA-256 `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133`. Aucune recompilation ni modification du noyau, de l'oubli 1/128, des seuils 84, 1 536 et 768 ou des 16 confirmations. Aucun essai humain.

La graine historique 31 002 a servi uniquement à contrôler l'instrumentation. Le bras naturel reproduit les 1 200 états de référence octet par octet. Les 176 premiers états du bras rare sont identiques au naturel.

Les 24 nouvelles graines 41 001–41 024 ont toutes le délai 3 actif au tick 176. Les six bras de chaque graine partagent le même état initial et les mêmes 176 premiers états. Aucune exclusion. De 177 à 1 200, le banc agit sur le bit lu par E5. Quand il faut inverser ce bit, il présente provisoirement 83 ou 84 à la place du signal de la cellule 8 dans la WRAM émulée, après le calcul cellulaire. Il restaure l'octet avant le calcul des prédictions. Le partenaire copie le bit effectivement inscrit dans l'historique trois ticks plus tôt. Il ne consulte pas le signal brut. Les conséquences de cette intervention sur les entrées ultérieures et le moteur restent dans la boucle.

## Résultats sur les 1 024 ticks d'intervention

Le délai de première perte compte les pas depuis le tick 176, avec 1 pour le tick 177. Les médianes et étendues portent sur les essais qui décrochent. Les autres sont censurés à 1 024. Chaque bras totalise 24 576 ticks après le préfixe.

| Bras | Émissions effectives cumulées | Sessions avec rechute | Première perte, médiane [min–max] | Ticks verrouillés |
|---|---:|---:|---:|---:|
| N · Naturel | 4 275 | 18/24 | 570 [263–995] | 16 863 |
| D · 32 par bloc | 12 288 | 0/24 | 24 censures | 24 576 |
| R · 1 par bloc | 384 | 24/24 | 742 [620–930] | 18 177 |
| Z · Toujours 0 | 0 | 24/24 | 363,5 [263–373] | 8 614 |
| U · Toujours 1 | 24 576 | 24/24 | 363,5 [279–370] | 8 630 |
| T · Une émission naturelle sur seize | 426 | 11/24 | 398 [263–421] | 17 556 |

Aucun reverrouillage avant la fin parmi les 101 sessions ayant décroché. Dans R, il subsiste de 2 à 7 émissions à partir du tick de perte inclus selon la graine. L'absence complète d'émissions n'est donc pas indispensable à la rechute.

### Comparaisons appariées

Les colonnes indiquent quels bras décrochent au moins une fois. Le code à deux chiffres du JSON suit l'ordre des bras, 1 pour rechute. Les différences sont exprimées en points de pourcentage, premier bras moins second.

| Paire | Aucun (00) | Second seul (01) | Premier seul (10) | Les deux (11) | Différence |
|---|---:|---:|---:|---:|---:|
| R / D | 0 | 0 | 24 | 0 | +100 |
| Z / D | 0 | 0 | 24 | 0 | +100 |
| U / D | 0 | 0 | 24 | 0 | +100 |
| T / N | 6 | 7 | 0 | 11 | −29,17 |
| N / D | 6 | 0 | 18 | 0 | +75 |

Le critère principal strict R/D est satisfait sans contre-exemple dans ce lot. La séquence rare conserve une position active de la séquence dense dans chacun des 16 blocs. Le contrôle U montre qu'une stimulation maximale peut aussi faire perdre le délai. Face à un signal constant, connaître l'émission peut cesser d'améliorer la prédiction par rapport à la seule réponse précédente. C'est une interprétation compatible avec les gains observés.

### Ce qui résiste à une explication par la fréquence seule

**Rechutes spontanées.** Dans les 18 N qui décrochent, la dernière émission active antérieure précède la perte de 329 à 400 ticks (médiane 395,5). Aucun antécédent manquant. Aucune nouvelle émission active du décrochage à la fin. D prévient la rechute dans les 18 paires. Le banc remplace toutefois le signal dès 177, avant les pertes. Il n'établit pas qu'une relance tardive suffirait ni pourquoi la cellule 8 cesse de franchir 84.

**Résultat contraire à une réduction monotone du verrouillage.** T ne crée aucune perte supplémentaire face à N. Il en évite sept, graines 41 001, 41 005, 41 007, 41 008, 41 014, 41 017 et 41 021. En T, les 13 essais qui tiennent ont 448 à 499 émissions naturelles avant filtrage, dont 28 à 32 passent. Les 11 essais qui décrochent n'en ont que 0 à 90, dont 0 à 6 passent. Ces plages sont descriptives, sans nouveau seuil. Filtrer les émissions courantes change les réponses reçues et donc la production future. T ne rejoue pas un seizième d'une bande N figée.

**Limite causale.** L'expérience établit une condition suffisante sur ces trajectoires sous intervention. La densité, les transitions et les espacements changent ensemble. Aucune loi universelle de décrochement ni aucun taux d'erreur humain n'en découlent. Une prochaine expérience pourrait conserver strictement le même nombre de bits actifs et varier leur répartition temporelle, avec des départs appariés et les mêmes paramètres.

## Intégrité et échecs techniques

- 144/144 traces complètes, 172 800 ticks. Copie exacte, signal restauré, lois d'émission et préfixes vérifiés. Les 172 800 états canoniques à [phase fixe](PASS_11_PHASE.md) concordent avec la fin audio. L'ancien critère de cadence des retours audio échoue encore sur 144/144 traces. Il reste séparé du verdict de phase.
- Un second calcul Python à partir des états binaires, sans émulateur, reproduit les tables de probabilités et les 1 555 200 moyennes entières d'erreur de Brier. Les 101 sorties se produisent à un gain compris entre 763 et 768 inclus. Aucune sortie au-dessus du seuil, aucune sortie attendue manquante. Le contrôle vérifie également la loi de copie, les 148 octets par tick entre les deux lectures et les premières pertes consignées.
- Les distances depuis l'émission précédente et les délais de perte sont vides en l'absence de perte, sauf `elapsed` qui porte alors la censure 1 024. Dans les relevés locaux, `ticks.csv` conserve le bit naturel calculé depuis le signal restauré. `channel.csv` distingue explicitement naturel et effectif. La colonne `gain3` est la différence signée des erreurs de base et du délai 3. Les commandes et les états complets sont régénérables localement.

## Reproduction

Depuis la racine avec la ROM et les symboles de référence du [banc PASS 11](PASS_11_BANC.md), utiliser un dossier neuf et Python sans optimisation.

```sh
python -B experiments/pass11_rare.py build/p11_rare_run --workers 12
python -B experiments/pass11_rare_check.py build/p11_rare_run
python -B -c "from pathlib import Path as P; assert all((P('build/p11_rare_run')/f).read_text()==(P('docs/reports/data/pass11')/f).read_text() for f in ('rare.csv','rare.json'))"
```

La synthèse et les empreintes des bandes et états sont versionnées. Les fichiers de ROM, de sauvegarde et les traces locales volumineuses restent hors dépôt.
