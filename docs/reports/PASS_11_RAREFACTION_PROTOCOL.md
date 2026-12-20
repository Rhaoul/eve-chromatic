# PASS 11 — La raréfaction des émissions suffit-elle à provoquer une rechute ?

Préenregistrement prospectif, base `442c961`. L'[association exploratoire précédente](PASS_11_PHASE.md) entre absence d'émission et rechute motive l'expérience. Aucun ancien essai ne compte dans le verdict. La question porte sur la suffisance au niveau du canal d'émission sous copie déterministe, sans présumer la cause interne de l'arrêt des émissions.

## Plan

24 graines nouvelles 41 001–41 024 incluses, six bras appariés par graine, 144 sessions de 1 200 ticks. Ce lot borné vise une réplication sur états différents et la recherche de contre-exemples. Aucun calcul de puissance pour l'humain. Même initialisation directe que [PASS 11](PASS_11_PROTOCOL.md), sans jumeau dans cette intervention intra-graine. ROM PASS 10 SHA-256 `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133`, PyBoy 2.9.0, CGB, audio émulé. Conserver émission à 84, délais 0–7, EWMA 1/128, entrée 1 536, sortie 768, confirmation 16, modulation motrice, ressources et cadence. Aucun ajustement.

Les ticks 1–176 sont naturels et communs. La fenêtre 177–1 200 contient 16 blocs de 64 ticks. Dans **tous** les bras, A(t) = émission effective(t−3), zéro pour t ≤ 3. Aucun arrêt ni décalage du partenaire. Mesurer séparément le signal brut de la cellule 8, son bit naturel et le bit effectif inscrit dans l'historique E5. La réponse A et la rétroaction motrice peuvent ensuite modifier la trajectoire, comme dans la boucle d'origine.

| Bras | Émission effective après le préfixe |
|---|---|
| N | Naturelle, sans écriture sur le signal |
| D | 32 bits actifs par bloc, positions pseudo-aléatoires |
| R | 1 bit actif par bloc, sous-ensemble des positions de D. Comparaison principale avec D |
| Z | Toujours 0, limite silencieuse |
| U | Toujours 1, contrôle de constance à forte activité |
| T | Amincissement du canal naturel courant. Garder la première émission active à partir de 177, puis une sur seize (rangs 1, 17, 33…). Comparaison secondaire avec N |

Pour D et R, partir de `s XOR 0xD11EC0DE`, générer une suite xorshift32 (13,17,5 comme dans la sonde) sans réinitialisation entre blocs. Trier les 64 positions de chaque bloc par valeur croissante puis indice et prendre les 32 premières ou la première. Le banc ne choisit aucune position d'après les sorties observées. Les séquences imposées sont une intervention de mesure, sans prétention de reproduire un partenaire humain.

Intervenir uniquement dans l'émulateur après le calcul cellulaire et avant la lecture du seuil. Si le bit doit changer, présenter temporairement 83 ou 84 en WRAM, puis restaurer l'octet original dès l'entrée de `e5_closed_loop_step`, avant le calcul des erreurs. Ne modifier ni les poids, ni le prédicteur, ni le générateur courant. Vérifier la restauration et l'égalité du bit attendu avec le bit bas de `em_hist`. Tester le mécanisme sur une ancienne graine hors lot si nécessaire.

## Critères et limites fixés avant essai

- Contrôles obligatoires pour les 144 traces : états initiaux identiques par graine, égalité des 148 octets sur chacun des 176 ticks communs, copie exacte au délai 3 sur 1 200 ticks, respect des six lois, [lecture à phase fixe](PASS_11_PHASE_PROTOCOL.md) et identité avec l'état au retour audio. Maintenir le décompte séparé des échecs de cadence historique. Vérifier à chaque sortie de verrouillage que le gain du délai précédemment actif est ≤ 768. Une erreur technique rend la confirmation incomplète. Conserver les échecs, sans substituer de graine.
- Une graine est à risque si le délai 3 est actif au tick 176. Publier les autres séparément, sans redéfinir le départ. Moins de 20 graines à risque donne un résultat indécis. Première rechute = première transition d'un délai actif vers 255 entre 177 et 1 200, même si le verrouillage revient ensuite. Un changement direct de délai ne compte pas. Censurer à 1 024 ticks sans rechute. Compter aussi les retours, ticks actifs, émissions et gain à la sortie.
- **Test principal strict** : R provoque une rechute et D reste verrouillé sur chaque graine à risque. Un contre-exemple suffit à rejeter la suffisance systématique à cette densité et cet horizon. Toujours publier les quatre effectifs appariés et la différence de proportions R−D. Distinguer une induction sur certaines paires d'une garantie sur l'ensemble du lot.
- **Contrôles** : appliquer la même grille à Z/D, U/D et T/N. Si Z et U décrochent tous deux face à D, la seule rareté des « 1 » n'est pas nécessaire. Si Z décroche mais R tient, distinguer silence et rareté. T peut finir sans émission si la source naturelle se tait. Ne pas le confondre avec R qui reste non nul à chaque bloc.
- **Lien avec les rechutes spontanées** : parmi les N qui décrochent, compter les paires où D évite la rechute, mesurer la distance depuis la dernière émission active antérieure à la perte et signaler toute absence d'antécédent. Une prévention par D ne prouve pas une cause unique. Les bras modifient aussi la structure temporelle et les entrées ultérieures. Aucun changement de ROM, d'oubli ou de seuil, aucun essai humain.
