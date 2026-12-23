# Journal de bord

Une entrée par séance, la plus récente en haut.

## 2026-12-23 : simulation de trajectoires avec numpy

**Fait**
- `simuler_trajectoires` : mouvement brownien géométrique sous la probabilité risque-neutre, sans boucle Python.
- Tests : forme, cours positifs, graine, moyenne à 3 erreurs-types, volatilité, cas limite σ = 0.
- `exemples/jour3_simulation.py` : trois graphiques dans `figures/`.
- Résultat sur 100 000 simulations : moyenne de 99,44 pour 99,50 en théorie, soit 1,1 erreur-type d'écart.

**Décidé**
- Paramètres indicatifs, non calibrés : S0 = 100, r = 2,5 %, q = 3 %, σ = 18 %, T = 1 an.
- Tableau : une ligne par trajectoire, une colonne par date.

**À faire**
- Formule de Black-Scholes pour un call et un put européens.

Ressenti : (à compléter)

## 2026-12-21 : mise en place du projet

**Fait**
- Structure du dépôt : `src/phoenix/`, `tests/`, `docs/`.
- Environnement virtuel `.venv` (Python 3.14) et `requirements.txt`.
- Premiers tests avec pytest : imports des bibliothèques et N(0) = 0,5.

**Décidé**
- Versions des bibliothèques fixées, pour pouvoir refaire la même installation.
- Pas d'accès Internet dans les tests.

**À faire**
- Formule de Black-Scholes pour un call et un put européens.

Ressenti : Totale découverte de Claude Code et de sa mise en place dans le terminal, un peu "dépassé" par toutes les commandes tapées pour tout initialiser et créer les dossiers piliers du projet. J'ai compris les principaux dossiers et fonctions de ceux-ci avec les codes associés, pour autant j'aurais été incapable de tout faire tout seul, en espérant que la suite de la construction du pricer m'apprenne plus de choses, en visant davantage des connaissances techniques sur le produit que sur les lignes de code en elles-mêmes, je me rends bien compte que l'IA est largement meilleure pour écrire du code ; ce serait une perte de temps a priori que d'essayer de savoir tout coder à la main, étant donné que même un débutant peut le faire très rapidement, c'est un sacré outil mais il ne faut pas se faire dépasser et remplacer.
