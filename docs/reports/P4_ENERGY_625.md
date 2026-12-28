# P4 · L’énergie de 5 est le seul écart après 625

[Préenregistrement](P4_ENERGY_625_PROTOCOL.md) `dcf4544` sur `c39ca1f`.
**Échanger 163 et 164 en cellule 5 transfère X5 à 626 et X8 à 632
dans les deux sens aux deux délais.** Le contrôle des 148 octets
précise la portée du résultat. L’énergie de 5 (position 22) est déjà
l’unique écart après 625. Sa substitution reconstitue entièrement
l’état du donneur. Les 507 ticks suivants reproduisent son flux
octet par octet, entrées et absorptions comprises.

## Coupe et trajectoires

[Durée de 13 ticks](P4_DURATION_613.md), graine 779041, délais 1 et 3.
L et H désignent les copies dont la réserve de 5 valait respectivement
63 et 64 après 612. Entrée commune de 255 en 5 de 613 à 625 inclus.
À 623, les absorptions valent 9 et 10 et les deux réserves reviennent
à 6. À 625, elles valent toujours 6. Les deux copies ont X5 = 255
et une charge de 255. Copier uniquement l’énergie une fois après
625, sur des états frais. Garder les 147 autres octets du receveur.
Aucune stimulation supplémentaire de 626 à 1132 inclus.

| Trajectoire | Énergie après 625 | X5 à 626 | X6 à 627 | X7 à 630 | X7 à 631 | X8 à 632 |
|---|---:|---:|---:|---:|---:|---:|
| L témoin | 163 | 69 | 60 | 79 | 87 | 59 |
| H → L | 164 | 70 | 61 | 80 | 86 | 58 |
| H témoin | 164 | 70 | 61 | 80 | 86 | 58 |
| L → H | 163 | 69 | 60 | 79 | 87 | 59 |

À 626, l’absorption de 6 et le coût basal de 2 donnent 167 ou 168
unités disponibles. Leur quotient entier par 8 passe de 20 à 21.
Avec une diffusion de 175 et deux coûts de 63, X5 vaut 69 ou 70.
L’ordre des signaux s’inverse en 7 entre 630 et 631. À 632, X9
précédent vaut 87 et X8 précédent 117. Pour X7 = 87 ou 86, les
numérateurs en 8 valent 13 056 et 13 024. La division entière par
128 donne 102 et 101, puis X8 vaut 59 et 58.

## Écarts face au receveur intact

Résultats identiques dans les deux orientations en valeur absolue.
Les bornes indiquent les premier et dernier écarts, avec des retours
à égalité entre les deux. Les comptes sont par orientation.

| Mesure | Premier tick | Dernier tick | Ticks différents, délai 1 | Délai 3 | Maximum absolu |
|---|---:|---:|---:|---:|---:|
| X5 | 626 | 1117 | 119 | 114 | 4 |
| X6 | 627 | 1110 | 86 | 85 | 3 |
| X7 | 630 | 769 | 66 | 66 | 2 |
| X8 | 632 | 770 | 49 | 49 | 2 |
| Bit de 8 (seuil 84) | aucun | aucun | 0 | 0 | 0 |

Aucun échec de transfert au donneur. Les états des deux témoins
restent distincts à 1132. La différence d’énergie suffit à reproduire
les deux suites dans ces états précis. Les deux délais proviennent
d’une seule graine. Le test ne démontre ni l’indispensabilité de
chaque intermédiaire ni le transfert entre états restant distincts.
La prochaine coupe utile est après 626. Échanger alors X5 seul,
sans copier l’énergie, permettrait de tester si X8 à 632 et la suite
de ses 49 écarts dépendent encore de l’énergie résiduelle.

## Reproduction

[Analyse Python](../../experiments/p4_energy_625.py) 3.12.9 et
[pilote C99](../../experiments/p4_follow_601.c) inchangé, GCC MSYS2
16.1.0 -O2. Le paramètre 601 du pilote historique commande une
boucle autonome de 512 pas. L’état restauré est celui de 625.
Seuls les 507 premiers pas sont conservés et analysés. Les quatre
témoins intacts reproduisent l’archive de 626 à 1132. Deux flux
natifs concordants, octets, restaurations, entrées et tirages
vérifiés, 64 896 transitions cellulaires recalculées. Les trois
tableaux se reproduisent octet par octet. Banc natif seul, noyau,
ROM, oubli et seuils préservés.

```sh
python -B experiments/p4_energy_625.py build/energy625_new
python -B experiments/p4_energy_625.py docs/reports/data/p4_energy_625 build/energy625_check
```

[Synthèse](data/p4_energy_625/summary.csv),
[suivi](data/p4_energy_625/ticks.csv), [calculs de 626 à 632](data/p4_energy_625/terms.csv),
[flux](data/p4_energy_625/runs.xz) et [empreinte](data/p4_energy_625/sha256.txt).
Ordre délai 1 puis 3, receveur L puis H, témoin puis échange,
507 enregistrements de 180 octets par branche. Dans la synthèse,
before et after listent les positions différentes du donneur
à la coupe. Une liste vide signifie l’égalité.
