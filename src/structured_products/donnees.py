"""Téléchargement et lecture des clôtures du CAC 40.

Le téléchargement demande Internet une seule fois : les cours sont enregistrés
dans un fichier CSV, qui est ensuite relu hors ligne.

Hypothèse : ^FCHI est un INDICE DE PRIX, sans dividendes réinvestis. Il baisse
mécaniquement quand une société détache son dividende. L'effet sur la volatilité
est très faible, mais il faut garder q dans Black-Scholes : l'oublier
surestimerait le call.

Source : Yahoo Finance, via yfinance. Le CSV n'est pas versionné dans Git, car
les conditions de Yahoo limitent la redistribution des données.
"""

from pathlib import Path

import pandas as pd
import yfinance as yf

SYMBOLE_CAC40 = "^FCHI"
CHEMIN_CAC40 = Path(__file__).resolve().parents[2] / "data" / "cac40.csv"


def telecharger_cac40(debut, fin, chemin=CHEMIN_CAC40):
    """Télécharge les clôtures du CAC 40 et les enregistre dans un fichier CSV.

    Paramètres
        debut  : première date, incluse (par exemple "2020-01-01")
        fin    : dernière date, EXCLUE (convention de yfinance). Donner la date du
                 jour évite de prendre pour une clôture un cours en pleine séance.
        chemin : fichier CSV à écrire, remplacé s'il existe

    Renvoie les clôtures, relues depuis le fichier.
    """
    historique = yf.Ticker(SYMBOLE_CAC40).history(
        start=debut, end=fin, auto_adjust=False
    )
    # On vérifie avant d'écrire, pour ne pas écraser un bon fichier par un vide.
    if historique.empty:
        raise RuntimeError(
            f"Yahoo n'a renvoyé aucun cours pour {SYMBOLE_CAC40} entre {debut} et "
            f"{fin}. Vérifier la connexion Internet et les dates."
        )

    # Les jours sans clôture connue sont retirés.
    clotures = historique["Close"].dropna().rename("cloture")
    # On ne garde que le jour : l'heure et le fuseau horaire sont inutiles ici.
    clotures.index = pd.Index(clotures.index.strftime("%Y-%m-%d"), name="date")

    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    clotures.to_csv(chemin)
    return charger_cac40(chemin)


def charger_cac40(chemin=CHEMIN_CAC40):
    """Relit les clôtures enregistrées, sans Internet.

    Renvoie une série pandas : une clôture par date, de la plus ancienne à la plus
    récente.
    """
    tableau = pd.read_csv(chemin, index_col="date", parse_dates=["date"])
    return tableau["cloture"].sort_index()
