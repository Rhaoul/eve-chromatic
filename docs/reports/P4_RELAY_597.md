# P4 · Pourquoi les signaux cessent d’être interchangeables à 597

[Protocole](P4_RELAY_597_PROTOCOL.md) `dd7ae1e` sur `9c8ec60`.
**À 596, deux interventions différentes font franchir la même
division entière à la cellule 6 au tick suivant. Après 597, changer
le signal de 7 d’une unité modifie aussi sa propre trajectoire et
le transfert échoue.** Même mécanisme par réflexion en 10 et 9.

## Comparaisons

Graine 779041, délais 1 et 3, masques historiques 7 et 11. Sur le
même fond B, les bras du [croisement initial](P4_CROSS_601.md)
ont reçu les trois charges de A à 576. Face à 31, le bras 29 a
conservé X7 de B, 23 a conservé X9 et 21 les deux. X est le signal,
Q la charge. La réponse est X8 sondé (+1 à 577) moins X8 libre
à 601. Le transfert réciproque exige que le bras incomplet passe
de 0 à −1 et 31 de −1 à 0, sur les quatre paires.

Les calculs suivants détaillent la trajectoire libre du receveur
29 avec Q6 et Q7 copiées de 31. Le retournement de résultat vient
du signal libre de 8 (23 ou 24). Le signal sondé à 601 vaut 23
dans ces comparaisons.

## De 596 à 597

Après 596, les signaux naturels (X6, X7) sont (85, 72) en 29 et
(86, 73) en 31. Le numérateur de diffusion en 6 vaut
`8 × X5 + 56 × X7 + 64 × X6`, avec X5 = 74. La division entière
par 128 passe à 79 à partir de **10 112**. Dans les trois cas,
les coûts entiers de signal et de charge et l’apport d’énergie
valent 21, 12 et 31.

| Échange après 596 | Numérateur en 6 | Diffusion | X6 à 597 | X7 à 597 | X8 libre à 601 |
|---|---:|---:|---:|---:|---:|
| Q6 + Q7 | 10 064 | 78 | 76 | 64 | 23 |
| Q6 + Q7 + X7 | 10 120 | 79 | 77 | 64 | 24 |
| Q6 + Q7 + X6 | 10 128 | 79 | 77 | 64 | 24 |

L’ajout de 56 ou de 64 suffit. En 7, les trois numérateurs
7 976, 8 040 et 7 984 donnent tous 62. X7 converge à 64.
Les deux triplets ont ainsi le même effet à 601 sans produire
exactement le même état à 597.

### Deuxième substitution après 597

Pour chaque triplet appliqué à 596, échanger à 597 les octets qui
diffèrent de la suite des deux charges seules. En 29, le triplet
avec X7 ne laisse que X6 différent parmi les 80 octets. Celui avec
X6 laisse aussi X5 différent. **X6 seul transfère réciproquement
l’issue dans les deux comparaisons**. X5 seul échoue. En 23, X10
réussit et X11 seul échoue. Cela donne 16 succès sur 16 pour le
signal du second rang, et 0 sur 8 pour celui du troisième rang
quand il diffère. L’échange des deux signaux et celui des 80 octets
réussissent chacun 16 fois sur 16.

Dans l’orientation initiale vers 31, les deux charges seules donnent
déjà 0 à 601, comme les triplets. Les 48 tests de seconde substitution
y sont non informatifs. La réciprocité du transfert initial et celle
de cette seconde expérience portent sur des comparaisons différentes.

## Après 597, réintroduire l’écart perdu

X7 vaut désormais 64 dans les deux bras naturels. Le copier revient
à échanger les charges seules. Pour séparer cette égalité d’un
changement de sensibilité, le banc réintroduit à 597 l’écart signé
observé à 596, puis son opposé, sur copies fraîches. En libre vers
29, cela donne ±1. Dans la copie sondée, l’écart initial est nul.
Les charges Q6 et Q7 sont cette fois copiées après 597.

| Intervention en 29 | X6 à 597 / 598 / 599 | X7 à 597 / 598 / 599 / 600 | X8 libre à 601 |
|---|---|---|---:|
| Charges seules | 76 / 70 / 77 | 64 / 83 / 63 / 57 | 23 |
| X7 + 1 | 76 / 71 / 78 | 65 / 84 / 62 / 57 | 23 |
| X7 − 1 | 76 / 70 / 78 | 63 / 84 / 62 / 57 | 23 |
| X6 + 1 | 77 / 71 / 78 | 64 / 83 / 63 / 58 | 24 |
| X6 − 1 | 75 / 71 / 78 | 64 / 83 / 63 / 58 | 24 |

- **Pourquoi les deux signes réussissent en 6.** À 598, avec X6 = 77,
  diffusion et coût de signal valent 71 et 19. Avec 75 ils valent
  70 et 18. Le solde est 52 dans les deux cas, contre 51 avec 76.
- **Pourquoi X7 échoue.** Les deux perturbations donnent X7 = 84
  à 598. À 599, le coût de signal passe de 20 à 21, à diffusion
  identique de 64. X7 tombe à 62 au lieu de 63. À 600, malgré
  X6 = 78 dans les quatre essais perturbés, le numérateur en 7
  vaut 6 720 au lieu de 6 784. La diffusion perd une unité. X7
  atteint 57 au lieu de 58, puis la diffusion en 8 reste à 42
  au lieu de 43 à 601.

Le défaut de contraste naturel n’explique donc pas à lui seul l’échec.
L’effet dépend aussi de la cellule perturbée et des divisions entières.
Les deux signes au premier rang échouent à transférer réciproquement
dans les 24 tests, y compris les interventions bilatérales. Ils
réussissent seulement vers 31. Au second rang les 24 tests réussissent
dans les deux orientations. Aucun résultat tiers. Ces essais portent
sur une seule amplitude non nulle et quatre paires apparentées
d’une graine. Ils ne démontrent ni symétrie générale des perturbations
ni chemin causal unique.

## Vérification et reproduction

| Série | Tests appariés | Réciproques | Un seul sens | Aucun | Non informatifs |
|---|---:|---:|---:|---:|---:|
| Croisements naturels et ablations | 2 304 | 92 | 2 120 | 92 | 0 |
| Écarts signés | 48 | 24 | 24 | 0 | 0 |
| Secondes substitutions | 120 | 48 | 0 | 24 | 48 |

Les tests naturels incluent les copies d’octets déjà égaux, donc
plusieurs listes peuvent redonner le même état. À 596, le retrait
de n’importe quel champ des triplets minimaux perd la réciprocité.
À 597, seul le triplet avec le signal éloigné reste minimal par côté.

[Banc Python](../../experiments/p4_relay_597.py) 3.12.9,
[pilote C99](../../experiments/p4_chain_601.c) inchangé,
GCC MSYS2 16.1.0 -O2. Deux flux identiques, 1 436 reprises distinctes,
1 396 contrôles historiques ou de continuité identiques octet par
octet, 109 440 transitions cellulaires recalculées. Restaurations,
substitutions et tirages vérifiés. Les deux tableaux se reproduisent
octet par octet. Banc natif, noyau, ROM, oubli et seuils inchangés.

```sh
python -B experiments/p4_relay_597.py build/relay_new
python -B experiments/p4_relay_597.py docs/reports/data/p4_relay_597 build/relay_check
```

[Issues](data/p4_relay_597/outcomes.csv), [termes par tick](data/p4_relay_597/terms.csv.xz),
[flux](data/p4_relay_597/runs.xz) et [empreinte](data/p4_relay_597/sha256.txt).
Les colonnes fix0, fix1, reverse0 et reverse1 renvoient à job,
libre puis sondé. Pour natural et signed, fix reçoit depuis 31.
Le signe final indique le sens de l’écart source moins receveur.
Pour to29_X7 par exemple, le premier transfert va vers 29 avec
X7, puis fix copie du triplet vers les charges seules. Flux par ordre
de première reprise dans plan, 180 octets par tick jusqu’à 601.

Prochaine question, si l’on conserve X6 à sa valeur atteinte et
rétablit seulement X7 à 83 après 598 dans les essais signés en 7,
quels écarts disparaissent à 601 ? Tester séparément les deux signes,
car X6 diffère encore à 598.
