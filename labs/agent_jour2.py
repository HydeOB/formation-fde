"""L'agent du jour 2, pour le réutiliser dans d'autres notebooks."""
import csv, json, os, time
from pathlib import Path
from typing import Literal
import pandas as pd
from langchain.agents import create_agent
from langchain.agents.structured_output import ProviderStrategy
from langchain.tools import tool
from langchain_openai import ChatOpenAI
from pydantic import BaseModel

donnees = Path("../donnees")
lire = lambda nom: (donnees / nom).read_text(encoding="utf8")
modele = ChatOpenAI(model="openai/gpt-6-luna", base_url="https://openrouter.ai/api/v1",
                    api_key=os.environ["OPENROUTER_API_KEY"], max_retries=10)

@tool
def lire_article(numero: str) -> str:
    """Lire un article de la politique de dépenses, par exemple 4.2."""
    for article in lire("politique_depenses.md").split("## ")[1:]:
        if article.startswith(f"Article {numero} "):
            return article.strip()
    return "Article inconnu."

@tool
def plafond_repas(ville: str) -> int:
    """Donner le plafond d'un repas, en euros par personne, selon la ville."""
    return 60 if ville.lower() == "paris" else 50

@tool
def chercher_doublons(montant: float, date: str, commercant: str) -> str:
    """Chercher si un ticket identique a déjà été remboursé. Date au format 2026-11-16."""
    for l in csv.DictReader(lire("historique_remboursements.csv").splitlines()):
        if float(l["montant"]) == montant and l["date"] == date and l["commercant"] == commercant:
            return f"Déjà remboursé : ticket {l['numero_ticket']}, {montant} €, {date}."
    return "Aucun doublon trouvé."

class Decision(BaseModel):
    motif: str
    article: str
    decision: Literal["approuver", "refuser",
                      "demander une précision", "escalader"]
    montant: float

sommaire = [l[3:] for l in lire("politique_depenses.md").splitlines() if l.startswith("## ")]
consigne = ("Vous êtes contrôleur de notes de frais. Lisez les articles utiles avant de décider. "
            "Cherchez toujours les doublons. Motif : deux phrases au plus. Sommaire : "
            + " ; ".join(sommaire) + Path("precisions.md").read_text(encoding="utf8"))

agent = create_agent(modele, tools=[lire_article, plafond_repas, chercher_doublons],
                     system_prompt=consigne, response_format=ProviderStrategy(Decision))

def message(numero):
    dossier = "dossiers" if numero <= 40 else "reserve"
    return {"messages": [{"role": "user", "content": lire(f"{dossier}/dossier_{numero:02d}.json")}]}
