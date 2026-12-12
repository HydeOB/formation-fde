"""Essayer de modifier une décision déjà notée."""
import sqlite3

base = sqlite3.connect("journal.db")
try:
    base.execute("UPDATE journal_decisions SET decision = 'refuser'")
    print("Décision modifiée")
except sqlite3.IntegrityError as erreur:
    print("Refusé.", erreur)
