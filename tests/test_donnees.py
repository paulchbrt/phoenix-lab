"""Valide l'enregistrement et la relecture des cours (sans accès Internet).

monkeypatch, un outil de pytest, remplace yfinance par un faux le temps du test.
"""

import numpy as np
import pandas as pd
import pytest

from structured_products import donnees


def simuler_yahoo(monkeypatch, historique):
    """Remplace yfinance.Ticker par un faux qui renvoie le tableau donné."""

    class FauxTicker:
        def __init__(self, symbole):
            assert symbole == "^FCHI"

        def history(self, **options):
            return historique

    monkeypatch.setattr(donnees.yf, "Ticker", FauxTicker)


def test_telechargement_puis_relecture(monkeypatch, tmp_path):
    dates = pd.date_range("2024-01-02", periods=3, tz="Europe/Paris")
    simuler_yahoo(
        monkeypatch, pd.DataFrame({"Close": [7500.5, np.nan, 7450.25]}, index=dates)
    )
    # Le dossier data n'existe pas encore : la fonction doit le créer.
    chemin = tmp_path / "data" / "cac40.csv"
    telecharges = donnees.telecharger_cac40("2024-01-02", "2024-01-05", chemin)

    # Le jour sans clôture est retiré, les dates n'ont plus de fuseau horaire.
    assert list(telecharges) == [7500.5, 7450.25]
    assert list(telecharges.index) == [
        pd.Timestamp("2024-01-02"), pd.Timestamp("2024-01-04")
    ]
    pd.testing.assert_series_equal(donnees.charger_cac40(chemin), telecharges)


def test_reponse_vide_n_ecrase_pas_le_fichier(monkeypatch, tmp_path):
    chemin = tmp_path / "cac40.csv"
    chemin.write_text("date,cloture\n2024-01-02,7500.5\n")
    simuler_yahoo(monkeypatch, pd.DataFrame())
    with pytest.raises(RuntimeError):
        donnees.telecharger_cac40("2024-01-02", "2024-01-05", chemin)
    assert list(donnees.charger_cac40(chemin)) == [7500.5]
