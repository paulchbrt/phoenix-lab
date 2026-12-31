"""Valide la note à capital garanti (sans accès Internet)."""

import numpy as np
import pytest

from structured_products.note_capital_garanti import (
    budget_options,
    participation,
    prix_call_monnaie,
    prix_zero_coupon,
    remboursement,
    valeur_note,
    valeur_note_mc,
)
from structured_products.simulation import simuler_trajectoires

# Hypothèses indicatives, non calibrées sur le marché.
N = 100
MARCHE = dict(T=5.0, r=0.025, q=0.03, sigma=0.18)
MARGE = 0.02

pour_chaque_marche = pytest.mark.parametrize(
    "changement",
    [{}, {"T": 8.0}, {"r": 0.04}, {"q": 0.0}, {"sigma": 0.30}],
    ids=["base", "T", "r", "q", "sigma"],
)


def test_decomposition_a_la_main():
    # exp(-0,125) = 0,8825 : 100 = 88,25 (zéro-coupon) + 2 (marge) + 9,75 (calls).
    assert prix_zero_coupon(N, 5, 0.025) == pytest.approx(88.25, abs=0.005)
    assert budget_options(N, 5, 0.025, MARGE) == pytest.approx(9.75, abs=0.005)


@pour_chaque_marche
@pytest.mark.parametrize("marge", [0.0, 0.02, 0.05])
def test_note_vaut_nominal_moins_marge(changement, marge):
    marche = MARCHE | changement
    p = participation(**marche, marge=marge)
    assert valeur_note(N, **marche, p=p) == pytest.approx(N - marge * N)


@pour_chaque_marche
def test_formule_dans_l_intervalle_monte_carlo(changement):
    # Test le plus fort : la simulation part du remboursement, sans formule du call.
    marche = MARCHE | changement
    p = participation(**marche, marge=MARGE)
    resultat = valeur_note_mc(N, **marche, p=p, n_simulations=100_000, graine=42)
    assert resultat.borne_basse <= valeur_note(N, **marche, p=p) <= resultat.borne_haute
    # L'intervalle doit être étroit, sinon le test ne prouverait rien.
    assert resultat.erreur_type < 0.002 * N


def test_monte_carlo_sans_volatilite():
    # Sans hasard et avec r > q, la hausse est certaine : aucune imprécision.
    marche = MARCHE | {"sigma": 0.0, "q": 0.0}
    resultat = valeur_note_mc(N, **marche, p=0.5, n_simulations=100, graine=1)
    assert resultat.prix == pytest.approx(valeur_note(N, **marche, p=0.5))
    assert resultat.erreur_type == pytest.approx(0, abs=1e-12)


@pytest.mark.parametrize(
    "performance, attendu",
    [(0.0, 100), (0.6, 100), (1.0, 100), (1.2, 116), (2.0, 180)],
)
def test_remboursement_exemples(performance, attendu):
    # Participation de 80 % : une hausse de 20 % rapporte 16 %.
    assert remboursement(N, 0.8, performance) == pytest.approx(attendu)


def test_capital_toujours_garanti():
    p = participation(**MARCHE, marge=MARGE)
    performances = simuler_trajectoires(
        1.0, **MARCHE, n_pas=1, n_simulations=100_000, graine=1
    )[:, -1]
    assert performances.min() < 0.6  # Des scénarios de forte baisse sont bien testés.
    assert np.all(remboursement(N, p, performances) >= N)


@pytest.mark.parametrize(
    "parametre, valeurs, sens",
    [
        # Limité à 5 % : à taux élevé, le call renchérit plus vite que le budget.
        ("r", np.linspace(0.01, 0.05, 9), 1),
        ("q", np.linspace(0.0, 0.06, 13), 1),
        ("sigma", np.linspace(0.05, 0.60, 12), -1),
        ("marge", np.linspace(0.0, 0.10, 11), -1),
    ],
)
def test_sens_de_variation(parametre, valeurs, sens):
    base = MARCHE | {"marge": MARGE}
    p = [participation(**base | {parametre: valeur}) for valeur in valeurs]
    assert np.all(sens * np.diff(p) > 0)


@pytest.mark.parametrize("changement", [{"r": 0.0}, {"r": -0.01}, {"T": 0.0}])
def test_budget_negatif(changement):
    with pytest.raises(ValueError, match="Budget d'options négatif"):
        participation(**MARCHE | changement, marge=MARGE)


def test_budget_nul():
    # Toute la somme disponible part dans la marge : aucune participation.
    marge_maximale = 1 - np.exp(-MARCHE["r"] * MARCHE["T"])
    assert participation(**MARCHE, marge=marge_maximale) == pytest.approx(0, abs=1e-12)


def test_call_sans_valeur():
    # Sans volatilité et avec q > r, l'indice baisse à coup sûr : le call vaut 0.
    assert prix_call_monnaie(5, 0.025, 0.03, 0.0) == 0
    with pytest.raises(ValueError, match="ne vaut rien"):
        participation(**MARCHE | {"sigma": 0.0}, marge=MARGE)


@pytest.mark.parametrize(
    "erreur", [{"N": 0}, {"T": -1}, {"sigma": -0.1}, {"n_simulations": 1}]
)
def test_entrees_invalides(erreur):
    p = {"N": N, "p": 0.8, "n_simulations": 100, "graine": 1} | MARCHE | erreur
    with pytest.raises(ValueError):
        valeur_note_mc(**p)


def test_marge_negative():
    with pytest.raises(ValueError):
        participation(**MARCHE, marge=-0.01)
