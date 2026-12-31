"""Note à capital garanti : participation et graphiques avec les cours du CAC 40.

Lancement : .venv/bin/python exemples/note_capital_garanti.py
Internet n'est nécessaire que si data/cac40.csv n'existe pas encore. Pour actualiser
les cours, supprimer ce fichier et relancer. Les graphiques vont dans figures/.
"""

import sys
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))  # Pour trouver le paquet structured_products.

from structured_products.donnees import CHEMIN_CAC40, charger_cac40, telecharger_cac40
from structured_products.graphiques import figure_participation, figure_remboursement, nombre
from structured_products.note_capital_garanti import (
    budget_options,
    participation,
    prix_call_monnaie,
    prix_zero_coupon,
    valeur_note,
    valeur_note_mc,
)
from structured_products.volatilite import JOURS_PAR_AN, volatilite_historique

# --- CONTRAT ------------------------------------------------------------------
N = 100.0     # Nominal.
T = 5.0       # Maturité en années.
MARGE = 0.02  # Marge de la banque. Si elle monte, la participation baisse.

# --- HYPOTHÈSES ---------------------------------------------------------------
# Taux et dividendes : valeurs rondes, NON calibrées sur le marché.
R = 0.025     # Taux sans risque. S'il monte, la participation monte (zone usuelle).
Q = 0.03      # Dividendes. S'ils montent, le call baisse, la participation monte.
# Volatilité : mesurée sur la dernière année de cours. Si elle monte, la participation
# baisse. Une banque utiliserait la volatilité implicite à 5 ans.
# Émetteur sans risque de défaut : la garantie suppose que la banque survit 5 ans.
# ------------------------------------------------------------------------------

DEBUT = "2020-01-01"
N_SIMULATIONS = 200_000
GRAINE = 42


def obtenir_cours():
    """Relit le fichier local, ou télécharge les cours s'il n'existe pas."""
    if CHEMIN_CAC40.exists():
        return charger_cac40()
    print("Téléchargement des cours du CAC 40...")
    return telecharger_cac40(DEBUT, date.today().isoformat())


def enregistrer(figure, nom):
    dossier = RACINE / "figures"
    dossier.mkdir(exist_ok=True)
    figure.savefig(dossier / nom, dpi=150)
    print(f"Enregistré : figures/{nom}")


def main():
    cours = obtenir_cours()
    # 252 rendements demandent 253 cours.
    sigma = volatilite_historique(cours.iloc[-(JOURS_PAR_AN + 1):])
    marche = dict(T=T, r=R, q=Q, sigma=sigma)
    p = participation(**marche, marge=MARGE)

    print(f"Volatilité sur 1 an au {cours.index[-1]:%d/%m/%Y} : "
          f"{nombre(100 * sigma)} %")
    print(f"Hypothèses : r = {nombre(100 * R)} %, q = {nombre(100 * Q)} %, "
          "émetteur sans risque de défaut\n")

    print(f"Nominal versé          : {nombre(N):>7}")
    print(f"  Zéro-coupon          : {nombre(prix_zero_coupon(N, T, R)):>7}")
    print(f"  Marge de la banque   : {nombre(MARGE * N):>7}")
    print(f"  Budget d'options     : {nombre(budget_options(N, T, R, MARGE)):>7}")
    print(f"Call à la monnaie      : {nombre(100 * prix_call_monnaie(**marche)):>7} %")
    print(f"PARTICIPATION          : {nombre(100 * p):>7} %\n")

    mc = valeur_note_mc(N, **marche, p=p, n_simulations=N_SIMULATIONS, graine=GRAINE)
    print(f"Valeur de la note      : {nombre(valeur_note(N, **marche, p=p)):>7}")
    print(f"Valeur Monte Carlo     : {nombre(mc.prix):>7}   "
          f"[{nombre(mc.borne_basse)} ; {nombre(mc.borne_haute)}] à 95 %")

    p_18 = participation(**marche | {"sigma": 0.18}, marge=MARGE)
    print(f"Participation si sigma = 18 % : {nombre(100 * p_18)} %\n")

    enregistrer(figure_participation(**marche, marge=MARGE), "note_participation.png")
    enregistrer(figure_remboursement(N, p), "note_remboursement.png")


if __name__ == "__main__":
    main()
