# P4 · Deux voisins à 580, une charge et un voisin à 592

**Aux quatre paires, le transfert réciproque du signal à 580 exige
les cellules 7 et 9 ensemble. Celui du bit à 592 exige la charge de 8
et au moins un des deux voisins.** Parmi les combinaisons testées,
seul le transfert des trois facteurs reproduit les deux réponses
simultanément. Les deux prévisions du protocole tiennent. Pour le
bit, le troisième facteur est superflu.

[Préenregistrement 6f216e3](P4_NEIGHBOURS_576_PROTOCOL.md) ·
[Transferts](data/p4_neighbours_576/transfers.csv) ·
[Réponses par sens](data/p4_neighbours_576/outcomes.csv) ·
[Calculs de 577 à 592](data/p4_neighbours_576/early.csv) ·
[Interactions](data/p4_neighbours_576/interactions.csv)

## Intervention

Base `2ec28b3`. Reprise des [quatre paires](P4_LOCAL_576.md) de
779041 après 576, délais 1 et 3, masque A = 7 ou 11, B = 15.
Deux couples à réflexion près. Les 32 délais de la campagne initiale
ne sont pas rééchantillonnés. Chaque combinaison repart des états
originaux, dans les deux sens. Q désigne la charge de 8, L la cellule
7 entière et R la cellule 9 entière. Les réserves du milieu restent
au receveur. Un échange complet distinct sert de témoin positif.

À 576, Q vaut 214 dans A et 215 dans B. Pour chacun des voisins,
le couple (signal, charge) vaut (89, 65) dans A et (90, 64) dans B.
Énergie et poids des voisins sont déjà identiques entre histoires.
La réponse est la différence signée avec sonde moins sans sonde,
séparément pour le signal de 8 et pour le bit (signal ≥ 84).
La sonde ajoute une unité en 8 à 577 seulement.

## Résultats du croisement

Même tableau pour les quatre paires. Chaque couple indique les
réponses du receveur A puis du receveur B. Un transfert réciproque
inverse exactement les deux réponses de référence.

| Transfert | Signal à 580 (A, B) | Bit à 592 (A, B) | Deux critères transférés |
|---|---:|---:|---:|
| Aucun | −1, 0 | +1, 0 | 0/4 |
| Q | −1, 0 | 0, 0 | 0/4 |
| L | −1, −1 | +1, 0 | 0/4 |
| R | −1, −1 | +1, 0 | 0/4 |
| Q + L | −1, −1 | 0, +1 | 0/4 |
| Q + R | −1, −1 | 0, +1 | 0/4 |
| L + R | 0, −1 | 0, 0 | 0/4 |
| Q + L + R | 0, −1 | 0, +1 | 4/4 |
| État complet | 0, −1 | 0, +1 | 4/4 |

### Tick 580 · Arrondi de la diffusion

Le poids de 8 vaut 32. Le numérateur entier de diffusion est
`32 × (signal7 + signal9) + 64 × signal8` avant mise à jour.
La division entière par 128 donne 40 à 5 120 et 39 à 5 088.
Les autres termes sont identiques dans toutes les branches.
Les charges 209 et 210 donnent toutes deux 52 après division par
quatre. La commande vaut donc diffusion − 6 − 52 + 31.

| Configuration | Numérateur libre → sondé | Diffusion | Signal de 8 |
|---|---:|---:|---:|
| A sans échange ou B recevant les deux voisins | 5 120 → 5 056 | 40 → 39 | 13 → 12 |
| Un voisin transféré, dans les deux sens | 5 120 → 5 088 | 40 → 39 | 13 → 12 |
| B sans échange ou A recevant les deux voisins | 5 184 → 5 184 | 40 → 40 | 13 → 13 |

Ces lignes valent avec et sans Q. Un seul voisin suffit à faire
apparaître la réponse −1 chez B, mais il faut les deux pour la
supprimer chez A. L’interaction L × R vaut +1 dans les deux sens.

### Tick 592 · Deux contributions d’une unité

Le signal libre de 8 vaut 82 partout. Le signal sondé vaut 84
exactement quand la diffusion passe de 35 à 36 et que la pénalité
de charge passe de 43 à 42 (charge entrante 172 → 171). Les autres
termes restent fixes. L’entrée endogène vaut 64 et la sonde de 577
n’est plus appliquée.

- Libre, 35 − 5 + 64 − 43 + 31 = 82.
- Sondé avec franchissement, 36 − 5 + 64 − 42 + 31 = 84.

Chez B, Q seule et chaque voisin seul échouent à reproduire le
franchissement. Avec Q et un voisin, le numérateur sondé atteint
4 640, au-dessus du seuil entier 4 608. Avec Q et les deux voisins,
il vaut exactement 4 608. Chez A, Q seule ou les deux voisins sans
Q suppriment la réponse. Les interactions Q × L et Q × R valent
chacune +1 sur le bit chez B. Le terme à trois facteurs vaut −1
chez B, +1 chez A. Ces différences sont calculées par inclusion et
exclusion autour de la branche sans échange. Elles décrivent la
réponse mesurée sans établir la nécessité de chaque champ du voisin.

## Suivi jusqu’à 1088 et échecs

Les minima réciproques du bit sur 512 ticks restent Q + L et Q + R.
Pour le signal entier, L + R suffit uniquement de B vers A.
Dans le sens inverse, la première différence au donneur survient à
586. Avec Q et un seul voisin, B reproduit le bit du donneur mais
le signal entier diverge à 601. Chez A, il diffère déjà à 580.

Q + L + R transfère réciproquement les deux séries de réponse.
Une vérification complémentaire des flux bruts montre même que
les signaux libres et sondés de 8 reproduisent chacun ceux du donneur
pendant les 512 ticks. Dans ces 16 comparaisons, les 148 octets
d’état restent pourtant différents du donneur à 1088. L’identité de
sortie ne démontre donc pas une réunion des états complets.

Ces résultats concernent quatre paires apparentées d’une seule
graine. Les deux différences initiales de chaque voisin, signal et
charge, ont été transférées ensemble. La prochaine ablation pourrait
les dissocier à 576, avec et sans Q, pour déterminer laquelle des
deux contribue aux réponses à 580 et 592.

## Reproduction et contrôles

Banc natif C99 [p4_local_576.c](../../experiments/p4_local_576.c)
inchangé, GCC MSYS2 16.1.0, -O2, Python 3.12.9. Les 144 trajectoires
comprennent huit combinaisons et le témoin complet, deux receveurs,
deux conditions de sonde et quatre paires. Deux flux concordants,
contrôle des octets, tirages et sonde, reproduction exacte des
témoins historiques sans échange, Q seul et échange complet.
Recalcul entier de 1 179 648 transitions cellulaires. Les quatre
CSV se reproduisent octet par octet. Aucune nouvelle émulation.
Noyau, ROM, oubli et seuils inchangés.

```sh
python -B experiments/p4_neighbours_576.py build/p4_neighbours_576
python -B experiments/p4_neighbours_576.py docs/reports/data/p4_neighbours_576 build/p4_neighbours_576/recount
```

Dossier neuf pour la collecte. [Flux](data/p4_neighbours_576/runs.xz)
et [empreinte](data/p4_neighbours_576/sha256.txt). Par délai puis
masque croissants, ordre none, Q, L, QL, R, QR, LR, QLR, all.
Receveur A puis B, bras libre puis sondé. Par tick, 148 octets
d’état, 16 entrées et 16 absorptions. Les dates vides indiquent
l’absence d’écart. Dans les CSV, R désigne ici le voisin 9.
