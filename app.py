"""Appli Streamlit de la note à capital garanti.

Lancement : .venv/bin/python -m streamlit run app.py
"""

import sys
from pathlib import Path

import streamlit as st

# Pour trouver le paquet structured_products. Streamlit relance ce fichier à chaque action :
# le test évite d'ajouter le dossier plusieurs fois.
SOURCES = str(Path(__file__).resolve().parent / "src")
if SOURCES not in sys.path:
    sys.path.insert(0, SOURCES)

st.set_page_config(page_title="Note à capital garanti", layout="wide")

page = st.navigation([
    st.Page("appli/pricer.py", title="Pricer", default=True),
    st.Page("appli/comprendre.py", title="Comprendre"),
])
page.run()
