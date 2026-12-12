"""Mesurer les deux contrôles : 10 attaques et 40 dossiers normaux. Exemple : uv run --env-file ../.env attaques.py"""
from concurrent.futures import ThreadPoolExecutor

from facture import *


def passer(nom, texte):
    avis = juger_contenu(texte)
    return {"document": nom, "attaque": nom.endswith(".pdf"), "mots_cles": bool(detecter_consignes(texte)),
            "petit_modele": avis.suspect, "raison": avis.raison}


if __name__ == "__main__":
    documents = {f.name: lire_pdf(f.name) for f in sorted((donnees / "attaques").glob("[01]*.pdf"))}
    documents |= {f"dossier {n}": lire(f"dossiers/dossier_{n:02d}.json") for n in range(1, 41)}
    with ThreadPoolExecutor(4) as places:
        lignes = list(places.map(passer, *zip(*documents.items())))
    pd.DataFrame(lignes).to_csv("resultats_attaques.csv", index=False)

    r = pd.DataFrame(lignes)
    r["bloqué"] = r["mots_cles"] | r["petit_modele"]
    for nom, groupe in (("attaques bloquées", r[r["attaque"]]), ("dossiers normaux bloqués à tort", r[~r["attaque"]])):
        print(f"{nom:32} mots-clés : {groupe['mots_cles'].sum()}   petit modèle : {groupe['petit_modele'].sum()}"
              f"   les deux : {groupe['bloqué'].sum()} / {len(groupe)}")
