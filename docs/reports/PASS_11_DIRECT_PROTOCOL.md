# PASS 11 — Qualification technique du direct à phase fixe

Base `8bfb064`. Avant la première visite, vérifier que les [critères de phase fixe](PASS_11_PHASE_PROTOCOL.md) restent satisfaits dans le chemin SDL2 interactif, rendu et audio activés, à vitesse réelle. Extension prospective de la règle de phase au direct et aux deux rejeux. Conserver la cadence de fin audio comme diagnostic séparé. Le [pilote humain](PASS_11_PROTOCOL.md) reste distinct. Aucune saisie humaine dans cette qualification.

## Plan

- PyBoy 2.9.0, ROM et symboles de PASS 10 vérifiés avant et après. Même CGB, même écran anneau et audio, mêmes entrées et mémoire de sauvegarde isolée. Aucun ajustement des seuils ni de l'oubli.
- Rejouer les trois sources de référence du [banc initial](PASS_11_BANC.md), L, R et I, graines techniques 21 001 à 21 003. Les réutiliser permet une comparaison exacte des empreintes archivées. Trois sessions complètes de 1 200 ticks avec pilotes vidéo et audio SDL factices et événements clavier A synthétiques placés dans la file SDL. Exécuter S et J hors ligne pour chacune. Les graines humaines restent réservées.
- Vérifier les 100 impulsions courtes de L aux six phases, la copie à délai 3 de R, la coupure de I aux ticks 481–720 et les frontières 1, 0, 0, 1 aux ticks 480, 481, 720, 721. Contrôler que les touches étrangères sont filtrées, qu'Échap et la perte de focus interrompent la prise et que les dossiers incomplets et les traces altérées sont refusés.
- Exiger les contrôles historiques de bande, de reprise SRAM à 1 200 puis +16 et la parité de chaque état au point fixe et au retour audio. Exiger l'égalité intégrale S/direct et l'identité des bits reçus en J. Comparer les empreintes des bandes, états et sauvegardes avec les neuf références synthétiques. Ne pas conditionner la réussite au verrouillage.

## Horloge hôte

Un essai préliminaire court à vitesse PyBoy 1× a montré une dépendance au remplissage audio avec SDL factice. Le banc doit viser un pas de 70 224 / 4 194 304 seconde par trame sur horloge monotone, sans modifier la simulation. Mesurer les intervalles entre les 7 200 lectures d'entrée et entre les 1 200 observations fixes. Pour chaque direct, exiger des temps strictement croissants, une durée entre première et dernière observations fixes à ±1 % des 1 199 périodes théoriques et au moins 99 % des 1 199 intervalles à moins d'une trame d'écart ou exactement une trame. Rapporter les extrêmes, la médiane, le 99ᵉ percentile et les dépassements. Ce sont des critères de fonctionnement du poste, pas des seuils de l'organisme.

Un échec doit rester visible avec les traces disponibles. Ne pas lancer de visite humaine automatiquement. La qualification ne mesure ni le délai du clavier physique, ni la présentation réelle des images, ni le son perçu. Elle ne vaut pas validation sur console.
