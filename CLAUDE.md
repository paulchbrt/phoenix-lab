# CLAUDE.md : règles du projet structured-products-lab

## Objectif
Construire un pricer de note à capital garanti sur le CAC 40 : Black-Scholes, Monte Carlo, appli Streamlit.
La note à capital garanti est le produit principal. Les autres produits, dont l'autocall Phoenix, sont des extensions possibles.
C'est un projet vitrine pour mes candidatures de stage en finance de marché : je dois pouvoir expliquer chaque résultat en entretien.

## Mon niveau
Débutant en Python et en produits dérivés. Je veux comprendre le produit et la finance plus que la syntaxe : explique d'abord l'intuition financière, puis la formule, puis le code.

## Produit
- Nominal 100, maturité 5 ans, capital garanti à 100 % à l'échéance, marge de la banque de 2 % du nominal
- Remboursement : N × [1 + p × max(S_T/S_0 − 1, 0)], sans plafond
- Participation : p = (1 − exp(−rT) − m) / c, où c est le prix du call à la monnaie en fraction de S_0

## Règles
1. **Plan d'abord** : toujours proposer un plan et attendre mon accord avant de coder.
2. **Expliquer** chaque choix simplement, et définir tout terme technique à sa première apparition.
3. **Valider** : tout calcul de pricing a un test de validation (formule fermée, parité call-put, cas limites ou convergence).
4. **Signaler les hypothèses** : taux, dividendes, volatilité. Donner la valeur, la source et l'effet attendu sur le prix.
5. **Français** pour les commentaires et les noms de variables.
6. **Environnement** : utiliser le `.venv` du projet ; versions fixées dans `requirements.txt`.
7. **Git** : ne jamais faire de push sans mon accord.
8. **Tests** sans accès Internet.

## Commandes
- Tests : `.venv/bin/python -m pytest`
- Appli : `.venv/bin/python -m streamlit run app.py`
- Dépendances : `.venv/bin/python -m pip install -r requirements.txt`

## Structure du dépôt
- `src/structured_products/` : code du pricer
- `app.py`, `appli/` : appli Streamlit (navigation, puis une page par fichier)
- `.streamlit/config.toml` : thème de l'appli
- `tests/` : tests pytest
- `exemples/` : scripts de démonstration, un par thème ou par produit
- `figures/` : graphiques produits par les exemples
- `requirements.txt`, `pytest.ini` : dépendances et configuration des tests

## Feuille de route
1. [x] numpy et simulation de trajectoires
2. [x] Black-Scholes : call et put européens
3. [x] Monte Carlo, comparé à Black-Scholes
4. [x] Volatilité historique du CAC 40
5. [x] Note à capital garanti : pricing, tests, exemple
6. [x] Appli Streamlit
   - Page « Comprendre », destinée aux débutants en finance, avec quatre onglets :
     le produit en bref, la méthode de pricing, les formules en LaTeX, le lexique
7. [x] README

Déjà fait pour les sensibilités : courbes de la participation selon r, sigma, q et T
(`figure_participation`), et delta du call seul (`delta_call`).

Extensions possibles, sans ordre de priorité :
- [ ] Sensibilités chiffrées de la participation (effet de +1 point de volatilité, de taux...)
- [ ] Sensibilités de la note (delta, gamma, vega...)
- [ ] Volatilité implicite et smile
- [ ] Risque de défaut de l'émetteur
- [ ] Note avec plafond
- [ ] Autocall Phoenix
