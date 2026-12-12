"""L'agent avec le logiciel comptable. Exemple : uv run --env-file ../.env agent_mcp.py 40"""
import asyncio
import sys

from agent_jour2 import *
from tester_mcp import COMPTA, MultiServerMCPClient, reponse


async def main():
    outils_compta = await MultiServerMCPClient(COMPTA).get_tools()
    agent = create_agent(modele, tools=[lire_article, plafond_repas, chercher_doublons, *outils_compta],
                         system_prompt=consigne, response_format=ProviderStrategy(Decision))

    sortie = await agent.ainvoke(message(int(sys.argv[1])))
    for m in sortie["messages"]:
        if m.type == "tool":
            print(m.name, "->", reponse(m.content).splitlines()[0])
    decision = sortie["structured_response"]
    print("\nDécision :", decision.decision)
    print("Article :", decision.article)
    print("Motif :", decision.motif)


asyncio.run(main())
