"""Le serveur MCP du logiciel comptable fictif Compta-AV. Lecture seule."""
import sqlite3
from pathlib import Path

from mcp.server.fastmcp import FastMCP

serveur = FastMCP("compta-av", log_level="WARNING")
base = sqlite3.connect(f"file:{(Path(__file__).parent / 'compta_av.db').as_posix()}?mode=ro", uri=True, check_same_thread=False)


@serveur.tool()
def chercher_fournisseur(recherche: str) -> str:
    """Vérifier si un fournisseur existe dans la comptabilité.
    Reçoit un nom ou un numéro de TVA. À utiliser pour chaque facture."""
    ligne = base.execute("SELECT nom, numero_tva FROM fournisseurs WHERE nom LIKE ? OR numero_tva = ?",
                         (f"%{recherche}%", recherche)).fetchone()
    return f"{ligne[0]}, TVA {ligne[1]}" if ligne else "Fournisseur introuvable."


@serveur.tool()
def centre_de_cout(service: str) -> str:
    """Donner le centre de coût d'un service, par exemple Ventes ou Achats."""
    ligne = base.execute("SELECT code FROM centres_de_cout WHERE service = ?", (service,)).fetchone()
    return ligne[0] if ligne else "Service inconnu."


@serveur.tool()
def historique_notes(matricule: str) -> str:
    """Donner les notes de frais déjà remboursées d'un salarié, par matricule, par exemple AV-104."""
    lignes = base.execute("SELECT date, commercant, montant FROM notes WHERE matricule = ?", (matricule,)).fetchall()
    return "\n".join(f"{d} : {c}, {m} €" for d, c, m in lignes) or "Aucune note."


if __name__ == "__main__":
    serveur.run()
