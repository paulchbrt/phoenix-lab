"""Valide le prix Monte Carlo du call (sans accès Internet)."""

import pytest

from structured_products.black_scholes import prix_call
from structured_products.monte_carlo import prix_call_mc

# Hypothèses indicatives, non calibrées sur le marché.
PARAMETRES = dict(S0=100, K=100, T=1.0, r=0.025, q=0.03, sigma=0.18)


@pytest.mark.parametrize("K", [80, 100, 120])
def test_black_scholes_dans_l_intervalle(K):
    p = PARAMETRES | {"K": K}
    resultat = prix_call_mc(**p, n_simulations=100_000, graine=42)
    assert resultat.borne_basse <= prix_call(**p) <= resultat.borne_haute


def test_erreur_type_divisee_par_deux():
    # L'erreur-type est en 1/racine(N) : 4 fois plus de scénarios, 2 fois plus précis.
    petit = prix_call_mc(**PARAMETRES, n_simulations=25_000, graine=1)
    grand = prix_call_mc(**PARAMETRES, n_simulations=100_000, graine=2)
    assert petit.erreur_type / grand.erreur_type == pytest.approx(2, rel=0.05)


def test_graine():
    premier = prix_call_mc(**PARAMETRES, n_simulations=1_000, graine=1)
    identique = prix_call_mc(**PARAMETRES, n_simulations=1_000, graine=1)
    different = prix_call_mc(**PARAMETRES, n_simulations=1_000, graine=2)
    assert premier == identique
    assert premier.prix != different.prix


def test_couverture_de_l_intervalle():
    # Sur 1 000 graines, environ 95 % des intervalles contiennent le prix exact.
    # Tolérance de 2 points : environ 3 erreurs-types de cette proportion,
    # racine(0,95 * 0,05 / 1000) = 0,7 point.
    prix_exact = prix_call(**PARAMETRES)
    n_graines = 1_000
    succes = 0
    for graine in range(n_graines):
        resultat = prix_call_mc(**PARAMETRES, n_simulations=2_000, graine=graine)
        succes += resultat.borne_basse <= prix_exact <= resultat.borne_haute
    assert succes / n_graines == pytest.approx(0.95, abs=0.02)


@pytest.mark.parametrize("K", [80, 100, 120])
def test_limite_volatilite_nulle(K):
    # Sans hasard, tous les scénarios sont identiques : aucune imprécision.
    p = PARAMETRES | {"K": K, "sigma": 0.0}
    resultat = prix_call_mc(**p, n_simulations=100, graine=1)
    assert resultat.prix == pytest.approx(prix_call(**p))
    assert resultat.erreur_type == pytest.approx(0, abs=1e-12)


@pytest.mark.parametrize(
    "erreur", [{"S0": 0}, {"K": -1}, {"T": -1}, {"sigma": -0.1}, {"n_simulations": 1}]
)
def test_entrees_invalides(erreur):
    p = PARAMETRES | {"n_simulations": 100, "graine": 1} | erreur
    with pytest.raises(ValueError):
        prix_call_mc(**p)
