"""Valide l'appli Streamlit sans navigateur ni accès Internet.

AppTest, fourni par Streamlit, exécute l'appli et donne accès à son contenu.
"""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from structured_products import donnees
from structured_products.graphiques import nombre
from structured_products.note_capital_garanti import participation

APPLI = str(Path(__file__).resolve().parents[1] / "app.py")


@pytest.fixture
def appli(monkeypatch, tmp_path):
    """L'appli sans fichier de cours : même résultat sur toutes les machines."""
    monkeypatch.setattr(donnees, "CHEMIN_CAC40", tmp_path / "absent.csv")
    appli = AppTest.from_file(APPLI, default_timeout=30).run()
    assert not appli.exception
    return appli


def test_participation_affichee(appli):
    assert appli.slider(key="sigma").value == 18.0  # Valeur de repli.
    attendu = participation(T=5, r=0.025, q=0.03, sigma=0.18, marge=0.02)
    assert appli.metric[0].value == f"{nombre(100 * attendu, 1)} %"
    assert appli.metric[3].value == "98,00"


def test_curseur(appli):
    appli.slider(key="r").set_value(4.0).run()
    assert not appli.exception
    attendu = participation(T=5, r=0.04, q=0.03, sigma=0.18, marge=0.02)
    assert appli.metric[0].value == f"{nombre(100 * attendu, 1)} %"


def test_note_impossible(appli):
    # À taux nul, la garantie coûte tout le nominal : message, pas de plantage.
    appli.slider(key="r").set_value(0.0).run()
    assert not appli.exception
    assert "Note impossible" in appli.error[0].value
    assert len(appli.metric) == 0


def test_volatilite_historique_par_defaut(monkeypatch, tmp_path):
    # Cours alternant 100 et 101 : la volatilité vient bien du fichier.
    chemin = tmp_path / "cac40.csv"
    jours = [f"2024-{1 + i // 28:02d}-{1 + i % 28:02d}" for i in range(300)]
    lignes = [f"{jour},{100 + i % 2}" for i, jour in enumerate(jours)]
    chemin.write_text("date,cloture\n" + "\n".join(lignes) + "\n")
    monkeypatch.setattr(donnees, "CHEMIN_CAC40", chemin)
    appli = AppTest.from_file(APPLI, default_timeout=30).run()
    assert not appli.exception
    # Écart-type de ±ln(1,01), annualisé : environ 15,8 %.
    assert appli.slider(key="sigma").value == pytest.approx(15.8)


def test_page_comprendre(appli):
    appli.switch_page("appli/comprendre.py").run()
    assert not appli.exception
    assert len(appli.tabs) == 4
    assert len(appli.latex) >= 6
