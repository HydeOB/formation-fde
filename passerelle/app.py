"""La passerelle de paiement : un seul point d'entrée, quatre contrôles, un journal."""
import csv
import os
import secrets
import sqlite3
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

DONNEES = Path(__file__).parent.parent / "donnees"
JOURNAL = Path(__file__).parent / "journal_passerelle.csv"
PLAFOND_DOSSIER = 500
PLAFOND_JOUR = 2000
LISTE_BLANCHE = {f["fournisseur"] for f in csv.DictReader((DONNEES / "fournisseurs.csv").open(encoding="utf8"))}

app = FastAPI()
base = sqlite3.connect(Path(__file__).parent / "paiements.db", check_same_thread=False)
base.execute("CREATE TABLE IF NOT EXISTS paiements (numero TEXT UNIQUE, montant REAL, jour TEXT)")


class Paiement(BaseModel):
    numero: str
    fournisseur: str
    montant: float


# 1. La clé d'API : sans elle, on n'entre pas
def verifier_cle(cle):
    return secrets.compare_digest(cle.encode(), os.environ["PASSERELLE_CLE"].encode())


# 2. Les quatre contrôles, dans l'ordre
def controler(p):
    jour = datetime.now().strftime("%Y-%m-%d")
    deja = base.execute("SELECT COALESCE(SUM(montant), 0) FROM paiements WHERE jour = ?", (jour,)).fetchone()[0]
    if not 0 < p.montant <= PLAFOND_DOSSIER:
        return f"refusé : plafond de {PLAFOND_DOSSIER} € par dossier"
    if deja + p.montant > PLAFOND_JOUR:
        return f"refusé : plafond de {PLAFOND_JOUR} € par jour"
    if p.fournisseur not in LISTE_BLANCHE:
        return "refusé : fournisseur hors de la liste blanche"
    try:
        base.execute("INSERT INTO paiements VALUES (?, ?, ?)", (p.numero, p.montant, jour))
        base.commit()
    except sqlite3.IntegrityError:
        return "refusé : ce dossier est déjà payé"
    return "accepté"


# 3. Le journal : jamais la clé, jamais le RIB
def journaliser(appelant, montant, resultat):
    with JOURNAL.open("a", encoding="utf8", newline="") as f:
        csv.writer(f).writerow([datetime.now().isoformat(" ", "seconds"), appelant, "/paiements", montant, resultat])


# 4. La route : le seul chemin vers le paiement
@app.post("/paiements")
def payer(p: Paiement, x_api_key: str = Header(""), x_appelant: str = Header("inconnu")):
    resultat = controler(p) if verifier_cle(x_api_key) else "refusé : clé absente ou fausse"
    journaliser(x_appelant, p.montant, resultat)
    if resultat != "accepté":
        raise HTTPException(401 if "clé" in resultat else 403, resultat)
    return {"resultat": resultat}
