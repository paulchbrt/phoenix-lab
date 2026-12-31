"""Page « Comprendre » : le produit expliqué à un débutant en finance."""

import streamlit as st

st.title("Comprendre la note à capital garanti")

produit, methode, formules, lexique = st.tabs(
    ["Le produit en bref", "La méthode de pricing", "Les formules", "Le lexique"]
)

with produit:
    st.markdown(
        """
### L'idée
Vous confiez 100 € à une banque pendant 5 ans. À la fin :

- si le CAC 40 a **baissé**, vous récupérez vos 100 € ;
- s'il a **monté**, vous récupérez 100 € plus une part de la hausse. Cette part
  s'appelle la **participation**.

### Un exemple, avec une participation de 80 %

| CAC 40 sur 5 ans | Vous recevez |
|---|---|
| − 40 % | 100 € |
| inchangé | 100 € |
| + 20 % | 116 € |
| + 50 % | 140 € |

### Ce que cette garantie coûte
- Vous ne touchez pas les **dividendes** du CAC 40.
- Si l'indice ne monte pas, vous récupérez 100 € alors qu'un placement sans risque
  aurait rapporté des intérêts.
- La garantie vaut **à l'échéance**, pas avant, et ne couvre pas l'**inflation**.
- Elle dépend de la **solvabilité de la banque**.
"""
    )

with methode:
    st.markdown(
        """
### Trois briques
La banque découpe vos 100 € (exemple : taux de 2,5 %, 5 ans, marge de 2 %).

1. **La garantie : 88,25 €.** Placés à 2,5 % pendant 5 ans, ils redeviennent 100 €.
   C'est un **zéro-coupon**.
2. **La marge : 2 €.** Elle rémunère la banque.
3. **Le moteur : 9,75 €.** C'est le **budget d'options** : il achète des **calls**, qui
   rapportent si le CAC 40 monte et ne coûtent rien de plus s'il baisse.

### D'où vient la participation ?
C'est un budget divisé par un prix. Si toute la hausse coûte 12 € et que le budget est de
9,75 €, on en achète 9,75 / 12, soit environ 81 %.

### Qu'est-ce qui la fait varier ?

| Si ceci augmente | Participation | Pourquoi |
|---|---|---|
| Taux r | ↑ en général | la garantie coûte moins cher, le budget grossit |
| Dividendes q | ↑ | ils freinent l'indice, donc le call coûte moins cher |
| Volatilité | ↓ | de fortes hausses sont plus probables, le call coûte plus cher |
| Marge | ↓ | il reste moins pour les calls |

**Pourquoi « en général » pour le taux ?** Un taux plus haut renchérit aussi le call. Aux
taux usuels, l'effet sur le budget l'emporte. À taux élevé (vers 8 % avec les réglages de
départ), les deux effets se compensent, puis la participation baisse légèrement.

**Et si les taux sont presque nuls ?** La garantie coûte presque 100 € : il ne reste rien
pour les calls, et la note devient impossible.

### Comment vérifier le résultat ?
On calcule la valeur de la note de deux façons : avec la formule de Black-Scholes, et par
**Monte Carlo**, en simulant un grand nombre de scénarios du CAC 40. Les tests du projet
vérifient que les deux méthodes concordent.
"""
    )

with formules:
    st.markdown("**Remboursement à l'échéance.** Le maximum avec 0 crée la garantie.")
    st.latex(r"N \times \left[1 + p \times \max\left(\frac{S_T}{S_0} - 1,\ 0\right)\right]")

    st.markdown("**Zéro-coupon.** Ce qu'il faut placer aujourd'hui pour avoir N en T.")
    st.latex(r"ZC = N\, e^{-rT}")

    st.markdown("**Budget d'options.** Ce qui reste après la garantie et la marge.")
    st.latex(r"B = N\,\left(1 - e^{-rT} - m\right)")

    st.markdown(
        "**Prix du call à la monnaie** (Black-Scholes), en fraction du cours initial. "
        "Le premier terme est la valeur de l'indice reçu, le second celle du prix payé."
    )
    st.latex(r"c = e^{-qT}\,\mathcal{N}(d_1) - e^{-rT}\,\mathcal{N}(d_2)")
    st.latex(
        r"d_1 = \frac{\left(r - q + \frac{\sigma^2}{2}\right) T}{\sigma\sqrt{T}}"
        r"\qquad d_2 = d_1 - \sigma\sqrt{T}"
    )

    st.markdown("**Participation.** Un budget divisé par un prix.")
    st.latex(r"p = \frac{1 - e^{-rT} - m}{c}")

    st.markdown(
        "**Valeur de la note.** La garantie plus les calls : il manque exactement la "
        "marge pour arriver au nominal."
    )
    st.latex(r"V = N e^{-rT} + p\,N\,c = N\,(1 - m)")

    st.markdown(
        "**Monte Carlo.** L'indice simulé, où Z est un tirage au hasard selon la loi "
        "normale. La valeur est la moyenne des remboursements, actualisée."
    )
    st.latex(
        r"\frac{S_T}{S_0} = \exp\left[\left(r - q - \frac{\sigma^2}{2}\right)T"
        r" + \sigma\sqrt{T}\,Z\right]"
    )

    st.markdown(
        r"""
**Notations** : $N$ nominal, $S_0$ et $S_T$ cours de l'indice au départ et à l'échéance,
$T$ maturité en années, $r$ taux sans risque, $q$ taux de dividende, $\sigma$ volatilité,
$m$ marge, $p$ participation, $\mathcal{N}$ fonction de répartition de la loi normale.
"""
    )

with lexique:
    st.markdown(
        """
- **Actualiser** : calculer ce que vaut aujourd'hui une somme reçue plus tard.
- **À la monnaie** : se dit d'une option dont le strike est égal au cours actuel.
- **Black-Scholes** : modèle qui donne le prix d'une option par une formule.
- **Call** : droit, sans obligation, d'acheter un actif à un prix fixé d'avance.
- **Dividende** : part du bénéfice qu'une entreprise verse à ses actionnaires.
- **Échéance, maturité** : date de fin du produit, et durée jusqu'à cette date.
- **Intervalle de confiance à 95 %** : fourchette construite pour contenir la vraie
  valeur dans 95 % des cas.
- **Monte Carlo** : méthode qui estime une valeur en moyennant beaucoup de scénarios
  tirés au hasard.
- **Nominal** : somme sur laquelle le contrat est calculé, ici le capital garanti.
- **Participation** : part de la hausse de l'indice versée à l'investisseur.
- **Risque de crédit** : risque que l'émetteur ne puisse pas rembourser.
- **Sous-jacent** : actif dont dépend le produit, ici le CAC 40.
- **Strike** : prix d'exercice de l'option, fixé d'avance.
- **Taux sans risque** : rendement d'un placement supposé sans défaut.
- **Volatilité** : ampleur des variations d'un cours, exprimée par an. *Historique* :
  mesurée sur le passé. *Implicite* : déduite du prix des options.
- **Zéro-coupon** : obligation sans intérêts intermédiaires, qui paie tout à la fin.
"""
    )
