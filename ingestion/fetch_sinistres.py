import os
import pandas as pd
from dotenv import load_dotenv
from sklearn.datasets import fetch_openml
from sqlalchemy import create_engine

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))

# On télécharge le second fichier d'OpenML : uniquement les sinistres déclarés
donnees = fetch_openml(data_id=41215, as_frame=True, parser="auto")
df = donnees.frame

# On renomme les colonnes comme pour les contrats, pour rester cohérent
df = df.rename(columns={
    "IDpol": "id_police",
    "ClaimAmount": "montant_sinistre",
})

# On écrit la table dans PostgreSQL
df.to_sql("sinistres", engine, if_exists="replace", index=False, method="multi", chunksize=5000)
print(f"{len(df)} sinistres chargés")
