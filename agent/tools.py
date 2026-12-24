import os
import re

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))

# Seuls ces mots sont autorisés en début de requête : l'agent ne peut pas modifier la base
MOTS_AUTORISES = ("select", "with")

FORBIDDEN = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|TRUNCATE|GRANT|REVOKE|ATTACH|PRAGMA)\b",
    re.IGNORECASE,
)

def is_select_only(sql: str) -> bool:
    # 1. retirer les commentaires AVANT de tester
    cleaned = re.sub(r"--[^\n]*", "", sql)
    cleaned = re.sub(r"/\*.*?\*/", "", cleaned, flags=re.DOTALL)
    cleaned = cleaned.strip().rstrip(";").strip()

    # 2. doit commencer par SELECT (ou WITH pour un CTE)
    if not re.match(r"^(SELECT|WITH)\b", cleaned, re.IGNORECASE):
        return False

    # 3. aucun mot-clé d'écriture, en délimitant par \b pour
    #    ne pas matcher une sous-chaîne d'un identifiant
    return FORBIDDEN.search(cleaned) is None
def run_sql(requete: str) -> str:
    """Exécute une requête SQL en lecture seule et renvoie le résultat sous forme de tableau."""
    # 1. Contrôle unique : commentaires retirés, mots-clés délimités par \b
    if not is_select_only(requete):
        return "Erreur : seules les requêtes SELECT sont autorisées."

    # 2. On exécute et on renvoie au maximum 50 lignes, pour ne pas noyer le LLM
    try:
        df = pd.read_sql(text(requete), engine)
    except Exception as e:
        return f"Erreur SQL : {e}"

    if df.empty:
        return "La requête n'a renvoyé aucune ligne."

    return df.head(50).to_string(index=False)
