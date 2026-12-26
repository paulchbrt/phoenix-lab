"""Prix Black-Scholes d'un call et d'un put européens, et delta du call.

Call : droit d'acheter l'indice au prix K à la date T, gain max(S_T - K, 0).
Put  : droit de vendre l'indice au prix K à la date T, gain max(K - S_T, 0).

Hypothèses du modèle (les mêmes que dans simulation.py) : r, q et sigma sont
constants, et les dividendes sont versés en continu.

Paramètres communs à toutes les fonctions
    S0    : cours initial
    K     : prix d'exercice (strike)
    T     : échéance en années
    r     : taux sans risque annuel continu (0.025 pour 2,5 %)
    q     : taux de dividende annuel continu
    sigma : volatilité annuelle
"""

import numpy as np
from scipy.stats import norm


def _calculer_d1_d2(S0, K, T, r, q, sigma):
    """Calcule d1 et d2, y compris quand sigma = 0 ou T = 0.

    d1 = [ln(S0/K) + (r - q + sigma²/2) * T] / (sigma * racine(T))
    d2 = d1 - sigma * racine(T)
    """
    if S0 <= 0 or K <= 0:
        raise ValueError("S0 et K doivent être strictement positifs.")
    if T < 0 or sigma < 0:
        raise ValueError("T et sigma ne peuvent pas être négatifs.")

    # Ampleur du hasard entre aujourd'hui et l'échéance.
    ecart_type = sigma * np.sqrt(T)

    if ecart_type == 0:
        # Plus de hasard : la formule diviserait par zéro, mais le gain est connu.
        # avance > 0 : le cours final dépasse K, exercice certain, N(+inf) = 1.
        # avance < 0 : le call n'est jamais exercé, N(-inf) = 0.
        # avance = 0 : on prend la limite d1 = d2 = 0. Les prix sont nuls. À
        # l'échéance avec S0 = K, le delta n'est pas défini : 0,5 est une convention.
        avance = np.log(S0 / K) + (r - q) * T
        limite = 0.0 if avance == 0 else np.copysign(np.inf, avance)
        return limite, limite

    d1 = (np.log(S0 / K) + (r - q + 0.5 * sigma**2) * T) / ecart_type
    d2 = d1 - ecart_type
    return d1, d2


def prix_call(S0, K, T, r, q, sigma):
    """Prix du call : S0 * exp(-q*T) * N(d1) - K * exp(-r*T) * N(d2).

    Premier terme : valeur actuelle de l'indice reçu en cas d'exercice.
    Second terme  : valeur actuelle du strike payé, pondérée par N(d2), la
    probabilité risque-neutre que S_T dépasse K.
    """
    d1, d2 = _calculer_d1_d2(S0, K, T, r, q, sigma)
    return S0 * np.exp(-q * T) * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)


def prix_put(S0, K, T, r, q, sigma):
    """Prix du put : K * exp(-r*T) * N(-d2) - S0 * exp(-q*T) * N(-d1).

    N(-d2) = 1 - N(d2) : probabilité risque-neutre que S_T finisse sous K.
    La formule n'utilise pas la parité call-put, qui sert de test indépendant.
    """
    d1, d2 = _calculer_d1_d2(S0, K, T, r, q, sigma)
    return K * np.exp(-r * T) * norm.cdf(-d2) - S0 * np.exp(-q * T) * norm.cdf(-d1)


def delta_call(S0, K, T, r, q, sigma):
    """Delta du call : exp(-q*T) * N(d1).

    Variation du prix du call quand l'indice monte de 1. C'est aussi la quantité
    d'indice à détenir pour couvrir la vente d'un call.
    """
    d1, _ = _calculer_d1_d2(S0, K, T, r, q, sigma)
    return np.exp(-q * T) * norm.cdf(d1)
