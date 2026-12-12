# E5 · La Chambre d’écho

**Statut :** pilote et confirmation des délais exécutés dans le banc synthétique JavaScript. L'épreuve principale à trois ticks satisfait les critères fixés. La validation SM83 en émulateur couvre le [témoin E0 de PASS 01](../docs/reports/PASS_01_GBC.md). L'expérience E5 reste dans le banc.

**Place dans le projet :** la Chambre d’écho précise le [contrôle de rejeu d’E5](../docs/EXPERIMENTS.md). Elle ne remplace ni E0 ni E1–E4. Pour tester l’instrument dès maintenant, exécuter la référence autonome ci-dessous. Attendre la revue des prérequis E3/E4 avant toute intégration au noyau ou à la ROM.

## Question

**EVE peut-elle apprendre que ce qu’elle fait change ce qui lui revient, sans étiquette « joueur » ?** Un rythme ou un signal périodique peut être prévisible sans répondre à EVE. La différence recherchée tient à la relation entre son émission et la réponse, non à la réponse prise isolément.

## Deux chambres, une seule bande

À chaque tick logique, EVE émet un bit `x_t`. Le prédicteur voit `y_{t-1}` et éventuellement `x_t`, prédit `y_t`, puis reçoit `y_t`. Pendant l’apprentissage, la correction arrive seulement *après* l’observation. Les émissions du pilote sont des sondes binaires pseudo-aléatoires, pas une politique apprise.

| Chambre | Émission propre | Réponse observée |
|---|---|---|
| Réactive | Suite `x_t` | La source synthétique utilise `x_t`, sa réponse précédente et un tirage indépendant. |
| Rejeu exact | Suite indépendante `x′_t`, de même loi | Copie de chaque `y_t` de la chambre réactive, au même tick, sans lire `x′_t`. |

Apparier par graine : même état initial, même horloge logique, même durée, même bande et mêmes réponses avant/après la coupure apprentissage/test. Un hash de la bande et une assertion tick par tick doivent le vérifier. Tester l’indépendance des sondes et la différence des suites sans les sélectionner selon le résultat. Source, générateur et bras restent dans le banc ; aucun drapeau de mode n’entre dans EVE. En variante causale dirigée, forcer 0 ou 1 à un tick avec le même passé et le même tirage de source : la source réactive doit pouvoir changer sa réponse, celle en rejeu non. Faire ce contrôle séparément du score d’apprentissage.

## Instrument de mesure

- **Témoin :** deux estimations `P(y_t=1 | y_{t-1})`. **Modèle avec émission :** quatre estimations `P(y_t=1 | y_{t-1}, x_t)`. Initialiser chaque estimation à 128 et encoder les probabilités sur 0…255. Pas d’identifiant de source, de chronomètre de source ni d’accès aux réponses futures.
- **Apprentissage :** pour chacune des deux estimations consultées, `p ← (7*p + 255*y + 4) >> 3`. 256 ticks d’apprentissage. Tester ensuite 256 ticks avec les six paramètres gelés. Pas de remise à zéro de l’historique à la frontière.
- **Mesure :** erreur de Brier, moyenne de `(p − 255*y)^2 / 255²` ; plus bas est meilleur. Par graine, définir le gain comme erreur du témoin moins erreur du modèle avec émission. Le contraste principal est **gain réactif moins gain rejeu**. L’unité appariée est la graine, pas le tick. Le témoin doit obtenir la même erreur dans les deux bras puisqu’il ne reçoit que la même bande.
- Pour commencer à parler d’un effet reproductible, annoncer avant le test un ensemble de nouvelles graines, la taille et la règle de décision. Proposition à geler : sur 64 graines inédites, exiger un gain réactif moyen ≥ 0,03, un gain absolu moyen en rejeu ≤ 0,01 (valeur absolue de la moyenne signée), et une borne basse de l’IC apparié à 95 % du contraste > 0. Publier moyennes, dispersion et paires individuelles. Ces seuils sont des critères de travail, choisis après le pilote et non des résultats préenregistrés. Si le rejeu gagne de façon substantielle, vérifier une fuite, la dépendance des sondes ou un artefact ; ne pas relâcher les seuils après coup.
- Après cette vérification seulement, tester d’autres règles de réponse et délais en les déclarant à part. Pour une réponse humaine, A fournit une impulsion brute échantillonnée dans une fenêtre fixée, sans signification imposée ; rejouer les mêmes événements aux mêmes ticks dans l’autre bras. Vérifier qu’il y a assez de réponses et publier les cas sans réponse. Pas de badge « joueur détecté ».

## Pilote déjà réalisé

64 graines (1 à 64), source artificielle conçue pour la vérification. La source renvoie `x_t` pour 128 valeurs du tirage 0…255, répète `y_{t-1}` pour les 96 suivantes et renvoie la parité du tirage sinon.

| Chambre | Historique seul | Historique + émission |
|---|---:|---:|
| Réactive | 0,231108 | 0,163511 |
| Rejeu exact | 0,231108 | 0,229729 |

Dans le pilote, le modèle plus riche gagne 64 fois sur 64 en réactif et 36 fois sur 64 en rejeu : un faible gain isolé ne classe pas une session. Le résultat vérifie l’instrument sur une source construite pour répondre. Il ne démontre ni l’identification d’un humain, ni un apprentissage déjà intégré au noyau EVE.

## Essai exploratoire avec trois ticks de délai

Le 11 décembre 2026, le banc JavaScript a repris les graines 1 à 64 du pilote. La branche de la source qui recopie l'émission a lu `x_(t−3)` au lieu de `x_t`. La persistance et le bruit sont restés identiques dans la loi. Les trois générateurs avancent pendant trois ticks de préremplissage, sans réponse ni apprentissage. Ensuite, chaque paire partage les 512 réponses ticks pour tick. Le témoin, l'actualisation et la coupure 256/256 sont ceux du pilote. Le modèle a reçu soit l'émission courante, soit l'émission d'il y a trois ticks, avec le même décalage sur la suite indépendante du rejeu.

| Émission fournie au prédicteur | Gain Brier moyen en réactif | Gain Brier moyen en rejeu |
|---|---:|---:|
| Courante | +0,002037 | −0,000462 |
| D'il y a trois ticks | +0,068917 | +0,001441 |

Le contraste apparié moyen vaut +0,002499 avec l'émission courante et +0,067477 avec l'émission retardée. Dans ce banc, une faible amélioration avec l'émission courante coexiste donc avec une réponse causale retardée. Le délai de trois ticks a été fourni au prédicteur à l'avance. L'essai porte sur la sensibilité de l'instrument à l'alignement temporel, sur une source synthétique et les graines déjà utilisées.

## Confirmation des délais sur de nouvelles graines

Plan fixé dans `94db547`, avant le premier calcul sur ces graines. La campagne se déroule dans le banc natif ou JavaScript.

1. **Matrice.** Utiliser les 64 graines inédites 65 à 128, sans remplacement. Pour chaque graine, générer les mêmes deux suites d'émissions et le même flux de tirages de source pour tous les délais réels `d ∈ {0, 1, 3, 7}`. Préremplir les sept ticks `−7…−1` en avançant les trois générateurs exactement une fois par tick, puis fixer `y_−1 = 0`. Sur les ticks `0…511`, la source répond par `x_(t−d)` si le tirage est inférieur à 128, par `y_(t−1)` de 128 à 223, puis par la parité du tirage. Le bras rejeu reçoit exactement cette bande et utilise sa propre suite d'émissions. Entre délais réels, la bande peut changer. Dans chaque paire, vérifier l'identité de la bande symbole par symbole et archiver son SHA-256, calculé sur un octet 0 ou 1 par réponse.
2. **Prédiction gelée.** Pour chaque paire et pour chacun des décalages candidats `ℓ ∈ {0, 1, 3, 7}`, repartir de tables à 128. Le témoin reçoit `y_(t−1)`. Le modèle reçoit aussi l'émission propre `x_(t−ℓ)` ou `x′_(t−ℓ)`. Apprendre aux ticks 0 à 255, puis évaluer aux ticks 256 à 511 avec les paramètres gelés et l'historique continu. Les étiquettes de délai réel et de bras restent dans le banc. La matrice des décalages est fixée avant le test. Un éventuel choix automatique de décalage ferait l'objet d'un essai distinct, avec sélection sur apprentissage seulement et choix gelé avant l'évaluation.
3. **Contrôles.** Vérifier les états initiaux, le gel des six paramètres sur l'évaluation et l'égalité exacte des sommes d'erreur du témoin dans les deux bras. Vérifier que les suites d'émissions sont distinctes et publier leur proportion de bits identiques pour les décalages testés, sans sélectionner de graines sur ce résultat. Consigner les états initiaux des trois générateurs et signaler un éventuel état nul. Séparément de la prédiction, intervenir sur le bit lu par la source, à passé et tirage fixés. Pour un délai `d`, cette intervention doit changer la réponse lorsque le tirage est inférieur à 128. En rejeu, la bande est fixe et la même intervention laisse la réponse identique.
4. **Décision.** Par graine, noter `G_R(d,ℓ)` et `G_J(d,ℓ)` les gains Brier des bras réactif et rejeu, puis `C(d,ℓ) = G_R(d,ℓ) − G_J(d,ℓ)`. Pour l'épreuve principale à trois ticks, reprendre les seuils de travail proposés après le pilote sur `(d,ℓ) = (3,3)`. Exiger une moyenne de `G_R` ≥ 0,03, une valeur absolue de la moyenne signée de `G_J` ≤ 0,01 et une borne basse de l'IC à 95 % de `C(3,3)` > 0. Exiger aussi une borne basse > 0 pour `C(3,3) − C(3,0)` afin de vérifier que le bon alignement améliore le contraste. Pour les deux IC, calculer un intervalle bilatéral de Student sur les 64 différences par graine (63 degrés de liberté). Toutes les conditions sont requises. Le seuil sur la moyenne du rejeu sert de garde-fou et ne constitue pas un test d'équivalence. Pour le reste de la matrice, publier moyennes, dispersions et IC à titre descriptif.
5. **Archives.** Publier le commit, la version de l'interpréteur ou du compilateur, les commandes, les graines, les bandes et empreintes, les sommes d'erreur entières par bras et modèle, et les résultats des contrôles. Publier les essais hors diagonale même si certains décalages incorrects donnent un gain. L'historique de la réponse peut transporter des indices décalés. Consigner tout échec sans changer la règle de décision sur ces graines.

## Résultats de confirmation

Campagne exécutée le 11 décembre 2026 avec Node.js 24.18.0. Les 64 graines 65 à 128 ont toutes été utilisées dans la matrice fixée, soit 256 bandes et 1 024 comparaisons appariées. Un recalcul indépendant en Python a reproduit chaque bande, chaque empreinte, les quatre sommes d'erreur de chaque comparaison et les synthèses des 16 cases.

| Critère fixé pour trois ticks | Mesure | Verdict |
|---|---:|---|
| Gain réactif moyen ≥ 0,03 | 0,071572 | Satisfait |
| Valeur absolue du gain signé moyen en rejeu ≤ 0,01 | 0,003349 | Satisfait |
| Borne basse de l'IC à 95 % de `C(3,3)` > 0 | 0,064252 | Satisfait |
| Borne basse de l'IC à 95 % de `C(3,3) − C(3,0)` > 0 | 0,066811 | Satisfait |

Le gain d'alignement `C(3,3) − C(3,0)` vaut **0,071053** en moyenne, IC à 95 % [0,066811 ; 0,075296]. Les intervalles sont calculés sur les différences appariées par graine. Les gains sont positifs quand le modèle avec émission réduit l'erreur.

| Délai réel | Décalage testé | Gain réactif | Gain rejeu | Contraste | IC à 95 % du contraste |
|---:|---:|---:|---:|---:|---:|
| 0 | **0** | 0,070354 | 0,001749 | 0,068605 | [0,063887 ; 0,073323] |
| 0 | 1 | 0,002162 | 0,003410 | −0,001248 | [−0,004454 ; 0,001958] |
| 0 | 3 | 0,002016 | 0,001549 | 0,000467 | [−0,002455 ; 0,003389] |
| 0 | 7 | 0,003459 | 0,002810 | 0,000649 | [−0,002033 ; 0,003332] |
| 1 | 0 | −0,002706 | 0,000161 | −0,002867 | [−0,006312 ; 0,000578] |
| 1 | **1** | 0,066167 | −0,001800 | 0,067967 | [0,064178 ; 0,071755] |
| 1 | 3 | −0,002452 | −0,001274 | −0,001178 | [−0,004711 ; 0,002355] |
| 1 | 7 | −0,000978 | −0,002825 | 0,001847 | [−0,001687 ; 0,005381] |
| 3 | 0 | 0,002201 | 0,005031 | −0,002831 | [−0,005261 ; −0,000400] |
| 3 | 1 | 0,002124 | 0,002632 | −0,000508 | [−0,004365 ; 0,003349] |
| 3 | **3** | 0,071572 | 0,003349 | 0,068223 | [0,064252 ; 0,072194] |
| 3 | 7 | 0,005323 | 0,002497 | 0,002826 | [−0,000088 ; 0,005741] |
| 7 | 0 | −0,000990 | −0,003339 | 0,002349 | [−0,001371 ; 0,006069] |
| 7 | 1 | 0,000355 | −0,001594 | 0,001949 | [−0,000823 ; 0,004721] |
| 7 | 3 | −0,000643 | −0,000088 | −0,000555 | [−0,003562 ; 0,002452] |
| 7 | **7** | 0,066645 | −0,000650 | 0,067295 | [0,063359 ; 0,071230] |

**Contrôles.** Aucun état initial nul des générateurs, aucune suite d'émissions identique, aucune divergence de bande ou de somme d'erreur du témoin et aucune modification des paramètres aux 524 288 pas d'évaluation contrôlés. Les suites d'émissions concordent sur 16 325, 16 326, 16 332 et 16 332 bits sur 32 768 aux décalages 0, 1, 3 et 7. Cette mesure décrit la concordance empirique. Pour chaque délai réel, à passé et tirage fixés, forcer le bit change 16 350 réponses réactives sur 32 768, exactement les cas où le tirage est inférieur à 128. Le rejeu reste identique dans tous les cas.

**Résultats négatifs et portée.** Avec la source à trois ticks, le modèle à émission courante gagne moins en réactif qu'en rejeu. Ce résultat négatif est descriptif. Les douze contrastes hors diagonale sont compris entre −0,002867 et +0,002826. Pour chaque délai réel, le contraste moyen le plus élevé est obtenu avec le décalage correspondant. Cette comparaison décrit un prédicteur dont chaque décalage était fourni à l'avance. La sélection autonome d'un délai et la robustesse à d'autres lois de réponse demandent des essais séparés.

**Reproduction.** Depuis la racine du dépôt, exécuter le banc, puis comparer le résultat à l'archive.

```sh
node experiments/e5_delay_confirmation.js e5-confirmation.json
cmp e5-confirmation.json docs/reports/data/e5-delay/confirmation.json
```

Le banc produit l'archive même si un critère statistique échoue. Le statut 0 indique que les critères et les contrôles sont satisfaits. Le JSON enregistre l'état initial des trois générateurs, les comptes de bits identiques, les interventions, les sommes d'erreur entières par bras et modèle, les moyennes, les écarts-types et les IC. L'ordre des entrées et des scores suit `delays`. Chaque score est une paire de bras réactif puis rejeu, chacun avec les sommes du témoin puis du modèle avec émission. Chaque bande réactive est aussi la bande rejouée. Elle est encodée en Base64 sur 64 octets, huit réponses par octet du bit faible au bit fort. Le SHA-256 de bande porte sur la suite décompressée de 512 octets 0 ou 1. SHA-256 du JSON produit avec Node.js 24.18.0 `50c32f4a6a336d3dead67387b36e99303c70c1cba3515c95b181aa5a50d7e261`. [Banc JavaScript](../experiments/e5_delay_confirmation.js) · [Archive de confirmation](../docs/reports/data/e5-delay/confirmation.json)

## Sélection du délai

Le banc a ensuite sélectionné le délai sur l’apprentissage seul et l’a gelé avant l’évaluation. Sur 64 nouvelles graines, il retrouve le délai réactif dans les 256 essais du catalogue. Les résultats négatifs du rejeu et les limites sont documentés avec les données. [Sélection du délai](../docs/reports/E5_SELECTION_DELAI.md)

Une campagne séparée teste des lois d’inversion, de XOR et de copie faible, ainsi que trois délais hors catalogue. Elle documente la perte du gain prédictif hors catalogue et les erreurs de sélection avec la copie faible. [Robustesse du sélecteur](../docs/reports/E5_ROBUSTESSE_DELAI.md)

Le banc compare ensuite trois variantes sur de nouvelles graines. Étendre le catalogue à tous les délais de 0 à 7 rétablit la sélection exacte pour la copie, l’inversion et le XOR. L’abstention supprime les choix sur le rejeu et la source autonome dans ces essais, au prix d’écarter presque tout le signal causal de la copie faible. [Catalogue étendu et abstention](../docs/reports/E5_CATALOGUE_ABSTENTION.md)

En copie faible, prolonger l’apprentissage à 4 096 ticks permet au sélecteur brut de retrouver 511 délais sur 512 sur de nouvelles graines. À seuils fixes, l’abstention écarte encore tous ces choix et ne retient aucun rejeu. [Durée d’apprentissage en copie faible](../docs/reports/E5_DUREE_COPIE_FAIBLE.md)

Sur des graines distinctes, la calibration de l’abstention retient ensuite 430 délais exacts sur 512 en copie faible. Elle accepte aussi un rejeu supplémentaire dans le lot de test et échoue au critère de non-augmentation des faux positifs. [Calibration et test indépendant](../docs/reports/E5_CALIBRATION_ABSTENTION.md)

Sur un nouveau lot, une calibration avec marge de sécurité retient 244 délais exacts sur 512 contre 272 sans marge. Les deux écartent tous les rejeux du lot. La règle avec marge échoue au minimum de récupération fixé avant mesure. [Marge de sécurité sur les rejeux](../docs/reports/E5_MARGE_SECURITE_REJEU.md)

Sur un lot élargi de 256 nouvelles graines, les seuils sans marge restent inchangés. Ils retiennent 1 134 délais exacts sur 2 048 et n’acceptent aucun des 2 304 rejeux. La proportion de graines avec un rejeu accepté est estimée séparément. [Test élargi des seuils sans marge](../docs/reports/E5_SANS_MARGE_LOT_ELARGI.md)

Sur 128 autres graines, les mêmes seuils retiennent 541 délais exacts en inversion faible et 567 en XOR faible sur 1 024 essais par loi. Aucun rejeu n’est retenu, et l’abstention écarte aussi une part importante des délais exacts. [Transfert à l’inversion et au XOR faibles](../docs/reports/E5_INVERSION_XOR_FAIBLES.md)

Quand le délai change pendant l’apprentissage, la règle s’abstient presque toujours. Après le gel, elle conserve le délai initial même quand il devient erroné et dégrade la prédiction. Aucun rejeu n’est retenu dans ce lot. [Changement de délai en cours d’essai](../docs/reports/E5_DELAI_VARIABLE.md)

Une fenêtre réapprise sur les 4 096 derniers ticks récupère le nouveau délai dans 56 essais sur 64 en passant de 1 à 6 ticks, et dans 50 sur 64 dans l’autre sens. Aucun rejeu n’est retenu dans ce lot et la récupération peut être temporaire. [Fenêtre glissante et récupération](../docs/reports/E5_FENETRE_GLISSANTE.md)

Une comparaison sur de nouvelles graines montre que les fenêtres de 1 024 et 2 048 ticks récupèrent plus vite que celle de 4 096, avec davantage de rechutes et de rejeux retenus. Même la fenêtre de 4 096 accepte un rejeu dans ce lot. [Comparaison des tailles de fenêtre](../docs/reports/E5_TAILLES_FENETRE.md)

Une confirmation par trois choix concordants à 2 048 ticks réduit les faux positifs du sélecteur brut sur de nouvelles graines. Le temps de récupération remonte au niveau de 4 096 et la récupération sans rechute reste moins fréquente. [Confirmation par trois choix](../docs/reports/E5_CONFIRMATION_TROIS_CHOIX.md)

À 2 048 ticks, deux choix concordants récupèrent plus vite que trois ou que la fenêtre de 4 096. Sur ce lot distinct, ils retiennent sept bandes rejouées contre zéro pour ces deux comparateurs et rechutent davantage que la fenêtre longue. [Confirmation par deux choix](../docs/reports/E5_CONFIRMATION_DEUX_CHOIX.md)

À 3 072 ticks, le banc récupère plus vite qu’à 4 096, avec davantage de rechutes et trois rejeux retenus. L’essai fixe C99 reproduit le JavaScript tick par tick. Le réapprentissage à 4 096 coûte environ 20,24 secondes CPU dans le binaire SM83 de banc isolé. [Fenêtre de 3 072 ticks et coût d’une décision](../docs/reports/E5_FENETRE_3072.md)

Le banc C99 répartit ensuite le même réapprentissage sur 256 tranches. Les 256 états concordent avec le JS en émulation. La pire tranche prend 343 824 T-cycles et le résultat est publié après 25,71 secondes à raison d’une tranche toutes les six trames. [Décision fractionnée](../docs/reports/E5_DECISION_FRACTIONNEE.md)

## Mandat Codex

1. **Préserver le travail local.** Lire `AGENTS.md`, `docs/ARCHITECTURE.md` et la feuille de route. Ne pas modifier le témoin E0, PASS 01 ni le comportement de la ROM actuelle. Reproduire d’abord la référence ci-dessous. Pour ce test de banc, la présence de la console n’est pas nécessaire.
2. **Porter le banc, pas le jeu.** Si l’on lance un essai natif, écrire le petit prédicteur en C99 portable, sans allocation ni flottants, et garder la source dans le runner. Comparer à la référence par tick et en fin d’essai, pas seulement la moyenne. Tester bornes 0/255, états initiaux, absence de mise à jour en évaluation et égalité exacte de la bande. Consigner commit, commande, versions, graines et sommes d’erreur entières. Dans un premier temps, traiter les bras l’un après l’autre.
3. **Mesurer la cible après validation du passage E5.** L’état des deux modèles pour une chambre fait six octets et la bande de 512 bits tient en 64 octets ; l’environnement, les états auxiliaires, les accumulateurs, le rendu et la pile s’y ajoutent. L’actualisation tient sur 16 bits ; pour l’erreur, former la différence dans un type signé capable de représenter −255…255, élargir **avant** de multiplier et sommer sur 32 bits (max. 16 646 400 par modèle et fenêtre). Comparer les états canoniques et les sommes natives et émulées. Mesurer ROM, WRAM statique, pic de pile et cycles par tick, séparément du rendu. Reprendre le cadre E0 GBC en vitesse normale ; ne pas écrire sur cartouche dans cette passe.
4. **Présentation, seulement après le test.** Un écran en tuiles suffit : une forme pour l’émission, une pour la réponse et, en mode diagnostic, leur effet sur la prédiction. Montrer ce que le système apprend, sans réponse scénarisée. Documenter séparément ce qui a été simulé, compilé, émulé et testé physiquement.

## Référence JavaScript autonome

Copier le bloc dans un fichier `echo_reference.js` et lancer `node echo_reference.js`. Cette référence privilégie la lisibilité ; elle ne représente pas l’occupation mémoire de la ROM.

```js
function bits(seed) {
  let x = seed >>> 0;
  return () => { x ^= x << 13; x ^= x >>> 17; x ^= x << 5; return x >>> 24; };
}
function traces(seed) {
  const a = bits(Math.imul(seed, 0x9e3779b9) ^ 0x11223344);
  const b = bits(Math.imul(seed, 0x85ebca6b) ^ 0x55667788);
  const n = bits(Math.imul(seed, 0xc2b2ae35) ^ 0x99aabbcc);
  let y = 0;
  return Array.from({length: 512}, () => {
    const p = a() & 1, other = b() & 1, roll = n();
    const next = roll < 128 ? p : roll < 224 ? y : (roll & 1);
    const tick = [p, other, y, next];
    y = next;
    return tick;
  });
}
function score(rows, col) {
  const base = [128,128], probe = [128,128,128,128];
  const e = [0,0];
  const upd = (p,y) => (7*p + y + 4) >> 3;
  rows.forEach((row,t) => {
    const prev = row[2], k = 2*prev + row[col], y = 255*row[3];
    if (t < 256) { base[prev] = upd(base[prev], y); probe[k] = upd(probe[k], y); }
    else { e[0] += (base[prev]-y)**2; e[1] += (probe[k]-y)**2; }
  });
  return e.map(x=>x/(256*255*255));
}
const runs = Array.from({length:64}, (_,i) => {
  const tape = traces(i+1);
  return [score(tape,0), score(tape,1)];
});
for (const c of [0,1]) {
  const means = [0,1].map(m => runs.reduce((s,r)=>s+r[c][m],0)/runs.length);
  console.log(c === 0 ? "responsive" : "replay", means,
              runs.filter(r=>r[c][1]<r[c][0]).length);
}
```

## Rejouer l'essai exploratoire à trois ticks

Reprendre les fonctions `bits` et `score` du bloc précédent. Lancer le bloc suivant à leur suite dans le même fichier JavaScript. Il réutilise les graines 1 à 64 du pilote.

```js
function delayedPilot(seed) {
  const a = bits(Math.imul(seed, 0x9e3779b9) ^ 0x11223344);
  const b = bits(Math.imul(seed, 0x85ebca6b) ^ 0x55667788);
  const n = bits(Math.imul(seed, 0xc2b2ae35) ^ 0x99aabbcc);
  const own = [], other = [], tape = [];
  let y = 0;
  for (let t = 0; t < 515; ++t) {
    own.push(a() & 1);
    other.push(b() & 1);
    const roll = n();
    if (t < 3) continue;
    const next = roll < 128 ? own[t-3] : roll < 224 ? y : (roll & 1);
    tape.push([own[t], own[t-3], y, next, other[t], other[t-3]]);
    y = next;
  }
  return tape;
}
for (const [lag, reactive, replay] of [[0, 0, 4], [3, 1, 5]]) {
  const sums = [0, 0];
  for (let seed = 1; seed <= 64; ++seed) {
    const tape = delayedPilot(seed);
    const [base, withProbe] = score(tape, reactive);
    const [replayBase, withReplayProbe] = score(tape, replay);
    if (base !== replayBase) throw new Error("Unmatched baseline");
    sums[0] += base - withProbe;
    sums[1] += replayBase - withReplayProbe;
  }
  console.log(lag, sums.map(sum => sum / 64));
}
```
