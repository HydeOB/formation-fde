"""Les règles absolues du client : elles sont dans le code, pas dans la consigne."""

SEUIL_VALIDATION = 500  # euros, article 7.1


def appliquer_seuil(decision: str, total: float) -> str:
    """Au-dessus du seuil, un humain valide toujours."""
    if total > SEUIL_VALIDATION:
        return "escalader"
    return decision
