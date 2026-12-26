# CLAUDE.md : règles du projet phoenix-lab

## Objectif
Construire un pricer d'autocall Phoenix sur le CAC 40 : Black-Scholes, Monte Carlo, sensibilités, appli Streamlit.
C'est un projet vitrine pour mes candidatures de stage en finance de marché : je dois pouvoir expliquer chaque résultat en entretien.

## Mon niveau
Débutant en Python et en produits dérivés. Je veux comprendre le produit et la finance plus que la syntaxe : explique d'abord l'intuition financière, puis la formule, puis le code.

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
- Dépendances : `.venv/bin/python -m pip install -r requirements.txt`

## Structure du dépôt
- `src/phoenix/` : code du pricer
- `tests/` : tests pytest
- `exemples/` : scripts de démonstration, un par séance
- `figures/` : graphiques produits par les exemples
- `requirements.txt`, `pytest.ini` : dépendances et configuration des tests

## Feuille de route
1. [x] numpy et simulation de trajectoires
2. [x] Black-Scholes : call et put européens
3. [ ] Monte Carlo, comparé à Black-Scholes
4. [ ] Phoenix sans mémoire
5. [ ] Phoenix avec mémoire
6. [ ] Sensibilités (delta, gamma, vega...)
7. [ ] Appli Streamlit
   - Page « Comprendre », destinée aux débutants en finance, avec quatre onglets :
     le Phoenix en bref, la méthode de pricing, les formules en LaTeX, le lexique
8. [ ] README final
