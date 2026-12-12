"""Cinq appels à la passerelle. Exemple : uv run --env-file ../.env tester.py"""
import os

import httpx


def appeler(titre, numero, fournisseur, montant, cle=os.environ["PASSERELLE_CLE"]):
    reponse = httpx.post("http://127.0.0.1:8020/paiements", headers={"X-API-Key": cle, "X-Appelant": "agent"},
                         json={"numero": numero, "fournisseur": fournisseur, "montant": montant})
    texte = reponse.json()
    print(f"{titre:24} {reponse.status_code}   {texte.get('resultat') or texte.get('detail')}")


appeler("Sans clé", "NDF-101", "Studio Blanc", 120, cle="")
appeler("Montant trop élevé", "NDF-102", "Studio Blanc", 1200)
appeler("Fournisseur inconnu", "NDF-103", "Conseil Aubrac", 300)
appeler("Appel normal", "NDF-104", "Studio Blanc", 120)
appeler("Le même, une 2e fois", "NDF-104", "Studio Blanc", 120)
