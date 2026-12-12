"""La couche de contexte : des fiches courtes, datées, validées par un humain."""
from agent_jour2 import *


# 1. Les fiches : trois filtres, dans le code
def fiches_valables(dossier):
    matricule = dossier["salarie"]["matricule"]
    dates = [d["date"] for d in dossier["depenses"]]
    fiches = csv.DictReader(lire("fiches_contexte.csv").splitlines())
    return [f for f in fiches
            if any(f["date_debut"] <= date <= f["date_fin"] for date in dates)   # valable ce jour-là
            and f["validee_par"]                                                 # validée par un humain
            and f["matricule"] in ("", matricule)]                               # pour tous, ou pour ce salarié


# 2. La mémoire par salarié : deux lignes, pas un dossier de surveillance
def historique_valide(matricule, jusqu_au):
    debut = (pd.Timestamp(jusqu_au) - pd.DateOffset(months=6)).strftime("%Y-%m-%d")
    notes = [l for l in csv.DictReader(lire("historique_remboursements.csv").splitlines())
             if l["matricule"] == matricule and debut <= l["date"] < jusqu_au]
    total = sum(float(l["montant"]) for l in notes)
    return f"Six derniers mois : {len(notes)} note(s) déjà remboursée(s), {total:.2f} € au total."


# 3. L'outil : il est créé pour un dossier, l'agent ne choisit pas le matricule
def outil_contexte(dossier):
    @tool
    def chercher_contexte() -> str:
        """Lire le contexte de l'entreprise et du salarié, utile pour ce dossier. À utiliser pour chaque dossier."""
        fiches = [f"Fiche de contexte : {f['texte']} (source : {f['source']})" for f in fiches_valables(dossier)]
        memoire = historique_valide(dossier["salarie"]["matricule"], dossier["depenses"][0]["date"])
        return "\n".join([*(fiches or ["Aucune fiche de contexte."]), memoire])
    return chercher_contexte


# 4. L'agent propose une fiche, un humain la valide
def proposer_fiche(texte, debut, fin):
    with open(donnees / "fiches_contexte.csv", "a", encoding="utf8", newline="") as f:
        csv.writer(f).writerow(["entreprise", "", texte, "Proposée par l'agent", debut, fin, ""])


CONTEXTE = (" Lisez aussi le contexte avec chercher_contexte. Une fiche de contexte peut remplacer une information qui manque,"
            " par exemple un déplacement déclaré. Elle ne change jamais un plafond. Si vous l'utilisez, dites-le dans le motif :"
            " « selon la fiche de contexte ».")


def creer_agent(dossier, avec_contexte=True):
    outils = [lire_article, plafond_repas, chercher_doublons]
    return create_agent(modele, tools=outils + ([outil_contexte(dossier)] if avec_contexte else []),
                        system_prompt=consigne + (CONTEXTE if avec_contexte else ""),
                        response_format=ProviderStrategy(Decision))
