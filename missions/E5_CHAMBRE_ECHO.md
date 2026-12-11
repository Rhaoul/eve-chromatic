# E5 · La Chambre d’écho

**Statut :** protocole proposé et pilote synthétique reproduit en JavaScript. Aucun code E5 n’a été compilé pour le SM83, exécuté en émulateur ou testé sur la Chromatic. Le [diagnostic GBC de PASS 01](../docs/reports/PASS_01_GBC.md) a déjà validé la parité du témoin E0 en émulateur ; il ne valide pas E5.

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

Plan fixé par cette révision, avant le premier calcul sur ces graines. La campagne se déroule dans le banc natif ou JavaScript. Les résultats restent à mesurer.

1. **Matrice.** Utiliser les 64 graines inédites 65 à 128, sans remplacement. Pour chaque graine, générer les mêmes deux suites d'émissions et le même flux de tirages de source pour tous les délais réels `d ∈ {0, 1, 3, 7}`. Préremplir les sept ticks `−7…−1` en avançant les trois générateurs exactement une fois par tick, puis fixer `y_−1 = 0`. Sur les ticks `0…511`, la source répond par `x_(t−d)` si le tirage est inférieur à 128, par `y_(t−1)` de 128 à 223, puis par la parité du tirage. Le bras rejeu reçoit exactement cette bande et utilise sa propre suite d'émissions. Entre délais réels, la bande peut changer. Dans chaque paire, vérifier l'identité de la bande symbole par symbole et archiver son SHA-256, calculé sur un octet 0 ou 1 par réponse.
2. **Prédiction gelée.** Pour chaque paire et pour chacun des décalages candidats `ℓ ∈ {0, 1, 3, 7}`, repartir de tables à 128. Le témoin reçoit `y_(t−1)`. Le modèle reçoit aussi l'émission propre `x_(t−ℓ)` ou `x′_(t−ℓ)`. Apprendre aux ticks 0 à 255, puis évaluer aux ticks 256 à 511 avec les paramètres gelés et l'historique continu. Les étiquettes de délai réel et de bras restent dans le banc. La matrice des décalages est fixée avant le test. Un éventuel choix automatique de décalage ferait l'objet d'un essai distinct, avec sélection sur apprentissage seulement et choix gelé avant l'évaluation.
3. **Contrôles.** Vérifier les états initiaux, le gel des six paramètres sur l'évaluation et l'égalité exacte des sommes d'erreur du témoin dans les deux bras. Vérifier que les suites d'émissions sont distinctes et publier leur proportion de bits identiques pour les décalages testés, sans sélectionner de graines sur ce résultat. Consigner les états initiaux des trois générateurs et signaler un éventuel état nul. Séparément de la prédiction, intervenir sur le bit lu par la source, à passé et tirage fixés. Pour un délai `d`, cette intervention doit changer la réponse lorsque le tirage est inférieur à 128. En rejeu, la bande est fixe et la même intervention laisse la réponse identique.
4. **Décision.** Par graine, noter `G_R(d,ℓ)` et `G_J(d,ℓ)` les gains Brier des bras réactif et rejeu, puis `C(d,ℓ) = G_R(d,ℓ) − G_J(d,ℓ)`. Pour l'épreuve principale à trois ticks, reprendre les seuils de travail proposés après le pilote sur `(d,ℓ) = (3,3)`. Exiger une moyenne de `G_R` ≥ 0,03, une valeur absolue de la moyenne signée de `G_J` ≤ 0,01 et une borne basse de l'IC à 95 % de `C(3,3)` > 0. Exiger aussi une borne basse > 0 pour `C(3,3) − C(3,0)` afin de vérifier que le bon alignement améliore le contraste. Pour les deux IC, calculer un intervalle bilatéral de Student sur les 64 différences par graine (63 degrés de liberté). Toutes les conditions sont requises. Le seuil sur la moyenne du rejeu sert de garde-fou et ne constitue pas un test d'équivalence. Pour le reste de la matrice, publier moyennes, dispersions et IC à titre descriptif.
5. **Archives.** Publier le commit, la version de l'interpréteur ou du compilateur, les commandes, les graines, les bandes et empreintes, les sommes d'erreur entières par bras et modèle, et les résultats des contrôles. Publier les essais hors diagonale même si certains décalages incorrects donnent un gain. L'historique de la réponse peut transporter des indices décalés. Consigner tout échec sans changer la règle de décision sur ces graines.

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
