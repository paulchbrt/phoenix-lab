"""Graphiques de la note à capital garanti, partagés par l'exemple et l'appli.

Chaque fonction renvoie une figure matplotlib, à enregistrer ou à afficher.
"""

import numpy as np
from matplotlib.figure import Figure

from structured_products.note_capital_garanti import (
    budget_options,
    participation,
    prix_zero_coupon,
    remboursement,
)

BLEU, ORANGE, ENCRE, GRIS = "#2a78d6", "#d9591c", "#222222", "#8a8a8a"

# Pour chaque paramètre : titre, nom de l'axe, valeurs testées, et facteur
# d'affichage (100 pour écrire un taux en %).
COURBES = {
    "r": ("Taux sans risque", "r (%)", np.linspace(0, 0.08, 161), 100),
    "sigma": ("Volatilité", "sigma (%)", np.linspace(0.08, 0.40, 161), 100),
    "q": ("Dividendes", "q (%)", np.linspace(0, 0.06, 121), 100),
    "T": ("Maturité", "T (années)", np.linspace(0.5, 10, 191), 1),
}


def nombre(x, decimales=2):
    """Écrit un nombre à la française : 1234.5 devient « 1 234,50 »."""
    return f"{x:,.{decimales}f}".replace(",", " ").replace(".", ",")


def _habiller(axe, titre, nom_x, nom_y=""):
    """Applique le style commun à tous les graphiques."""
    axe.set_title(titre, loc="left", color=ENCRE)
    axe.set(xlabel=nom_x, ylabel=nom_y)
    axe.spines[["top", "right"]].set_visible(False)
    axe.spines[["left", "bottom"]].set_color(GRIS)


def participation_ou_vide(**parametres):
    """Participation, ou NaN (« pas de valeur ») si la note est impossible.

    matplotlib ne trace pas les NaN : la courbe s'arrête à la limite.
    """
    try:
        return participation(**parametres)
    except ValueError:
        return np.nan


def figure_participation(T, r, q, sigma, marge):
    """Quatre courbes : p selon r, sigma, q et T, les autres paramètres fixés.

    Le point orange marque les paramètres choisis. L'échelle verticale est commune,
    pour comparer l'importance des effets.
    """
    base = dict(T=T, r=r, q=q, sigma=sigma, marge=marge)
    p_base = 100 * participation_ou_vide(**base)

    figure = Figure(figsize=(10, 7), layout="constrained")
    axes = figure.subplots(2, 2, sharey=True)
    for i, (axe, (nom, reglage)) in enumerate(zip(axes.flat, COURBES.items())):
        titre, nom_x, valeurs, facteur = reglage
        p = [100 * participation_ou_vide(**base | {nom: v}) for v in valeurs]
        axe.plot(facteur * valeurs, p, color=BLEU, linewidth=2)
        axe.plot(facteur * base[nom], p_base, "o", color=ORANGE, markersize=9,
                 markeredgecolor="white", markeredgewidth=1.5)
        _habiller(axe, titre, nom_x, "Participation (%)" if i % 2 == 0 else "")
        axe.xaxis.set_major_formatter(lambda x, position: f"{x:g}".replace(".", ","))
        # Même étendue si la courbe s'arrête avant : la zone vide est impossible.
        axe.set_xlim(facteur * valeurs[0], facteur * valeurs[-1])
    # Après la boucle : fixer l'échelle commune plus tôt couperait des courbes.
    axes[0, 0].set_ylim(bottom=0)
    figure.suptitle("Participation selon chaque paramètre (point orange : cas étudié)",
                    x=0.01, ha="left", color=ENCRE)
    return figure


def figure_remboursement(N, p):
    """Remboursement à l'échéance selon S_T/S_0, comparé à l'indice."""
    performances = np.linspace(0.4, 1.8, 141)

    figure = Figure(figsize=(9, 5), layout="constrained")
    axe = figure.subplots()
    axe.plot(performances, N * performances, color=GRIS, linewidth=2,
             label="Même somme placée dans l'indice (hors dividendes)")
    axe.plot(performances, remboursement(N, p, performances), color=BLEU,
             linewidth=2.5, label=f"Note (participation {nombre(100 * p, 1)} %)")
    _habiller(axe, "Remboursement à l'échéance", "S_T / S_0 (1 = indice inchangé)",
              "Somme reçue")
    axe.xaxis.set_major_formatter(lambda x, position: nombre(x, 1))
    axe.yaxis.set_major_formatter(lambda y, position: nombre(y, 0))
    axe.legend(frameon=False, loc="upper left")
    return figure


def figure_decomposition(N, T, r, marge):
    """Barre unique : où vont les N euros versés par l'investisseur."""
    parts = [
        ("Zéro-coupon", prix_zero_coupon(N, T, r), BLEU),
        ("Calls", budget_options(N, T, r, marge), ORANGE),
        ("Marge", marge * N, GRIS),
    ]
    figure = Figure(figsize=(9, 1.7), layout="constrained")
    axe = figure.subplots()
    gauche = 0
    for nom, montant, couleur in parts:
        # Le bord blanc sépare les segments ; la légende porte les montants, car
        # un petit segment n'a pas la place pour un texte.
        axe.barh(0, montant, left=gauche, color=couleur, edgecolor="white",
                 linewidth=2, label=f"{nom} : {nombre(montant)}")
        gauche += montant
    axe.set_xlim(0, N)
    axe.axis("off")
    figure.legend(*axe.get_legend_handles_labels(), loc="outside upper left",
                  ncols=3, frameon=False)
    return figure
