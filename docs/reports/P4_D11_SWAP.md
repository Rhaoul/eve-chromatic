# P4 · délai 11, inversion de l’issue par une seule lecture

**Dans chacun des 78 états, (33,33) entraîne l’extinction au tick 23
et (34,34) permet la survie jusqu’à 512.** Une seule mise à jour des
lectures au tick 13 suffit à inverser l’issue dans les deux sens sur
cette cohorte. Aucun échec du profil strict.

[Préenregistrement dd61529](P4_D11_SWAP_PROTOCOL.md) ·
[Paires](data/p4_d11_swap/pairs.csv) · [Issues](data/p4_d11_swap/outcomes.csv)
· [Ticks clés](data/p4_d11_swap/ticks.csv) · [Traces](data/p4_d11_swap/runs.bin.xz)
· [Contrôles](data/p4_d11_swap/parity.json)

## Comparaison à état fixé

Base `8c9e9ab`. Pour chaque graine de [P4_D11](P4_D11.md), les trois
bras repartent des mêmes 148 octets après 12. N conserve la boucle intacte.
Les bras 33 et 34 substituent uniquement les deux lectures de la cellule
0 à 13. Les signaux émis par les voisins restent intacts. Toutes les
lectures redeviennent naturelles à 14. Chaque bras est suivi jusqu’à
512, y compris après extinction (signal et énergie simultanément nuls).

| Lectures de N à 13 | États | Survies N | Survies sous 33 | Survies sous 34 |
|---|---:|---:|---:|---:|
| (32,32) | 5 | 0 | 0 | 5 |
| (33,33) | 71 | 0 | 0 | 71 |
| (34,34) | 2 | 2 | 0 | 2 |
| Total | 78 | 2 | 0 | 78 |

Face à N, 33 provoque deux extinctions et 34 en évite 76. Les trois
autres profils appariés (deux survies, deux extinctions, inversion
opposée) sont absents. Aucune reprise après extinction. Chaque changement
d’issue accompagne une première différence de sortie à 13. Les 78 autres
comparaisons avec N sont identiques sur les 500 ticks, y compris les
cinq substitutions de 32 par 33.

## Chaîne observée

Les 78 cellules démarrent le tick 13 avec un signal de 102, une charge
de 179, une énergie de 12, un poids gauche de 32 et une réserve de 62.
Pour deux lectures égales à v, la diffusion vaut ⌊(102 + v)/2⌋. Les
valeurs 32 et 33 donnent 67. La valeur 34 donne 68. Les deux bras
absorbent 10 et disposent de 20 après coût basal. La commande vaut
diffusion − 25 − 44 + 2. Seul l’octet du signal central diffère
entre les deux sorties de 180 octets à 13, dans les 78 comparaisons.

| Tick | Signal 33 / 34 | Absorption 33 / 34 | Énergie finale 33 / 34 |
|---|---:|---:|---:|
| 13 | 0 / 1 | 10 / 10 | 20 / 20 |
| 14 | 0 / 0 | 0 / 4 | 18 / 22 |
| 22 | 0 / 0 | 0 / 0 | 2 / 6 |
| 23 | 0 / 1 à 2 | 0 / 0 | 0 / 4 |
| 24 | 0 / 4 à 6 | 0 / 4 | 0 / 6 |
| 512 | 0 / 65 à 68 | 0 / 6 | 0 / 120 à 128 |

À 23 sous 33, le coût basal consomme les deux unités restantes, même
pour les 24 états qui lisent alors (53,53). Sous 34, 12 cellules émettent
1 et 66 émettent 2. Toutes absorbent 4 au tick suivant.

Les survivantes naturelles 774052 et 774117 retrouvent sous 34 leurs
couples (signal, énergie) à 512, respectivement (68,126) et (67,124).
Sous 33, toutes deux s’éteignent à 23.

## Portée et limites

L’intervention isole l’effet du couple de lectures dans ces états
sélectionnés au délai 11. Le signal de 1 à 13 peut aussi modifier la
réponse des voisins. L’essai ne démontre donc pas que les quatre unités
absorbées à 14 suffiraient à elles seules. Une prochaine ablation pourrait
croiser, après 14, l’énergie de 0 et le reste de l’état des deux bras
pour séparer leurs contributions. Aucune estimation de fréquence sur une
grille indépendante ni au-delà de 512.

## Vérification et reproduction

Deux flux C99 concordent (GCC 16.1.0 MSYS2). Pour les 234 trajectoires,
le rejeu continu depuis P4 reproduit la restauration à chaque tick.
Les 78 témoins N reproduisent intégralement l’archive. Python 3.12.9
recalcule 1 872 000 transitions cellulaires. Les quatre contrôles PyBoy
à phase fixe portent sur N uniquement (774052, 774117, 774001, 774128),
774 ticks chacun. Le recomptage reproduit les trois CSV octet pour octet.
Noyau, ROM, oubli et seuils inchangés.

```sh
python -B experiments/p4_d11_swap.py build/p4_d11_swap
python -B experiments/p4_d11_swap_summary.py build/p4_d11_swap/analysis build/p4_d11_swap/analysis
python -B experiments/p4_d11_swap_summary.py docs/reports/data/p4_d11_swap build/p4_d11_swap/recount
```

Dossier neuf pour la collecte. Archive dans l’ordre des graines du JSON,
puis N (0), 33, 34, ticks 13 à 512. Chaque ligne binaire contient
148 octets d’état, 16 entrées et 16 absorptions. Les dates nulles
indiquent l’absence d’événement à 512.
