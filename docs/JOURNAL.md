# Journal de recherche

## P4 · À état fixé, Q5 départage X8 uniquement à E4 = 176

[Préenregistrement](reports/P4_J_E4_Q5_PROTOCOL.md) et
[résultats](reports/P4_J_E4_Q5.md). De 172 à 175, les deux charges
reproduisent les 30 écarts. À 171, les deux échouent. À 176,
seule Q5 = 67 réussit. À énergie 175 et charge 67 identiques,
le cas antérieur sans bascule diffère par X4, X5 et la réserve de 4.

## P4 · Q5 départage les 16 configurations à E4 = 176 sur J

[Préenregistrement](reports/P4_J_176_GRID_PROTOCOL.md) et
[résultats](reports/P4_J_176_GRID.md). Après 1146, les huit cas
à Q5 = 67 reproduisent les 498 valeurs de X8 du témoin 162.
Les huit à Q5 = 66 reproduisent le témoin 161. Aucun autre
changement du bit hors 1491. L’effet à E4 plus faible reste ouvert.

## P4 · Après 1146, le transfert de X8 par E4 est asymétrique

[Préenregistrement](reports/P4_J_E4_1146_PROTOCOL.md) et
[résultats](reports/P4_J_E4_1146.md). Les deux échanges de E4
entre témoins intacts donnent 83 à 1491 et reproduisent les
498 valeurs de X8 du témoin 161. Le donneur est suivi uniquement
dans le sens 161 → 162. Aucun nouvel écart de bit.

## P4 · Le transfert de X4 à 1142 reste local aux points testés

[Préenregistrement](reports/P4_J_X4_1142_PROTOCOL.md) et
[résultats](reports/P4_J_X4_1142.md). Dans les deux sens, le
silence à 1145, l’absorption de 4 et Q5 à 1146 suivent le donneur.
Le bit à 1491 et les 502 valeurs de X8 restent ceux du receveur
malgré des écarts internes à chaque tick.

## P4 · La première divergence hors E4 apparaît à 1142

[Préenregistrement](reports/P4_J_161_162_PROTOCOL.md) et
[résultats](reports/P4_J_161_162.md). Sur J, les énergies disponibles
167 et 168 donnent 20 et 21 après division entière par huit.
X4 vaut 14 contre 15, puis 0 contre 1 à 1145. À 1146,
l’absorption de 4 diverge et Q5 vaut 66 contre 67. Le rôle de
ce premier écart de signal dans la bascule à 1491 reste à tester.

## P4 · Une seule bascule à 1491 sur les onze énergies de J

[Préenregistrement](reports/P4_J_E4_1491_PROTOCOL.md) et
[résultats](reports/P4_J_E4_1491.md). Avec X4 = 255 et Q4 = 215
après 1139, X8 à 1491 passe de 83 à 84 entre E4 = 161 et 162.
À 167 et 168, X8 diffère du témoin à 170 sur 14 ticks entre
1216 et 1232 sans différence de bit. Trois trajectoires de X8
se distinguent sur cette coupe.

## P4 · Sur J, la suppression de la bascule dépend du sens

[Préenregistrement](reports/P4_J_XQE_1139_PROTOCOL.md) et
[résultats](reports/P4_J_XQE_1139.md). Après 1139, seul le triplet
mixte (85,194,160) retrouve 83 en X8 à 1491. Il conserve 16 écarts
de X8 entre 1183 et 1205. Échanger X4, Q4 et E4 ensemble reconstruit
exactement le donneur dans les deux sens.

## P4 · Échange réciproque de X4 après 1139

[Préenregistrement](reports/P4_X4_1139_PROTOCOL.md) et
[résultats](reports/P4_X4_1139.md). À 1140, les cellules 3 et 5
reproduisent le signal, la charge et l’énergie du donneur. À 1491,
seul A suit deux donneurs distincts dans les deux sens. J atteint
84 dans les deux échanges alors que les témoins valent 83.

## P4 · Le septième tick à 255 modifie les effets de Q3 et Q4

[Préenregistrement](reports/P4_Q34_1139_PROTOCOL.md) et
[résultats](reports/P4_Q34_1139.md). À 1139, les quatre états
subissent le même changement en cellule 4. À 1140, l’effet de Q3
sur l’énergie de 3 disparaît et celui de Q4 sur X4 apparaît.
Le premier passage exclusif de Q4 à Q3 concerne X3 à 1153,
puis X8 à 1478 pour la cellule 8. La voie causale reste à tester.

## P4 · Q4 seule échoue sur 42 des 160 stimulations

[Préenregistrement](reports/P4_Q34_GRID_PROTOCOL.md) et
[résultats](reports/P4_Q34_GRID.md). Les hybrides séparent X8
dans 57 conditions, dont 50 communes aux témoins. Sur les 45
bascules historiques, Q4 suffit pour le bit dans 17 cas et Q3
dans 21. À amplitude 255, prolonger de six à sept ticks fait
passer de Q4 à Q3 la charge suffisante pour reproduire X8.

## P4 · Q4 seule transfère la réponse de X8 à 1491

[Protocole](reports/P4_Q34_1491_PROTOCOL.md) et
[résultats](reports/P4_Q34_1491.md). Sur 779041 avec une impulsion
de 4 à 1133, échanger Q4 reproduit X8 du donneur pendant 512 ticks
dans les deux sens. Q3 seule conserve X8 du receveur. Sans impulsion,
aucune combinaison ne sépare X8. Le bit ne diverge qu’à 1491 sous
impulsion. Généralisation aux autres stimulations à vérifier.

## P4 · Après 1132, une entrée commune en 4 peut séparer X8

[Préenregistrement](reports/P4_CELL4_1133_PROTOCOL.md) et
[résultats](reports/P4_CELL4_1133.md). Sans stimulation, X4 et X5
divergent spontanément, X8 reste égal jusqu’à 1644. Sur la même
paire, 57 des 160 stimulations séparent X8 après arrêt, dont 45
séparent le bit uniquement à 1491. La contribution respective de
Q3 et Q4 reste ouverte. Aucun changement du noyau, de la ROM ou de l’oubli.

## P4 · À 1132, les derniers écarts sont dans les cellules 3 et 4

[Protocole](reports/P4_LATE_1132_PROTOCOL.md) et
[résultats](reports/P4_LATE_1132.md). Sur 779041, aucun nouvel
écart de X8 en 362 ticks. Les réserves coïncident toutes dès 1095.
À X5 initial 70, les quatre comparaisons gardent des écarts dans
l’anneau. Au délai 3 vers H, seules Q3 et Q4 diffèrent à 1132.

## P4 · Même série de X8 malgré deux trajectoires distinctes

[Protocole](reports/P4_LATE_770_PROTOCOL.md) et
[résultats](reports/P4_LATE_770.md). Les deux doubles échanges
transfèrent les 34 écarts de X8 sans nouvelle divergence. À X5
initial 70, leurs états restent distincts pendant les 105 ticks.
E5 seul échoue dans trois des quatre orientations à cette valeur.

## P4 · Les champs nécessaires à 665 dépendent du signal initial

[Protocole](reports/P4_LATE_665_PROTOCOL.md) et
[résultats](reports/P4_LATE_665.md). À X5 initial égal à 69,
l’énergie de 5 suffit à transférer l’écart de 709. À 70, lui
associer la charge de 5 ou de 6 suffit aux deux délais. Les deux
charges seules réussissent réciproquement au délai 3 uniquement.
X8 reste identique entre 666 et 708 dans toutes les branches.

## P4 · Les 49 écarts de X8 se répartissent en deux groupes

[Protocole](reports/P4_X5_626_PROTOCOL.md) et
[résultats](reports/P4_X5_626.md). Après échange de X5 seul à 626,
les 15 écarts de 632 à 665 suivent le signal initial et les 34 de
709 à 770 suivent l’énergie initiale. Aucun écart nouveau jusqu’à
1132 aux deux délais de 779041. Aucun changement de bit.

## P4 · L’énergie de 5 porte seule l’écart à 625

[Protocole](reports/P4_ENERGY_625_PROTOCOL.md) et
[résultats](reports/P4_ENERGY_625.md). Échanger 163 et 164 rétablit
l’état entier du donneur. Aux deux délais, X5 suit le donneur à 626
et X8 à 632. Face au receveur intact, 49 écarts de X8 sans changement
du bit. Aucun écart au donneur sur les 507 ticks observés.

## P4 · La trace de réserve atteint X8

[Protocole](reports/P4_DURATION_613_PROTOCOL.md) et
[résultats](reports/P4_DURATION_613.md). Sur 779041 aux deux délais,
dix ticks à 255 dès 613 séparent les absorptions à 623. Onze suffisent
pour X5 et treize pour X8. Seules quatre durées par délai atteignent
X8 sur la grille, sans écart au seuil 84 jusqu’à 1132.

## P4 · La réserve reste suffisante dans les deux copies

[Protocole](reports/P4_POOL_612_PROTOCOL.md) et
[résultats](reports/P4_POOL_612.md). À chacun des deux délais de
779041, 301 stimulations sur 360 prolongent la trace isolée après
612. Aucune ne réactive une différence dans l’anneau. Les 90 cas
commençant à 612 sont séparés, avec une marge minimale de +1.

## P4 · Un écart à 605, puis réunion complète

[Protocole](reports/P4_FOLLOW_601_PROTOCOL.md) et
[résultats](reports/P4_FOLLOW_601.md). Sur 779041, B → A rejoint
le donneur à 604. A → B donne −1 à 605 quand les deux témoins
donnent 0, sans franchissement de seuil. X5 diffère à nouveau à
611, puis seule la réserve en 5 diffère jusqu’à 620 inclus.

## P4 · Même réponse à 601 malgré deux écarts d’état

[Protocole](reports/P4_X7_600_PROTOCOL.md) et
[résultats](reports/P4_X7_600.md). Échanger seulement X7 après 600
inverse la réponse de 8 sur les quatre paires de 779041. X5 et X6
demeurent distincts du donneur à 601. La durée du transfert reste
à mesurer.

## P4 · X6, unique écart après 599

[Protocole](reports/P4_X6_599_PROTOCOL.md) et
[résultats](reports/P4_X6_599.md). Pour (70, 42) et (71, 42)
sur 779041, échanger X6 après 599 reconstitue les 148 octets
du donneur. X7 à 600 puis la réponse à 601 suivent le donneur
dans les deux sens sur les quatre paires.

## P4 · X8 suffit à 599, X6 intervient à 600

[Protocole](reports/P4_X6_X8_598_PROTOCOL.md) et
[résultats](reports/P4_X6_X8_598.md). X8 = 42 donne X7 = 63 à 599
avec X6 initial à 70 ou 71. Seul 71 rétablit alors la réponse −1
à 601. À facteurs fixés, les deux historiques libres de chaque
paire coïncident sur les 148 octets dès la coupe à 598.

## P4 · Même correction après 598, deux issues à 601

[Protocole](reports/P4_X7_598_PROTOCOL.md) et
[résultats](reports/P4_X7_598.md). Remettre uniquement X7 à 83
suffit après +1 sur 4/4 paires et échoue après −1 sur 4/4.
À 599, la diffusion en 7 perd une unité dans le second cas,
compensant la baisse du coût. La copie sondée avait déjà X7 à 83.

## P4 · Deux interventions à 596 passent par le même signal à 597

[Protocole](reports/P4_RELAY_597_PROTOCOL.md) et
[résultats](reports/P4_RELAY_597.md). Une fois les deux charges
copiées, agir sur X6 ou X7 à 596 franchit la même division en 6.
À 597, réintroduire ±1 en 7 échoue dans le sens vers 29, tandis
que les deux signes réussissent en 6. Même résultat par réflexion
sur 779041. Les contrastes secondaires vers 31 sont non informatifs.

## P4 · Deux, puis trois, puis deux champs par côté

[Protocole](reports/P4_CROSS_601_PROTOCOL.md),
[complément](reports/P4_CROSS_601_FIVE_PROTOCOL.md) et
[résultats](reports/P4_CROSS_601.md). De 596 à 598 la prévision
de deux champs par côté échoue. Lorsque les deux côtés diffèrent,
aucun quintuplet de signaux ou de charges sur les 16 cellules ne
suffit. Six champs permettent le transfert réciproque à 601 sur
les quatre paires de 779041. À 599, quatre suffisent à nouveau.

## P4 · Le premier écart calculé apparaît au second rang à 577

[Protocole](reports/P4_CHAIN_601_PROTOCOL.md) et
[résultats](reports/P4_CHAIN_601.md). Dans le sens A → B, échanger
Q6 ou Q10 aux coupes 580–592 transfère réciproquement la réponse
de 601 pour les bras unilatéraux. Échec de tout octet isolé à
594–599. À 601 la diffusion libre de 8 franchit une unité dans le
bras 31 seul. Le signal sondé reste à 23 dans les quatre bras.

## P4 · Les trois charges passent les deux instants puis échouent à 601

[Protocole](reports/P4_FIRST_FIELDS_576_PROTOCOL.md) et
[résultats](reports/P4_FIRST_FIELDS_576.md). Les 32 combinaisons
après 576 séparent les deux sens sur 779041. Q7 et Q9 suffisent en
B → A pour la réponse de signal. En A → B, il faut aussi Q8, X7 et X9.
Pour le bit, Q8 avec Q7 ou Q9 suffit dans les deux sens. Le seul
tick discriminant pour cette mesure est 592. Banc natif inchangé
côté C99, aucune modification du noyau, de la ROM ou de l’oubli.

## P4 · Deux instants, deux combinaisons minimales

[Protocole](reports/P4_NEIGHBOURS_576_PROTOCOL.md) et
[résultats](reports/P4_NEIGHBOURS_576.md). Sur les quatre paires de
779041, le transfert de 7 et 9 avec la charge de 8 reproduit les
deux réponses jusqu’à 1088. Le signal à 580 dépend des deux voisins.
Au tick 592, un seul voisin avec la charge suffit à transférer le bit.

## P4 · Croisement local à 576

[Protocole](reports/P4_LOCAL_576_PROTOCOL.md) et [rapport](reports/P4_LOCAL_576.md).
La prévision de transfert réciproque du bit à 592 échoue dans les
quatre paires. La charge seule efface le contraste. L’échange de
réserve ne modifie aucune absorption pendant les 512 ticks observés.

## P4 · Accès à une trace silencieuse

[Protocole](reports/P4_LATENT_PROTOCOL.md), [contrôle ciblé](reports/P4_LATENT_FOLLOWUP_PROTOCOL.md)
et [rapport](reports/P4_LATENT.md). Dans quatre paires sur vingt,
la charge de 6 ou 10 au tick 512 transfère la réponse à une sonde
en 8. La sonde principale masque les premières différences libres.
Une sonde de +4 rend le signal distinct onze ticks plus tôt.
Huit paires restent distinctes à 1536 sans contraste sur la grille.

## P4 · Champs nécessaires et persistance après la perturbation

Sur 779041 aux délais 1 et 3, le [croisement factoriel](reports/P4_SECOND_FIELDS.md)
identifie les deux charges et les deux énergies comme seul ensemble
minimal parmi les six champs testés avec le premier rang échangé.
La [réunion complète](reports/P4_FIELD_REUNION.md) est retardée de
deux ticks dans un sens malgré des sorties identiques en 8.

La [réplication indépendante](reports/P4_FIELD_REPLICATION.md)
retrouve un transfert du bit sur 780050. Sur les 128 graines,
quatre fournissent des paires admissibles avec suivi complet.
Aucune ne distingue les énergies de 6 et 10 entre les deux histoires.

## P4 · Les deux charges du deuxième rang

[Préenregistrement](reports/P4_CHARGE_TRANSFER_PROTOCOL.md) et
[résultats](reports/P4_CHARGE_TRANSFER.md). Sur 779041, chaque charge
isolée laisse la réponse du bit au niveau du premier rang. Les deux
ensemble transfèrent la réponse dans 18 cas sur 20 à 64 ticks, dont
15 reconstituent déjà exactement l’état du deuxième rang complet.
Les délais 1 et 3 divergent au tick 196 sur le bit.

## P4 · Transfert réciproque autour de la cellule 8

[Protocole](reports/P4_NEIGHBOUR_TRANSFER_PROTOCOL.md) et
[résultats](reports/P4_NEIGHBOUR_TRANSFER.md). Sur 779041, le rayon 1
efface le contraste du bit à 64 ticks. Le rayon 2 échange exactement
les réponses aux 20 délais distinguables et crée un écart aux 12 autres.
Sur 362 ticks, huit délais perdent un transfert acquis à plus petit rayon.

## P4 · Sonde à état local retrouvé

La [comparaison à quatre branches](reports/P4_MATCHED_PROBE.md)
détecte un effet différentiel sur le signal dans 100 des 128 paires
complètes, sur le bit dans 20. Ces 20 cas proviennent de 779041.
Les 32 contrôles négatifs restent identiques sur 20 ticks seulement.

## P4 · Silences spontanés et retour du signal

Le [recensement](reports/P4_NATURAL_DROPS.md) sur 64 graines intactes
retrouve 67 épisodes de reprise en 0 malgré une baisse nette de
diffusion. Les coupes d+3 et d+4 en repèrent 62. En 8, la présence de
reprises chez le témoin sans appui supplémentaire motive une
[ablation au tick de reprise](reports/P4_RETURN_TRACE.md). Dans
644 des 824 paires avec appui et entrée réellement omise, le bit
d’émission diffère plus tard. Il reste identique au tick de reprise
de référence dans toutes les paires.

## P4 · Coût du silence et baisse de diffusion

[Préenregistrement](reports/P4_SILENCE_DELAYS_PROTOCOL.md) et [résultats](reports/P4_SILENCE_DELAYS.md).
Hors délai témoin 16, les 9 750 augmentations d’un tick coûtent
deux unités chacune. Sur les 1 415 cas avec baisse nette aux deux
charges, 52 concernent des cellules déjà silencieuses et vivantes.
Ces 52 cas proviennent du délai 15.

## P4 · Durée du silence et réserve minimale

[Préenregistrement](reports/P4_4D_SILENCE_PROTOCOL.md) et [résultats](reports/P4_4D_SILENCE.md).
Au-delà de 4D, les 1 213 pas qui prolongent le silence d’un tick
augmentent tous le minimum de deux unités. Les voisins de la cellule
maintenue silencieuse par une énergie initiale nulle permettent de
retrouver la durée au minimum sur les 11 812 couples état–charge.

## P4 · Réserve minimale à charge 4D

[Préenregistrement](reports/P4_4D_ENERGY_PROTOCOL.md) et [résultats](reports/P4_4D_ENERGY.md).
Le balayage des 256 énergies sur les 80 états donne un minimum de
5 après 20 sans inversion. À ce minimum, le signal revient à 22
avec une intensité de 1 à 3 et l’absorption reprend à 23.

## P4 · Diffusion et survie

[Préenregistrement](reports/P4_4D_PROTOCOL.md) et [résultats](reports/P4_4D.md).
Sur 64 nouvelles graines, la frontière du signal suit 4D pour les
80 états silencieux admissibles. À la charge 4D, 33 survivent grâce
à une reprise retardée. Les 304 états déjà éteints à la coupe figurent
séparément dans la grille des cinq délais.

## P4 · Frontière de charge après le tick 20

[Protocole](reports/P4_D16_UNIT_PROTOCOL.md) et [résultats](reports/P4_D16_UNIT.md).
Au délai 16, les 24 états des 12 graines sélectionnées survivent à
107 jusqu’à 512 et s’éteignent à 108 dès 22. La diffusion vaut 27
partout à 21. À issue égale, 107 et 106 donnent pourtant des signaux
distincts à 25 dans les huit comparaisons nouvelles correspondantes.

## P4 · échange de charge après 20

[Protocole](reports/P4_D16_CHARGE_PROTOCOL.md) et [résultats](reports/P4_D16_CHARGE.md).
À diffusion égale, les charges échangées modifient la commande de 1 à 0
ou de 0 à 1. Les 24 échanges inversent l’issue à 512.

## P4 · trois niveaux d’énergie au délai 16

[Protocole](reports/P4_D16_PROTOCOL.md) et [chronologie](reports/P4_D16.md).
Les douze triplets dépensent toute leur énergie à 17 puis absorbent
à 18. Le bras 5 maintient son signal à 19. À 21, le bras 3 réémet
et le bras 4 reste silencieux avant son extinction à 22.

## P4 · frontière avant réception

[Protocole](reports/P4_PRE_PULSE_PROTOCOL.md) et [résultats](reports/P4_PRE_PULSE.md).
Le minimum de reprise suit le premier tick favorable sur les 18 944
coupes. Au délai 16, le minimum de survie dépasse la prévision dans
700 coupes et 168 profils de survie sont non monotones.

## P4 · généralisation de la pente

[Protocole](reports/P4_DELAY_SLOPE_PROTOCOL.md) et [résultats](reports/P4_DELAY_SLOPE.md).
Hors délai 11, les 10 252 intervalles évaluables donnent une pente de −2.
Le premier instant favorable varie de 22 à 24. Dix-sept délais restent
sans intervalle mesurable.

## P4 · déplacement de la frontière pendant le silence

[Protocole](reports/P4_D11_SLOPE_PROTOCOL.md) et [résultats](reports/P4_D11_SLOPE.md).
La pente vaut −2 sur les 1 248 intervalles. La prédiction d’une première
absorption à 24 échoue dans 1 242 branches qui absorbent dès 23.

## P4 · frontière énergétique après 14

[Protocole](reports/P4_D11_THRESHOLD_PROTOCOL.md) et [résultats](reports/P4_D11_THRESHOLD.md).
À 19 unités, il reste une unité au tick 23 et l’absorption reprend à 24.
Les 468 branches à 19, 20 et 21 survivent jusqu’à 512.

## P4 · croisement de l’énergie après 14

[Protocole](reports/P4_D11_ENERGY_PROTOCOL.md) et [résultats](reports/P4_D11_ENERGY.md).
L’échange de l’énergie centrale inverse l’issue dans les deux sens.
À énergie égale, huit graines gardent des états complets différents
jusqu’à 512 sans divergence de survie.

## P4 · inversion au tick 13

[Protocole](reports/P4_D11_SWAP_PROTOCOL.md) et [résultats](reports/P4_D11_SWAP.md).
À état fixé, (34,34) évite les 76 extinctions naturelles et (33,33)
provoque l’extinction des deux survivantes. Seul le signal central
diffère entre les deux bras après 13.

## P4 · délai 11, première divergence après réception

[Protocole](reports/P4_D11_PROTOCOL.md) et [résultats](reports/P4_D11.md).
À état central égal après 12, les voisins produisent 34 contre 32 ou 33.
L’écart de signal au tick 13 disparaît à 14, quand l’écart d’énergie
apparaît. La suffisance du changement de lecture reste à tester.

## P4 · juste après réception

[Préenregistrement](reports/P4_RECEIVED_PROTOCOL.md) et [résultats](reports/P4_RECEIVED.md).
Le test de reprise manque de cas négatifs. Pour la survie, l’énergie
seule égale le couple sur la cohorte principale. Deux survies au délai
11 échappent aux deux tables.

## P4 · premier silence de quatre ticks

[Protocole](reports/P4_QUIET4_PROTOCOL.md), [tables gelées](reports/data/p4_quiet4/train/tables.json)
et [évaluation indépendante](reports/P4_QUIET4.md). Sur 1 796 reprises,
760 précèdent une extinction. À état complet identique, la variation
du délai futur suffit à produire trois issues distinctes.

## P4 · demande, réserve et capacité de stockage

[Préenregistrement](reports/P4_DEMAND_PROTOCOL.md) et [résultats](reports/P4_DEMAND.md).
La réserve réduit certaines absorptions positives sans jamais les annuler.
Les 3 048 extinctions surviennent sans demande, avec une réserve pleine.
La place disponible ne limite aucune absorption sur cette grille.

## P4 · bilan énergétique de 0, 1 et 15

[Protocole](reports/P4_BUDGET_PROTOCOL.md) et [résultats](reports/P4_BUDGET.md).
L’écart apparaît à la première entrée reçue en 0 au tick 245. Dans les
3 023 extinctions, l’avance acquise avant la fin de la préparation
dépasse l’écart supplémentaire jusqu’à l’extinction.

## P4 · portée de la symétrie de l’anneau

[Protocole](reports/P4_MIRROR_PROTOCOL.md) et [démonstration avec mesures](reports/P4_MIRROR.md).
Aucun écart sur 2 130 560 états. La réflexion impose des poids équilibrés
en 0 et 8 mais autorise logiquement une paire à faible énergie hors axe.
Les 3 862 observations à énergie 3 ou 4 se limitent à la cellule 0.

## P4 · recherche passive du profil critique

[Préenregistrement](reports/P4_NATURAL104_PROTOCOL.md) puis [résultats](reports/P4_NATURAL104.md).
Sur 4 096 trajectoires intactes, faible énergie et asymétrie ne coïncident
jamais. Deux récupérations du profil élargi à poids 32 se produisent sur
la graine 767082. L’effet naturel de l’orientation reste indécis.

## P4 · poids du récepteur au tick 23

[Protocole](reports/P4_CROSS104_PROTOCOL.md) puis [résultats](reports/P4_CROSS104.md).
Dans les quatre états critiques, inverser les lectures 53 et 51 inverse
l’issue à poids gauche 31 ou 33. Les douze témoins à 32 reproduisent
l’archive. La fréquence naturelle de ces états reste inconnue.

## P4 · somme 104 sous asymétrie naturelle

[Préenregistrement 7b333a2](reports/P4_ASYM_PROTOCOL.md) puis [résultats et archives](reports/P4_ASYM.md). Dès les poids 31 et 33, l'orientation de 53 change le signal si le signal initial est pair. Les trois trajectoires restent identiques pour les signaux impairs. Les 28 414 observations asymétriques concernent des cellules déjà survivantes. Le profil de faible énergie recherché est absent.

## P4 · compensation à somme 104

[Préenregistrement 17ea947](reports/P4_SUM104_PROTOCOL.md) puis [résultats et traces](reports/P4_SUM104.md). À 23, sous pondération équilibrée, les trois lectures de somme 104 réactivent le signal et donnent des trajectoires identiques à état fixé. Trois des quatre témoins s'éteignent à 24. Les états complets issus des quatre histoires restent distincts à 512.

## P4 · échange réciproque des poids voisins

[Préenregistrement eee0fd4](reports/P4_WEIGHTS_PROTOCOL.md) puis [huit issues et traces](reports/P4_WEIGHTS.md). Après 19, les deux combinaisons mixtes de poids produisent 51 et 52 au tick 23, dans les deux ordres. La diffusion entière reste à 25 et la cellule 0 s'éteint à 24. Seule la combinaison des deux poids de 203 permet la survie à 512 sur ce cas.

## P4 · divergence entre 203 et 204 à état fixé

[Préenregistrement d50f9db](reports/P4_203_PROTOCOL.md) puis [chronologie et traces](reports/P4_203.md). Graine 764001, délai 1, intervention au tick 16. À 19, seuls les poids des cellules 1 et 15 diffèrent. Les voisins produisent ensuite 52 contre 51. À 24, le bras 203 absorbe quatre unités et le bras 204 s'éteint. Les deux bras ont dépensé autant d'énergie jusque-là.

## P4 · déplacement de la frontière de récupération

[Préenregistrement 87129b1](reports/P4_MOBILE_PROTOCOL.md) puis [résultats, figure et archives](reports/P4_MOBILE.md). Sur les 6 136 transitions du sous-groupe fixé, le minimum de réactivation baisse toujours de quatre unités. Celui de survie baisse de quatre dans 5 882 cas et davantage dans les 254 autres. Le balayage exhaustif retrouve 1 205 observations menacées avec perte de survie à amplitude supérieure. Au tick 23, les 1 143 trajectoires intactes encore menacées sont déjà à leur mise à jour fatale.

## P4 · les deux exceptions au tick 23

[Préenregistrement fd8a0f1](reports/P4_T23_PROTOCOL.md) puis [résultats et traces](reports/P4_T23.md). Pour 762104 et 762873 au délai 10, le témoin (49,49) reproduit l'extinction à 24. Avec (50,50) à 23 seulement, le signal atteint 1 puis la cellule absorbe quatre unités à 24 et reste active à 512. Portée limitée à ces deux états.

## Croisement énergie et signaux à état fixé

[Préenregistrement eb4d25c](reports/P4_ENERGY_PROTOCOL.md) puis [résultats et archives](reports/P4_ENERGY.md). Sur 8 776 états P4, l'hypothèse stricte échoue deux fois. Avec 5 unités d'énergie et (53,53), les graines 762104 et 762873 au délai 10 ne retrouvent aucun signal au tick 23 et s'éteignent à 24. Avec (54,54), aucune extinction aux deux niveaux d'énergie jusqu'à 512.

## Frontière 53 → 54 sur toute la grille P4

[Préenregistrement 47af6f7](reports/P4_GRID_PROTOCOL.md) puis [résultats et archives](reports/P4_GRID.md). Sur 1 024 nouvelles graines et 32 délais, la frontière évite 8 613 extinctions sur 32 768 essais. Les succès coïncident avec le profil local fixé avant acquisition. Dans 2 026 autres essais, le signal passe aussi de 0 à 1 mais la cellule survit dans les deux bras.

## P4 à état fixé au tick 22

[Préenregistrement 360157b](reports/ABC22_FIXED_PROTOCOL.md) puis [résultats et relevés](reports/ABC22_FIXED.md). Pour les 360 états intacts, 52 et 53 conduisent à l'extinction au tick 23. Avec 54 et 55, le signal de 1 au tick 22 permet l'absorption de 4 unités au tick suivant. Aucune extinction jusqu'à 512. Portée limitée aux états sélectionnés des 205 paires.

## Boucle intacte et bande sans impulsion au tick 22

[Préenregistrement 26cbae8](reports/ABC22_TAPE_PROTOCOL.md) puis [résultats et relevés](reports/ABC22_TAPE.md). La bande distingue les 205 paires ABC22 sur les deux côtés, avec un écart de diffusion de +1 dans chaque paire. Une hausse de diffusion entre boucle intacte et bande se produit aussi chez 164 des 170 négatifs. Le rôle causal de la frontière observée reste à tester à état fixé.

## Réplication de la concentration P4 au tick 22

[Préenregistrement 2430408](reports/ABC22_PROTOCOL.md) puis [résultats et archives](reports/ABC22.md). Les 205 paires résiduelles sur les graines 760001 à 761024 sont toutes en P4 au tick 22 des deux côtés. Les délais diffèrent pour 55 paires. L'extraction indépendante retrouve chaque paire. Le mécanisme de cette concentration reste ouvert.

## Comparaison des lectures A, B et C

[Préenregistrement 4483050](reports/ABC_PROTOCOL.md) puis [résultats et archives](reports/ABC.md). Sur 1 024 nouvelles graines, A laisse 2 015 cibles ambiguës, B 5 667 et C 3 894. A distingue tous les négatifs C14 des positifs observés. Les 32 tables gelées produisent toujours 2 301 fausses alertes communes C14. Sur leurs 81 omissions communes, trois restent ambiguës en réunissant les lectures. Les 217 paires résiduelles se concentrent en P4 au tick 22, observation exploratoire.

## Distance spatiale des 22 paires P4

[Préenregistrement 6e1b6e6](reports/DISTANCE_PROTOCOL.md) puis [résultats et figure](reports/DISTANCE.md). Au rang 2, huit ticks de passé distinguent 21 paires sur 22. Pour la paire 17, le seul écart remonte à 25 ticks. Au présent, le rayon 3 distingue 18 paires et le rayon 4 les 22. Étude descriptive sur les paires déjà sélectionnées, sans apprentissage.

## Profondeur du passé local

[Préenregistrement b08aeca](reports/PROFONDEUR_PROTOCOL.md) puis [mesures et contrôles](reports/PROFONDEUR.md). Sur 432 671 paires K9 d’étiquettes opposées, la médiane des premières différences observées est de trois ticks. En P4, 22 paires ont les mêmes 281 vecteurs passés et le même état enrichi au présent. Les essais intacts s’éteignent au même tick, mais l’effet de la substitution diffère. Aucun réapprentissage ni changement du noyau.

## Tables gelées et nouveaux lots de test

[Préenregistrement 6f62fd0](reports/CROISEMENT_PROTOCOL.md) puis [croisement et relevés](reports/CROISEMENT.md). Sans réapprentissage, les 32 tables sont évaluées sur les mêmes 16 lots disjoints de 64 graines. Sur 17 omissions S16 communes, trois coïncident avec des négatifs même en conservant les signaux temporel et spatial bruts. Une analyse exploratoire de C14 montre que deux états enrichis rassemblent 1 860 des 2 318 fausses alertes et quatre cibles. Banc seul.

## Stabilité des décisions entre lots

[Préenregistrement a8a4d90](reports/STABILITE_CASES_PROTOCOL.md) puis [résultats et données](reports/STABILITE_CASES.md). Sur 16 lots disjoints de 256 graines, TL 429 s’active 8 fois et H 461 cinq fois. Les 32 tables passent le rappel global mais aucune n’atteint 32/35 en S16 sur les 64 graines de test communes. Les quatre omissions communes concernent trois autres cases. C14 reste à 151 trajectoires alertées sur 2 048. Banc seul.

## Taille de calibration de TL et H

[Préenregistrement 164d2a8](reports/CALIBRATION_TAILLE_PROTOCOL.md) puis [résultats sur 64 graines réservées](reports/CALIBRATION_TAILLE.md). Les calibrations imbriquées de 64, 256 et 1 024 graines montrent un gain de rappel S16 par franchissement du seuil dans deux cases déjà connues. À 1 024, TL et H retrouvent les mêmes 515 cibles sur 518. Les 156 fausses alertes C14 persistent et les FP globaux augmentent par rapport à 64. Aucun contraste ne satisfait tous les critères. Banc seul.

## Hybride 3+4+1

[Préenregistrement e8c4452](reports/HYBRIDE_PROTOCOL.md) puis [rapport et données](reports/HYBRIDE.md). Après 64 graines de calibration, 64 nouvelles graines réservées. Face au temporel faible, H retrouve une cible de plus en S16 mais perd trois cibles R12 et S15 dans des cases inédites. Les mêmes 154 trajectoires C14 déclenchent une alerte. Le bit spatial ne sépare pas ces observations des cibles P4. Critères non atteints, banc seul.

## Cinq bits faibles ou forts

[Préenregistrement 84d52b0](reports/BITS_FAIBLES_PROTOCOL.md) puis [résultats et relevés](reports/BITS_FAIBLES.md). Sur 64 graines réservées après 64 de calibration, les bits faibles réduisent les ambiguïtés mais laissent 154 trajectoires C14 faussement alertées. En S16, le spatial passe de 6 à 13 détections et le temporel de 2 à 30 sur 37, sous les 34 requises. Les 154 alertes temporelles partagent une case avec 136 cibles de même signal brut. Banc uniquement.

## Partage des huit bits

[Préenregistrement 866fba3](reports/PARTAGE_BITS_PROTOCOL.md) puis [résultats](reports/PARTAGE_BITS.md). Sur 64 nouvelles graines après 64 de calibration, conserver la marge et les cinq bits forts du signal réduit l’ambiguïté des tables. Les deux partages restent à égalité sur les vecteurs complets et sur C14. Le spatial retrouve 5/36 cibles S16 et le temporel 1/36. Deux états locaux communs à C14 et S16 expliquent 248 observations C14 ambiguës sur ce lot. Banc seul.

## Mémoire temporelle ou perception spatiale à budget égal

[Préenregistrement 811094f](reports/TEMPS_ESPACE_PROTOCOL.md) puis [résultats et données](reports/TEMPS_ESPACE.md) sur 64 nouvelles graines après 64 graines de calibration séparées. La moyenne spatiale V1 réduit le minimum empirique d’erreurs de 133 à 108 face à T1 et les trajectoires faussement alertées en C14 de 315 à 7 sur 2 048. Le critère principal échoue avec 262/546 détections et 7/21 en S16. La compression du vecteur local dans la table crée des ambiguïtés en C14. Banc seul, noyau, ROM et oubli inchangés.

## Mémoire courte et instants critiques

- [Préenregistrement f2229df](reports/MEMOIRE_LOCALE_PROTOCOL.md) puis [comparaison sur 64 graines](reports/MEMOIRE_LOCALE.md). La règle E retrouve les 559 cibles et émet 1 579 fausses alertes, soit 127 de plus que M. Son gain de rappel vient de la prise en compte des cellules encore actives. La mémoire filtre une partie des erreurs.
- Les trois valeurs précédentes ne lèvent aucun des douze conflits. Les huit bits réduisent le minimum empirique de 165 à 161 erreurs. Parité de 36 117 états intacts sous PyBoy. Aucun changement de cible.

## Prédicteurs locaux · banc PASS 10

- [Protocole 83bbb13](reports/PREDICTEURS_PROTOCOL.md) puis [sept règles entières](reports/PREDICTEURS.md). La règle principale M conserve les 483 détections du témoin énergétique et réduit les faux positifs de 3 997 à 1 494. Elle alerte sur 15,22 % des trajectoires sans cible et manque 26 cas S16 encore actifs.
- Les 35 989 états de référence contrôlés sous PyBoy concordent. Les prédicteurs et les substitutions restent sur hôte.

## Substitutions temporelles du retour voisin

- [Préenregistrement 177af2d](reports/SUBSTITUTIONS_PROTOCOL.md) puis [comparaison dans les deux sens](reports/SUBSTITUTIONS.md) sur 64 graines nouvelles. Un tick suffit pour 85/85 cas principaux, dont 79 trous internes. Sur 82 paires où les références survivent, les substitutions peuvent provoquer une extinction à des débuts différents.
- Parité PyBoy de 37 298 états intacts. Recalcul complémentaire sans raccourci de 124 928 substitutions sur les paires discordantes. Noyau, ROM et oubli inchangés.

## Fragmentation des fenêtres · ablation des voisins

- [Préenregistrement 92d3cb4](reports/VOISINS_PROTOCOL.md) puis [sept conditions sur 64 nouvelles graines](reports/VOISINS.md). En R12, le rejeu des deux voisins comble les 84 trous, sans retirer de succès aux 27 fenêtres fragmentées. En S16, 24 des 25 fenêtres disparaissent. En P4, 11 fragmentations apparaissent.
- Seule la référence intacte est exécutée sous PyBoy, avec 37 298 états identiques au C99. Les substitutions de lectures restent dans le banc hôte.

## Fenêtre de récupération · banc PASS 10

- [Préenregistrement 93e59f7](reports/RECUPERATION_PROTOCOL.md) puis [carte sur 64 graines](reports/RECUPERATION.md). Sur 768 témoins voués à l'extinction, 310 ont au moins un délai efficace et 458 n'en ont aucun dans les 32 positions testées. La reprise du prélèvement peut être transitoire.
- 26 220 états prévus et 10 948 états exploratoires concordent sous PyBoy. Aucun changement de la cible ni de l'oubli.

## Extinction cellulaire · banc PASS 10

- [Protocole 02bdb01](reports/EXTINCTION_PROTOCOL.md) puis [123 136 essais synthétiques](reports/EXTINCTION.md). Le silence peut être réversible. L'extinction locale devient irréversible quand signal et énergie sont nuls ensemble. Les 21 952 extinctions en maintien continu arrivent après le dernier bit actif.
- Correction de synchronisation du lecteur au démarrage puis parité de 12 832 états prévus et 3 200 états exploratoires sous PyBoy. Aucune modification du noyau, de la ROM ou de l'oubli.

## PASS 11 — Direct à phase fixe

- Après [préenregistrement](reports/PASS_11_DIRECT_PROTOCOL.md), les [trois prises SDL synthétiques et leurs six rejeux](reports/PASS_11_DIRECT.md) reproduisent les neuf références. Les 3 597 intervalles mesurés en direct respectent la tolérance d'une trame.
- La cadence en fin audio échoue toujours sur les neuf traces. La première visite libre reste à faire avec les périphériques réels. ROM et oubli inchangés.

## PASS 11 — Ordre des intervalles

- [Préenregistrement](reports/PASS_11_ORDRE_PROTOCOL.md) puis [144 essais appariés](reports/PASS_11_ORDRE.md). B inverse les intervalles de A et raccourcit le maintien de 1 tick sur 16 graines et de 2 ticks sur huit. L'inversion D/C produit six égalités. Le retour au délai 3 tombe au tick 1 010 dans chaque session.
- Le contraste entre séquences symétriques atteint 7 à 8 ticks, avec une dispersion différente. La lecture à phase fixe demeure conforme malgré l'échec de cadence en fin audio. ROM et oubli inchangés.

## PASS 11 — Proximité à coupure fixe

- [Préenregistrement](reports/PASS_11_PROXIMITE_PROTOCOL.md) puis [144 essais appariés](reports/PASS_11_PROXIMITE.md). Parmi les cinq historiques de mêmes espacements réordonnés, le maintien augmente avec la proximité sur les 24 graines. Écart médian de +56 ticks entre les extrêmes, récupération identique.
- À âge moyen égal, le calendrier central tient trois ticks de plus en médiane que le témoin régulier. L'écart de gain entre les deux extrêmes à la coupure vient surtout de l'erreur de base. La lecture à phase fixe demeure conforme malgré l'échec du critère historique de cadence audio. ROM et oubli inchangés.

## PASS 11 — Position du silence

- [Préenregistrement](reports/PASS_11_POSITION_PROTOCOL.md) puis [120 essais appariés](reports/PASS_11_POSITION.md) sur 24 graines. La fenêtre de reprise a été corrigée de 97 à 96 ticks avant acquisition pour égaliser les entrées. Le maintien pendant le silence diminue à chacune des cinq positions successives sur toutes les graines.
- Les 120 essais décrochent puis retrouvent le délai 3 à la même occasion relative. La position agit ici sur la durée de maintien. La phase fixe reste conforme, la cadence en fin audio échoue sur les 120 traces. ROM et oubli inchangés.

## PASS 11 — Organisation temporelle à quantité égale

- [Préenregistrement](reports/PASS_11_TEMPS_PROTOCOL.md) puis [96 essais sur 24 graines](reports/PASS_11_TEMPS.md). À 32 émissions et 32 copies reçues par bras, le délai 3 persiste en rythme régulier. Avec le grand silence, les 24 essais décrochent puis retrouvent ce délai au tick 1 010, après 16 confirmations consécutives.
- Quatre pertes réversibles sur les bandes aléatoires. Les salves provoquent 24 pertes sans retour dans la fenêtre. La cadence historique en fin audio échoue sur les 96 traces, la lecture à phase fixe reste conforme. ROM et oubli inchangés.

## PASS 11 — Raréfaction sous copie continue

- [Préenregistrement](reports/PASS_11_RAREFACTION_PROTOCOL.md) puis [144 essais appariés](reports/PASS_11_RAREFACTION.md). Sur les 24 graines, le canal à une émission par bloc de 64 décroche et le canal à 32 tient. Les deux signaux constants décrochent également. Le partenaire copie sans interruption au délai 3.
- 18 pertes naturelles, toutes évitées avec le canal dense. L'amincissement en boucle fermée laisse 11 pertes et en évite sept. La fréquence seule ne suffit pas à caractériser les trajectoires. Prochaine question possible — que change l'espacement des émissions à nombre de bits actifs égal ?

## PASS 11 — Confirmation à phase fixe

- [Préenregistrement](reports/PASS_11_PHASE_PROTOCOL.md) publié avant essai, puis [résultats](reports/PASS_11_PHASE.md) sur 40 nouvelles graines. Les 105 600 lectures à phase fixe reproduisent l'état de fin audio. Les 105 512 intervalles de lecture sont de six VBlank. La cadence historique échoue sur les 88 traces.
- Aucune modification du témoin ni de l'oubli. Aucun déclenchement dans les 24 rejeux sur jumeaux. Une seule perte pendant la coupure parmi les sept directs initialement verrouillés, sans reprise observée. La raréfaction des émissions avant les rechutes mérite un contrôle indépendant.

## PASS 11 — Vérification du banc PyBoy

- [Rapport et reproduction](reports/PASS_11_BANC.md). Cinq conditions synthétiques, 11 traces de 1 200 ticks. Les trois copies synchronisées reproduisent chaque état, aucun des trois jumeaux ne se verrouille et les 11 reprises concordent.
- Le délai 3 demeure actif pendant toute la coupure de 240 ticks. Aucune récupération mesurable. La source réactive continue perd son verrouillage au tick 918 dans un autre essai.
- Le critère de six VBlank entre lectures au retour audio échoue sur toutes les traces malgré une cadence d'entrée exacte. Le contrôle complémentaire à phase fixe reproduit les 13 200 états. À préenregistrer et revérifier avant essai humain. ROM et seuils inchangés.

## PASS 11 — Contingence vécue · protocole préparé

- [Pilote humain prévu](reports/PASS_11_PROTOCOL.md). PASS 10 reste le témoin. Seuils inchangés, cinq conditions, aucune donnée humaine collectée.
- [Contrôle préalable sous PyBoy](reports/PASS_11_REJEU.md). Sur une bande synthétique de 220 ticks, la copie synchronisée à état identique reproduit les 137 ticks verrouillés et chaque état canonique. Le rejeu décalé de PASS 10 et le jumeau à séquence endogène distincte de type PASS 08 donnent chacun 0/220. Le jumeau est retenu pour mesurer les faux déclenchements.
- Prochaine étape avant acquisition humaine — vérifier l'enregistrement des entrées par trame, la coupure et la reprise sur des bandes synthétiques complètes.

## 2026-12-14 — PASS 10 / ROM unifiée candidate MBC5+SRAM (`"EVE1"` v2), APU harmonique et latch joypad

- Campagne pré-enregistrée (`93e1845`) unifiant dans une ROM candidate **MBC5 + 8 Kio SRAM + Battery (`0x1B`)** (`make gbc-p10`, [p10_main.c](../platforms/gbc/p10_main.c)) la boucle fermée PASS 08, l'expression Chromatic PASS 09 affinée en **projection harmonique pentatonique (Do mineur `C3..C6`, 4 canaux APU + cache Wave RAM + repère moteur `em_t`)**, un **latch `joypad()` matériel en interruption VBlank** capturant les appuis courts `< 100 ms`, et la persistance ping-pong CRC-16 **`"EVE1"` v2 (`148` o)** (`eve_e6.gbc` et `tests/test_storage.c` v1 intacts). Voir [rapport PASS 10](reports/PASS_10_UNIFIED.md).
- **Stockage natif (`tests/test_storage_v2.c`) & 3 sessions `.sav` PyBoy 2.9.0 :** CRC-16 `0x29B1`, **`162 / 162` coupures simulées**, rejet croisé v1/v2 ; boot à froid + double sauvegarde `START` → reprise à chaud exacte bit à bit au boot et après `+16` ticks → corruption Slot B → repli exact sur Slot A (`seq = 1`).
- **Latch, signatures & budgets SM83 (`8 / 8` critères satisfaits) :** appui court `A` de 2 trames (`~33 ms`) capturé, divergence `reactive-d3` / `replay-exact` / `famine`, `mute B` (`RMS = 0,0`), ROM banque 0 **`8 705` o** (53 %), WRAM basse **`376` o** + pile `131` o (normal) / `244` o (save, total max **`620` o** = 15,1 % de 4 Kio), boucle normale **`≤ 212 820` T-cycles (50,51 % de 6 trames)**, cadence **`[6, 6]` trames (`9,95467` ticks/s)**, `64/64` contrôles VRAM. Lanceur interactif `.sav` ajouté ([play_p10.py](../experiments/play_p10.py)), et chemin/doc clavier de [play_p09.py](../experiments/play_p09.py) corrigés.
- **Prochaine étape :** essais interactifs humains en émulateur en attendant la livraison de la ModRetro Chromatic physique et la validation matérielle sur cartouche de développement MBC5+SRAM.

## 2026-12-14 — PASS 09 / Expression Chromatic (anneau en tuiles CGB + synthèse APU 4 canaux)

- Campagne pré-enregistrée (`c547ab1`) sur cible isolée `make gbc-p09` ([p09_main.c](../platforms/gbc/p09_main.c) ; `eve_e6.gbc`, `eve_p08.gbc` et `storage.c` v1 intacts) ajoutant une projection en lecture seule (zéro script narratif, zéro badge) : anneau organique 16 cellules + arêtes `w_L` + palettes dynamiques `(e, r)` + halo `omega` (bascule `SELECT` vers vue diagnostic) et synthèse matérielle APU 8-bit sur les 4 canaux (`CH1` moteur/`omega`, `CH2` biais `w_L`/volume `e`, `CH3` Wave RAM vivante `x[0..15]`, `CH4` bruit réfractaire `r`, mute `B`). Voir [rapport PASS 09](reports/PASS_09_EXPRESSION.md).
- **Invariance et signatures (PyBoy 2.9.0 `sound_emulated=True`) :** parité 3 voies exacte sur `144` o identique à PASS 08 ; en `reactive-d3` live (`A`, `220` ticks), `active_lag = 3`, `omega = 201,28`, halo VRAM `6,84`, sweep CH1 `100 %`, duty `50 %`, vs `replay-exact` (`active_lag = 255`, halo `0,0`, sweep `0 %`, duty `12,5 %`) ; en `famine` (`BAS`), `NR22` chute de `10,53` à `4,28` et le `RMS` audio de `10,36` à `4,26` ; sous `B` (mute), `NR51 = 0x00` et `RMS = 0,0` exact.
- **Budgets SM83 (4 canaux APU + anneau en tuiles) :** ROM banque 0 `7 093` o (43 %), WRAM basse `341` o + pile `139` o (`480` o = 11,7 % de 4 Kio), coût cumulé par tick `≤ 219 932` T-cycles (**52,20 %** de 6 trames), cadence exacte **`[6, 6]` trames (`9,95466` ticks/s)** et `64/64` contrôles VRAM conformes. Lanceur interactif ajouté (`experiments/play_p09.py`).
- **Prochaine étape (PASS 10) :** écoute interactive de `eve_p09.gbc`, puis unification éventuelle en ROM candidate MBC5+SRAM (`"EVE1"` v2) prête pour la validation physique sur Chromatic.

## 2026-12-13 — PASS 08 / Boucle fermée relationnelle (oubli, abstention et rétroaction motrice SM83)

- Campagne pré-enregistrée (`a86aa24`) en deux volets dotant le prédicteur E5 d'un **oubli exponentiel 16 bits** (`err_ewma[9]`, `τ = 128` ticks), d'une **porte d'abstention à hystérésis** (`M_on = 1536`, `M_off = 768`, `K = 16`) et d'une **rétroaction motrice bornée sur la cellule `8`** (`u[8] = 64 + (omega >> 2)`), sans étiquette de source. Voir [rapport PASS 08](reports/PASS_08_CLOSED_LOOP.md).
- **Volet A (`896` essais, `64` graines inédites `801..864`, parité C99 / Python sur `75 776` o, conservation `896/896`, viabilité `100 %`) :**
  - **A1 (stationnaire apparié)** : `64 / 64` verrouillages `ℓ = 3` en `reactive-d3` (`omega` fin moy. `201,77`) et **`0,00 %` de faux verrouillages** sur chacun des 4 contrôles (`replay-exact`, `shifted`, `periodic`, `noise`).
  - **Conséquence fonctionnelle (`closed-loop` vs ablation `open-loop`)** : contraste moteur **`C_x8 = +1,9104`** (IC 95 % `[+1,4076 ; +2,4132]`, `p_perm = 0,000999`), `C_em = +0,0493`, `C_dw = +28,97` (`60,78` vs `31,81`) et sonde post-session à `omega = 0` **`C_dprobe = +23,33`** (`39,84` vs `16,52`).
  - **A2 (interventions)** : `switch-d3-d5` **`59 / 64`** (`108,8` ticks moy.) et `decouple-reconnect` **`62 / 64` → `59 / 64`** en `closed-loop` (vs `64/64` en `open-loop`, limite dynamique due au surcroît de charge réfractaire locale sur `5/64` graines).
- **Volet B (cible isolée SM83 `eve_p08.gbc`, PyBoy 2.9.0 CGB vitesse normale ; `eve_e6.gbc` et `storage.c` v1 intacts) :** parité 3 voies exacte sur `144` o en boucle fermée verrouillée (`active_lag = 3`, `omega = 140`), ROM banque 0 `5 383` o, WRAM basse `339` o + `131` o pile (total `470` o = 11,5 % de 4 Kio), coût cumulé par tick `≤ 179 892` T-cycles (**42,69 %** de 6 trames), cadence **`9,95455` ticks/s** et `64/64` contrôles VRAM conformes.
- **Prochaine étape (PASS 09) :** expression Chromatic en tuiles et synthèse sonore 8-bit APU dérivée des variables actives (`x`, `r`, `e`, `w_L`, `omega`), sans scripts narratifs.

## 2026-12-13 — PASS 07 / E6 Embodiment (persistance MBC5+SRAM et validation émulateur)

- Campagne pré-enregistrée (`a39caae`) validant la persistance cartouche **MBC5 + 8 Kio SRAM + Battery (`0x1B`)** en format binaire explicite versionné (`"EVE1"`, v1, `162` o de payload petit-boutiste, **CRC-16/CCITT-FALSE**, double slot ping-pong `0xA000`/`0xA100` avec compteur monotone et commit atomique sur l'octet `0`). Voir [rapport PASS 07](reports/PASS_07_EMBODIMENT.md).
- **Tests natifs C99 (`tests/test_storage.c`, GCC 16.1.0 strict) :** vecteur CRC-16 `0x29B1`, round-trip, alternance ping-pong, corruption 1 bit, **176 / 176 coupures d'alimentation simulées** à chaque offset d'écriture, double corruption et rejet de version inconnue.
- **Validation 3 sessions PyBoy 2.9.0 (`eve_e6.gbc`, GBDK-2020 4.6.0 / SDCC 4.6.2) :** boot à froid + 2 sauvegardes sur appui **START** (`seq = 1` tick 32, `seq = 2` tick 48) → redémarrage à chaud depuis `.sav` avec parité bit à bit exacte des `162` o et poursuite `+16` ticks identique à une exécution continue → corruption volontaire du Slot B dans `.sav` et repli exact sur le Slot A (`seq = 1`, tick 32).
- **Budgets SM83 finaux (E0–E6 réunis) :** `6 412` o ROM banque 0 (39 %), `382` o WRAM basse + `255` o pile (`0x55`/`0xAA`, total `637` o = 15,6 % de 4 Kio), `e6_save_state` ~`532k` T-cycles (~127 ms, uniquement sur appui START), boucle normale ~`38 %` de 6 trames.
- **Jalon atteint :** l'ensemble de la feuille de route **E0 → E6** est implémenté, vérifié et documenté en natif et en émulation SM83 ; seule la validation physique sur cartouche de développement MBC5+SRAM et console ModRetro Chromatic reste en attente de matériel dédié.

## 2026-12-12 — PASS 06 / E5 Symbiosis (contingence couplée à l'organisme + coexistence SM83)

- Après fusion de `docs/e5-chambre-echo` dans `main` (`ed7e217`), campagne pré-enregistrée (`e9c1091`) en deux volets couplant le noyau E2/E4 de 64 octets (canal moteur observable `em_t = (x[8] >= 84)`, canal sensoriel unique `u[0] = 128·y_t`, sans étiquette de source) au prédicteur de contingence en ligne E5. Voir [rapport PASS 06](reports/PASS_06_SYMBIOSIS.md).
- **Volet A (320 essais, 64 graines inédites `701..764` × 5 sources `reactive-d3`, `replay-exact`, `shifted`, `periodic`, `noise`) :** conservation `320/320`, viabilité `512/512`, parité bit à bit C99 / Python sur `30 720` octets et bande `y_t` identique entre `reactive-d3` et `replay-exact` sur `64/64`. Tous les critères sont satisfaits : sélection exacte `ℓ* = 3` sur **64 / 64 graines (100 %)**, gain Brier `reactive-d3 = +0,063325`, `replay-exact = −0,003874`, contraste apparié **`+0,067199`** (IC 95 % `[0,062565 ; 0,071834]`), et gains négatifs sur les 4 contrôles sans contingence.
- **Volet B (coexistence SM83 unifiée `eve_e5.gbc`, PyBoy 2.9.0 CGB vitesse normale) :** parité 3 voies exacte (`158` octets), ROM banque 0 `4 757` o, WRAM basse `367` o + pile `132` o (`0x55`/`0xAA`, total `499` o), `e2_step + e2_env_apply + e5_online_step + e2_render` ≤ `164 008` T-cycles (**38,92 %** de 6 trames), cadence **`9,95455` ticks/s** (`421 324..421 404` T-cycles/intervalle) et `64/64` contrôles VRAM conformes.
- **Clôture E5 :** les cinq étapes E0–E5 sont validées en natif et en émulation SM83. Prochaine étape : **PASS 07 / E6 (Embodiment)** — format de sauvegarde cartouche robuste (CRC, double slot) et validation SRAM en émulateur avant tout essai matériel.

## 2026-12-12 — PASS 05 / E4 Individuation (clôture E4, levée des prérequis E5)

- Campagne pré-enregistrée (`d7f1ac3`) de 64 trajectoires continues sur 896 ticks (`4` environnements stochastiques appariés à 128 impulsions × `8` graines inédites `601..608` × `2` bras `plastic` / `frozen`, latence de 256 ticks de silence, puis batterie commune de 4 sondes). Conservation exacte `64/64`, parité bit à bit C99 (GCC 16.1.0) / Python 3.12.9 sur `526 336` octets. Voir [rapport PASS 05](reports/PASS_05_INDIVIDUATION.md).
- **Tous les critères pré-enregistrés sont satisfaits :** sur la réponse relative à la ligne de base pré-sonde `D_rel` (purement comportementale, sans accès à `w_L`), `plastic` atteint **`sep_ratio = 2,6724`** (`p_perm = 0,000999`) et **32 / 32 (100 %)** en classification aveugle LOO-1NN (zéro confusion sur la matrice 4×4), contre **`sep_ratio = 1,0313`** et **13 / 32 (40,6 %)** pour `frozen`. Sur les poids internes `w_L`, `sep_ratio = 7,0677`.
- **Clôture E4 :** la lignée principale E0 → E1 → E2 → E3 → E4 est complète. Les prérequis E3/E4 de [La Chambre d’écho](../missions/E5_CHAMBRE_ECHO.md) sont désormais satisfaits pour engager **E5 (Symbiosis)** et la jonction avec `docs/e5-chambre-echo`.

## 2026-12-12 — PASS 04 / E3 Memory (rétention structurale, mémoire métabolique et limites du rappel)

- Campagne pré-enregistrée (`fa2284d`) de 300 trajectoires continues sur 896 ticks (`5` histoires × `10` latences `lat-silence`, `lat-famine`, `8` graines `lat-noise` × `3` bras `memory` / `reset` / `frozen` × `2` sondes finales communes). Conservation exacte `300/300`, contrôle `reset` `D_L1 == 0` sur `60/60` paires, parité bit à bit C99 (GCC 16.1.0) / Python 3.12.9 sur `2 467 200` octets. Voir [rapport PASS 04](reports/PASS_04_MEMORY.md).
- **Mémoire structurale persistante :** les poids `w_L` survivent à 256 ticks de silence (`98,7–100 %`), de famine (`100–158 %`) et de bruit interférent (`88–122 %`). Sur `cw-vs-ccw` (`final-pulse0`), `memory` produit une divergence future `D_L1` **33×** supérieure à `frozen` après silence (`1 250` vs `38`) et **9,5×** supérieure après bruit (`1 302,0` vs `136,5`).
- **Deux découvertes clés (dont un résultat négatif) :** le contrôle `frozen` révèle une **mémoire métabolique lente** portée par les réserves locales `e_i` (`D_L1 = 467..703` après 256 ticks de silence sans plasticité) ; en contrepartie, le rappel aveugle par simple signe brut `A_0` échoue sous bruit (`8/16`) et s'inverse après famine parce que la ligne de base métabolique masque le signe brut de la sonde.
- **Clôture E3 :** la persistance du passé sur une réponse future est établie et décomposée entre `w_L` et `e_i`, avec sa limite de lecture brute. Prochaine étape : **PASS 05 / E4 (Individuation)**.

## 2026-12-11 — PASS 03 / E2 Mycelium (plasticité locale sur substrat E1b)

- Campagne pré-enregistrée (`9f9c51e`) de 117 essais (13 histoires de Phase 1 × 3 conditions `plastic` / `fixed` / `shuffled` × 3 sondes de Phase 2 à poids gelés et état dynamique réinitialisé), avec conservation synaptique `w_L + w_R = 64` (`w_L ∈ [8..56]`) et conservation métabolique E1b exacte sur `117/117` essais. Parité bit à bit C99 (GCC 16.1.0) / Python 3.12.9 sur `1 920 672` octets. Voir [rapport PASS 03](reports/PASS_03_MYCELIUM.md).
- **Différenciation structurale :** `steady` reste exactement à `32` (`mad = 0`) ; `wave-cw` et `wave-ccw` polarisent l'anneau en miroir (`mean_bias = ±23,94`) ; `source-0` et `source-0-8` forment des motifs biphasiques symétriques autour de chaque source ; `iso-random` (8 graines) reste centré près de zéro (`mean_bias` moyen `+1,81`).
- **Conséquences fonctionnelles et limites :** asymétrie de propagation exacte en miroir (`±87`) et sélectivité d'onde (`±82`) sur `wave-cw`/`wave-ccw`, et gain de portée symétrique sur `source-0` (`31 542` vs `31 490` en `fixed` et `31 373` en `shuffled`). Limites consignées : sélectivité d'onde modeste (~`0,11 %`), sensibilité de la sonde au site de départ en `iso-random`, et contrôle `shuffled` discriminant surtout sur les structures hétérogènes.
- **Validation cible SM83 et ROM interactive E2 en tuiles (protocole `8eda5dc`) :** parité bit à bit sur `1 008` octets entre GCC 16.1.0, Python 3.12.9 et PyBoy 2.9.0 ([e2_main.c](../platforms/gbc/e2_main.c), 3 783 o ROM banque 0, 1 143 o WRAM basse dont 1 008 o de snapshots, 129 o de pile sur sentinelles `0x55`/`0xAA`). Coûts mesurés : `e2_step` `76 292..80 880` T-cycles, `e2_env_apply` `6 732`, `e2_render` (64 tuiles, 4 palettes CGB) `40 988..41 596`, soit ~`30 %` d'un budget de 6 trames ; 64/64 vérifications VRAM conformes (polarisation live sous DROITE, famine sous BAS, récupération + impulsion A). Cadence mesurée à 7 trames (`8,5325` ticks/s) car `e2_step` franchit la frontière de la 1re trame dans une boucle `vsync()` sans compteur d'interruption VBlank. Voir [rapport SM83 E2](reports/PASS_03_GBC.md).
- **Prochaine étape :** consolider/fusionner les branches validées puis ouvrir **PASS 04 / E3 (Memory)**.

## 2026-12-11 — PASS 02b / E1b Homéostasie métabolique (clôture E1)

- Campagne pré-enregistrée (`8ab02bd`) de 84 trajectoires (4 lois × 21 cas) sur substrat diffusif sous-critique (`diffuse - ⌊x/4⌋`) avec comptabilité exacte des flux. Conservation interne/externe exacte sur `84/84`, contrôles négatifs validés (`starved` 4/4, `no-metabolic-drive` 0/21 vivants), parité bit à bit C99 (GCC 16.1.0) / Python 3.12.9 sur `12 391 680` octets. Voir [rapport PASS 02b](reports/PASS_02B_METABOLISM.md).
- **Contraste principal (`regulated` / `regulated-inhibit` vs `unregulated`) :**
  - Pénurie chronique (`regen = 4` et `3`) : `1 024 / 1 024` ticks en domaine strict `V_strict` avec réserve tampon (`min_energy = 90` et `59`) pour les deux lois régulées, contre échec (`V = 77` et `52`, `alive = 0`) pour `unregulated`.
  - Enveloppe de famines : survie et récupération complète en `famine-32` (`min_energy = 19` et `21`, `delta_tail_sum_x = 0`) là où `unregulated` meurt au tick 284 ; coupures globales de 64 et 128 ticks létales pour toutes les lois (survie prolongée de 27 à 42–43 ticks).
  - Chocs aléatoires (`random-shock`, 8 graines `301..308`) : **8/8 vivants** pour `regulated` (`min_energy = 16..68`) et `regulated-inhibit` (`min_energy = 120..128`), contre **0/8** pour `unregulated`. La charge réfractaire E0 joue un rôle mesurable d'amortisseur énergétique des chocs.
- **Clôture E1 :** la régulation métabolique à gain sous-critique établit un domaine viable actif avec réserve tampon, borné par les famines longues.
- **Validation cible SM83 d’E1b (`regulated-inhibit`, protocole `f797e10`) :** parité bit à bit sur 816 octets entre GCC 16.1.0, Python 3.12.9 et PyBoy 2.9.0 (CGB vitesse normale, GBDK-2020 4.6.0 / SDCC 4.6.2). Budgets mesurés : 2 256 o ROM banque 0, 936 o WRAM basse (dont 816 o de snapshots), 95 o de pile (double sentinelle `0x55`/`0xAA`), `e1b_step` en `66 204..68 108` T-cycles (16,16 % des 6 trames) et cadence `9,95454` ticks/s. Voir [rapport SM83 E1b](reports/PASS_02B_GBC.md). Prochaine étape : **PASS 03 / E2 (Mycelium)**.

## 2026-12-11 — PASS 02 / E1 Metabolism (résultat négatif conservé)

- Campagne pré-enregistrée (`9bc89c7`) de 76 trajectoires (4 lois × 19 cas) avec comptabilité explicite des flux (`energy`, `pool`, `uptake`, `c_basal`, `c_act`, `regen`). Conservation interne et externe exacte sur `76/76` essais, extinction du contrôle négatif `starved` sur `4/4`, et parité bit à bit C99 (GCC 16.1.0) / Python 3.12.9 sur `11 211 520` octets. Voir [rapport PASS 02](reports/PASS_02_METABOLISM.md).
- **Résultat négatif :** aucune des quatre lois ne maintient le domaine viable `V` jusqu'au tick 1 024 (`alive_at_end = 0/76`). Dans `regulated` et `unregulated`, le gain sur-critique `1.5x` hérité d'E0 combiné au drive métabolique additif déclenche un emballement vers `x = 255` qui vide la réserve `e` avant le tick 20, puis la charge réfractaire `r = 255` écrase `x` à `0` (extinction irréversible avant même les famines/chocs du tick 257).
- Dans `no-inhibit`, le plafond énergétique seul stabilise l'activité en flux tendu (`x = 47, 79, 111` selon `regen = 4, 6, 8`), mais à réserve nulle (`e = 0`, hors de `V`), entraînant la mort en 2 ticks dès le début d'une famine.
- **Prochaine question (PASS 02b / E1b) :** un substrat à gain spatial neutre (`≤ 1`) muni d'une rétroaction métabolique régulatrice peut-il éviter l'emballement initial, conserver une réserve tampon `e > 0` et survivre aux famines/chocs mieux qu'un contrôle sans régulation ?

## 2026-12-11 — PASS 01b / Balayage de l'inhibition et clôture E0

- Campagne pré-enregistrée (`3614229`) de 280 trajectoires (7 valeurs `k ∈ {2..8}` pour `⌊k·r / 8⌋` × 40 cas couvrant états initiaux hétérogènes, topologies spatiales et réexcitations à `Δ ∈ {8, 16, 32, 64}`). Parité bit à bit entre C99 (GCC 16.1.0) et recalcul Python indépendant sur `13 771 520` octets, plus concordance exacte avec les 12 ancres PASS 01. Voir [rapport PASS 01b](reports/PASS_01B_INHIBITION.md).
- La frontière entre verrouillage et extinction se situe entre `k = 3` (33/40 verrouillés, 7/40 retours au repos depuis des états initiaux hétérogènes) et `k = 4` (40/40 retours au repos). Pour `k ∈ {4..8}`, toutes les 200 trajectoires reviennent au repos complet sans aucun cycle ni point fixe intermédiaire, tout en propageant sur les 16 cellules à l'amplitude 128.
- La réexcitation montre un masquage dépendant de la géométrie à `Δ = 8` et `16`, une phase réfractaire sans propagation à `Δ = 32` (`probe_delta == total_delta`), et une récupération complète à `Δ = 64` pour tout `k ≥ 4`.
- **Clôture E0 :** cette famille à un paramètre ne produit que verrouillage (`k ≤ 3`) ou milieu excitable transitoire (`k ≥ 4`). Prochaine étape : ouvrir **PASS 02 / E1 (Metabolism)** avec comptabilité explicite des ressources et domaine viable.

## 2026-12-11 — Banc E5 / La Chambre d’écho (hors noyau)

- Sur la branche `docs/e5-chambre-echo` (jusqu’à `8d42ece`), un banc autonome d’instrumentation E5 ([La Chambre d’écho](../missions/E5_CHAMBRE_ECHO.md)) a été développé et éprouvé sans modifier `core/` ni la ROM E0 de PASS 01.
- **Confirmation et sélection de délai (JS, Node.js 24.18.0) :** sur les 64 graines inédites 65 à 128, l’épreuve principale à trois ticks satisfait tous les critères pré-enregistrés (gain réactif moyen 0,071572, gain absolu moyen en rejeu 0,003349, borne basse IC 95 % du contraste 0,064252). La sélection autonome sur un catalogue de huit délais (`0..7`) avec seuils d’abstention gelés a ensuite été testée sur la copie faible, l’inversion faible, le XOR faible, les changements de délai, plusieurs tailles de fenêtre glissante (1 024 à 4 096 ticks) et des règles de confirmation à deux ou trois choix.
- **Résultats négatifs et limites consignés :** hors catalogue, le gain prédictif disparaît ; raccourcir la fenêtre (1 024, 2 048 ou 3 072 ticks) ou confirmer sur deux choix accélère la récupération après changement de délai mais augmente les rechutes et réintroduit des faux positifs en rejeu ; les seuils sans marge écartent aussi une part importante des délais exacts en régime faible.
- **Portage C99 et budget SM83 :** l’essai fixe sur 4 096 ticks d’apprentissage (graine 1 473, copie faible au délai 6) reproduit exactement le banc JS en C99 natif (GCC 16.1.0) et en émulation CGB vitesse normale (GBDK-2020 4.6.0 / SDCC 4.6.2, PyBoy 2.9.0) sur 19 970 octets ([rapport Décision fractionnée](reports/E5_DECISION_FRACTIONNEE.md)). Réparti sur 256 tranches de 16 pas toutes les 6 trames, le calcul consomme au plus 343 824 T-cycles par tranche (81,60 % des 421 344 T-cycles de six trames), 46 octets de pile et 166 octets de WRAM fixe.
- **Limite d’intégration :** la 256e tranche ne laisse que 28 776 T-cycles jusqu’à l’échéance des six trames, ce qui ne suffit pas encore à coexister telle quelle avec `eve_step` (≤ 42 008 T-cycles) et le rendu E0 (≤ 16 448 T-cycles) en vitesse normale ; les entrées restent compilées en ROM de banc sans acquisition en direct.
- **Suite décidée :** consolider le dépôt et revenir à la lignée principale de l’organisme (clôture E0 / ouverture E1 Metabolism) avant toute intégration d’E5 au noyau ou à la ROM.

## 2026-12-10 — PASS 01 / Caractérisation E0

- Le pilote a été reproduit à l'identique. Le verrou survient au-delà d'une amplitude de 43 pour une impulsion unique depuis le repos, au même site et dans les conditions fixées.
- Supprimer la charge laisse le verrou accessible. Renforcer l'inhibition permet la propagation, le retour au repos et une réponse à une seconde impulsion après un délai suffisant dans les essais. L'effet dépend du délai et de la force de l'inhibition.
- 132 trajectoires, l'énumération des 65 536 états uniformes et les 256 amplitudes d'impulsion ont été comparées à des calculs indépendants. Les protocoles, les archives et les limites sont réunis dans le [rapport PASS 01](reports/PASS_01_GENESIS.md).
- Le [diagnostic GBC](reports/PASS_01_GBC.md) documente la construction et le niveau de validation sur cible. La prochaine question porte sur la robustesse de la récupération en E0.

## 2026-12-08 — Fondations / E0

- Manifeste et feuille de route formalisés. Axiome 3 retenu comme proposition expérimentale.
- Choix provisoire : anneau de 16 cellules, deux variables 8 bits, mise à jour synchrone, constantes témoins choisies pour simplicité. Aucune sémantique ou plasticité.
- Test natif de fumée exécuté sur une copie de travail avec cc, C99 strict, AddressSanitizer et UndefinedBehaviorSanitizer : réussite, sizeof(EveState)=36 octets sur l'hôte. Vérifier de nouveau après récupération du commit. Cela ne valide pas les comportements émergents ni la cible.
- Pas de campagne d'ablation, pas de compilation SDCC, pas de ROM ni d'émulation ou de test sur console. Pas de persistance.
- Prochaine question : quelles dynamiques subsistent lorsqu'on retire le stimulus, et quel rôle joue effectivement la charge réfractaire ? PASS 01.

### Pilote 00 — résultat négatif conservé

Validation des cinq blobs C/Makefile du commit initial et exécution de make test sanitize all réussies sur GCC 14.2.0 x86_64. Le premier essai à impulsion unique conduit au verrouillage de tous les signaux au tick 18 et des charges au tick 28. Voir [rapport et analyse du point fixe](reports/E0_PILOT_00.md). Le témoin reste inchangé ; la prochaine passe doit comparer les ablations et variantes sans maquiller le résultat.
