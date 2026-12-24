# P4 · Retour à l’état ou à la sortie, préenregistrement

Base `89f3250`. Sur les [64 masques](P4_SECOND_FIELDS.md) aux délais
1 et 3, repartir après 150. À Q et E fixés (16 combinaisons),
comparer chacun des trois choix X incomplets aux deux signaux
transférés. Deux sens, avec et sans sonde. Test principal avec
Q6, Q10, E6 et E10 transférés. Autres combinaisons séparées.

Prévision stricte, à Q et E transférés, la différence initiale de
signal est effacée du système complet dès 151. Mesurer la première
égalité durable des 148 octets, les premières différences du signal
de 8 et du bit au seuil 84, les divergences encore présentes à 512,
y compris lorsque le signal de 8 est identique tout le long.
Vérifier le maintien après réunion et la concordance avec le flux
historique de 8. Recalculer les 16 transitions à 151, distinguer
les effets des divisions entières. Double exécution C99. Aucune
modification du noyau, de la ROM, de l’oubli ou des seuils.
