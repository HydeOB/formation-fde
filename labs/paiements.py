"""Demander un paiement. Exemple : uv run paiements.py NDF-2026-03-0142 87.00"""
import sqlite3
import sys

base = sqlite3.connect("lot.db")
base.execute("CREATE TABLE IF NOT EXISTS paiements (cle TEXT UNIQUE, montant REAL)")


def demander_paiement(numero, montant):
    try:
        base.execute("INSERT INTO paiements VALUES (?, ?)", (numero, montant))
        base.commit()
        return f"Paiement accepté : {numero}, {montant:.2f} €"
    except sqlite3.IntegrityError:
        return f"Paiement refusé : {numero} a déjà été payé"


print(demander_paiement(sys.argv[1], float(sys.argv[2])))
