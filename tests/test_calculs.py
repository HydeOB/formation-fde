"""Tests des outils de calcul : le montant exact, au centime près."""

from pilote.calculs import indemnite_km, indemnite_repas, plafond, tva_recuperable


def test_plafond_repas_selon_la_ville():
    assert plafond("repas", "Paris") == 60
    assert plafond("repas", "Lyon") == 50


def test_240_km_avec_5_chevaux():
    assert indemnite_km(240, 5) == 152.64


def test_repas_au_restaurant_en_deplacement():
    assert indemnite_repas("restaurant en déplacement") == 21.40


def test_hotel_jamais_de_tva():
    assert tva_recuperable("hôtel", 11.80, facture_entreprise=True) == 0


def test_repas_simple_ticket_pas_de_tva():
    assert tva_recuperable("repas", 7.95, facture_entreprise=False) == 0


def test_repas_avec_facture():
    assert tva_recuperable("repas", 7.95, facture_entreprise=True) == 7.95
