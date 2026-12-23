import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from agent.agent import poser_question

st.set_page_config(page_title="Agent assurance auto", page_icon="🚗", layout="wide")
st.title("Agent analyste sinistres auto")
st.caption("Posez une question en français sur le portefeuille de 678 013 contrats.")

question = st.text_input("Votre question", placeholder="Quelle région a la fréquence de sinistres la plus élevée ?")

if st.button("Analyser") and question:
    with st.spinner("Analyse en cours..."):
        texte, action, resultat = poser_question(question)

    st.subheader("Réponse")
    st.write(texte)

    with st.expander("Détail technique (SQL et résultat brut)"):
        st.code(action, language="sql")
        st.text(resultat)

       # On affiche le graphique seulement si l'agent a choisi l'outil GRAPHIQUE
    chemin = "outputs/graphique.png"
    if action.strip().upper().startswith("GRAPHIQUE") and os.path.exists(chemin):
        st.image(chemin)

