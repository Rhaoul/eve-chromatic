# P4 · après 14, l’échange d’énergie inverse l’issue

**Dans les 78 états appariés, changer uniquement l’énergie de la cellule
0 après 14 suffit à inverser l’issue dans les deux sens.** À 18 unités,
la cellule s’éteint à 23. À 22, elle recommence à absorber à 24 et
survit jusqu’à 512. Les différences entre les deux bases modifient
certaines trajectoires sans changer ces issues.

[Préenregistrement f40be55](P4_D11_ENERGY_PROTOCOL.md) ·
[Profils par graine](data/p4_d11_energy/profiles.csv) ·
[Issues](data/p4_d11_energy/outcomes.csv) ·
[Comparaisons à énergie égale](data/p4_d11_energy/pairs.csv) ·
[Ticks clés](data/p4_d11_energy/ticks.csv)

## Intervention et témoins

Base `044e373`. Les 78 graines du [délai 11](P4_D11_SWAP.md) fournissent
chacune deux états après 14. B33 et B34 désignent les bases issues des
lectures (33,33) et (34,34) au seul tick 13. Le banc fixe une fois
l’énergie centrale à 18 ou 22, sans toucher aux 147 autres octets.
La réserve reste celle de la base. La boucle évolue librement de 15 à 512.

| Base | Énergie après 14 | Statut | Extinctions à 23 | Survies à 512 |
|---|---:|---|---:|---:|
| B33 | 18 | Témoin | 78 | 0 |
| B33 | 22 | Échange | 0 | 78 |
| B34 | 18 | Échange | 78 | 0 |
| B34 | 22 | Témoin | 0 | 78 |

L’ajout de quatre unités évite 78 extinctions sur B33. Leur retrait
provoque 78 extinctions sur B34. Un seul profil sur les 78 graines,
aucune exception, aucune reprise après extinction (premier zéro simultané
du signal et de l’énergie). Les 312 branches partagent 78 histoires.

## Quand l’énergie change l’issue

| Tick | Énergie pour 18 / 22 | Signal pour 18 / 22 | Absorption pour 18 / 22 |
|---|---:|---:|---:|
| 15 | 16 / 20 | 0 / 0 | 0 / 0 |
| 22 | 2 / 6 | 0 / 0 | 0 / 0 |
| 23 | 0 / 4 | 0 / 1 à 2 | 0 / 0 |
| 24 | 0 / 6 | 0 / 4 à 6 | 0 / 4 |
| 512 | 0 / 120 à 128 | 0 / 65 à 68 | 0 / 6 |

À 15, les réserves centrales des deux bases sont déjà revenues à 64.
À 23, les voisins fournissent des signaux de 51 à 53. Avec deux unités
restantes, le coût basal épuise l’énergie avant le calcul du signal.
Avec six unités, il en reste quatre. Dans chacune des deux bases,
12 cellules produisent 1 et 66 produisent 2. Toutes peuvent ainsi
absorber au tick suivant. Aucune absorption après 14 dans les bras à 18.

Les survivantes naturelles 774052 et 774117 suivent le même profil.
À 22 unités, les deux bases donnent à 512 les couples (signal, énergie)
(68,126) pour 774052 et (67,124) pour 774117. À 18 unités, toutes deux
atteignent (0,0) au tick 23.

## Ce que le reste de l’état conserve

Après 14, une fois l’énergie égalisée, la réserve de 0 diffère dans
les 78 paires (64 sur B33 et 60 sur B34). C’est le seul écart dans
61 paires. Pour les 17 autres, les signaux des cellules 1 et 15
diffèrent aussi. Aucun autre octet ne diffère.

- Pour chaque niveau d’énergie, 70 paires donnent des traces identiques
  dès 15 et jusqu’à 512. Les huit autres diffèrent à chacune des 498
  mises à jour. À 15, les écarts d’état à 18 portent sur les signaux
  de 1 et 15 dans cinq cas, de 2 et 14 dans trois cas.
- À 18, les quatre champs centraux restent identiques entre bases dans
  les 78 paires tout au long du suivi.
- À 22, la cellule 0 diverge entre bases à 24 dans sept paires et à 25
  pour 774060. Derniers écarts à 48 pour 774088 et à 136 pour 774089.
  Pour 774034, 774060, 774068, 774076, 774091 et 774101, un écart
  central subsiste à 512. Toutes ces cellules survivent.

L’effet causal de l’énergie est établi pour ces deux valeurs, sur ces
bases et à cet instant. La boucle voisine reste active dans les quatre
bras. L’expérience ne mesure donc pas la survie en son absence. Elle ne
fixe pas non plus le seuil minimal de récupération. Tester séparément
19, 20 et 21 dans les deux bases permettrait de le rechercher et de
vérifier si les écarts entre bases deviennent décisifs près de ce seuil.

## Contrôles et reproduction

Deux flux C99 concordent (GCC 16.1.0 MSYS2). Les 147 octets conservés
sont contrôlés pour chaque bras. Le rejeu continu depuis P4 reproduit
chaque restauration. Les 156 témoins reproduisent intégralement leurs
archives. Python 3.12.9 recalcule 2 486 016 transitions cellulaires.
Les quatre contrôles PyBoy à phase fixe portent sur N intacte, 774 ticks
par graine. Le recomptage reproduit les quatre CSV à l’identique.
Noyau, ROM, oubli et seuils inchangés.

```sh
python -B experiments/p4_d11_energy.py build/p4_d11_energy
python -B experiments/p4_d11_energy_summary.py build/p4_d11_energy/analysis build/p4_d11_energy/analysis
python -B experiments/p4_d11_energy_summary.py docs/reports/data/p4_d11_energy build/p4_d11_energy/recount
```

Dossier neuf pour la collecte. [Traces](data/p4_d11_energy/runs.bin.xz)
dans l’ordre des graines et des bras du [JSON](data/p4_d11_energy/parity.json),
puis ticks 15 à 512, avec 148 octets d’état, 16 entrées et 16 absorptions.
Dates nulles si événement absent. Les indices d’octet commencent à zéro.
Les comparaisons central, state et trace portent respectivement sur les
4, 148 et 180 premiers octets de chaque ligne.
