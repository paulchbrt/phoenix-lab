"""Vérifie que l'environnement est bien installé (sans accès Internet)."""

import importlib

import pytest
from scipy.stats import norm


# pytest lance ce test une fois par nom de la liste.
@pytest.mark.parametrize(
    "nom",
    ["structured_products", "numpy", "scipy", "pandas", "matplotlib", "yfinance", "streamlit"],
)
def test_import(nom):
    importlib.import_module(nom)


def test_loi_normale_en_zero():
    # N(0) = 0,5 : une loi normale centrée est symétrique autour de 0.
    assert norm.cdf(0) == pytest.approx(0.5)
