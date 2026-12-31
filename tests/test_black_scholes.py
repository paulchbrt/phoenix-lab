"""Valide les formules de Black-Scholes (sans accès Internet)."""

import numpy as np
import pytest

from structured_products.black_scholes import delta_call, prix_call, prix_put

# Hypothèses indicatives, non calibrées sur le marché.
MARCHE = dict(S0=100, T=1.0, r=0.025, q=0.03)
SIGMA = 0.18

# Chaque test qui utilise K est lancé pour un strike sous, égal et au-dessus de S0.
pour_chaque_strike = pytest.mark.parametrize("K", [80, 100, 120])


def valeur_a_terme_actualisee(S0, K, T, r, q):
    """S0*exp(-q*T) - K*exp(-r*T) : valeur d'un achat à terme au prix K."""
    return S0 * np.exp(-q * T) - K * np.exp(-r * T)


@pour_chaque_strike
def test_parite_call_put(K):
    # Détenir un call et vendre un put revient à acheter l'indice à K en T.
    ecart = prix_call(K=K, sigma=SIGMA, **MARCHE) - prix_put(K=K, sigma=SIGMA, **MARCHE)
    assert ecart == pytest.approx(valeur_a_terme_actualisee(K=K, **MARCHE))


# 0.0001 : on s'approche de la limite. 0.0 : cas où la formule diviserait par zéro.
@pytest.mark.parametrize("sigma", [0.0001, 0.0])
@pour_chaque_strike
def test_limite_volatilite_nulle(K, sigma):
    valeur = valeur_a_terme_actualisee(K=K, **MARCHE)
    assert prix_call(K=K, sigma=sigma, **MARCHE) == pytest.approx(max(valeur, 0))
    assert prix_put(K=K, sigma=sigma, **MARCHE) == pytest.approx(max(-valeur, 0))
    delta_attendu = np.exp(-MARCHE["q"] * MARCHE["T"]) if valeur > 0 else 0
    assert delta_call(K=K, sigma=sigma, **MARCHE) == pytest.approx(delta_attendu)


@pour_chaque_strike
def test_bornes_du_call(K):
    prix = prix_call(K=K, sigma=SIGMA, **MARCHE)
    borne_basse = max(valeur_a_terme_actualisee(K=K, **MARCHE), 0)
    borne_haute = MARCHE["S0"] * np.exp(-MARCHE["q"] * MARCHE["T"])
    assert borne_basse <= prix <= borne_haute


@pour_chaque_strike
def test_call_croissant_avec_sigma(K):
    # Plus de volatilité augmente les gains possibles, la perte reste limitée.
    volatilites = np.arange(5, 65, 5) / 100  # De 5 % à 60 %.
    prix = [prix_call(K=K, sigma=sigma, **MARCHE) for sigma in volatilites]
    assert np.all(np.diff(prix) > 0)


@pour_chaque_strike
def test_bornes_du_delta(K):
    delta = delta_call(K=K, sigma=SIGMA, **MARCHE)
    assert 0 <= delta <= np.exp(-MARCHE["q"] * MARCHE["T"])


def test_valeur_de_reference():
    # Exemple classique du manuel de Hull, arrondi au centime.
    # Les tests précédents ne détectent pas l'oubli de sigma²/2 dans d1.
    hull = dict(S0=42, K=40, T=0.5, r=0.10, q=0.0, sigma=0.20)
    assert prix_call(**hull) == pytest.approx(4.76, abs=0.005)
    assert prix_put(**hull) == pytest.approx(0.81, abs=0.005)


@pour_chaque_strike
def test_delta_par_differences_finies(K):
    # On bouge S0 de ±h et on mesure la pente du prix.
    h = 0.01
    prix_haut = prix_call(K=K, sigma=SIGMA, **MARCHE | {"S0": MARCHE["S0"] + h})
    prix_bas = prix_call(K=K, sigma=SIGMA, **MARCHE | {"S0": MARCHE["S0"] - h})
    pente = (prix_haut - prix_bas) / (2 * h)
    assert delta_call(K=K, sigma=SIGMA, **MARCHE) == pytest.approx(pente, abs=1e-6)


@pytest.mark.parametrize(
    "K, call, put, delta",
    [(80, 20, 0, 1), (100, 0, 0, 0.5), (120, 0, 20, 0)],
)
def test_a_l_echeance(K, call, put, delta):
    # À T = 0, il ne reste que le gain immédiat. Pour S0 = K, delta conventionnel.
    p = MARCHE | {"T": 0.0, "K": K, "sigma": SIGMA}
    assert prix_call(**p) == pytest.approx(call)
    assert prix_put(**p) == pytest.approx(put)
    assert delta_call(**p) == pytest.approx(delta)


@pytest.mark.parametrize("erreur", [{"S0": 0}, {"K": -1}, {"T": -1}, {"sigma": -0.1}])
@pytest.mark.parametrize("fonction", [prix_call, prix_put, delta_call])
def test_entrees_invalides(fonction, erreur):
    p = MARCHE | {"K": 100, "sigma": SIGMA} | erreur
    with pytest.raises(ValueError):
        fonction(**p)
