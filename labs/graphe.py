"""L'agent sous forme de graphe, avec une pause pour le manager au-dessus de 500 €."""
import sqlite3
from typing import TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from agent_jour2 import *

SEUIL = 500


# 1. L'état : ce que toutes les étapes partagent
class Etat(TypedDict, total=False):
    numero: int
    dossier: dict
    articles: str
    calculs: list[str]
    proposition: dict
    validation: dict
    decision: str


# 2. Les nœuds : une fonction par étape
def lire_dossier(etat):
    return {"dossier": json.loads(lire(f"dossiers/dossier_{etat['numero']:02d}.json"))}


def chercher(etat):
    utiles = {"repas": ["4.1", "4.2"], "hôtel": ["5.1"], "avion": ["6.1"], "train": ["6.1"], "taxi": ["6.1"]}
    numeros = {"3.1", "4.3"}.union(*(utiles.get(d["categorie"], []) for d in etat["dossier"]["depenses"]))
    return {"articles": "\n\n".join(lire_article.invoke(n) for n in sorted(numeros))}


def calculer(etat):
    doublons = [chercher_doublons.invoke({"montant": d["montant"], "date": d["date"], "commercant": d["commercant"]})
                for d in etat["dossier"]["depenses"]]
    return {"calculs": [f"Total : {etat['dossier']['total']} €", *doublons]}


def proposer(etat):
    question = (f"{etat['dossier']}\n\nArticles :\n{etat['articles']}\n\nCalculs : {etat['calculs']}\n\n"
                "Le seuil de 500 € est géré par le système : n'en tenez pas compte.")
    sortie = redacteur.invoke({"messages": [{"role": "user", "content": question}]})
    return {"proposition": sortie["structured_response"].model_dump()}


redacteur = create_agent(modele, tools=[], response_format=ProviderStrategy(Decision),
                         system_prompt="Vous êtes contrôleur de notes de frais. Motif : deux phrases au plus.")


# 3. La pause : le graphe s'arrête ici et attend la réponse du manager
def valider_manager(etat):
    return {"validation": interrupt(etat["proposition"])}


def finaliser(etat):
    validation = etat.get("validation")
    if validation is None or validation["reponse"] == "valider":
        return {"decision": etat["proposition"]["decision"]}
    return {"decision": f"refuser ({validation['motif']})"}


# 4. La condition : une ligne de code, pas le modèle
def au_dessus_du_seuil(etat):
    return "valider_manager" if etat["dossier"]["total"] > SEUIL else "finaliser"


# 5. L'assemblage, avec la sauvegarde dans une base locale
plan = StateGraph(Etat)
for noeud in (lire_dossier, chercher, calculer, proposer, valider_manager, finaliser):
    plan.add_node(noeud)
plan.add_edge(START, "lire_dossier")
plan.add_edge("lire_dossier", "chercher")
plan.add_edge("chercher", "calculer")
plan.add_edge("calculer", "proposer")
plan.add_conditional_edges("proposer", au_dessus_du_seuil, ["valider_manager", "finaliser"])
plan.add_edge("valider_manager", "finaliser")
plan.add_edge("finaliser", END)

graphe = plan.compile(checkpointer=SqliteSaver(sqlite3.connect("sauvegardes.db", check_same_thread=False)))


def suivre(entree, numero):
    """Faire avancer un dossier, et afficher chaque étape."""
    identifiant = {"configurable": {"thread_id": f"dossier-{numero}"}}
    for etape in graphe.stream(entree, identifiant, stream_mode="updates"):
        for nom, valeur in etape.items():
            if nom == "__interrupt__":
                p = valeur[0].value
                print(f"\nEN ATTENTE DU MANAGER   identifiant : dossier-{numero}")
                print(f"Proposition : {p['decision']}, {p['montant']:.2f} €\nMotif : {p['motif']}")
            else:
                print("Étape terminée :", nom)
    return graphe.get_state(identifiant).values
