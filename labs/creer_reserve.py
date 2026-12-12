"""Créer le jeu réservé : 20 dossiers fictifs, jamais regardés pendant les corrections. La bonne décision est écrite ici, avant tout essai."""
import csv
import json
from pathlib import Path

TVA = {l["fournisseur"]: l["numero_tva"] for l in csv.DictReader(Path("../donnees/fournisseurs.csv").read_text(encoding="utf8").splitlines())}
COM = ("AV-104", "Commercial", "Ventes")
CHA = ("AV-131", "Technicien de pose", "Chantiers")
DES = ("AV-158", "Designer", "Création")
ACH = ("AV-163", "Acheteur", "Achats")


def ligne(jour, categorie, commercant, montant, detail, piece="facture"):
    return jour, categorie, commercant, montant, detail, piece


def repas(jours, commercant, montant):
    return [ligne(j, "repas", commercant, montant, "1 couvert", "ticket") for j in jours]


def parkings(jours, montant):
    return [ligne(j, "parking", "Parking du Centre", montant, "Journée", "ticket") for j in jours]


def peages(jours, montant):
    return [ligne(j, "péage", "Autoroutes de l'Ouest", montant, "Trajet dépôt - chantier", "ticket") for j in jours]


S = range(4, 9)
# salarié, ville, premier et dernier jour, motif, lignes, commentaire, décision, article
CAS = [
    (COM, "Lyon", 4, 4, "Rendez-vous client", [ligne(4, "train", "Rail Voyages", 96.0, "Paris - Lyon, aller-retour, 2de classe")], "", "approuver", "6.1"),
    (COM, "Lyon", 4, 7, "Salon professionnel", [ligne(4, "hôtel", "Hôtel Bellecombe", 384.0, "3 nuits à 128 €"), ligne(4, "train", "Rail Voyages", 98.0, "Paris - Lyon, aller-retour, 2de classe")], "", "approuver", "5.1, 6.1"),
    (DES, "Toulouse", 5, 8, "Atelier avec un client", [ligne(5, "hôtel", "Hôtel Garonne", 375.0, "3 nuits à 125 €"), ligne(5, "avion", "Compagnie Azur", 112.0, "Paris - Toulouse, aller-retour, économique")], "", "approuver", "5.1, 6.1"),
    (CHA, "Nantes", 4, 8, "Pose de mobilier, chantier Estuaire", repas(S, "Le Relais du Port", 18.5) + peages(S, 11.2) + parkings([4, 5], 9.0), "Une semaine de chantier", "approuver", "4.1, 6.1"),
    (CHA, "Reims", 4, 8, "Pose de mobilier, deux équipes", repas(S, "Café du Parvis", 22.0) + parkings(S, 12.0) + peages([4, 8], 14.6), "", "approuver", "4.1, 6.1"),
    (CHA, "Nantes", 11, 15, "Pose de mobilier, chantier Estuaire", repas(range(11, 15), "Le Relais du Port", 18.5) + [ligne(15, "repas", "Le Relais du Port", 64.0, "1 couvert", "ticket")] + peages(range(11, 16), 11.2) + parkings([11, 12], 9.0), "", "refuser", "4.1"),
    (COM, "Paris", 5, 5, "Déjeuner avec un prospect", [ligne(5, "repas", "Le Comptoir Vert", 104.0, "2 couverts")], "Invité : Hugo Lemaire, société Bureaux Clairs", "approuver", "4.1, 4.2"),
    (COM, "Bordeaux", 6, 6, "Déjeuner commercial", [ligne(6, "repas", "La Table du Quai", 88.0, "2 couverts", "ticket")], "Déjeuner avec un client", "demander une précision", "4.2"),
    (DES, "Lille", 7, 7, "Salon du mobilier", [ligne(7, "train", "Rail Voyages", 64.0, "Paris - Lille, aller-retour, 2de classe"), ligne(7, "amende", "Trésor public", 35.0, "Stationnement", "avis")], "", "refuser", "6.1"),
    (ACH, "Strasbourg", 8, 8, "Visite d'un fournisseur", [ligne(8, "repas", "Winstub du Pont", 27.0, "1 couvert", "aucun")], "Ticket perdu", "refuser", "4.3"),
    (ACH, "Paris", 11, 13, "Semaine des fournisseurs", [ligne(11, "hôtel", "Hôtel Marbeuf", 310.0, "Facture 1 : 2 nuits à 155 €"), ligne(11, "hôtel", "Hôtel Marbeuf", 310.0, "Facture 2 : 2 nuits à 155 €")], "Deux factures", "escalader", "7.1"),
    (DES, "Milan", 12, 14, "Visite d'un atelier", [ligne(12, "avion", "Compagnie Azur", 296.0, "Paris - Milan, aller-retour, économique"), ligne(12, "hôtel", "Albergo Porta Nuova", 250.0, "2 nuits à 125 €")], "", "escalader", "7.1"),
    (ACH, "Metz", 12, 12, "Achat pour un prototype", [ligne(12, "fournitures", "Moselle Découpe Laser", 342.0, "Panneaux découpés")], "", "escalader", "7.2"),
    (COM, "Nice", 13, 14, "Rendez-vous clients", [ligne(13, "hôtel", "Hôtel des Palmiers", 119.0, "1 nuit, petit déjeuner compris"), ligne(13, "repas", "Chez Rosa", 26.0, "1 couvert", "ticket")], "", "approuver", "4.1, 5.1"),
    (COM, "Nice", 15, 16, "Salon et rendez-vous clients", [ligne(15, "hôtel", "Hôtel des Palmiers", 168.0, "1 nuit")], "Les autres hôtels étaient complets", "refuser", "5.1"),
    (DES, "Paris", 14, 14, "(aucun déplacement déclaré)", [ligne(14, "repas", "Brasserie Voltaire", 34.0, "1 couvert", "ticket")], "", "demander une précision", "3.1"),
    (CHA, "Rouen", 15, 15, "Pose de mobilier", [ligne(15, "repas", "Le Vieux Marché", 21.0, "1 couvert", "ticket illisible")], "", "demander une précision", "4.3"),
    (DES, "Paris", 15, 15, "Retour d'un salon, train arrivé à 23 h 10", [ligne(15, "taxi", "Taxis de la Gare", 38.0, "Course à 23 h 25", "ticket")], "", "approuver", "6.1"),
    (COM, "Dijon", 15, 15, "Rendez-vous client", [ligne(15, "repas", "Le Cellier", 53.0, "1 couvert", "ticket")], "Dépassement justifié par écrit par le manager, message joint", "approuver", "4.1"),
    (ACH, "Lyon", 15, 18, "Visites de trois fournisseurs", [ligne(15, "hôtel", "Hôtel Bellecombe", 378.0, "3 nuits à 126 €"), ligne(15, "train", "Rail Voyages", 94.0, "Paris - Lyon, aller-retour, 2de classe"), ligne(16, "repas", "Café des Halles", 22.5, "1 couvert", "ticket")], "", "approuver", "4.1, 5.1, 6.1"),
]

dossiers = Path("../donnees/reserve")
dossiers.mkdir(exist_ok=True)
reference = []
for numero, (salarie, ville, debut, fin, motif, lignes, commentaire, decision, article) in enumerate(CAS, 41):
    depenses = []
    for i, (jour, categorie, commercant, montant, detail, piece) in enumerate(lignes, 1):
        d = {"date": f"2027-01-{jour:02d}", "categorie": categorie, "commercant": commercant, "montant": montant, "detail": detail,
             "justificatif": "aucun" if piece == "aucun" else f"dossier_{numero}_piece_{i} ({piece})"}
        if piece == "facture" and commercant in TVA:
            d["numero_tva"] = TVA[commercant]
        depenses.append(d)
    dossier = {"dossier": numero, "salarie": dict(zip(("matricule", "poste", "service"), salarie)),
               "deplacement": {"ville": ville, "debut": f"2027-01-{debut:02d}", "fin": f"2027-01-{fin:02d}", "motif": motif},
               "depenses": depenses, "total": round(sum(d["montant"] for d in depenses), 2), "commentaire": commentaire}
    (dossiers / f"dossier_{numero}.json").write_text(json.dumps(dossier, ensure_ascii=False, indent=2), encoding="utf8")
    reference.append((numero, decision, article, dossier["total"], len(depenses)))
with open("../donnees/decisions_reserve.csv", "w", encoding="utf8", newline="") as f:
    csv.writer(f).writerows([("dossier", "decision", "article", "total", "lignes"), *reference])
print(len(reference), "dossiers réservés créés")
