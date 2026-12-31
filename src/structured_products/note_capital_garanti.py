"""Note à capital garanti sur le CAC 40 : participation et valeur.

Intuition : l'investisseur verse le nominal N, que la banque répartit en trois.
    1. Un zéro-coupon (obligation qui paie tout à la fin) : il rend N à
       l'échéance, c'est la garantie du capital.
    2. La marge de la banque.
    3. Le reste, appelé budget d'options, achète des calls sur l'indice : ils
       donnent la participation à la hausse.

Remboursement à l'échéance : N * [1 + p * max(S_T/S_0 - 1, 0)].

Hypothèses
    - Taux r, dividendes q et volatilité sigma constants (modèle de
      Black-Scholes), dividendes versés en continu.
    - L'investisseur ne touche pas les dividendes : S_T/S_0 suit l'indice de prix.
    - Émetteur sans risque de défaut. En réalité, la garantie dépend de la
      solvabilité de la banque. Elle emprunte à un taux supérieur à r, ce qui
      augmenterait p, en échange de ce risque.
    - Ni frais, ni impôts, ni smile (volatilité différente selon le strike).

Paramètres communs aux fonctions
    N     : nominal, la somme versée par l'investisseur
    T     : maturité en années
    r     : taux sans risque annuel continu (0.025 pour 2,5 %)
    q     : taux de dividende annuel continu
    sigma : volatilité annuelle
    marge : marge de la banque, en fraction du nominal (0.02 pour 2 %)
    p     : participation (0.95 pour 95 % de la hausse)
"""

import numpy as np

from structured_products.black_scholes import prix_call
from structured_products.monte_carlo import QUANTILE_95, ResultatMonteCarlo
from structured_products.simulation import simuler_trajectoires

# En dessous, le call est considéré comme gratuit : on ne peut pas diviser par lui.
PRIX_CALL_MINIMAL = 1e-12


def prix_zero_coupon(N, T, r):
    """Prix aujourd'hui de N reçu à coup sûr dans T années : N * exp(-r*T)."""
    if N <= 0:
        raise ValueError("Le nominal N doit être strictement positif.")
    if T < 0:
        raise ValueError("T ne peut pas être négatif.")
    return N * np.exp(-r * T)


def budget_options(N, T, r, marge):
    """Somme restante pour acheter des calls : N - zéro-coupon - marge * N.

    Le résultat est négatif si les taux sont trop bas pour financer la garantie.
    """
    if marge < 0:
        raise ValueError("La marge ne peut pas être négative.")
    return N - prix_zero_coupon(N, T, r) - marge * N


def prix_call_monnaie(T, r, q, sigma):
    """Prix du call à la monnaie (strike = cours initial), en fraction de S0.

    Le prix d'un call est proportionnel à l'indice quand K = S0 : on peut donc
    prendre S0 = K = 1. Un résultat de 0.10 signifie 10 % du cours initial.
    """
    return prix_call(S0=1.0, K=1.0, T=T, r=r, q=q, sigma=sigma)


def participation(T, r, q, sigma, marge):
    """Participation à la hausse : p = (1 - exp(-r*T) - marge) / c.

    c est le prix du call à la monnaie. C'est un budget divisé par un prix : avec
    un budget de 5 et un call à 10, on achète un demi-call, donc p = 50 %.

    Effets : p augmente avec q, et baisse avec sigma et la marge. L'effet de r est
    double : r augmente le budget, mais aussi le prix du call. Le premier effet
    domine aux niveaux de taux usuels, le second peut l'emporter à taux élevé.

    Lève une ValueError si aucune participation n'est possible.
    """
    budget = budget_options(1.0, T, r, marge)
    if budget < 0:
        raise ValueError(
            "Budget d'options négatif : le zéro-coupon et la marge coûtent plus "
            "que le nominal. Il faut un taux ou une maturité plus élevés, ou une "
            "marge plus faible."
        )
    c = prix_call_monnaie(T, r, q, sigma)
    if c < PRIX_CALL_MINIMAL:
        raise ValueError("Le call ne vaut rien : la participation n'est pas définie.")
    return budget / c


def remboursement(N, p, performance):
    """Somme reçue à l'échéance : N * [1 + p * max(performance - 1, 0)].

    performance : S_T / S_0, un nombre ou un tableau (1.20 pour une hausse de 20 %).
    """
    return N * (1 + p * np.maximum(performance - 1, 0))


def valeur_note(N, T, r, q, sigma, p):
    """Valeur aujourd'hui de la note : N * exp(-r*T) + p * N * c.

    Avec la participation calculée par participation(), elle vaut N - marge * N :
    l'investisseur paie N un produit qui vaut un peu moins.
    """
    return prix_zero_coupon(N, T, r) + p * N * prix_call_monnaie(T, r, q, sigma)


def valeur_note_mc(N, T, r, q, sigma, p, n_simulations, graine):
    """Estime la valeur de la note par Monte Carlo, avec un intervalle à 95 %.

    On simule l'indice, on applique le remboursement du contrat, puis on actualise.
    La formule du call n'est pas utilisée : c'est une vérification indépendante.

    n_simulations : nombre de scénarios, au moins 2
    graine        : entier qui fixe le tirage aléatoire (résultat reproductible)
    """
    if sigma < 0:
        raise ValueError("sigma ne peut pas être négatif.")
    if n_simulations < 2:
        raise ValueError("Il faut au moins 2 simulations pour estimer l'erreur-type.")

    # Valeur aujourd'hui de 1 euro reçu à l'échéance. Contrôle aussi N et T.
    facteur_actualisation = prix_zero_coupon(N, T, r) / N

    # Avec S0 = 1, le cours final est directement la performance S_T / S_0.
    performances = simuler_trajectoires(
        1.0, r, q, sigma, T, n_pas=1, n_simulations=n_simulations, graine=graine
    )[:, -1]
    valeurs = facteur_actualisation * remboursement(N, p, performances)

    prix = valeurs.mean()
    erreur_type = valeurs.std(ddof=1) / np.sqrt(n_simulations)
    demi_largeur = QUANTILE_95 * erreur_type
    return ResultatMonteCarlo(
        prix, erreur_type, prix - demi_largeur, prix + demi_largeur
    )
