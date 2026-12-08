# Programme expérimental E0–E6

Toutes les passes sont des hypothèses ouvertes. Aucun résultat n'est présupposé. Chaque campagne conserve les traces, la configuration, les seeds, le commit et les résultats négatifs. Les seuils scientifiques doivent être figés avant les données de confirmation ; les pilotes ne sont pas une confirmation.

| Passe | Question | Critère ou contrôle à préparer |
|---|---|---|
| E0 Genesis | Que produit une dynamique locale minimale ? | Reproductibilité exacte, bornes, propagation, comparaison charge active/inactive et réseau isolé |
| E1 Metabolism | Le système maintient-il un domaine viable sous ressources limitées ? | Comptabilité explicite des flux, temps viable, récupération après perturbation, contrôle sans régulation |
| E2 Mycelium | Des relations plastiques se différencient-elles ? | Comparaison topologie fixe, plasticité active et coefficients mélangés ; mesure de structure et conséquence fonctionnelle |
| E3 Memory | Le passé modifie-t-il une réponse future ? | Histoires différentes, même épreuve finale ; remise à zéro et poids gelés ; rappel sans fuite de vérité |
| E4 Individuation | Des trajectoires distinctes persistent-elles ? | Même état initial, expériences distinctes, test commun ; séparer hasard et effet de l'histoire |
| E5 Symbiosis | Peut-il distinguer une relation interactive ? | Sources appariées, replay, intervention, généralisation ; aucun label de source dans le noyau |
| E6 Embodiment | Le même organisme s'exécute-t-il sur la console ? | Parité native/émulateur, ROM et budget mesurés, sauvegarde et reprise validées sur cartouche compatible |

L'incarnation technique est préparée dès E0 (compilation/émulation), E6 est la validation complète sur matériel.

## E0 : traces et ablations

Exécuter le noyau tel quel sur silence, impulsion isolée, impulsions périodiques et séquences pseudo-aléatoires à seed fixé. Proposer 1024 ticks par scénario et 10 seeds pour la suite stochastique. Comparer à un modèle sans charge et à des cellules sans couplage, avec même entrée et état initial. Ne pas ajuster les coefficients après chaque trace. Consigner activité totale, maximum, durée de réponse, fraction de saturation, répétitions d'états (hors tick), effets de la charge, corrélation spatiale. Rechercher aussi extinction et saturation. Pas de seuil arbitraire de « vie ». Tester les invariants et la concordance bit à bit entre plateformes.

## E5 : protocole relationnel (à préparer après E3/E4)

Hypothèse H-R : une adaptation locale peut être sensible à la contingence des signaux, au-delà de leur fréquence ou de leur simple régularité.

Concevoir un canal d'émission d'EVE, observable par l'environnement, et un canal de stimuli identique pour :
1. bruit à seed fixé ; 2. source périodique ; 3. agent réactif répondant avec délai aux émissions ; 4. replay des stimuli d'une session réactive, sans réponse causale aux émissions présentes ; 5. version mélangée ou décalée dans le temps, à statistiques marginales appariées autant que possible.

Même initialisation, amplitude, budget d'impulsions et durée. Randomiser l'ordre entre répliques ; séparer les campagnes d'exploration et de test ; tester des délais et partenaires jamais rencontrés. Étiquettes, horloge de source et générateur ne doivent pas être visibles de l'organisme. Les labels sont réservés au banc de mesure. Le replay contrôle les effets du signal sans sa contingence, non tous les facteurs statistiques possibles.

Mesurer une modification durable de la réponse à une perturbation standardisée, la réciprocité temporelle et la différence de comportement entre agent réactif et replay. Utiliser des interventions (découpler/reconnecter, changer délai) et des ablations (mémoire réinitialisée, plasticité gelée, émission déconnectée). Préenregistrer métriques, seuils et puissance/tailles d'échantillon avant confirmation. Comparer à une règle fixe réactive : la simple corrélation n'établit pas l'apprentissage. Une convention éventuelle doit changer une conséquence fonctionnelle mesurable ; vérifier la généralisation et exclure l'exploitation d'un artefact de l'environnement.

Ce protocole n'établirait au mieux qu'une sensibilité opérationnelle à la contingence, pas la reconnaissance d'une personne ni une conscience de l'autre. Les essais humains viennent après les contrôles synthétiques.

## Format de rapport

Question / hypothèse / version / protocole / contrôles / métriques et seuils prévus / résultats / limites / interprétation / prochaine expérience. Séparer explicitement ce qui est conçu, simulé, compilé, émulé et vérifié physiquement.
