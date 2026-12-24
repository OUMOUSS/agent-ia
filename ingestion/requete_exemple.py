import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))

requete = """
SELECT region,
       SUM(nb_sinistres) AS sinistres,
       SUM(exposition)   AS annees_assurance,
       ROUND((SUM(nb_sinistres) / SUM(exposition))::numeric, 4) AS frequence
FROM contrats
GROUP BY region
ORDER BY frequence DESC
"""


df = pd.read_sql(requete, engine)
print(df)
