"""Tests métier : les règles que Claire Morel ne veut jamais voir violées."""

from pilote.regles import appliquer_seuil


def test_plus_de_500_euros_jamais_approuve():
    assert appliquer_seuil("approuver", 620) == "escalader"


def test_500_euros_ou_moins_la_decision_reste():
    assert appliquer_seuil("approuver", 500) == "approuver"
