import json
import os
import sys
import time

import yaml

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent.agent import poser_question

with open("evals/questions.yaml", encoding="utf-8") as f:
    questions = yaml.safe_load(f)

FICHIER_RESULTATS = "evals/resultats.json"

# On reprend les réponses déjà enregistrées, pour ne pas tout recommencer
if os.path.exists(FICHIER_RESULTATS):
    with open(FICHIER_RESULTATS, encoding="utf-8") as f:
        resultats = json.load(f)
else:
    resultats = {}

def poser_avec_patience(question, essais=6):
    """Pose une question, en attendant si le quota (429) ou une panne (503) survient."""
    for tentative in range(essais):
        try:
            return poser_question(question)
        except Exception as e:
            message = str(e)
            if "429" not in message and "503" not in message:
                raise                          # autre erreur : on la laisse remonter
            attente = 45 * (tentative + 1)     # 45 s, 90 s, 135 s...
            print(f"    API indisponible ({'503' if '503' in message else '429'}), pause de {attente} s...")
            time.sleep(attente)
    raise RuntimeError("Gemini indisponible après plusieurs essais.")
reussis, sans_reference = 0, 0

for i, item in enumerate(questions, 1):
    q = item["question"]
    attendu = str(item.get("reponse_attendue") or "").strip().lower()

    if q in resultats:                       # déjà répondu lors d'un run précédent
        texte = resultats[q]["texte"]
    else:
        texte, action, resultat = poser_avec_patience(q)
        resultats[q] = {"texte": texte, "action": action, "resultat": resultat}
        with open(FICHIER_RESULTATS, "w", encoding="utf-8") as f:
            json.dump(resultats, f, ensure_ascii=False, indent=2)
        time.sleep(4)

    if attendu:
        # On normalise les deux côtés : minuscules, sans espaces ni espaces fines
        def normaliser(s):
            return s.replace(" ", "").replace("\u202f", "").replace("\u00a0", "").lower()

        ok = normaliser(attendu) in normaliser(texte)

        reussis += ok
        marque = "OK  " if ok else "ECHEC"
    else:
        sans_reference += 1
        marque = "A VERIFIER"

    print(f"[{marque}] {i}. {q}")
    if marque != "OK  ":
        print(f"    attendu ~ {attendu or '(à juger)'}")
        print(f"    réponse  : {texte[:200]}")

total = len(questions) - sans_reference
print(f"\nScore : {reussis}/{total} ({round(100 * reussis / total, 1)} %)")
print(f"{sans_reference} questions sans réponse de référence, à vérifier à la main.")
