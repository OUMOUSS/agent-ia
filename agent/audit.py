import json
import os
from datetime import UTC, datetime

FICHIER = "outputs/audit.jsonl"

def journaliser(question: str, outil: str, requete: str, resultat: str, duree: float) -> None:
    """Écrit une ligne JSON par interaction, sans jamais enregistrer de secret."""
    os.makedirs("outputs", exist_ok=True)
    entree = {
        "horodatage": datetime.now(UTC).isoformat(timespec="seconds"),
        "question": question[:300],
        "outil": outil,
        "requete": requete[:1000],
        "statut": "erreur" if resultat.startswith("Erreur") else "succes",
        "duree_s": round(duree, 2),
    }
    with open(FICHIER, "a", encoding="utf-8") as f:
        f.write(json.dumps(entree, ensure_ascii=False) + "\n")
