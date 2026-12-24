import os

from dotenv import load_dotenv
from google import genai

from agent.prompt import PROMPT_SYSTEME
from agent.tools import run_sql
from agent.tools_plot import creer_graphique
from agent.tools_quality import check_data_quality

load_dotenv()
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
MODELE = "gemini-3.5-flash-lite"

# 1. On demande au modèle de choisir un outil et d'écrire une requête si nécessaire
def appeler_llm(contenu: str) -> str:
    reponse = client.models.generate_content(model=MODELE, contents=contenu)
    return (reponse.text or "").strip()

def nettoyer(texte: str) -> str:
    return texte.replace("```sql", "").replace("```", "").strip()

def separer(action: str) -> tuple:
    """Sépare le nom de l'outil (1re ligne) du reste."""
    lignes = action.split("\n", 1)
    outil = lignes[0].strip().upper()
    if outil in ("SQL", "GRAPHIQUE", "QUALITE", "REFUS"):
        return outil, lignes[1].strip() if len(lignes) > 1 else ""
    return "SQL", action

def executer(outil: str, contenu: str) -> str:
    if outil == "QUALITE":
        return check_data_quality()
    if outil == "GRAPHIQUE":
        return creer_graphique(contenu)
    return run_sql(contenu)

def rediger(question: str, action: str, resultat: str) -> str:
    return appeler_llm(f"""Question : {question}
Action : {action}
Résultat : {resultat}
Réponds brièvement en français, uniquement à partir du résultat.
L'exposition est en années, les montants et la prime pure en euros.
La fréquence est un nombre de sinistres par année d'assurance.""")

def poser_question(question: str, essais: int = 3) -> tuple:
    action = nettoyer(appeler_llm(f"{PROMPT_SYSTEME}\n\nQuestion : {question}"))
    outil, contenu = separer(action)

    if outil == "REFUS":      # on s'arrête ici, sans toucher à la base
        return f"Je ne peux pas répondre : {contenu}", action, "Aucune requête exécutée."

    resultat = executer(outil, contenu)
    for _ in range(essais - 1):
        if not resultat.startswith("Erreur SQL"):
            break
        correction = nettoyer(appeler_llm(f"""{PROMPT_SYSTEME}
Question : {question}
Requête en échec : {contenu}
{resultat}
Renvoie uniquement la requête SQL corrigée."""))
        _, contenu = separer(correction)
        action = f"{outil}\n{contenu}"
        resultat = executer(outil, contenu)

    return rediger(question, action, resultat), action, resultat


if __name__ == "__main__":
    while True:
        question = input("\nVotre question (ou 'quitter') : ")
        if question.lower() in ("quitter", "exit", "q"):
            break
        texte, action, resultat = poser_question(question)
        print(f"\nAction du modèle :\n{action}")
        print(f"\nRésultat brut :\n{resultat}")
        print(f"\nRéponse : {texte}")
