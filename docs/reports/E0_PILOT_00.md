# E0 / Pilot 00 — impulsion et saturation

Date : 2026-12-08. Code de référence : 05cf02311bd1e499f3ff89256c3e4bed84f6c1f4.

## Méthode et intégrité

Exécution sur x86_64, cc GCC Debian 14.2.0-19 (14.2.0). Les SHA des blobs core/eve.c, core/eve.h, tests/test_eve.c, Makefile et platforms/native/demo.c de la copie locale ont été comparés aux SHA GitHub : concordance pour les cinq.

```sh
make test sanitize all
./build/eve_demo > trace.csv
```

Tests de fumée et ASan/UBSan réussis ; sizeof(EveState)=36 octets sur l'hôte. Le CSV contient 2048 lignes de données (128 ticks × 16 cellules). État initial nul ; une impulsion de 128 sur cellule 0 au tick 1 ; silence ensuite. Aucun hasard.

## Observation

| Tick | Somme des signaux (max 4080) | Signal max |
|---:|---:|---:|
| 1 | 124 | 124 |
| 2 | 173 | 58 |
| 3 | 237 | 81 |
| 8 | 1231 | 243 |
| 16 | 3672 | 255 |
| 32 | 4080 | 255 |
| 64 | 4080 | 255 |
| 128 | 4080 | 255 |

Premier tick avec tous les signaux à 255 : 18.
Premier tick avec tous les signaux ET toutes les charges à 255 : 28.
L'état reste saturé jusqu'au tick 128.

## Interprétation et vérification analytique

Pour u=0, l'état uniforme x=r=255 est un point fixe de la loi actuelle : drive=255+127-63-4=315, donc x'=255 ; r'=clip8(255-8+31)=255. Le réseau ne peut donc pas sortir de cet état sans changement de loi ou entrée d'un autre type. Avec des stimuli uniquement positifs, il reste aussi bloqué. Le repos nul est également absorbant. Le système est déterministe mais cette expérience ne démontre ni homéostasie ni autonomie. La charge actuelle n'est pas suffisante pour empêcher ce verrouillage.

## Prochaine expérience

Conserver le témoin exactement tel quel. Dans PASS 01, ajouter des variantes distinctes : (a) charge supprimée ; (b) couplage supprimé ; (c) gain total de transmission réduit et/ou charge inhibitrice plus forte, une variable à la fois. Prévoir des scénarios et métriques avant la campagne de comparaison, mesurer extinction, verrouillage, durée de réponse et réponse à un second stimulus après délai. Un système toujours silencieux n'est pas un succès supérieur à un système toujours saturé. Ne pas sélectionner une loi parce que son rendu paraît vivant.

Ce pilote n'est pas une campagne contrôlée et ne valide pas les performances sur SM83. Aucun essai ROM/émulateur/Chromatic.
