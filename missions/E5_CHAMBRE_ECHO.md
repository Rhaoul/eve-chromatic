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
