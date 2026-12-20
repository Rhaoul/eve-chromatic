# PASS 11 — Contingence vécue

**Protocole prospectif de pilote humain. Aucune session humaine acquise.** Le [contrôle synthétique préalable](PASS_11_REJEU.md) est exclu des résultats du pilote.

## Question unique

Une personne qui voit et entend EVE sans connaître son mécanisme produit-elle, en interaction libre, davantage de temps verrouillé que le rejeu de ses propres gestes sur un jumeau dont la séquence endogène est distincte ?

Le contraste principal porte sur chaque paire **libre / jumeau**. La consigne réactive et la rupture de contact aident à interpréter un éventuel échec. On ne cherche ni à maximiser les verrouillages ni à attribuer un état mental à EVE. La personne peut choisir de ne jamais appuyer.

## Témoin et paramètres gelés

- [PASS 10](PASS_10_UNIFIED.md), commit `4f9a24bdd8877c0497513bc98971af9a3ef854af`, `eve_p10.gbc` SHA-256 `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133`. Vérifier avant et après. Aucun changement de ROM, noyau, expression, stockage ou cadence. PyBoy 2.9.0, CGB, affichage anneau, son actif, vitesse réelle en direct, six VBlank par tick. Aucun diagnostic visible.
- [Implémentation de référence](../../platforms/gbc/p10_main.c#L310) et [PASS 08](PASS_08_PROTOCOL.md). Émission si `x[8] >= 84`, délais 0 à 7, erreurs Brier entières initialisées à 16 384, oubli EWMA 1/128. Meilleur délai de plus petit indice en cas d'égalité. Entrée ou changement après 16 choix consécutifs du même candidat à gain ≥ 1 536. Sortie prioritaire si gain du délai actif ≤ 768. Abstention 255. Modulation motrice inchangée. Aucun réétalonnage.
- **Unité de mesure** de 1 200 ticks logiques consécutifs, environ 120,55 s à 9,95467 ticks/s. Numérotation 1 à 1 200 dès le premier pas, sans période exclue. SRAM volatile neuve à 0xFF pour chaque départ. Seul A est transmis. Pas de direction, START, B ou SELECT pendant la mesure. La personne dispose d'un arrêt externe immédiat.

## Plan fixé avant acquisition

Pilote descriptif de **8 personnes volontaires distinctes**, une visite chacune, trois sessions en direct par personne. Ce choix borne la charge à environ six minutes de mesure par personne. Il ne garantit aucune puissance confirmatoire. Les premiers résultats, y compris un unique essai personnel, restent des observations individuelles. Fermer après huit participations commencées, sans remplacement conditionné aux résultats. Signaler toute connaissance préalable du mécanisme et présenter séparément les personnes déjà informées. Une cohorte entièrement informée laisse la question de la découverte spontanée ouverte.

Recueillir l'accord avant la première entrée. Attribuer un numéro i de 1 à 8 par ordre d'arrivée. Garder les gestes, horaires relatifs et sauvegardes localement sous pseudonyme, sans captation du visage, de la voix ni de l'écran personnel. Autoriser le retrait. Ne publier que des synthèses autorisées. Conserver le même poste, clavier, affichage, réglages audio et distance de jeu par visite. Consigner matériel, versions, latences connues et interruptions.

| Condition | Déroulement | Fonction |
|---|---|---|
| L · Libre | « Observez et écoutez. Vous pouvez utiliser A comme vous le souhaitez, ou simplement regarder. » | Contraste principal, avant tout guidage |
| R · Réactive | « Essayez de répondre avec A à des changements que vous remarquez à l'écran ou dans le son. » Aucun rythme ni indice imposé. | Accessibilité sous consigne |
| S · Rejeu synchronisé | Pour chaque bande L, R et I, même état initial, même séquence endogène, mêmes commandes aux mêmes trames, aucun décalage. | Contrôle d'intégrité déterministe |
| J · Jumeau | Pour chacune des mêmes bandes, remplacer uniquement les quatre octets initiaux du générateur par la seconde formule ci-dessous. Rejouer sans décalage et sans consulter les émissions du jumeau. | Contrôle principal des faux déclenchements |
| I · Interruption et reconnexion | Même consigne que R. Ticks 1–480 en direct, 481–720 avec A forcé à zéro par le banc, 721–1 200 en direct. Écran, son et dynamique continus. | Perte et retour du verrouillage |

L passe toujours en premier pour préserver la découverte. Après L, annoncer qu'une coupure temporaire est possible sans révéler sa position. Ordre R puis I pour i = 1, 4, 6, 7 et I puis R pour les autres. Pause de 60 s entre sessions. Ne restituer aucun score. Après chaque session demander simplement « Qu'avez-vous remarqué ? » et noter séparément une réponse facultative. L'effet d'ordre interdit une attribution causale de la différence L/R à la seule consigne.

Les deux rejeux sont automatiques, hors présence du participant. Plan complet de 24 sessions directes et 48 rejeux, soit 72 traces. Le préambule de 17 ticks de PASS 10 reste documenté séparément. Il ne constitue pas une sixième condition.

## Appariement et contrôle du banc

1. Avant tout humain, reproduire le [cas 801](PASS_11_REJEU.md), puis vérifier le futur enregistreur sur 1 200 ticks avec A relâché, maintenu et des impulsions de deux trames aux six phases du tick. Vérifier également les bornes de coupure et la reprise de sauvegarde. Geler la révision du banc et ses essais avant collecte. Aucun ajustement selon le nombre de verrouillages.
2. Pour i et c = 0 (L), 1 (R), 2 (I), fixer `s = 11001 + 3*(i-1) + c`. Au retour de `_p10_load_state` avant tout tirage, vérifier le démarrage à froid au tick zéro. Initialiser `_p10_rng_endo` en WRAM émulée, petit-boutiste, produits modulo 2³², zéro remplacé par 1. Direct et S utilisent `(s * 0x9e3779b9) XOR 0x11223344`, J utilise `(s * 0x85ebca6b) XOR 0x55667788`. Vérifier les 144 autres octets initiaux identiques. Ces flux pseudo-aléatoires distincts reprennent PASS 08. La ROM à froid sans intervention conserve la graine 801.
3. Enregistrer par trame le bouton physique et le bouton transmis après filtrage, index VBlank et horodatage monotone. Pour I, relâcher le bouton virtuel dès la fin de la lecture du tick 480 avant le premier échantillon destiné à 481. Rétablir l'état physique après la lecture de 720. Contrôler `prev_y == 0` sur toute la coupure. La coupure retire la stimulation et la contingence ensemble. Le dernier bit antérieur agit encore sur la cellule 0 au premier pas de coupure.
4. Au retour de `p10_audio_step`, lire les 148 octets canoniques via `read_live_payload`, le tick, `prev_y`, l'émission, le délai actif, ω et les poids. Archiver les empreintes des bandes et traces. Exiger 1 200 ticks sans trou, six VBlank entre lectures, égalité bit à bit de `prev_y` direct/S/J et des 148 octets direct/S à chaque tick. Une différence en S invalide la paire, même si les moyennes concordent. Ne jamais exclure J pour ressemblance avec le direct.
5. Si défaut technique, noter le premier écart, la cause et les données manquantes. Refaire uniquement un rejeu défaillant à partir de la bande intacte en conservant l'échec. Ne pas répéter une interaction pour obtenir un succès. Arrêt volontaire, perte de focus ou bande incomplète donnent une session incomplète, jamais un zéro imputé. Compter les exclusions par condition.

## Mesures et interprétation fixées

Poser `L_t = 1` si le délai actif diffère de 255, sinon 0. Un ω nul ne suffit pas à définir l'abstention. Pour chaque session, calculer `F = somme(L_t)/1200`. L'état initial est déverrouillé.

- **Principal** — pour chaque personne, `D = F(libre) − F(jumeau de libre)`. Publier toutes les différences en points de pourcentage, leur médiane, étendue et nombres positifs, nuls et négatifs sur les paires valides. Une médiane positive indique un excès descriptif dans cet échantillon. Médiane nulle ou négative, données insuffisantes ou contrôles en échec doivent apparaître explicitement. Les ticks et les rejeux ne sont pas des personnes supplémentaires.
- **Faux déclenchements** — dans J, compter chaque transition 0→1, les sessions avec au moins une entrée, les ticks actifs et la plus longue séquence active. Donner numérateurs et dénominateurs séparés par condition, même si le dernier tick est éteint. S est exclu de ce taux. Le repère historique de PASS 08 (≤ 5 % de ticks sur sa fenêtre) ne fixe aucun taux acceptable par session. Ce pilote ne qualifie aucun réglage de jeu.
- **Dynamique** — premier tick actif, durée cumulée, rechutes 1→0, changements directs de délai, histogramme des délais, moyenne de ω et fraction de A consommée. Rapporter les absences de verrouillage comme censurées à 1 200, avec effectifs. Donner le contraste R/J séparément. Aucun délai humain « correct » n'est présumé.
- **Intervention** — publier les trois fractions actives par phase de I et de son jumeau. Parmi les essais actifs à 480, mesurer le premier retour à 0 depuis 481. Parmi ceux-là, si inactifs à 720, mesurer le premier retour à 1 depuis 721. Première occasion = 1 tick. Compter séparément jamais acquis, maintien, retour pendant la coupure et absence de reprise. Censures à 240 et 480 ticks. Donner aussi les mêmes fenêtres en R sans coupure.
- **Structure et reprise, secondaires** — à 480, 720 et 1 200, somme sur les 16 cellules de `|w_left(t) − w_left(0)|` et distance analogue direct/J. Hors fenêtre, sur copie isolée, relâcher A, déclencher START, reprendre la SRAM v2 dans une instance vierge sans réinjecter de graine. Comparer les 148 octets sauvegardés au redémarrage puis après 16 ticks silencieux face à la continuation ayant subi le même START. Consigner le tick réellement sauvegardé et tout écart. Cela vérifie la persistance numérique. La spécificité durable d'une histoire exigerait une autre passe.

Toute conclusion reste limitée à la sensibilité de cette boucle aux entrées humaines et à son contrôle apparié. Le jumeau change aussi la trajectoire motrice. Une différence seule ne prouve ni apprentissage humain réciproque, ni identification d'une personne. Les essais sur Chromatic physique formeront une étape distincte, sans supposer un accès à la WRAM sur console.
