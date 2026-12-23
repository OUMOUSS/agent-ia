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

