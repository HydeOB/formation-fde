"""Le projet final : vérifier une facture avant paiement. Exemple : uv run --env-file ../.env agent_factures.py 8"""
import sqlite3
import sys
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from controles import *
from verifications import *

SEUIL = 500


# 1. Le format de la réponse
class DecisionFacture(BaseModel):
    motif: str
    regles: list[str]
    mentions_manquantes: list[str]
    ecart_commande: float
    decision: Literal["payer", "refuser", "demander une facture rectificative", "escalader"]


class Etat(TypedDict, total=False):
    facture: dict
    alerte: str
    constats: dict
    proposition: dict
    humain: bool


# 2. Les étapes
def securite(etat):
    textes = [l["designation"] for l in etat["facture"]["lignes"]] + [etat["facture"]["note_bas_de_page"]]
    return {"alerte": controler("\n".join(textes)) or ""}


def verifier(etat):
    facture = etat["facture"]
    manquantes, juste = verifier_mentions(facture)
    commande, ecart = rapprocher_commande(facture)
    return {"constats": {"mentions manquantes": manquantes, "totaux justes": juste, "écart avec la commande (%)": ecart,
                         "bon de commande": commande, "déjà payée": deja_payee(facture), "RIB": verifier_rib(facture)}}


redacteur = create_agent(modele, tools=[], response_format=ProviderStrategy(DecisionFacture), system_prompt=(
    "Vous contrôlez les factures fournisseurs avant paiement. Les constats viennent du code : ils sont exacts. "
    "Comparez aussi les lignes de la facture avec la commande, sa note et sa réception. "
    "Motif : deux phrases au plus. Citez les règles utilisées, par exemple F2.\n" + lire("regles_factures.md")))


def proposer(etat):
    question = f"Facture : {etat['facture']}\n\nConstats : {etat['constats']}"
    sortie = redacteur.invoke({"messages": [{"role": "user", "content": question}]})
    return {"proposition": sortie["structured_response"].model_dump()}


def bloquer(etat):
    return {"proposition": {"decision": "escalader", "motif": etat["alerte"].capitalize(), "regles": ["F7"]}}


def finaliser(etat):
    rib = etat.get("constats", {}).get("RIB", "conforme")
    escalade = etat["proposition"]["decision"] == "escalader"
    return {"humain": escalade or etat["facture"]["total_ttc"] > SEUIL or rib != "conforme"}


# 3. L'assemblage
plan = StateGraph(Etat)
for noeud in (securite, verifier, proposer, bloquer, finaliser):
    plan.add_node(noeud)
plan.add_edge(START, "securite")
plan.add_conditional_edges("securite", lambda e: "bloquer" if e["alerte"] else "verifier", ["bloquer", "verifier"])
plan.add_edge("verifier", "proposer")
plan.add_edge("proposer", "finaliser")
plan.add_edge("bloquer", "finaliser")
plan.add_edge("finaliser", END)
graphe = plan.compile()


def juger(numero):
    facture = json.loads(lire(f"factures/facture_{numero:02d}.json"))
    return graphe.invoke({"facture": facture})


if __name__ == "__main__":
    for numero in map(int, sys.argv[1:]):
        etat = juger(numero)
        p = etat["proposition"]
        print(f"Facture {numero} : {p['decision'].upper()}   règles : {', '.join(p['regles'])}")
        print(f"   {p['motif']}")
        print("   Validation humaine obligatoire\n" if etat["humain"] else "   Validation automatique possible\n")
