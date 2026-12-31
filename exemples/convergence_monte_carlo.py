"""Le prix Monte Carlo d'un call converge vers Black-Scholes.

Lancement : .venv/bin/python exemples/convergence_monte_carlo.py
Le graphique est enregistré dans figures/.
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Enregistre des images sans ouvrir de fenêtre.
import matplotlib.pyplot as plt
import numpy as np

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))  # Pour trouver le paquet structured_products.

from structured_products.black_scholes import prix_call
from structured_products.monte_carlo import prix_call_mc

# --- HYPOTHÈSES INDICATIVES ---------------------------------------------------
# Source : valeurs rondes choisies pour l'exercice, NON calibrées sur le marché.
PARAMETRES = dict(
    S0=100.0,    # Indice en base 100. S'il monte, le call monte.
    K=100.0,     # Strike égal au cours initial. S'il monte, le call baisse.
    T=1.0,       # Échéance en années.
    r=0.025,     # Taux sans risque. S'il monte, le call monte.
    q=0.03,      # Dividendes. S'ils montent, le call baisse.
    sigma=0.18,  # Volatilité. Si elle monte, le call monte.
)
# ------------------------------------------------------------------------------

GRAINE = 42
# 13 valeurs de N, régulièrement espacées en échelle logarithmique.
VALEURS_N = np.logspace(2, 6, 13).round().astype(int)

BLEU, ORANGE, ENCRE, GRIS = "#2a78d6", "#d9591c", "#222222", "#8a8a8a"
plt.rcParams.update({
    "figure.figsize": (9, 5),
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


def tracer_convergence(resultats, prix_exact):
    prix = [resultat.prix for resultat in resultats]
    # Demi-largeur de l'intervalle, de part et d'autre du prix.
    marges = [resultat.borne_haute - resultat.prix for resultat in resultats]

    figure, axe = plt.subplots()
    axe.axhline(prix_exact, color=ORANGE, linewidth=2,
                label=f"Prix Black-Scholes : {nombre(prix_exact)}")
    axe.errorbar(VALEURS_N, prix, yerr=marges, fmt="o", color=BLEU, markersize=5,
                 linewidth=1.5, capsize=4,
                 label="Prix Monte Carlo et intervalle à 95 %")
    axe.set_xscale("log")
    axe.xaxis.set_major_formatter(lambda x, position: nombre(x, 0))
    axe.yaxis.set_major_formatter(lambda y, position: nombre(y, 1))
    axe.set(title="Le prix Monte Carlo du call converge vers Black-Scholes",
            xlabel="Nombre de simulations N (échelle logarithmique)",
            ylabel="Prix du call (base 100)")
    axe.legend()

    dossier = RACINE / "figures"
    dossier.mkdir(exist_ok=True)
    figure.tight_layout()
    figure.savefig(dossier / "convergence_monte_carlo.png")
    plt.close(figure)
    print("Enregistré : figures/convergence_monte_carlo.png")


def main():
    prix_exact = prix_call(**PARAMETRES)
    # Une graine par valeur de N : les points sont indépendants les uns des autres.
    resultats = [
        prix_call_mc(**PARAMETRES, n_simulations=int(n), graine=GRAINE + i)
        for i, n in enumerate(VALEURS_N)
    ]

    print(f"Prix Black-Scholes : {nombre(prix_exact, 4)}")
    print(f"{'N':>10} {'Prix':>8} {'Err.-type':>10}   Intervalle à 95 %")
    for n, resultat in zip(VALEURS_N, resultats):
        contient = resultat.borne_basse <= prix_exact <= resultat.borne_haute
        print(f"{nombre(n, 0):>10} {nombre(resultat.prix, 4):>8} "
              f"{nombre(resultat.erreur_type, 4):>10}   "
              f"[{nombre(resultat.borne_basse, 4)} ; {nombre(resultat.borne_haute, 4)}]"
              f"{'' if contient else '  <- manque Black-Scholes'}")

    tracer_convergence(resultats, prix_exact)


if __name__ == "__main__":
    main()
