"""Valide la simulation des trajectoires (sans accès Internet)."""

import numpy as np
import pytest

from structured_products.simulation import simuler_trajectoires

# Hypothèses indicatives, non calibrées sur le marché.
PARAMETRES = dict(S0=100, r=0.025, q=0.03, sigma=0.18, T=1.0, n_pas=12)


@pytest.fixture(scope="module")
def trajectoires():
    """Un seul grand échantillon, partagé par plusieurs tests."""
    return simuler_trajectoires(**PARAMETRES, n_simulations=100_000, graine=42)


def test_forme_et_cours_initial(trajectoires):
    # 12 pas de temps donnent 13 dates, car on compte la date 0.
    assert trajectoires.shape == (100_000, 13)
    assert np.all(trajectoires[:, 0] == PARAMETRES["S0"])


def test_cours_toujours_positifs(trajectoires):
    assert np.all(trajectoires > 0)


def test_graine():
    premiere = simuler_trajectoires(**PARAMETRES, n_simulations=100, graine=1)
    identique = simuler_trajectoires(**PARAMETRES, n_simulations=100, graine=1)
    differente = simuler_trajectoires(**PARAMETRES, n_simulations=100, graine=2)
    np.testing.assert_array_equal(premiere, identique)
    assert not np.array_equal(premiere, differente)


def test_moyenne_risque_neutre(trajectoires):
    # E[S_T] = S0 * exp((r - q) * T), à 3 erreurs-types près.
    p = PARAMETRES
    S_T = trajectoires[:, -1]
    moyenne_theorique = p["S0"] * np.exp((p["r"] - p["q"]) * p["T"])
    erreur_type = S_T.std(ddof=1) / np.sqrt(len(S_T))
    assert abs(S_T.mean() - moyenne_theorique) < 3 * erreur_type


def test_volatilite(trajectoires):
    # L'écart-type de ln(S_T / S0) vaut sigma * racine(T).
    # Le test de moyenne ne le vérifie pas : E[S_T] ne dépend pas de sigma.
    p = PARAMETRES
    rendements = np.log(trajectoires[:, -1] / p["S0"])
    assert rendements.std(ddof=1) == pytest.approx(
        p["sigma"] * np.sqrt(p["T"]), rel=0.01
    )


def test_cas_limite_volatilite_nulle():
    # Sans volatilité, il n'y a plus de hasard : S(t) = S0 * exp((r - q) * t).
    p = PARAMETRES | {"sigma": 0.0}
    resultat = simuler_trajectoires(**p, n_simulations=3, graine=1)
    dates = np.linspace(0, p["T"], p["n_pas"] + 1)
    attendu = p["S0"] * np.exp((p["r"] - p["q"]) * dates)
    np.testing.assert_allclose(resultat, np.tile(attendu, (3, 1)))
