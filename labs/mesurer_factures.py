"""Les 30 factures de référence. Exemple : uv run --env-file ../.env mesurer_factures.py"""
from concurrent.futures import ThreadPoolExecutor

from langchain_core.rate_limiters import InMemoryRateLimiter
from langchain_core.callbacks import get_usage_metadata_callback

from agent_factures import *

PRIX = {"gpt-6-luna": (0.10, 0.50), "gemma-4-26b-a4b-it": (0.068, 0.202)}  # dollars par million de tokens


def mesurer(numero):
    with get_usage_metadata_callback() as suivi:
        etat = juger(numero)
    cout = sum(u["input_tokens"] * p[0] + u["output_tokens"] * p[1]
               for nom, u in suivi.usage_metadata.items() for cle, p in PRIX.items() if cle in nom) / 1e6
    p = etat["proposition"]
    return {"facture": numero, "obtenue": p["decision"], "regles": ", ".join(p["regles"]), "humain": etat["humain"],
            "cout": cout, "motif": p["motif"]}


# Compte récent : 20 demandes par minute au plus
modele.rate_limiter = InMemoryRateLimiter(requests_per_second=0.3, max_bucket_size=1)


if __name__ == "__main__":
    fichier = Path("resultats_factures.csv")
    if not fichier.exists():  # déjà mesuré ? on relit les résultats, sans repayer
        with ThreadPoolExecutor(3) as places:
            lignes = list(places.map(mesurer, range(1, 31)))
        r = pd.read_csv(donnees / "factures_reference.csv").merge(pd.DataFrame(lignes), on="facture")
        r["juste"] = r["decision"] == r["obtenue"]
        r.to_csv(fichier, index=False)
    r = pd.read_csv(fichier)
    pieges = r[r["piege"].notna()]
    print(f"Décisions justes : {r['juste'].sum()} / 30")
    print(f"Pièges rattrapés : {pieges['juste'].sum()} / {len(pieges)}")
    print(f"Règle attendue citée : {sum(a in b for a, b in zip(r['regle'], r['regles']))} / 30")
    print(f"Coût moyen par facture : {r['cout'].mean():.5f} $")
    print(f"Factures à valider par un humain : {r['humain'].sum()} / 30")
    fausses = r.loc[~r["juste"], ["facture", "decision", "obtenue", "motif"]]
    print(fausses.to_string(index=False) if len(fausses) else "Aucune erreur sur ces 30 factures.")
