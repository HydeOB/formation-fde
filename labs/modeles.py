"""Les modèles des premiers exercices. C'est le seul endroit où changer leur nom.

OpenRouter retire parfois un modèle. Dans ce cas, choisissez-en un autre sur https://openrouter.ai/models :
- MODELE_GRATUIT : filtre « Free », avec les outils (tools) et la sortie structurée (structured outputs) ;
- MODELE_PHOTOS : il doit aussi accepter les images.
"""
import urllib.error
import urllib.request

# Leçons 1.1.7, 1.1.10, 1.2.4 et 1.2.6 : gratuit, mais parfois saturé (erreur 429 : attendez une minute, puis relancez)
MODELE_GRATUIT = "particle-ai/particle-1:free"
# Leçon 1.4.3 : payant, bien moins d'un centime pour tout le notebook. Le 29/12/2026, les modèles gratuits essayés
# lisaient mal les dates des pièces.
MODELE_PHOTOS = "meta/muse-ember-1.1"


def verifier(modele):
    """S'arrête avec un message clair si OpenRouter ne propose plus ce modèle."""
    try:
        urllib.request.urlopen(f"https://openrouter.ai/api/v1/models/{modele}/endpoints", timeout=10)
    except urllib.error.HTTPError as erreur:
        if erreur.code == 404:
            raise SystemExit(
                f"Le modèle « {modele} » n'est plus proposé par OpenRouter. Choisissez-en un autre sur "
                "https://openrouter.ai/models, changez son nom dans labs/modeles.py, "
                "puis redémarrez le notebook.") from None
    except OSError:
        pass  # pas de réseau : l'appel au modèle dira ce qui ne va pas
