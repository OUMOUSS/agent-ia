import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import streamlit as st
from sqlalchemy import text

from agent.agent import poser_question
from agent.tools import engine

st.set_page_config(page_title="Agent assurance auto", page_icon="🚗", layout="wide")

def chiffre(requete):
    """Exécute une petite requête et renvoie le premier chiffre, formaté."""
    try:
        return pd.read_sql(text(requete), engine).iloc[0, 0]
    except Exception:
        return "—"

st.title("Agent analyste sinistres auto")
st.caption("Interrogez un portefeuille réel de 678 013 contrats d'assurance auto, en français.")

# --- Cartes de chiffres clés, calculées depuis PostgreSQL ---
c = st.columns(4)
c[0].metric("Contrats", f"{int(chiffre('SELECT COUNT(*) FROM contrats')):,}".replace(",", " "))
c[1].metric("Sinistres", f"{int(chiffre('SELECT COUNT(*) FROM sinistres')):,}".replace(",", " "))
c[2].metric("Montant moyen", f"{int(chiffre('SELECT ROUND(AVG(montant_sinistre)::numeric, 0) FROM sinistres'))} €")
c[3].metric("Fréquence moyenne", f"{chiffre('SELECT ROUND((SUM(nb_sinistres)/SUM(exposition))::numeric, 4) FROM contrats')}")

st.divider()

# --- Questions suggérées ---
st.subheader("Questions suggérées")
suggestions = [
    "Quelle région a la fréquence de sinistres la plus élevée ?",
    "Quel carburant a le coût moyen le plus élevé ?",
    "Les véhicules diesel ont-ils plus de sinistres que les essence ?",
    "Montre-moi un graphique du coût moyen par carburant",
    "Les données sont-elles fiables ?",
]
if "question" not in st.session_state:
    st.session_state.question = ""

lignes = st.columns(3)
for i, s in enumerate(suggestions):
    if lignes[i % 3].button(s, use_container_width=True):
        st.session_state.question = s

# --- Saisie libre ---
st.text_input("Votre question", key="question")

if st.button("Analyser", type="primary") and st.session_state.question:
    with st.spinner("Analyse en cours..."):
        if os.path.exists("outputs/graphique.png"):
            os.remove("outputs/graphique.png")
        texte, action, resultat = poser_question(st.session_state.question)

    st.subheader("Réponse")
    st.write(texte)

    with st.expander("Comment as-tu obtenu ce résultat ?"):
            st.markdown("**1. Ta question**")
            st.write(st.session_state.question)
            st.markdown("**2. Outil choisi par l'agent**")
            st.write(action.split("\n")[0])
            st.markdown("**3. Formule métier applicable**")
            if "frequence" in st.session_state.question.lower():
                st.code("fréquence = SUM(nb_sinistres) / SUM(exposition)")
            elif "cout" in st.session_state.question.lower() or "coût" in st.session_state.question.lower():
                st.code("coût moyen = AVG(montant_sinistre)")
            elif "prime" in st.session_state.question.lower():
                st.code("prime pure = SUM(montant_sinistre) / SUM(exposition)")
            else:
                st.code("agrégation directe sur la table concernée")
            st.markdown("**4. Requête exécutée**")
            st.code(action, language="sql")
            st.markdown("**5. Résultat brut**")
            st.text(resultat)
            st.caption("Source : jeu de données public freMTPL2, chargé dans PostgreSQL.")


    chemin = "outputs/graphique.png"
    if action.strip().upper().startswith("GRAPHIQUE") and os.path.exists(chemin):
        st.image(chemin)
