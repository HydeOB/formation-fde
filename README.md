# Formation FDE : le projet du cours

Vous construisez un agent qui contrôle les notes de frais d'Atelier Varenne, une entreprise fictive.

## Démarrer

1. `uv sync` installe Python et les bibliothèques du projet.
2. Copiez `.env.example`, renommez la copie en `.env` et collez votre clé OpenRouter après le signe `=`.
3. `uv run --env-file .env jupyter lab` ouvre les notebooks.
4. Dans JupyterLab, ouvrez `labs/semaine1_installation.ipynb` et exécutez la première cellule.

## Contenu

- `labs/` : les exercices de chaque journée.
- `donnees/` : les dossiers, les décisions de référence, les règles, les factures et les attaques de test.
- `projet/` : le cahier des charges, la charte et la politique de dépenses.
- `pilote/` et `tests/` : les calculs et les règles, avec leurs tests (`uv run pytest`).
- `compta_av/` : le logiciel comptable fictif et son serveur MCP.
- `passerelle/` : la passerelle de paiement, pour la semaine 3.
- `CONTROLE_FINAL.md` : la liste à cocher à la fin du cours.

Toutes les personnes, sociétés et pièces sont inventées. Le fichier `.env` est exclu de Git : ne le publiez jamais.
