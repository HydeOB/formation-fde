"""Passer les 40 dossiers avec les trois versions. Exemple : uv run --env-file ../.env comparer_versions.py"""
import asyncio
import sys
from time import perf_counter

import recherche
from agent_jour2 import *
from tester_mcp import COMPTA, MultiServerMCPClient, reponse


class Avis(BaseModel):
    motif: str
    articles: list[str]
    decision: Literal["approuver", "refuser", "demander une précision", "escalader"]
    montant: float


@tool
def chercher_textes(requete: str, corpus: Literal["urssaf", "tva", "facture électronique"]) -> str:
    """Chercher dans les textes officiels. Décrire la dépense en quelques mots, par exemple : nuit d'hôtel."""
    return "\n\n".join(f"{m['article']} : {m['titre']}\n{m['texte']}" for m in recherche.chercher(requete, corpus=corpus))


CITER = " Dans articles, citez les numéros des articles qui justifient votre décision, et seulement ceux que vous avez lus."
TEXTES = (" Pour chaque type de dépense, cherchez aussi le texte officiel utile avec chercher_textes, dans le corpus urssaf pour les repas,"
          " dans le corpus tva pour l'hôtel et le transport. Ajoutez dans articles le numéro exact du texte officiel qui s'applique à chaque dépense, en plus des articles de la politique."
          " La politique décide du remboursement. Les textes officiels servent à la comptabilité.")


async def versions():
    compta = await MultiServerMCPClient(COMPTA).get_tools()
    base = [lire_article, plafond_repas, chercher_doublons]
    faire = lambda outils, texte: create_agent(modele, tools=outils, system_prompt=consigne + CITER + texte,
                                               response_format=ProviderStrategy(Avis))
    return {"v2-harnais": faire(base, ""),
            "v3-textes": faire([*base, chercher_textes], TEXTES),
            "v3-textes-mcp": faire([*base, chercher_textes, *compta], TEXTES + " Vérifiez chaque fournisseur dans la comptabilité.")}


async def passer(agent, numero, places):
    async with places:
        for essai in range(5):
            try:
                debut = perf_counter()
                sortie = await agent.ainvoke(message(numero))
                break
            except Exception as erreur:
                print("nouvel essai", numero, type(erreur).__name__)
                await asyncio.sleep(10 * (essai + 1))
        temps = perf_counter() - debut
    tokens = [m.usage_metadata for m in sortie["messages"] if getattr(m, "usage_metadata", None)]
    avis = sortie["structured_response"]
    lus = "\n".join(reponse(m.content) for m in sortie["messages"] if m.type == "tool")
    return {"dossier": numero, "obtenue": avis.decision, "motif": avis.motif, "articles": " ; ".join(avis.articles), "lus": lus,
            "outils": sum(m.type == "tool" for m in sortie["messages"]),
            "cout": sum(t["input_tokens"] * 0.10 + t["output_tokens"] * 0.50 for t in tokens) / 1e6, "temps": temps}


async def main():
    places = asyncio.Semaphore(4)
    for nom, agent in (await versions()).items():
        fichier = Path(f"resultats_{nom}.csv")
        if fichier.exists():
            continue
        lignes = await asyncio.gather(*(passer(agent, n, places) for n in range(1, 41)))
        pd.DataFrame(lignes).to_csv(fichier, index=False)
        print(nom, "terminé")


if __name__ == "__main__":
    asyncio.run(main())
