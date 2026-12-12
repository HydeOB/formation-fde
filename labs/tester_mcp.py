"""Tester le serveur MCP de Compta-AV, sans agent et sans modèle."""
import asyncio
import sys

from langchain_mcp_adapters.client import MultiServerMCPClient

# 1. L'adresse du serveur : ici, un programme Python à lancer sur cet ordinateur
COMPTA = {"compta-av": {"transport": "stdio", "command": sys.executable,
                        "args": ["../compta_av/serveur.py"]}}


def reponse(contenu):
    return contenu if isinstance(contenu, str) else contenu[0]["text"]


async def main():
    # 2. La liste des outils du serveur
    outils = {o.name: o for o in await MultiServerMCPClient(COMPTA).get_tools()}
    print("Outils :", ", ".join(outils), "\n")

    # 3. Deux essais : un fournisseur connu, puis celui du dossier 40
    for nom in ("Hôtel Garonne", "Lorraine Négoce Express"):
        print(nom, "->", reponse(await outils["chercher_fournisseur"].ainvoke({"recherche": nom})))


if __name__ == "__main__":
    asyncio.run(main())
