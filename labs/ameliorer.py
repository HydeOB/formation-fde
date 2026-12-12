"""Version 4 contre version 3, trois fois chacune. Exemple : uv run --env-file ../.env ameliorer.py
Puis une seule fois, à la fin : uv run --env-file ../.env ameliorer.py reserve"""
from comparer_versions import *

BUDGET = 1.0  # dollars


# Correction 1 : une règle générale dans la consigne
EQUIPE = (" Un repas d'équipe, entre salariés de l'entreprise, n'est pas un repas d'affaires :"
          " il n'y a pas d'invité à nommer, et seul l'article 4.1 s'applique.")


# Correction 2 : un outil qui compare les numéros de TVA, dans le code
@tool
def verifier_tva(commercant: str, numero_tva: str) -> str:
    """Comparer le numéro de TVA d'une facture avec celui de la comptabilité. À utiliser pour chaque facture."""
    for l in csv.DictReader(lire("fournisseurs.csv").splitlines()):
        if l["fournisseur"].lower() == commercant.lower():
            return "Numéro de TVA conforme." if l["numero_tva"] == numero_tva else \
                "Numéro de TVA invalide : il est différent de celui de la comptabilité."
    return "Fournisseur absent de la base : rien à comparer."


async def agents():
    compta = await MultiServerMCPClient(COMPTA).get_tools()
    base = [lire_article, plafond_repas, chercher_doublons, chercher_textes, *compta]
    v3 = consigne + CITER + TEXTES + " Vérifiez chaque fournisseur dans la comptabilité."
    faire = lambda outils, texte: create_agent(modele, tools=outils, system_prompt=texte, response_format=ProviderStrategy(Avis))
    return {"v3": faire(base, v3), "v4": faire([*base, verifier_tva], v3 + EQUIPE)}


async def lancer(nom, agent, numeros, fichier):
    places, depense = asyncio.Semaphore(4), 0.0

    async def un(n):
        nonlocal depense
        if depense > BUDGET:
            return {"dossier": n, "obtenue": "budget dépassé"}
        ligne = await passer(agent, n, places)
        depense += ligne["cout"]
        return ligne

    pd.DataFrame(await asyncio.gather(*(un(n) for n in numeros))).to_csv(fichier, index=False)
    print(f"{nom} : {fichier}, {depense:.3f} $", flush=True)


async def main():
    reserve = "reserve" in sys.argv
    versions = await agents()
    for essai in ["reserve"] if reserve else [1, 2, 3]:
        for nom, agent in versions.items():
            fichier = Path(f"boucle_{nom}_{essai}.csv")
            if not fichier.exists():
                await lancer(nom, agent, range(41, 61) if reserve else range(1, 41), fichier)


if __name__ == "__main__":
    asyncio.run(main())
