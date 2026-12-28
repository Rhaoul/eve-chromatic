# P4 · Stimulation commune de 4 après 1132, préenregistrement

Base `ac77f1e`, [suivi précédent](P4_LATE_1132.md), SHA-256
du flux décompressé `cde344c0b41ea2c35d5f090b91623db87cbe11760e3cbe512b23bd769132093f`.
Graine 779041, délai 3, X5 initial 70, sens L → H. Après 1132,
A = E5 + Q5 et B = E5 + Q6 diffèrent seulement par Q3 (26 et 24)
et Q4 (55 et 54). Aucun échange supplémentaire.

## Grille

Depuis les deux états archivés, témoin sans stimulation puis entrée
externe identique en 4 à partir de 1133, amplitudes constantes
1, 4, 8, 16, 32, 48, 64, 96, 128, 255 et durées entières de 1 à
16 ticks, soit 160 essais appariés. Aucune autre entrée ajoutée.
Chaque essai repart de 1132. Conserver la boucle et suivre les 512
ticks de 1133 à 1644 inclus, même si les états se rejoignent.

## Critères gelés

Pour X4, X5, X8 et le bit de 8 (seuil 84), calculer l’écart signé
A moins B, puis retrancher l’écart au même tick sans stimulation.
Distinguer divergence spontanée, divergence nouvelle quand le témoin
est égal, suppression et modification d’un écart préexistant.
Critère principal, au moins une divergence nouvelle de X8. Tester
séparément la modification du contraste pour chaque signal. Une
réponse commune dans les deux copies ne suffit pas. Publier dates
extrêmes, nombres de ticks, amplitudes maximales, première durée
efficace par amplitude, phase active ou après arrêt, et témoins
négatifs. Mesurer aussi la première réunion complète des 148 octets.
Ne pas déduire une voie unique de propagation de l’ordre des dates.

Deux exécutions natives identiques, conformité du témoin au pilote
autonome, préfixes partagés, restaurations, entrées et tirages
contrôlés, recalcul des 16 cellules à chaque tick. Suspendre les
conclusions en cas d’échec technique. Une paire, aucune inférence
hors grille. Banc seul, noyau, ROM, oubli et seuils préservés.
