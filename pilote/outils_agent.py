"""Les outils de calcul, présentés à l'agent."""

from langchain.tools import tool

from pilote import calculs

CONSIGNE_CALCUL = (
    "Ne calcule jamais un montant toi-même. "
    "Utilise toujours les outils de calcul."
)


@tool
def plafond(categorie: str, ville: str) -> float:
    """Donne le plafond d'un repas (« repas ») ou d'une nuit d'hôtel (« hotel »)."""
    return calculs.plafond(categorie, ville)


@tool
def indemnite_km(km_annee: float, chevaux: int) -> float:
    """Calcule l'indemnité kilométrique d'une voiture personnelle."""
    return calculs.indemnite_km(km_annee, chevaux)


@tool
def indemnite_repas(situation: str) -> float:
    """Donne le montant maximum admis par l'URSSAF pour un repas."""
    return calculs.indemnite_repas(situation)


@tool
def tva_recuperable(categorie: str, tva: float, facture_entreprise: bool) -> float:
    """Calcule la TVA récupérable. À utiliser pour chaque pièce qui affiche de la TVA."""
    return calculs.tva_recuperable(categorie, tva, facture_entreprise)


OUTILS_CALCUL = [plafond, indemnite_km, indemnite_repas, tva_recuperable]
