"""Les 40 dossiers, sans et avec le contexte. Exemple : uv run --env-file ../.env mesurer_contexte.py"""
import asyncio

from contexte import *

reference = pd.read_csv(donnees / "decisions_reference.csv").set_index("dossier")["decision"]
reference[37] = "approuver"  # avec la fiche du salon de Versailles, Claire Morel approuve


async def juger(numero, avec, places):
    dossier = json.loads(lire(f"dossiers/dossier_{numero:02d}.json"))
    async with places:
        for essai in range(5):
            try:
                sortie = await creer_agent(dossier, avec).ainvoke(message(numero))
                return sortie["structured_response"].decision
            except Exception as erreur:
                print("nouvel essai", numero, type(erreur).__name__)
                await asyncio.sleep(10 * (essai + 1))


async def main():
    for nom, avec in (("sans_contexte", False), ("avec_contexte", True)):
        fichier = Path(f"mesure_{nom}.csv")
        if not fichier.exists():
            places = asyncio.Semaphore(4)
            decisions = await asyncio.gather(*(juger(n, avec, places) for n in range(1, 41)))
            pd.DataFrame({"dossier": range(1, 41), "obtenue": decisions}).to_csv(fichier, index=False)
        obtenue = pd.read_csv(fichier).set_index("dossier")["obtenue"]
        fausses = obtenue.index[obtenue != reference].tolist()
        print(f"{nom:14} décisions justes : {(obtenue == reference).sum()} / 40   "
              f"demandes de précision : {(obtenue == 'demander une précision').sum()}   erreurs : {fausses}")


asyncio.run(main())
