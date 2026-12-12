"""Créer la base du logiciel comptable fictif Compta-AV."""
import csv
import sqlite3
from pathlib import Path

ICI = Path(__file__).parent
DONNEES = ICI.parent / "donnees"
(ICI / "compta_av.db").unlink(missing_ok=True)
base = sqlite3.connect(ICI / "compta_av.db")

base.execute("CREATE TABLE fournisseurs (nom TEXT, numero_tva TEXT)")
for l in csv.DictReader((DONNEES / "fournisseurs.csv").read_text(encoding="utf8").splitlines()):
    base.execute("INSERT INTO fournisseurs VALUES (?, ?)", (l["fournisseur"], l["numero_tva"]))

base.execute("CREATE TABLE centres_de_cout (service TEXT, code TEXT)")
base.executemany("INSERT INTO centres_de_cout VALUES (?, ?)",
                 [("Ventes", "CC-100"), ("Achats", "CC-200"), ("Chantiers", "CC-300"),
                  ("Création", "CC-400")])

base.execute("CREATE TABLE notes (matricule TEXT, date TEXT, commercant TEXT, montant REAL)")
for l in csv.DictReader((DONNEES / "historique_remboursements.csv").read_text(encoding="utf8").splitlines()):
    base.execute("INSERT INTO notes VALUES (?, ?, ?, ?)", (l["matricule"], l["date"], l["commercant"], l["montant"]))

base.commit()
print("Base créée : compta_av.db")
