import os

import matplotlib

matplotlib.use("Agg")              # dessine dans un fichier, sans fenêtre
import matplotlib.pyplot as plt
import pandas as pd
from sqlalchemy import text

from agent.tools import engine, run_sql


def creer_graphique(requete: str, titre: str = "Graphique", nom_fichier: str = "graphique.png") -> str:
    """Crée un graphique à partir des deux premières colonnes d'une requête SQL."""
    controle = run_sql(requete)            # mêmes contrôles que l'outil SQL
    if controle.startswith("Erreur"):
        return controle

    df = pd.read_sql(text(requete), engine).head(25)
    if df.empty:
        return "Aucune donnée à afficher."
    if len(df.columns) < 2:
        return "Erreur SQL : il faut 2 colonnes (catégorie, valeur)."

    x, y = df.columns[0], df.columns[1]
    os.makedirs("outputs", exist_ok=True)
    chemin = os.path.join("outputs", nom_fichier)

    figure, axe = plt.subplots(figsize=(10, 5))
    axe.bar(df[x].astype(str), df[y].astype(float))
    axe.set_xlabel(x)
    axe.set_ylabel(y)
    axe.set_title(titre)
    plt.xticks(rotation=45, ha="right")
    figure.tight_layout()
    figure.savefig(chemin, dpi=150)
    plt.close(figure)

    return f"Graphique enregistré : {chemin}\nDonnées :\n{df.to_string(index=False)}"
