# PASS 11 — Préenregistrement de la lecture à phase fixe

Amendement prospectif sur banc synthétique, base `0a7763c`. Les échecs du [premier banc](PASS_11_BANC.md) et le [protocole humain](PASS_11_PROTOCOL.md) restent archivés. Le contrôle complémentaire exploratoire sur 21 001–21 005 motive cette confirmation. Aucune de ces traces ne participe au verdict.

## Question et unité

La lecture à la fin du cinquième VBlank après l'entrée de calcul restitue-t-elle chaque état complet, avec un intervalle de six VBlank et avant la prochaine entrée ? L'unité temporelle est le compteur VBlank de la ROM, pas l'horloge de l'hôte. On mesure à la fin de la trame PyBoy où le compteur atteint la valeur visée.

ROM PASS 10 SHA-256 `78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133`, symboles du témoin, PyBoy 2.9.0, CGB, son émulé, affichage nul. Conserver intégralement les lois du banc, le générateur et les deux formules d'initialisation, les délais 0–7, l'émission à 84, l'oubli 1/128, les seuils 1 536 et 768 et les 16 confirmations. Aucun réglage après observation.

## Plan fermé

Huit blocs b = 0 à 7. Dans l'ordre L, R, I, A relâché, A maintenu, utiliser s = 31 001 + 5b + indice de 0 à 4. Ces 40 graines sont distinctes de celles du pilote humain. Pour L, R et I, exécuter direct, S et J appariés. Pour les deux entrées constantes, seulement le direct. Total prévu de 88 traces de 1 200 ticks, 105 600 états et 105 512 intervalles internes. Cet effectif élargit la couverture technique, sans estimation de puissance pour l'humain.

Reprendre les [entrées synthétiques existantes](../../experiments/pass11.py) à l'identique. L alterne les six phases d'impulsions de deux trames. R copie l'émission à délai 3. I impose aussi le maintien aux frontières et coupe la transmission de 481 à 720. S et J relisent la bande exacte, J avec séquence endogène distincte. Aucune exclusion selon la dynamique observée.

## Critères cumulatifs sans tolérance

1. Sur chaque trace, compteur observé à chaque trame sans saut pendant 7 200 VBlank. Pour le tick n de 1 à 1 200, entrée de `e2_step` à 6n−5 et lecture fixe à 6n modulo 256. Mesurer séparément les deux compteurs. Exiger 1 199 intervalles de six à chaque point, sans aucun tick manquant ou dupliqué.
2. Au point fixe, exactement n entrées et n retours audio. Le retour audio du tick n doit être déjà observé, à un décalage de 0 à 5 VBlank inclus depuis l'entrée. Égalité directe des 148 octets canoniques entre retour audio et phase fixe à chaque tick. Publier la marge en VBlank du retour à la lecture et les empreintes des deux traces.
3. Conserver tous les contrôles du banc initial sur les entrées, la coupure, la parité S, les bits reçus en J, les reprises au démarrage et pendant 16 ticks après START. Les diagnostics de verrouillage, rechutes et reconnexion restent descriptifs.
4. En parallèle, appliquer séparément la règle historique de six VBlank entre retours audio. Rapporter les distributions et les premiers écarts, même si la nouvelle règle réussit. La règle historique ne décide pas du nouveau verdict.

Un seul écart aux critères 1–3 invalide la confirmation. Conserver l'erreur, le premier point fautif disponible et les traces partielles. Continuer les autres cas indépendants. Aucun remplacement de graine. Distinguer une campagne incomplète d'une divergence mesurée. Vérifier aussi hors campagne que les contrôles refusent une phase déplacée, un retour tardif et un octet altéré. Une réussite ne qualifierait que la mesure émulée, sans validation du jeu en temps réel ni du matériel.
