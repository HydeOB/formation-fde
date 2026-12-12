"""Juger un dossier et noter la décision. Exemple : uv run --env-file ../.env auditer.py 17"""
import sys

from graphe import suivre
from journal import base, enregistrer_decision

numero = int(sys.argv[1])
etat = suivre({"numero": numero}, numero)
if "decision" in etat:
    enregistrer_decision(etat)
    curseur = base.execute("SELECT * FROM journal_decisions ORDER BY rowid DESC LIMIT 1")
    print("\nAjouté au journal :")
    for colonne, valeur in zip([c[0] for c in curseur.description], curseur.fetchone()):
        print(f"  {colonne:14} {valeur}")
