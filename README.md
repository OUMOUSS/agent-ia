# Agent IA d'analyse de sinistres d'assurance auto

Un agent qui répond en français à des questions sur un portefeuille réel de
**678 013 contrats d'assurance auto**. La question est traduite en SQL,
exécutée sur PostgreSQL, puis reformulée en une réponse courte. L'agent
choisit lui-même entre trois outils : requête SQL, contrôle qualité des
données et graphique.

## Ce que fait l'agent

| Question posée | Ce que fait l'agent |
|---|---|
| Quelle région a la fréquence la plus élevée ? | Écrit un `GROUP BY` et calcule |
| Les données sont-elles fiables ? | Lance 5 contrôles qualité |
| Montre-moi un graphique par région | Génère un PNG |
| Combien de sinistres en 2015 ? | **Refuse** : aucune colonne de date |

## Architecture
demo.gif

Voici tout, en un seul bloc.

bash


cd ~/agent-ia && cat > README.md << 'FIN'
# Agent IA d'analyse de sinistres d'assurance auto

Un agent qui répond en français à des questions sur un portefeuille réel de **678 013 contrats d'assurance auto**. La question est traduite en SQL, exécutée sur PostgreSQL, puis reformulée en une réponse courte. L'agent choisit lui-même entre trois outils : requête SQL, contrôle qualité des données et graphique.

## Ce que fait l'agent

| Question posée | Ce que fait l'agent |
|---|---|
| Quelle région a la fréquence la plus élevée ? | Écrit un GROUP BY et calcule |
| Les données sont-elles fiables ? | Lance 5 contrôles qualité |
| Montre-moi un graphique par région | Génère un PNG |
| Combien de sinistres en 2015 ? | Refuse : aucune colonne de date |

## Architecture

![Démo de l'agent](demo.gif)



Question (français) │ ├─ prompt métier (tables, définitions actuarielles, format de sortie) ▼ Gemini (gemini-3.5-flash-lite) ──► choix de l'outil + SQL │ ├─ run_sql → PostgreSQL (lecture seule) ├─ check_data_quality → 5 contrôles d'intégrité └─ creer_graphique → PNG dans outputs/ ▼ Réponse rédigée en français
## Résultats de l'évaluation

Jeu de 30 questions : simples, métier, et questions pièges (informations absentes des données — dates, sexe, noms, prédiction, écriture en base).

- 17/17 sur les questions à réponse vérifiée
- 6/6 sur les questions pièges : l'agent refuse, sans interroger la base
- 13 questions restantes, réponses vérifiées à la main

Les pièges sont la partie la plus importante : un agent qui invente est inutilisable. Une première version répondait « 26 639 sinistres en 2015 » alors que le jeu de données ne contient aucune date. La règle de refus dans le prompt a réglé le problème.

## Qualité des données

Les contrôles ont détecté deux anomalies réelles du jeu freMTPL2 :

- 1 224 contrats avec une exposition supérieure à 1 an
- 195 sinistres rattachés à une police inexistante (intégrité référentielle)

## Définitions métier encodées dans le prompt

| Notion | Formule |
|---|---|
| Fréquence | SUM(nb_sinistres) / SUM(exposition) |
| Coût moyen | AVG(montant_sinistre) |
| Prime pure | SUM(montant_sinistre) / SUM(exposition) |

Sans ces définitions, un LLM divise spontanément par le nombre de contrats et produit un résultat faux.

## Stack

Python 3.12 · Gemini API · PostgreSQL (Neon) · SQLAlchemy · pandas · Streamlit · matplotlib · uv · pytest / ruff

## Installation
uv sync

## Sécurité

L'outil run_sql n'accepte que les requêtes commençant par SELECT ou WITH, interdit les mots-clés d'écriture (DROP, DELETE, UPDATE…) et limite les résultats à 50 lignes. L'agent ne peut pas modifier la base.

L'agent se connecte à PostgreSQL avec un compte dédié dont les droits sont
limités à la lecture. La vérification par mots-clés reste une première barrière,
à compléter par un parseur SQL (SQLGlot) pour une protection complète.


## Structure
agent/ prompt, agent, outils SQL / qualité / graphique ingestion/ téléchargement et chargement des données evals/ 30 questions de test + script d'évaluation app/ interface Streamlit


## Données

freMTPL2, jeu de données **public et anonymisé** distribué par [OpenML](https://www.openml.org/d/41214). Il ne s'agit pas des données d'un assureur identifié : les 678 013 contrats sont une simulation mise à disposition pour la recherche et l'analyse actuarielle.

FIN

