"""Juger un dossier sans, puis avec le contexte. Exemple : uv run --env-file ../.env juger_contexte.py 37"""
import sys

from contexte import *

numero = int(sys.argv[1])
dossier = json.loads(lire(f"dossiers/dossier_{numero:02d}.json"))
for avec in (False, True):
    print("\n--- AVEC LE CONTEXTE ---" if avec else "--- SANS LE CONTEXTE ---")
    sortie = creer_agent(dossier, avec).invoke(message(numero))
    for m in sortie["messages"]:
        if m.type == "tool" and m.name == "chercher_contexte":
            print(m.content)
    avis = sortie["structured_response"]
    print("Décision :", avis.decision.upper())
    print("Motif :", avis.motif)
