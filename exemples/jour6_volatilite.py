"""Jour 6 : volatilité historique du CAC 40 et son effet sur le prix d'un call.

Lancement : .venv/bin/python exemples/jour6_volatilite.py
Internet n'est nécessaire qu'au premier lancement. Pour actualiser les cours,
supprimer data/cac40.csv et relancer. Le graphique est enregistré dans figures/.
"""

import sys
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Enregistre des images sans ouvrir de fenêtre.
import matplotlib.pyplot as plt

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))  # Pour trouver le paquet structured_products.

from structured_products.black_scholes import prix_call
from structured_products.donnees import CHEMIN_CAC40, charger_cac40, telecharger_cac40
from structured_products.volatilite import (
    JOURS_PAR_AN,
    volatilite_glissante,
    volatilite_historique,
)

# --- HYPOTHÈSES ---------------------------------------------------------------
# Taux et dividendes : valeurs rondes du jour 5, NON calibrées sur le marché.
T = 1.0      # Échéance en années.
R = 0.025    # Taux sans risque. S'il monte, le call monte.
Q = 0.03     # Dividendes. S'ils montent, le call baisse. ^FCHI est un indice de
             # prix, sans dividendes : mettre q = 0 surestimerait le call.
# Volatilité : mesurée sur les cours passés, avec 252 jours de bourse par an.
# Si elle monte, le call monte. On suppose que le passé ressemble au futur.
# ------------------------------------------------------------------------------

DEBUT = "2020-01-01"  # Pour voir le krach du Covid sur le graphique.
FENETRE = 30          # En jours de bourse, soit environ 6 semaines.

BLEU, ORANGE, ENCRE, GRIS = "#2a78d6", "#d9591c", "#222222", "#8a8a8a"
plt.rcParams.update({
    "figure.figsize": (9, 7),
    "savefig.dpi": 150,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": GRIS,
    "axes.titlelocation": "left",
    "text.color": ENCRE,
    "legend.frameon": False,
})


def nombre(x, decimales=2):
    """Écrit un nombre à la française : 1234.5 devient « 1 234,50 »."""
    return f"{x:,.{decimales}f}".replace(",", " ").replace(".", ",")


def obtenir_cours():
    """Relit le fichier local, ou télécharge les cours s'il n'existe pas."""
    if CHEMIN_CAC40.exists():
        return charger_cac40()
    print("Téléchargement des cours du CAC 40...")
    return telecharger_cac40(DEBUT, date.today().isoformat())


def tracer(cours, glissante, vol_5_ans):
    figure, (haut, bas) = plt.subplots(2, 1, sharex=True)

    haut.plot(cours.index, cours, color=BLEU, linewidth=1.5)
    haut.set(title="CAC 40 (indice de prix, sans dividendes)",
             ylabel="Points d'indice")
    haut.yaxis.set_major_formatter(lambda y, position: nombre(y, 0))

    bas.plot(glissante.index, 100 * glissante, color=ORANGE, linewidth=1.5)
    bas.axhline(100 * vol_5_ans, color=GRIS, linestyle="--", linewidth=1.5,
                label=f"Volatilité sur 5 ans : {nombre(100 * vol_5_ans, 1)} %")
    bas.set(title=f"Volatilité glissante sur {FENETRE} jours de bourse, annualisée",
            ylabel="Volatilité (%)")
    bas.set_ylim(bottom=0)
    bas.legend()

    dossier = RACINE / "figures"
    dossier.mkdir(exist_ok=True)
    figure.tight_layout()
    figure.savefig(dossier / "jour6_volatilite.png")
    plt.close(figure)
    print("Enregistré : figures/jour6_volatilite.png")


def main():
    cours = obtenir_cours()
    S0 = float(cours.iloc[-1])
    print(f"{len(cours)} clôtures, du {cours.index[0]:%d/%m/%Y} "
          f"au {cours.index[-1]:%d/%m/%Y}. Dernière : {nombre(S0)}")

    # Call à la monnaie : le strike K est égal au cours actuel S0.
    print(f"Call à la monnaie, échéance {nombre(T, 0)} an, K = {nombre(S0)}")
    print(f"{'Période':>8} {'Volatilité':>11} {'Prix (points)':>14} {'Prix (% de S0)':>15}")
    volatilites = {}
    for annees in (1, 5):
        n_rendements = annees * JOURS_PAR_AN
        if len(cours) < n_rendements + 1:
            raise ValueError(f"Pas assez de cours pour {annees} an(s).")
        # n rendements demandent n + 1 cours.
        sigma = volatilite_historique(cours.iloc[-(n_rendements + 1):])
        prix = prix_call(S0=S0, K=S0, T=T, r=R, q=Q, sigma=sigma)
        volatilites[annees] = sigma
        print(f"{f'{annees} an' + ('s' if annees > 1 else ''):>8} "
              f"{nombre(100 * sigma) + ' %':>11} {nombre(prix):>14} "
              f"{nombre(100 * prix / S0) + ' %':>15}")

    glissante = volatilite_glissante(cours, FENETRE)
    print(f"Volatilité glissante : min {nombre(100 * glissante.min(), 1)} % "
          f"({glissante.idxmin():%d/%m/%Y}), max {nombre(100 * glissante.max(), 1)} % "
          f"({glissante.idxmax():%d/%m/%Y}), dernière {nombre(100 * glissante.iloc[-1], 1)} %")
    tracer(cours, glissante, volatilites[5])


if __name__ == "__main__":
    main()
