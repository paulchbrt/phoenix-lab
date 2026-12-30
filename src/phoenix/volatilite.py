"""Volatilité historique : ampleur des variations passées d'un cours.

Elle regarde le passé. La volatilité implicite, déduite du prix des options,
reflète ce que le marché anticipe : c'est elle qui sert à coter une option.

Hypothèses
    - 252 jours de bourse par an : convention de marché (Paris est plutôt vers
      255). Avec 255, la volatilité serait 0,6 % plus haute en relatif, et le call
      légèrement plus cher.
    - Rendements quotidiens indépendants et de même volatilité : c'est ce qui
      autorise la multiplication par racine(252).
    - Cours d'un indice de prix, sans dividendes (voir donnees.py).
"""

import numpy as np
import pandas as pd

JOURS_PAR_AN = 252


def rendements_log(cours):
    """Rendements logarithmiques : r_t = ln(S_t / S_{t-1}).

    Ils s'additionnent dans le temps : leur somme vaut ln(dernier / premier).
    Dans le modèle de Black-Scholes, ils suivent une loi normale.

    cours : série pandas ou tableau, du plus ancien au plus récent.
    Renvoie une série avec une valeur de moins que cours, car le premier cours n'a
    pas de veille.
    """
    cours = pd.Series(cours, dtype=float)
    # « not (> 0) » détecte aussi les valeurs manquantes (NaN).
    if not (cours > 0).all():
        raise ValueError("Les cours doivent être strictement positifs et connus.")
    # shift(1) décale d'un jour : chaque cours est divisé par celui de la veille.
    return np.log(cours / cours.shift(1)).iloc[1:]


def volatilite_historique(cours):
    """Volatilité annualisée : écart-type des rendements * racine(252).

    L'écart-type est divisé par n - 1 (ddof=1), car la moyenne des rendements est
    elle aussi estimée sur l'échantillon.

    Pourquoi racine(252) : les variances de rendements indépendants s'additionnent.
    Variance annuelle = 252 * variance quotidienne, et on prend la racine.
    """
    rendements = rendements_log(cours)
    if len(rendements) < 2:
        raise ValueError("Il faut au moins 3 cours pour estimer une volatilité.")
    return float(rendements.std(ddof=1) * np.sqrt(JOURS_PAR_AN))


def volatilite_glissante(cours, fenetre):
    """Volatilité annualisée, recalculée chaque jour sur les derniers rendements.

    fenetre : nombre de rendements utilisés, en jours de bourse. Une fenêtre courte
    réagit vite mais donne une estimation bruitée ; une longue fait l'inverse.

    Renvoie une série qui commence au premier jour où la fenêtre est complète.
    """
    rendements = rendements_log(cours)
    if not 2 <= fenetre <= len(rendements):
        raise ValueError("fenetre doit être entre 2 et le nombre de rendements.")
    ecarts_types = rendements.rolling(fenetre).std(ddof=1)
    return ecarts_types.iloc[fenetre - 1:] * np.sqrt(JOURS_PAR_AN)
