"""Prix d'un call européen par simulation de Monte Carlo.

Idée : le prix est la moyenne actualisée du gain max(S_T - K, 0) sous la
probabilité risque-neutre. On simule beaucoup de cours finaux S_T, puis on
remplace cette moyenne théorique par la moyenne des gains simulés.

Hypothèses du modèle (les mêmes que dans simulation.py) : r, q et sigma sont
constants, et les dividendes sont versés en continu.
"""

from typing import NamedTuple

import numpy as np

from structured_products.simulation import simuler_trajectoires

# Une loi normale tombe à moins de 1,96 écart-type de sa moyenne dans 95 % des cas.
QUANTILE_95 = 1.96


class ResultatMonteCarlo(NamedTuple):
    """Prix estimé et mesure de son imprécision."""

    prix: float
    erreur_type: float
    borne_basse: float  # Intervalle de confiance à 95 %.
    borne_haute: float


def prix_call_mc(S0, K, T, r, q, sigma, n_simulations, graine):
    """Estime le prix du call et son intervalle de confiance à 95 %.

    Paramètres
        S0            : cours initial
        K             : prix d'exercice (strike)
        T             : échéance en années
        r             : taux sans risque annuel continu (0.025 pour 2,5 %)
        q             : taux de dividende annuel continu
        sigma         : volatilité annuelle
        n_simulations : nombre de scénarios, au moins 2
        graine        : entier qui fixe le tirage aléatoire (résultat reproductible)
    """
    if S0 <= 0 or K <= 0:
        raise ValueError("S0 et K doivent être strictement positifs.")
    if T < 0 or sigma < 0:
        raise ValueError("T et sigma ne peuvent pas être négatifs.")
    if n_simulations < 2:
        raise ValueError("Il faut au moins 2 simulations pour estimer l'erreur-type.")

    # Un seul pas suffit : le gain ne dépend que de S_T, et la formule de
    # simulation est exacte pour tout pas de temps.
    trajectoires = simuler_trajectoires(
        S0, r, q, sigma, T, n_pas=1, n_simulations=n_simulations, graine=graine
    )
    S_T = trajectoires[:, -1]

    # Valeur aujourd'hui du gain obtenu dans chaque scénario.
    gains_actualises = np.exp(-r * T) * np.maximum(S_T - K, 0)

    prix = gains_actualises.mean()
    # ddof=1 : on divise par N - 1, car la moyenne est elle-même estimée.
    erreur_type = gains_actualises.std(ddof=1) / np.sqrt(n_simulations)
    marge = QUANTILE_95 * erreur_type
    return ResultatMonteCarlo(prix, erreur_type, prix - marge, prix + marge)
