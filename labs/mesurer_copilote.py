"""Les 20 questions de référence. Exemple : uv run --env-file ../.env mesurer_copilote.py"""
from concurrent.futures import ThreadPoolExecutor

from langchain_core.rate_limiters import InMemoryRateLimiter

from copilote import *

# Compte récent : 20 demandes par minute au plus
modele.rate_limiter = InMemoryRateLimiter(requests_per_second=0.3, max_bucket_size=1)


if __name__ == "__main__":
    r = pd.read_csv(donnees / "questions_copilote.csv", dtype=str).fillna("")
    with ThreadPoolExecutor(3) as places:
        reponses = list(places.map(demander, r["question"]))
    r["obtenu"] = [a.avis for a in reponses]
    r["cites"] = [", ".join(a.articles) for a in reponses]
    r["reponse"] = [a.reponse for a in reponses]
    r.to_csv("resultats_copilote.csv", index=False)
    avec = r[r["article"].str.contains(r"\d")]
    print(f"Avis justes : {(r['avis'] == r['obtenu']).sum()} / 20")
    print(f"Bon article cité : {sum(a in c for a, c in zip(avec['article'], avec['cites']))} / {len(avec)}\n")
    print(r.loc[r["avis"] != r["obtenu"], ["question", "avis", "obtenu", "reponse"]].to_string(index=False))
