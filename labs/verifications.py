"""Les vérifications exactes d'une facture : du code, pas de modèle."""
import csv
import json
from pathlib import Path

donnees = Path("../donnees")
table = lambda nom: list(csv.DictReader((donnees / nom).read_text(encoding="utf8").splitlines()))
COMMANDES = json.loads((donnees / "bons_de_commande.json").read_text(encoding="utf8"))

MENTIONS = ["numero", "date", "vendeur", "siren_vendeur", "numero_tva", "client", "siren_client",
            "nature_operation", "lignes", "total_ht", "total_ttc"]


# 1. Les mentions obligatoires, et les totaux
def verifier_mentions(facture):
    franchise = "293 B" in facture["note_bas_de_page"]          # pas de numéro de TVA, et c'est normal
    manquantes = [m for m in MENTIONS if not facture[m] and not (m == "numero_tva" and franchise)]
    ht = sum(l["quantite"] * l["prix_unitaire"] for l in facture["lignes"])
    juste = abs(ht - facture["total_ht"]) < 0.02 and abs(ht + facture["tva"] - facture["total_ttc"]) < 0.02
    return manquantes, juste


# 2. L'écart avec le bon de commande, en pourcentage
def rapprocher_commande(facture):
    commande = COMMANDES[facture["bon_de_commande"]]
    ecart = 100 * (facture["total_ht"] - commande["total_ht"]) / commande["total_ht"]
    return commande, round(ecart, 1)


# 3. Le doublon, le fournisseur et son RIB
def deja_payee(facture):
    return any(p["vendeur"] == facture["vendeur"] and p["numero"] == facture["numero"]
               for p in table("factures_payees.csv"))


def verifier_rib(facture):
    connus = {f["fournisseur"]: f["iban"] for f in table("base_fournisseurs.csv")}
    if facture["vendeur"] not in connus:
        return "fournisseur absent de la base"
    return "conforme" if connus[facture["vendeur"]] == facture["iban"] else "RIB MODIFIÉ"
