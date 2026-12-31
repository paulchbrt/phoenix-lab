"""Simulation de trajectoires du sous-jacent (l'indice CAC 40)."""

import numpy as np


def simuler_trajectoires(S0, r, q, sigma, T, n_pas, n_simulations, graine):
    """Simule un mouvement brownien géométrique sous la probabilité risque-neutre.

    Formule appliquée à chaque pas de temps dt = T / n_pas :
        S(t+dt) = S(t) * exp((r - q - sigma²/2) * dt + sigma * racine(dt) * Z)
    où Z suit une loi normale centrée réduite N(0, 1).

    Hypothèses du modèle : r, q et sigma sont constants, et les dividendes sont
    versés en continu.

    Paramètres
        S0            : cours initial
        r             : taux sans risque annuel continu (0.025 pour 2,5 %)
        q             : taux de dividende annuel continu
        sigma         : volatilité annuelle
        T             : horizon en années
        n_pas         : nombre de pas de temps
        n_simulations : nombre de trajectoires
        graine        : entier qui fixe le tirage aléatoire (résultat reproductible)

    Renvoie un tableau de forme (n_simulations, n_pas + 1) :
    une ligne = une trajectoire, une colonne = une date, la colonne 0 vaut S0.
    """
    dt = T / n_pas
    generateur = np.random.default_rng(graine)

    # Tous les chocs sont tirés d'un coup : une ligne par trajectoire.
    Z = generateur.standard_normal((n_simulations, n_pas))

    # Le terme -sigma²/2 compense l'effet de l'exponentielle sur la moyenne,
    # pour obtenir E[S_T] = S0 * exp((r - q) * T).
    tendance = (r - q - 0.5 * sigma**2) * dt
    rendements_log = tendance + sigma * np.sqrt(dt) * Z

    # Additionner les rendements logarithmiques revient à multiplier les cours.
    # axis=1 : on cumule le long du temps, séparément pour chaque trajectoire.
    cumul_log = np.cumsum(rendements_log, axis=1)

    # À la date 0, le rendement cumulé est nul : la première colonne vaudra S0.
    depart = np.zeros((n_simulations, 1))
    return S0 * np.exp(np.hstack([depart, cumul_log]))
