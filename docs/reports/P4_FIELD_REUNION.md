# P4 · Quand deux trajectoires se rejoignent-elles ?

**La prévision d’une réunion complète dès 151 échoue dans 12 des
24 comparaisons principales.** Les 12 autres paires se rejoignent à
151. Toutes sont identiques dès 153. Le signal de 8 ne permet pas
de distinguer ces deux durées.

[Préenregistrement 3d7f18a](P4_FIELD_REUNION_PROTOCOL.md) ·
[Résultats](data/p4_field_reunion/pairs.csv) ·
[États complets](data/p4_field_reunion/runs.xz)

## Test principal

Base `89f3250`. Reprendre [les 64 masques](P4_SECOND_FIELDS.md) aux
délais 1 et 3 de 779041. À premier rang, charges et énergies de 6 et
10 transférés, comparer chacun des trois transferts incomplets de
signal (aucun, 6 seul ou 10 seul) aux deux signaux transférés.
Deux sens, avec et sans sonde. On recherche la première égalité des
148 octets et on vérifie son maintien à chaque tick jusqu’à 512.

- O vers I, réunion des 12 paires à 151. Dans la cellule 6, par
  exemple, les signaux 80 et 79 donnent des diffusions de 87 et 86.
  La soustraction du signal divisé par quatre retire respectivement
  20 et 19. Les deux contributions nettes valent 67.
- I vers O, réunion des 12 paires à 153. À 151, seuls les signaux
  de 5, de 11 ou des deux diffèrent, selon les côtés restés au
  receveur. La différence se propage donc vers l’extérieur du
  voisinage échangé. Exemple au délai 1 sans sonde, en 5, sans puis
  avec transfert des deux signaux. Les valeurs sont 74 et 75 à 151,
  76 et 77 à 152, puis 73 et 73 à 153. À cette dernière transition,
  la diffusion se confond et les deux quotients entiers valent 19.

## Autres combinaisons de charge et d’énergie

Sur les 360 autres comparaisons, 180 se rejoignent à 151, 68 à 153,
52 à 154 et 30 à 155. Les 30 restantes diffèrent encore à 512.
Dans 20 de ces 30 paires, le signal de 8 coïncide à chaque tick.
Dans les dix autres, il diverge sans jamais modifier le bit au seuil
84. L’égalité d’une sortie peut donc masquer une différence interne
persistante. Une différence à 512 ne prouve pas sa permanence.

Ce retour à un état identique après une perturbation est une manière
de tester le schéma A–B–A′. Il ne constitue pas un critère
d’apprentissage. Les comparaisons sont appariées sur une seule graine.

## Contrôles et reproduction

Banc C99, GCC MSYS2 16.1.0, -O2, Python 3.12.9. Deux flux concordants,
512 trajectoires, recalcul des 16 cellules à 151, concordance de
l’entrée et du signal de 8 avec chaque trace antérieure. Le recomptage
reproduit le CSV. Noyau, ROM, oubli et seuils inchangés.

```sh
python -B experiments/p4_field_reunion.py build/p4_field_reunion
python -B experiments/p4_field_reunion.py docs/reports/data/p4_field_reunion build/p4_field_reunion/recount
```

Dossier neuf pour la collecte. Même ordre que P4_SECOND_FIELDS, bras
libre puis sondé, ticks 151 à 512. Chaque ligne binaire contient
148 octets d’état, 16 entrées et 16 absorptions. Les valeurs
`changed151` sont des indices d’octets depuis zéro. Une date vide
indique un événement absent. Une suite possible serait de localiser
les écarts persistants à 512 dans les 20 paires à signal identique.
