"""Trajectoires simulées, distribution de S_T et convergence.

Lancement : .venv/bin/python exemples/simulation_trajectoires.py
Les trois graphiques sont enregistrés dans figures/.
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Enregistre des images sans ouvrir de fenêtre.
import matplotlib.pyplot as plt
import numpy as np

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))  # Pour trouver le paquet structured_products.

from structured_products.simulation import simuler_trajectoires

# --- HYPOTHÈSES INDICATIVES ---------------------------------------------------
# Source : valeurs rondes choisies pour l'exercice, NON calibrées sur le marché.
S0 = 100.0     # Indice en base 100. Changer S0 ne change que l'échelle.
r = 0.025      # Taux sans risque. S'il monte : E[S_T] monte, actualisation plus forte.
q = 0.03       # Dividendes. S'ils montent : E[S_T] baisse, le call coûte moins
               # cher et la participation de la note monte.
sigma = 0.18   # Volatilité constante. Si elle monte : E[S_T] inchangée mais plus de
               # dispersion : le call coûte plus cher, la participation baisse.
T = 1.0        # Horizon en années.
N_PAS = 252    # Environ un pas par jour de bourse sur un an.
# ------------------------------------------------------------------------------

GRAINE = 42
N_SIMULATIONS = 100_000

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


def enregistrer(figure, nom):
    dossier = RACINE / "figures"
    dossier.mkdir(exist_ok=True)
    figure.tight_layout()
    figure.savefig(dossier / nom)
    plt.close(figure)
    print(f"Enregistré : figures/{nom}")


def tracer_trajectoires():
    trajectoires = simuler_trajectoires(S0, r, q, sigma, T, N_PAS, 20, GRAINE)
    dates = np.linspace(0, T, N_PAS + 1)

    figure, axe = plt.subplots()
    # .T (transposée) : matplotlib trace une courbe par colonne.
    courbes = axe.plot(dates, trajectoires.T, color=BLEU, alpha=0.4, linewidth=1)
    courbes[0].set_label("20 trajectoires simulées")
    axe.plot(dates, S0 * np.exp((r - q) * dates), color=ORANGE, linewidth=2.5,
             label="Moyenne théorique S0·exp((r−q)t)")
    axe.set(title="20 trajectoires simulées sous la probabilité risque-neutre",
            xlabel="Temps (années)", ylabel="Cours (base 100)")
    axe.legend(loc="upper left")
    enregistrer(figure, "simulation_trajectoires.png")


def tracer_histogramme(S_T, moyenne_theorique):
    figure, axe = plt.subplots()
    axe.hist(S_T, bins=80, color=BLEU, edgecolor="white", linewidth=0.5)
    axe.axvline(moyenne_theorique, color=ORANGE, linewidth=2.5,
                label=f"Moyenne théorique : {nombre(moyenne_theorique)}")
    axe.axvline(S_T.mean(), color=ENCRE, linewidth=1.5, linestyle="--",
                label=f"Moyenne simulée : {nombre(S_T.mean())}")
    axe.set(title=f"Distribution de S_T ({nombre(N_SIMULATIONS, 0)} simulations)",
            xlabel="Cours final S_T (base 100)", ylabel="Nombre de simulations")
    axe.legend()
    enregistrer(figure, "simulation_histogramme.png")


def tracer_convergence(S_T, moyenne_theorique):
    # Moyenne des 1, 2, 3... premières simulations, sans boucle.
    n = np.arange(1, len(S_T) + 1)
    moyennes = np.cumsum(S_T) / n
    # Erreur-type = écart-type / racine(n) : l'imprécision normale d'une moyenne.
    # Écart-type théorique de S_T dans ce modèle (loi log-normale).
    ecart_type = moyenne_theorique * np.sqrt(np.exp(sigma**2 * T) - 1)
    marge = 3 * ecart_type / np.sqrt(n)

    debut = 99  # On commence à 100 simulations : avant, la moyenne est trop instable.
    n, moyennes, marge = n[debut:], moyennes[debut:], marge[debut:]

    figure, axe = plt.subplots()
    axe.fill_between(n, moyenne_theorique - marge, moyenne_theorique + marge,
                     color=GRIS, alpha=0.2, linewidth=0,
                     label="Théorie ± 3 erreurs-types")
    axe.plot(n, moyennes, color=BLEU, linewidth=1.8, label="Moyenne simulée")
    axe.axhline(moyenne_theorique, color=ORANGE, linewidth=2,
                label=f"Moyenne théorique : {nombre(moyenne_theorique)}")
    axe.set_xscale("log")
    axe.set_xlim(n[0], n[-1])
    axe.xaxis.set_major_formatter(lambda x, position: nombre(x, 0))
    axe.set(title="La moyenne simulée converge vers S0·exp((r−q)T)",
            xlabel="Nombre de simulations (échelle logarithmique)",
            ylabel="Moyenne des S_T (base 100)")
    axe.legend()
    enregistrer(figure, "simulation_convergence.png")


def main():
    # Un seul pas suffit ici : seul S_T compte, et la formule est exacte pour
    # tout pas de temps. Avec 252 pas, le tableau pèserait environ 200 Mo.
    S_T = simuler_trajectoires(S0, r, q, sigma, T, 1, N_SIMULATIONS, GRAINE)[:, -1]
    moyenne_theorique = S0 * np.exp((r - q) * T)
    erreur_type = S_T.std(ddof=1) / np.sqrt(len(S_T))

    print(f"Moyenne théorique : {nombre(moyenne_theorique, 3)}")
    print(f"Moyenne simulée   : {nombre(S_T.mean(), 3)}")
    print(f"Erreur-type       : {nombre(erreur_type, 3)}")
    print(f"Écart             : "
          f"{nombre((S_T.mean() - moyenne_theorique) / erreur_type)} erreur(s)-type(s)")
    print(f"Médiane simulée   : {nombre(np.median(S_T))}")
    print(f"Part des S_T < S0 : {nombre(100 * np.mean(S_T < S0), 1)} %")

    tracer_trajectoires()
    tracer_histogramme(S_T, moyenne_theorique)
    tracer_convergence(S_T, moyenne_theorique)


if __name__ == "__main__":
    main()
