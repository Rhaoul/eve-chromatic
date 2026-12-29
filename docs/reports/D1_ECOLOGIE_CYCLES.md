# D1 — Le régime stable et le régime retrouvé (29 décembre 2026)

**Qualification du pilote du 28 décembre : les huit témoins M à masque apparié finissent eux aussi par se stabiliser.** F est déjà dans son régime tardif à la coupe ; M vient d'être amputé artificiellement à cet instant. Les régimes atteints restent distincts. La constance sur toute la fenêtre n'est donc pas équivalente à une stabilité exclusive de F.

[Rapport D1 original](D1_ECOLOGIE_PILOTE.md) · [Code de relecture](../../experiments/d1_cycles.py) · [Relance native](../../experiments/d1_cycles.c) · [48 lignes de mesures](data/d1_cycles/cycles.csv) · [Empreintes](data/d1_cycles/parity.json).

## 1. Réanalyse de la trace originale

Base `368430f8646de2a949710169c80332d395401a6c`. Le pilote D1 natif a été intégralement régénéré ; les empreintes des 70 888 lignes et de la synthèse sont identiques aux archives. Analyse post hoc, exclusivement sur les huit graines et la durée de famine 48 ticks (coupe au tick 432). Aucun nouveau lot consommé.

On cherche le premier état récurrent sur les **80 octets** des cellules et du milieu, puis on vérifie que la même séquence de période p se répète exactement jusqu'à la fin de la fenêtre. La recherche commence à la coupe pour les bras libres et après l'impulsion pour les bras sondés. Les ensembles de valeurs d'un cycle sont comparés indépendamment de la phase. Les 148 octets ne sont pas déclarés constants : l'horloge, le RNG et éventuellement le prédicteur continuent à évoluer.

Les sites 0 et 8 sont absorbants dans ces 16 départs F/M. Sans autre entrée après la sonde, la seule commande endogène ordinaire cible le site 8, éteint. Avec une régénération nominale constante, la dynamique de ces 80 octets est autonome dans le régime testé. La répétition exacte sous ces conditions ne se réduit pas à une projection graphique ni à un cycle accidentel de la graine.

| Graine (suffixe) | F : début / période | M : début / période | L1 F−M signal à +64 | L1 F−M énergie à +64 |
|---:|---:|---:|---:|---:|
| 1 | 0 / 1 | 59 / 1 | 28 | 138 |
| 2 | 0 / 1 | 63 / 1 | 20 | 158 |
| 3 | 0 / 1 | 54 / 1 | 30 | 234 |
| 4 | 0 / 1 | 51 / 1 | 24 | 274 |
| 5 | 0 / 1 | 60 / 1 | 26 | 264 |
| 6 | 0 / 2 | 62 / 2 | 30 | 258 |
| 7 | 0 / 1 | 54 / 1 | 34 | 252 |
| 8 | 0 / 1 | 63 / 1 | 24 | 248 |

Les délais sont comptés depuis la coupe. Tous les ensembles de cycles F/M sont disjoints (8/8), même après établissement des deux régimes. F a déjà bénéficié de 128 ticks de reprise ; le temps de relaxation de M est mesuré depuis sa neutralisation. On ne peut donc pas conclure de ces délais que F se stabilise plus vite sous une horloge biologique commune. On peut en revanche établir que la neutralisation au moment de la coupe ne reproduit pas le même régime final.

## 2. La sonde produit un autre cycle

Dans le test initial, les huit F sondés atteignent un cycle différent, disjoint de leur propre cycle libre ; le début du nouveau cycle se situe entre +18 et +23. Six points fixes, deux cycles de période deux. Les huit M sondés aboutissent aussi à des cycles disjoints de leur libre. Le résultat 0/72 retours exacts du pilote reste inchangé. Pour les seize F/M à 48, l'écart de retour ne peut pas s'expliquer uniquement par un déphasage du même cycle.

Pour les huit F, les projections analytiques de l'anneau (tuiles des signaux, poids, palettes, halo et bit moteur) sont identiques entre avec et sans sonde sur les 128 derniers ticks dans sept cas. La graine 5 est l'exception. Les valeurs d'état ne suffisent donc pas à supposer une différence d'affichage directe. Il ne s'agit pas de mesures de framebuffer, PCM ou perception réelle ; aucune deuxième action n'a testé l'utilité de cette trace.

## 3. Contrôle différé ajouté après observation

Faire évoluer chaque état F et M librement jusqu'à +64, puis répéter l'épreuve depuis exactement son propre état complet. Refaire le test à +65 pour sonder l'autre phase possible. L'entrée unique est toujours la même assignation hôte de 128 au site commun du pilote. Le suivi après chaque coupe dure 256 ticks. Aucune nouvelle extinction n'est possible dans les sites déjà absorbants ; la vérification des masques est conservée. Ce contrôle égalise l'âge et permet aux deux bras d'avoir déjà atteint un régime, mais ne fixe ni le temps depuis chaque perte cellulaire, ni les énergies ou poids.

| Attente | F et M sondés : cycles disjoints de leur libre | F : résidu signal supérieur à M | F : résidu énergie supérieur à M |
|---:|---:|---:|---:|
| 0 (pilote) | 16/16 | 7/8 | 6/8 |
| 64 | 16/16 | 7/8 | 7/8 |
| 65 | 16/16 | 7/8 | 7/8 |

L'exception du résidu signal change (graine 2 à la coupe, graine 5 après attente). Le contraste descriptif résiste au délai, mais le classement n'est pas une loi générale.

**Comparer la destination de la sonde plutôt que sa seule distance :**
- À +64 versus +65, les ensembles des cycles sondés sont identiques dans chacun des huit F et huit M. En graine 6, le résidu de même tick change néanmoins (par exemple X de F : 13 puis 14).
- À la coupe initiale versus +64, les huit F sondés retrouvent les mêmes ensembles de cycles ; aucun des huit M sondés ne le fait. L'état de relaxation de M au moment de l'épreuve compte donc dans ce pilote.
- Pour chaque attente différée, les projections analytiques tardives sonde/libre sont égales dans 7/8 F et 8/8 M.

Ces essais restent interventionnels et natifs. Ils ne démontrent ni amélioration de résilience, ni mémoire fonctionnelle pour une deuxième action, ni différence perceptible. Une perturbation peut sélectionner un autre régime durable de l'anneau ; ce régime n'est pas en soi une adaptation.

## Intégrité et reproduction

GCC 14.2.0, Python 3.12.16 ; mêmes flags C99 stricts. La branche libre et la branche sondée repartent des mêmes 148 octets à chaque coupe ; les états, tirages et entrées sont vérifiés. Les branches libres différées reproduisent exactement les 148 octets de la trace originale sur leur portion commune. Deux exécutions natives des deux fenêtres différées sont identiques. La deuxième analyse reproduit le CSV. Le flux original doit correspondre à son empreinte LF ; les sorties différées sont normalisées LF pour comparer les empreintes entre plateformes. Aucun changement de noyau ni validation sous PyBoy.

```sh
python -B experiments/d1_ecologie.py build/d1_pilot
python -B experiments/d1_cycles.py build/d1_pilot/run1.csv build/d1_cycles
```

Dossiers neufs. La seconde commande produit `cycles.csv`, les deux traces différées `wait64.csv` et `wait65.csv` et leurs empreintes. Dans les mesures, `free_start` et `pulse_start` sont relatifs à la coupe de l'épreuve ; `FM_x64` et `FM_e64` sont les distances entre F et M libres au 64e tick de cette épreuve, et `late_projection_equal` compare le libre au sondé aux ticks 129–256. La synthèse suffit à relire les résultats, le code régénère les traces.

## Suite

Avant d'ouvrir la confirmation : vérifier la parité native/ROM sur des témoins sélectionnés et préenregistrer une comparaison des régimes. Pour réduire le biais temporel, ajouter un témoin M construit dès la fin de la famine puis relaxé 128 ticks, ou un témoin où les neutralisations individuelles suivent exactement les dates de perte de F tout en maintenant la régénération. Déclarer ces deux interventions distinctes et garder le témoin M historique. Définir les métriques et les conditions d'éligibilité avant les graines inédites. Aucun changement d'interface, aucune intervention sur une sauvegarde personnelle, aucune modification du pilote humain.
