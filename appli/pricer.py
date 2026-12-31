"""Page « Pricer » : curseurs, participation, décomposition et graphiques."""

import streamlit as st

from structured_products.donnees import CHEMIN_CAC40, charger_cac40
from structured_products.graphiques import (
    figure_decomposition,
    figure_participation,
    figure_remboursement,
    nombre,
)
from structured_products.note_capital_garanti import (
    budget_options,
    participation,
    prix_call_monnaie,
    prix_zero_coupon,
    valeur_note,
)
from structured_products.volatilite import JOURS_PAR_AN, volatilite_historique

SIGMA_PAR_DEFAUT = 0.18  # Valeur ronde, utilisée si les cours sont absents.


def volatilite_initiale():
    """Volatilité proposée au départ, et sa source. Aucun téléchargement ici."""
    if CHEMIN_CAC40.exists():
        cours = charger_cac40(CHEMIN_CAC40)
        if len(cours) > JOURS_PAR_AN:
            sigma = volatilite_historique(cours.iloc[-(JOURS_PAR_AN + 1):])
            source = (f"volatilité historique du CAC 40 sur 1 an, au "
                      f"{cours.index[-1]:%d/%m/%Y} (Yahoo Finance)")
            return sigma, source
    return SIGMA_PAR_DEFAUT, "valeur ronde, car les cours du CAC 40 sont absents"


sigma_initial, source_sigma = volatilite_initiale()

st.title("Note à capital garanti sur le CAC 40")
st.write(
    "L'investisseur récupère au moins son capital à l'échéance, plus une part de la "
    "hausse du CAC 40. Cette part, la **participation**, dépend du marché : "
    "déplacez les curseurs pour voir comment."
)

with st.sidebar:
    st.header("Contrat")
    N = st.number_input("Nominal", min_value=1.0, value=100.0, step=100.0, key="N")
    T = st.slider("Maturité (années)", 1.0, 10.0, 5.0, 0.5, key="T")
    marge = st.slider("Marge de la banque (% du nominal)", 0.0, 10.0, 2.0, 0.1,
                      key="marge") / 100
    st.header("Marché")
    r = st.slider("Taux sans risque r (%)", 0.0, 8.0, 2.5, 0.1, key="r") / 100
    q = st.slider("Dividendes q (%)", 0.0, 6.0, 3.0, 0.1, key="q") / 100
    # Le curseur est borné : on y ramène une volatilité historique extrême.
    sigma = st.slider("Volatilité sigma (%)", 8.0, 40.0,
                      min(max(round(100 * sigma_initial, 1), 8.0), 40.0), 0.1,
                      key="sigma") / 100
    st.caption(f"Volatilité de départ : {source_sigma}.")

try:
    p = participation(T, r, q, sigma, marge)
except ValueError as erreur:
    st.error(f"Note impossible avec ces paramètres. {erreur}")
    st.stop()

colonnes = st.columns(4)
colonnes[0].metric("Participation", f"{nombre(100 * p, 1)} %")
colonnes[1].metric("Budget d'options", nombre(budget_options(N, T, r, marge)))
colonnes[2].metric("Call à la monnaie",
                   f"{nombre(100 * prix_call_monnaie(T, r, q, sigma))} %")
colonnes[3].metric("Valeur de la note", nombre(valeur_note(N, T, r, q, sigma, p)))
# Une décimale seulement pour les demi-années : « 5 ans », « 2,5 ans ».
duree = nombre(T, 0 if T == int(T) else 1)
st.write(f"Si le CAC 40 gagne 20 % en {duree} an(s), l'investisseur gagne "
         f"{nombre(20 * p, 1)} %. S'il baisse, il récupère {nombre(N)}.")

st.subheader("Où va l'argent versé ?")
st.pyplot(figure_decomposition(N, T, r, marge))
st.write(
    f"Placer {nombre(prix_zero_coupon(N, T, r))} au taux sans risque redonne "
    f"{nombre(N)} à l'échéance : c'est la garantie. La banque garde sa marge, et le "
    "reste achète des calls."
)

st.subheader("Ce que reçoit l'investisseur")
st.pyplot(figure_remboursement(N, p))

st.subheader("Ce qui fait varier la participation")
st.pyplot(figure_participation(T, r, q, sigma, marge))
st.caption(
    "Une courbe s'arrête là où la note devient impossible : le budget d'options "
    "serait négatif."
)

with st.expander("Hypothèses et limites", expanded=True):
    st.markdown(
        f"""
- **Taux r** : constant. Les 2,5 % proposés sont une valeur ronde, non calibrée sur
  le marché. Une hausse de r augmente en général la participation.
- **Dividendes q** : constants et continus. Les 3 % proposés sont une valeur ronde,
  non calibrée. L'investisseur ne les touche pas. Une hausse de q augmente la
  participation.
- **Volatilité sigma** : constante. Au départ : {source_sigma}. Une banque utiliserait
  la volatilité implicite, déduite du prix des options. Une hausse de sigma réduit la
  participation.
- **Émetteur sans risque de défaut** : si la banque fait faillite, la garantie peut ne
  pas être honorée. Ce risque n'est pas dans le prix.
- **Garantie à l'échéance seulement** : avant, la note peut valoir moins que le nominal.
  La garantie ne protège pas non plus de l'inflation.
- Ni frais, ni impôts.
"""
    )
