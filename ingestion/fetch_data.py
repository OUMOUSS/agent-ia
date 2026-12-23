import os
import pandas as pd
from dotenv import load_dotenv
from sklearn.datasets import fetch_openml
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))

def telecharger_fremtpl2():
    """Télécharge le jeu de données freMTPL2 depuis OpenML et renvoie un DataFrame pandas."""
    print("Téléchargement depuis OpenML (cela peut prendre 1 à 2 minutes)...")
    data = fetch_openml(data_id=41214, as_frame=True, parser="auto")
    return data.frame

def preparer(df):
    """Renomme les colonnes et corrige les types, comme un script de nettoyage classique."""
    df = df.rename(columns={
        "IDpol": "id_police", "ClaimNb": "nb_sinistres", "Exposure": "exposition",
        "DrivAge": "age_conducteur", "VehAge": "age_vehicule", "VehPower": "puissance",
        "VehBrand": "marque", "VehGas": "carburant", "BonusMalus": "bonus_malus",
        "Region": "region", "Density": "densite",
    })
    df["nb_sinistres"] = df["nb_sinistres"].astype(int)
    return df

def charger(df, table):
    """Écrit le DataFrame dans PostgreSQL, en remplaçant la table si elle existe."""
    df.to_sql(table, engine, if_exists="replace", index=False, method="multi", chunksize=5000)
    print(f"{len(df)} lignes chargées dans la table {table}")

if __name__ == "__main__":
    df = preparer(telecharger_fremtpl2())
    print("Colonnes :", list(df.columns))
    charger(df, "contrats")
