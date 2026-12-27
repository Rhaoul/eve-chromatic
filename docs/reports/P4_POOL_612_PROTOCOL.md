# P4 · Stimulation commune de 5, préenregistrement

Base `6eb2a21`, [suivi précédent](P4_FOLLOW_601.md),
flux décompressé `b19776e60beb73f9a203b745e9aa6117364be0b6d37d6461fdfe530c71a1b35b`.
Graine 779041, délais 1 et 3, masques 7 et 11. Comparer A → B
(réserve de 5 à 64) au témoin A (63), historiques X7+ et X7− comme
doublons. Pas de nouvelle sonde en 8. Stimuler uniquement par
l’entrée externe de 5, à l’identique dans les deux copies. Conserver
la boucle endogène et la recharge de 6.

## Grille et chronologie

Tester tous les intervalles contigus inclus dans 612–620 (bornes
incluses), d’une impulsion à la fenêtre complète. Amplitude constante
par intervalle parmi 1, 4, 8, 16, 32, 48, 64, 96, 128, 255. Hors
intervalle, aucune entrée ajoutée. Inclure un témoin sans stimulation.
Chaque essai repart de l’archive, sans cumul. Les états identiques
peuvent être dédupliqués octet par octet.

La trace est isolée **après** 612. Analyse principale sur les 360
intervalles et amplitudes débutant à 613–620, depuis la fin de 612.
Les 90 cas commençant à 612 repartent de la fin de 611, où X5 et
l’énergie diffèrent encore. Les rapporter séparément. N’attribuer
une divergence ultérieure à la réserve seule que si après 612 les
148 octets ne diffèrent qu’en position 69. Vérifier ce point avant
d’interpréter chaque essai.

## Décision et contrôles

Hypothèse, au moins une stimulation principale fait réapparaître
une différence dans les 64 octets de l’anneau à partir de la seule
trace du milieu. Dater première divergence d’absorption, d’état de
l’anneau, de X5, de X8 et de son bit (seuil 84). Comparer les
réserves, le minimum disponible avant absorption, la demande hors
limite de réserve et sa marge, le premier tick d’identité des 148
octets et la durée gagnée ou perdue face à 621. Mesurer aussi si
l’entrée affecte X5 par rapport au témoin sans stimulation. Une
prolongation de l’écart de réserve seule ne vaut pas réactivation.

Suivi jusqu’à 1132 inclus (512 ticks après 620), avec arrêt permis
dès identité complète car les entrées futures sont communes.
Conserver les échecs et les cas censurés. Vérifier les témoins
contre l’archive, stimuli, tirages, restaurations, deux flux C99
concordants et transitions entières des 16 cellules. Suspendre les
conclusions si échec technique. Une graine, aucune extrapolation
hors grille. Banc seul, noyau, ROM, oubli et seuils inchangés.
