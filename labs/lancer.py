"""Lancer un dossier. Exemple : uv run --env-file ../.env lancer.py 16"""
import sys

from graphe import suivre

numero = int(sys.argv[1])
etat = suivre({"numero": numero}, numero)
if "decision" in etat:
    print("\nDécision finale :", etat["decision"])
