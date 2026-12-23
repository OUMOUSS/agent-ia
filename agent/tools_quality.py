from agent.tools import run_sql

# Chaque contrôle compte les lignes qui violent une règle métier.
# Un résultat de 0 veut dire que la règle est respectée.
CONTROLES = {
    "Régions nulles dans contrats":       "SELECT COUNT(*) AS n FROM contrats WHERE region IS NULL",
    "Montants de sinistres négatifs":     "SELECT COUNT(*) AS n FROM sinistres WHERE montant_sinistre < 0",
    "Exposition supérieure à 1 an":       "SELECT COUNT(*) AS n FROM contrats WHERE exposition > 1",
    "Polices en doublon":                 "SELECT COUNT(*) AS n FROM (SELECT id_police FROM contrats GROUP BY id_police HAVING COUNT(*) > 1) t",
    "Sinistres sans contrat associé":     "SELECT COUNT(*) AS n FROM sinistres s LEFT JOIN contrats c ON s.id_police = c.id_police WHERE c.id_police IS NULL",
}

def check_data_quality() -> str:
    """Lance tous les contrôles et renvoie un rapport lisible."""
    lignes = []
    for nom, requete in CONTROLES.items():
        resultat = run_sql(requete)
        lignes.append(f"{nom} : {resultat}")
    return "\n".join(lignes)
