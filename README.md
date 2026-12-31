# structured-products-lab

Comment une banque peut-elle garantir votre capital et vous verser une part de la hausse du
CAC 40 ? Ce projet construit et price ce produit, la **note à capital garanti**, en Python :
du modèle de Black-Scholes à une appli interactive, avec une vérification par Monte Carlo.

## Le produit

L'investisseur verse 100 pendant 5 ans. À l'échéance, il récupère au moins 100, plus une
part de la hausse du CAC 40, la **participation** $p$ :

$$N \times \left[1 + p \times \max\left(\frac{S_T}{S_0} - 1,\ 0\right)\right]$$

![Remboursement à l'échéance](figures/note_remboursement.png)

## La méthode

La banque répartit les 100 versés en trois :

| Brique | Formule | Montant |
|---|---|---|
| Zéro-coupon : il redonne 100 à l'échéance, c'est la garantie | $N e^{-rT}$ | 88,25 |
| Marge de la banque | $m N$ | 2,00 |
| Budget d'options : il achète des calls sur l'indice | $N(1 - e^{-rT} - m)$ | 9,75 |

La participation est ce budget divisé par le prix $c$ du call à la monnaie (strike égal au
cours initial), calculé avec Black-Scholes :

$$p = \frac{1 - e^{-rT} - m}{c} = \frac{9{,}75\ \%}{10{,}25\ \%} \approx 95\ \%$$

La note vaut alors $N(1 - m) = 98$ : l'investisseur paie 100, et la différence est la marge.

## Ce qui fait varier la participation

![Participation selon chaque paramètre](figures/note_participation.png)

- **Volatilité** : si elle monte, le call coûte plus cher et la participation baisse.
- **Dividendes** : s'ils montent, le call coûte moins cher et la participation monte.
- **Taux** : une hausse augmente le budget, mais renchérit aussi le call. Le premier effet
  domine aux taux usuels. Vers 8 %, la participation plafonne, puis baisse légèrement.
- **Taux très bas** : sous 0,4 % environ, la garantie et la marge coûtent plus de 100, et la
  note est impossible.

## Hypothèses et limites

| Hypothèse | Valeur | Source | Si elle augmente |
|---|---|---|---|
| Taux sans risque $r$ | 2,5 % | valeur ronde, non calibrée | $p$ monte (taux usuels) |
| Dividendes $q$ | 3 % | valeur ronde, non calibrée | $p$ monte |
| Volatilité $\sigma$ | 14,6 % | historique sur 1 an au 29/12/2026, Yahoo Finance | $p$ baisse |

- **Volatilité historique** : une banque utiliserait la volatilité implicite à 5 ans, déduite
  du prix des options. Avec 18 %, la participation tombe à 76 %.
- **Émetteur sans risque de défaut** : en réalité, la garantie dépend de la solvabilité de la
  banque.
- **Garantie à l'échéance seulement**, et hors inflation. L'investisseur ne touche pas les
  dividendes.
- Paramètres constants, ni smile de volatilité, ni frais, ni impôts.

## Validation

- La valeur de la note par formule fermée est dans l'intervalle de confiance à 95 % du prix
  Monte Carlo, qui simule le remboursement sans utiliser la formule du call.
- Le remboursement ne passe jamais sous le nominal.
- Le sens de variation de $p$ et les cas limites sont testés.
- Black-Scholes : parité call-put, valeurs de référence, volatilité nulle.

## Installation et lancement

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest                             # tests, sans Internet
.venv/bin/python exemples/note_capital_garanti.py      # résultats et figures
.venv/bin/python -m streamlit run app.py               # appli
```

Les cours du CAC 40 ne sont pas dans le dépôt. Le script d'exemple les télécharge au premier
lancement. Sans eux, l'appli démarre avec une volatilité de 18 %.

## Structure

- `src/structured_products/` : calculs (`note_capital_garanti.py`, `black_scholes.py`, `monte_carlo.py`...)
- `app.py`, `appli/` : appli Streamlit, avec une page « Comprendre » pour débutants
- `exemples/` : scripts de démonstration, dont les graphiques vont dans `figures/`
  - `simulation_trajectoires.py` : trajectoires simulées de l'indice et loi du cours final
  - `convergence_monte_carlo.py` : le prix Monte Carlo d'un call converge vers Black-Scholes
  - `volatilite_cac40.py` : volatilité historique du CAC 40 et effet sur le prix d'un call
  - `note_capital_garanti.py` : participation, valeur de la note et graphiques
- `tests/` : tests pytest

## Extensions possibles

- Sensibilités chiffrées de la participation et de la note (delta, gamma, vega...)
- Volatilité implicite et smile de volatilité
- Risque de défaut de l'émetteur
- Note à capital garanti avec plafond
- Autocall Phoenix
