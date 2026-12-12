"""Reprendre un dossier avec la réponse du manager.
Exemples : reprendre.py 16 valider      ou      reprendre.py 16 refuser "Salon non prévu au budget" """
import sys

from langgraph.types import Command

from graphe import suivre

numero, reponse = int(sys.argv[1]), sys.argv[2]
motif = sys.argv[3] if len(sys.argv) > 3 else ""
etat = suivre(Command(resume={"reponse": reponse, "motif": motif}), numero)
print("\nDécision finale :", etat["decision"])
