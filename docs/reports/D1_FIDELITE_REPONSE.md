# D1 — Discriminabilité n'est pas fidélité

2 janvier 2027, qualification **exploratoire** sur les huit graines D1 historiques, sans nouveau lot. Complément de [D1](D1_ECOLOGIE_PILOTE.md), des [contrôles J](D1_CALENDRIER_PERTES.md) et du [son](D1_SON.md). Le noyau PASS 10 reste inchangé.

## Question

Un organisme peut retrouver une forte différence de réaction entre deux gestes sans retrouver les réactions qu'il aurait eues sans crise. Mesurer seulement la séparation des réponses reviendrait à confondre différenciation et récupération.

## Mesure opérationnelle

Pour les durées 32 et 48, N (normal), F (famine), J (régénération normale, pertes forcées après les mêmes ticks entiers que F) sont observés depuis l'âge 256 + durée jusqu'à 272 ticks de reprise. Tous les états N/F qui recoupent les traces archivées sont vérifiés octet par octet; J reproduit la viabilité de F sur toute l'histoire. À +0,+32,+64,+96,+128,+160,+192,+224,+256, prendre trois copies jetables d'un même état : libre, impulsion directe de 128 pendant un tick sur le premier site, impulsion identique sur le second site. Les couples sont 5/6 (fixture principale) et 6/7 (sensibilité spatiale exploratoire). Chaque copie poursuit sa dynamique avec régénération 6 pendant 16 ticks; aucune perte externe n'est imposée *dans* les forks de J.

À partir de chaque site i, calculer le vecteur signé R_i^A = X_i^A - X_libre^A, sur les 16 signaux aux ticks 2..16 de récupération après impulsion (240 composantes). Le tick directement injecté est exclu. Mesurer séparément :

- séparation S_A = ||R_5^A - R_6^A||_1 (ou 6/7) ;
- fidélité E_{A,N} = ||R_5^A - R_5^N||_1 + ||R_6^A - R_6^N||_1 ;
- contraste F/J analogue ;
- norme de référence N et erreur N contre sa propre réponse au tick d'âge +1 (repères d'échelle; ce n'est pas une distribution nulle ni un seuil de validation).

Éligibilité : sites nonviables au cut de probe exclus et marqués, aucune imputation. Les pertes naturelles dans le libre sont consignées; tout écart de masque entre fork libre et stimulé est également marqué. Aucun écart de masque induit par les probes dans ce lot. À la sortie de famine, il reste des pertes naturelles à venir dans certains F (notamment 6×32), absentes dans le fork J en l'absence de forçage ultérieur. Ne pas traiter la comparaison F/J à ce seul instant comme une isolation du mécanisme.

## Fixture 6 × 32, sites 5/6

| Reprise | Séparation F | Séparation N | Erreur F/N | Erreur F/J |
|---:|---:|---:|---:|---:|
| 0 | 218 | 303 | 507 | 507 |
| 64 | 415 | 340 | 1003 | 631 |
| 128 | 429 | 360 | 1033 | 677 |
| 256 | 429 | 325 | 950 | 677 |

À +256 : norme des deux réponses N = 877; décalage d'un tick normal = 169; séparation J = 298. Le site 8 a disparu lors de la reprise, tandis que les sites 5 et 6 restent vivants. Les réponses se séparent davantage qu'en N, mais l'écart de fidélité à N augmente. Le dernier changement des paramètres audio projetés de F survient à +61; ensuite constants jusqu'à +272. Ce n'est pas un instant mesuré de retour d'une sonorité stable à l'oreille.

Sur les 8×32, les trois cas perdant le site 8 (5,6,8) ont une fin de fenêtre audio constante dès +62,+61,+63 respectivement. Leur erreur F/N au couple 5/6, à +256, est de 950–1190; les cinq cas sans perte ont une erreur de 217–287, sans plateau terminal d'au moins 16 ticks. C'est un contraste conditionnel observé, non une preuve que la perte de 8 cause l'écart.

## Contrepoint : 3 × 48, sites 5/6

| Reprise | Séparation F | Séparation N | Erreur F/N | Erreur F/J |
|---:|---:|---:|---:|---:|
| 0 | 168 | 369 | 713 | 498 |
| 64 | 357 | 351 | 750 | 429 |
| 128 | 457 | 374 | 845 | 345 |
| 256 | 457 | 336 | 845 | 345 |

À +256 : séparation J = 194; décalage normal d'un tick = 175. Le dernier changement audio à +83 marque la fin de la dernière transition dans la fenêtre observée, alors qu'un plateau plus court existe dès la sortie de famine. Le couple 5/6 cesse d'être éligible dans les graines 1 et 2 de cette durée. Avec 6/7, tous les huit sont éligibles, mais aucun F ne dépasse 90 % de la séparation N à +256 (F 133–311, N 617–714). Il faut conserver les identités des sites et non agréger des amplitudes de séparation comme si elles étaient interchangeables.

La projection audio contient table CH3 quantifiée, niveau et hauteur, pad CH2, paramètres moteur/bruit actifs. Ni phase d'oscillateur, ni réécriture, ni PCM. Aucun nouvel essai sous PyBoy, aucun test perceptif.

## Reproduire

```sh
python experiments/d1_ecologie.py pilot
python experiments/d1_response.py pilot/run1.csv response
```

[summary.csv](data/d1_response/summary.csv) : 288 lignes, couples et checkpoints séparés; [audio_tail.csv](data/d1_response/audio_tail.csv) : dernière variation, durée du plateau terminal observé, masque. [fixture_vectors.csv](data/d1_response/fixture_vectors.csv) : vecteurs signés complets des deux fixtures aux neuf checkpoints. [parity.json](data/d1_response/parity.json) : empreintes. C99, GCC, deux traces natives identiques. Les probes ne sont pas des gestes de bouton validés sous ROM, contrairement à la fixture plus ancienne.

**Prochaine étape scientifique** : avant de lancer de nouvelles graines, figer le choix des couples et amplitude, la durée de reprise, la fenêtre de réponse, les règles de viabilité (y compris les pertes pendant un probe), les endpoints continus S et E, l'observation audio et la calibration d'incertitude. Publier les inéligibles et examiner des graines disjointes. Un système peut se stabiliser en se transformant, pas nécessairement en revenant à son état de départ ; cette observation est compatible avec A→B→A′ mais ne suffit pas à démontrer l'apprentissage ou la reconnaissance du joueur.
