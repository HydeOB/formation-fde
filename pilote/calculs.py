"""Les outils de calcul : du code, sans modèle. Les chiffres sont dans donnees/baremes.json."""

import json
from pathlib import Path

FICHIER = Path(__file__).parent.parent / "donnees" / "baremes.json"
BAREMES = json.loads(FICHIER.read_text(encoding="utf8"))


def plafond(categorie: str, ville: str) -> float:
    """Plafond d'un repas ou d'une nuit d'hôtel, selon la ville."""
    zone = "Paris" if ville == "Paris" else "province"
    return BAREMES["plafonds"][categorie][zone]


def indemnite_km(km_annee: float, chevaux: int) -> float:
    """Indemnité kilométrique pour une voiture, au centime près."""
    puissance = str(min(max(chevaux, 3), 7))  # 3 CV et moins, 7 CV et plus
    for limite, taux, fixe in BAREMES["kilometrique"][puissance]:
        if limite is None or km_annee <= limite:
            return round(km_annee * taux + fixe, 2)


def indemnite_repas(situation: str) -> float:
    """Montant maximum admis par l'URSSAF pour un repas."""
    return BAREMES["repas"][situation]


def tva_recuperable(categorie: str, tva: float, facture_entreprise: bool) -> float:
    """TVA que l'entreprise peut récupérer."""
    if not facture_entreprise:  # CGI, article 271 : il faut une facture
        return 0.0
    # Hôtel et transport : CGI, annexe II, article 206
    # Carburant : CGI, article 298
    return round(tva * BAREMES["tva_recuperable"][categorie], 2)
