"""Valide les calculs de volatilité (sans accès Internet)."""

import numpy as np
import pytest

from structured_products.simulation import simuler_trajectoires
from structured_products.volatilite import (
    JOURS_PAR_AN,
    rendements_log,
    volatilite_glissante,
    volatilite_historique,
)

SIGMA = 0.18  # Hypothèse indicative : la volatilité que l'estimation doit retrouver.
ANNEES = 10


@pytest.fixture(scope="module")
def cours_simules():
    """Une trajectoire quotidienne de 10 ans, de volatilité connue."""
    return simuler_trajectoires(
        S0=100, r=0.025, q=0.03, sigma=SIGMA, T=ANNEES,
        n_pas=ANNEES * JOURS_PAR_AN, n_simulations=1, graine=42,
    )[0]


def test_rendements_log_exemple():
    # +10 % puis -10 % : on ne revient pas à 100 mais à 99.
    rendements = rendements_log([100, 110, 99])
    np.testing.assert_allclose(rendements, [np.log(1.1), np.log(0.9)])
    # Additivité : la somme donne le rendement sur toute la période.
    assert rendements.sum() == pytest.approx(np.log(99 / 100))


def test_volatilite_historique_exemple():
    # Pour deux rendements a et b, l'écart-type (n - 1) vaut |a - b| / racine(2).
    attendu = (np.log(1.1) - np.log(0.9)) / np.sqrt(2) * np.sqrt(252)
    assert volatilite_historique([100, 110, 99]) == pytest.approx(attendu)


def test_retrouve_la_volatilite_simulee(cours_simules):
    # Erreur-type d'une volatilité estimée sur n rendements : sigma / racine(2n).
    n = len(cours_simules) - 1
    erreur_type = SIGMA / np.sqrt(2 * n)
    assert abs(volatilite_historique(cours_simules) - SIGMA) < 3 * erreur_type


def test_cours_constant():
    assert volatilite_historique([100] * 10) == 0


def test_insensible_a_l_echelle(cours_simules):
    # La volatilité est relative : un indice 10 fois plus haut a la même.
    assert volatilite_historique(10 * cours_simules) == pytest.approx(
        volatilite_historique(cours_simules)
    )


def test_volatilite_glissante(cours_simules):
    fenetre = 30
    glissante = volatilite_glissante(cours_simules, fenetre)
    # n cours donnent n - 1 rendements, donc n - fenetre fenêtres complètes.
    assert len(glissante) == len(cours_simules) - fenetre
    # 30 rendements demandent 31 cours.
    assert glissante.iloc[0] == pytest.approx(
        volatilite_historique(cours_simules[: fenetre + 1])
    )
    assert glissante.iloc[-1] == pytest.approx(
        volatilite_historique(cours_simules[-(fenetre + 1):])
    )


@pytest.mark.parametrize("cours", [[100, 0, 100], [100, -5, 100], [100, np.nan, 100]])
def test_cours_invalides(cours):
    with pytest.raises(ValueError):
        rendements_log(cours)


def test_pas_assez_de_cours():
    with pytest.raises(ValueError):
        volatilite_historique([100, 101])


@pytest.mark.parametrize("fenetre", [1, 4])
def test_fenetre_invalide(fenetre):
    # 4 cours donnent 3 rendements : la fenêtre doit être 2 ou 3.
    with pytest.raises(ValueError):
        volatilite_glissante([100, 101, 102, 103], fenetre)
