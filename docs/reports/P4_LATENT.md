# P4 · Une trace accessible dans quatre paires sur vingt

**Une sonde de +4 en cellule 8 au tick 513 distingue quatre paires
dès 518. Sans sonde, leur signal diverge à 529.** Dans ces quatre
paires, échanger une seule charge après le tick 512 suffit pour
échanger les deux réponses à la sonde. Les seize autres ne donnent
aucun contraste sur la grille. Huit d’entre elles restent pourtant
différentes à 1536.

[Préenregistrement 912a37c](P4_LATENT_PROTOCOL.md) ·
[États à 512](data/p4_latent/locations.csv) ·
[Persistance par octet](data/p4_latent/fields.csv) ·
[Synthèse](data/p4_latent/summary.csv) · [Grille](data/p4_latent/grid.csv) ·
[Échanges](data/p4_latent/swaps.csv)

## Population et mesure

Base `4823b6c`. Les 20 paires de [P4_FIELD_REUNION](P4_FIELD_REUNION.md)
proviennent toutes de 779041, délais 1 et 3, receveur O, sonde
antérieure à 151. A désigne le masque incomplet et B la cible avec
les deux signaux transférés. À 512, les 148 octets ne coïncident
pas, bien que le signal de 8 ait été identique de 151 à 512.
Les 20 lignes représentent 12 couples d’états distincts et six à
réflexion près, en inversant gauche et droite et les poids associés.
Les quatre résultats positifs représentent deux couples à réflexion
près. Les effectifs décrivent ces trajectoires apparentées.

Après 512, aucun nouvel appui. Pour chaque sonde, comparer dans
chaque histoire la sortie avec sonde moins la sortie libre, puis
soustraire la réponse A de la réponse B. Calcul séparé sur le
signal entier en 8 et sur son bit d’émission (signal ≥ 84).
Un contraste de réponse peut apparaître quand la sonde **supprime**
une différence des témoins. C’est pourquoi on date aussi la première
différence libre depuis 512.

## 1 · Test principal et témoins libres

| Paires | Sans sonde jusqu’à 1536 | Sonde +64 en 8 à 513 |
|---|---|---|
| 4, masques 7 et 11 aux deux délais | Premier écart de signal à 529, du bit à 539 | Contrastes aux mêmes dates |
| 8 autres au délai 1 | États encore différents à 1536, sorties identiques | Aucun contraste |
| 8 autres au délai 3 | Réunion complète à 695 | Aucun contraste |

Dans chacune des quatre paires, 24 des 64 premières réponses du
signal diffèrent, puis 56 sur 512 ticks au total. Le bit diffère
dans la réponse à un seul tick, 539. À 529, les signaux libres
valent 47 et 48, les signaux sondés 44 et 44. À 539, les valeurs
libres sont 84 et 83 et les valeurs sondées 81 et 81. La sonde
principale masque donc ces écarts. Les deux sorties sondées ne
se distinguent directement qu’à 649 pour le signal et jamais pour
le bit sur ce suivi. **Aucune anticipation avec la sonde principale.**

## 2 · Localisation à 512

Les différences initiales concernent les cellules de l’anneau et
les réserves du milieu. Aucun écart initial du prédicteur, du
générateur ou de l’horloge. Les quatre paires sensibles ont une
charge de 55 dans A et 56 dans B au deuxième rang.

| Masque A | Cible B | Cellule | Octet de charge | Délais |
|---|---|---:|---:|---|
| 7 | 15 | 10 | 41 | 1 et 3 |
| 11 | 15 | 6 | 25 | 1 et 3 |

Pour +64 et pour la première sonde discriminante sélectionnée sur
la grille (+1 en 8), la charge indiquée est le seul octet isolé
qui transfère réciproquement les deux séries de réponse sur 512
ticks, signal et bit. Les échanges de la cellule correspondante,
de toutes les charges et de tous les écarts réussissent aussi.
Les champs signal, énergie, poids ou milieu pris chacun en bloc
échouent. Le prédicteur identique ne fournit pas de test discriminant.
Aucun échange ne crée de contraste dans les seize paires muettes
pour la sonde principale. Une substitution suffisante dans ces états
ne prouve pas une localisation exclusive ni permanente.

## 3 · Grille de réactivation

16 sites, amplitudes 1, 2, 4, 8, 16, 32, 64, impulsion unique
après 0, 64, 256 ou 512 ticks libres. Chaque branche repart de
sa propre trajectoire libre. Les 512 ticks incluent la sonde.
Les décomptes suivants sont **par paire sensible**, sur 112 essais
par attente, identiques en nombre dans les quatre paires.

| Attente | Signal, contrastes | Dont +1 à +8 | Bit, contrastes | Dont +1 à +8 |
|---:|---:|---:|---:|---:|
| 0 | 33 | 12 | 32 | 12 |
| 64 | 45 | 22 | 3 | 1 |
| 256 | 0 | 0 | 0 | 0 |
| 512 | 0 | 0 | 0 | 0 |

- Le minimum testé donnant un contraste est +1 en 8. Sans attente,
  ce contraste apparaît en même temps que la divergence libre.
  La plus faible anticipation du signal en amplitude est **+4 en 8**.
  À 518, les témoins valent 34 et 34, les bras sondés 34 et 35.
  Six couples site–amplitude par paire anticipent le signal, dont
  deux en 8 (+4 et +16). Aucun n’anticipe la première différence
  du bit. La stimulation de 0 ne donne aucun contraste.
- Après 64 ticks libres, +1 en 8 à 577 distingue le bit à 592
  pendant un tick. Les signaux libres valent 82 et 82, les signaux
  sondés 84 et 82. Cette fois le bit est directement visible, mais
  les histoires libres avaient déjà divergé à 539. Deux autres
  contrastes du bit apparaissent au 72e tick de suivi, avec +64
  en 7 ou en 9. Dans le CSV, `before_free` compare à la fenêtre
  courante, `before_any_free` à tout le passé depuis la coupe.
- La dernière attente efficace testée est 64. Aucun seuil temporel
  précis entre 64 et 256 ne peut être déduit. Les huit paires qui
  se rejoignent à 695 constituent des contrôles à états identiques
  pour les deux attentes les plus longues.

## Contrôle ciblé après lecture de la grille

[Protocole complémentaire 64247c9](P4_LATENT_FOLLOWUP_PROTOCOL.md) ·
[Résultats](data/p4_latent_followup/followup.csv).
Ce contrôle exploratoire utilise les cas déjà observés.

L’échange de la charge indiquée à 512 transfère dans les quatre
paires la réponse entière du signal à +4 (sonde à 513) et celle du
bit à +1 (sonde à 577), sur les 512 ticks respectifs. Le site miroir
a déjà la même charge dans A et B. Le premier retour à égalité de
l’octet ciblé survient à 526 dans les bras libres. À 576 cet octet
est identique, donc l’échanger alors ne produit aucun effet. Entre
autres différences à 576, la cellule 8 porte des charges 214 et 215
et les réserves du milieu en 8 valent 9 et 8. L’échange complet
transfère encore la réponse. La cause de la sensibilité à cet instant
reste à isoler. Une prochaine expérience pourrait croiser la charge
et la réserve locale de 8 à 576, en gardant les bras libres.

## Contrôles et reproduction

GCC MSYS2 16.1.0, C99 -O2, Python 3.12.9. Banc natif, sans nouvelle
émulation. Deux flux concordants, ajouts sans saturation, tirages
alignés, vérification des octets échangés, amplitude nulle conforme
à la boucle libre et copies identiques concordantes. Les cinq CSV
initiaux et celui du complément se recomptent à l’identique.
Noyau, ROM, oubli et seuils inchangés.

```sh
python -B experiments/p4_latent.py build/p4_latent_checked
python -B experiments/p4_latent.py docs/reports/data/p4_latent build/p4_latent_checked/recount
python -B experiments/p4_latent_followup.py build/p4_latent_followup
python -B experiments/p4_latent_followup.py docs/reports/data/p4_latent_followup build/p4_latent_followup/recount
```

Dossiers neufs pour les collectes. [Archives initiales](data/p4_latent/)
et [complément](data/p4_latent_followup/). Les calculs identiques
sont mutualisés dans l’ordre de première apparition des commandes
du banc. Les fichiers XZ contiennent les 148 octets par tick libre
sur 1024 ticks ou le signal de 8 sur 512 ticks par stimulation.
`parity.json` donne les nombres de commandes et empreintes. Dans
la grille, 1 désigne le tick de sonde. Les dates vides correspondent
à des événements absents. Une sensibilité mesurable à l’histoire
ne suffit pas à démontrer un apprentissage.
