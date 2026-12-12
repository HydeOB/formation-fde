"""Voir ce qui est sauvegardé pour un dossier. Exemple : uv run --env-file ../.env sauvegardes.py 16"""
import sys

from graphe import graphe

historique = graphe.get_state_history({"configurable": {"thread_id": f"dossier-{sys.argv[1]}"}})
for point in reversed(list(historique)):
    print(f"Prochaine étape : {', '.join(point.next) or 'aucune':18} Sauvegardé : {', '.join(point.values)}")
