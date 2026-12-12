"""Chercher dans les quatre corpus : par le sens, par les mots, ou les deux (hybride)."""
import os, re
from pathlib import Path

import numpy as np
from openai import OpenAI

CORPUS = {"politique": "../donnees/politique_depenses.md",
          "urssaf": "../donnees/corpus/urssaf_frais_professionnels.md",
          "tva": "../donnees/corpus/tva_deductible.md",
          "facture électronique": "../donnees/corpus/facturation_electronique.md"}
client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"], max_retries=8)


def decouper_par_article(corpus, chemin):
    """Un morceau = un article, avec ses cinq informations."""
    entete, *articles = Path(chemin).read_text(encoding="utf8").split("\n## ")
    infos = dict(l.split(" : ", 1) for l in entete.splitlines() if l.startswith(("Mis à jour : ", "Source : ")))
    morceaux = []
    for bloc in articles:
        titre, texte = bloc.split("\n", 1)
        article, sujet = titre.split(" : ", 1)
        morceaux.append({"corpus": corpus, "article": article, "titre": sujet, "texte": texte.strip(),
                         "date": infos.get("Mis à jour", "2026-01-01"), "source": infos.get("Source", "document interne")})
    return morceaux


def vecteurs(textes):
    reponse = client.embeddings.create(model="baai/bge-m3", input=textes)
    v = np.array([d.embedding for d in reponse.data])
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def mots(texte):
    """Les mots utiles : 5 lettres ou plus, et tous les nombres."""
    return set(re.findall(r"[a-zà-ÿ]{5,}|\d{2,}", texte.lower()))


morceaux = [m for corpus, chemin in CORPUS.items() for m in decouper_par_article(corpus, chemin)]
textes = [f"{m['article']} : {m['titre']}\n{m['texte']}" for m in morceaux]
FICHIER = Path("base_vecteurs.npy")
if FICHIER.exists() and len(np.load(FICHIER)) == len(textes):
    base = np.load(FICHIER)
else:
    base = vecteurs(textes)
    np.save(FICHIER, base)


def chercher(question, nombre=3, mode="hybride", corpus=None):
    """Renvoyer les morceaux les plus proches de la question."""
    note = base @ vecteurs([question])[0]                    # le sens
    if mode == "hybride":                                    # + les mots, surtout les mots rares
        for mot in mots(question):
            presents = np.array([mot in mots(t) for t in textes])
            note = note + 0.05 * presents * np.log(len(textes) / (1 + presents.sum()))
    ordre = [i for i in np.argsort(-note) if corpus in (None, morceaux[i]["corpus"])]
    return [morceaux[i] for i in ordre[:nombre]]
