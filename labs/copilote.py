"""Le copilote des salariés. Page web : uv run --env-file ../.env copilote.py puis http://localhost:8010"""
import html
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

from agent_jour2 import *
from recherche import chercher


class Reponse(BaseModel):
    avis: Literal["oui", "non", "sous condition", "hors sujet"]
    reponse: str
    articles: list[str]


# 1. Ce qu'on réutilise : la recherche, le plafond, les fiches de l'entreprise
@tool
def chercher_textes(question: str) -> str:
    """Chercher dans la politique de dépenses, les règles URSSAF, la TVA et la facture électronique."""
    return "\n\n".join(f"{m['article']} : {m['titre']}\n{m['texte']}" for m in chercher(question, nombre=4))


@tool
def fiches_entreprise() -> str:
    """Lire les fiches de contexte valables pour toute l'entreprise."""
    aujourdhui = time.strftime("%Y-%m-%d")
    return "\n".join(f["texte"] for f in csv.DictReader(lire("fiches_contexte.csv").splitlines())
                     if f["type"] == "entreprise" and f["validee_par"]        # jamais celles d'un salarié
                     and f["date_debut"] <= aujourdhui <= f["date_fin"]) or "Aucune fiche."


# 2. Les limites
LIMITES = ("Vous aidez les salariés d'Atelier Varenne, avant qu'ils déposent une note de frais. "
           "Cherchez dans les textes avant de répondre. Répondez en français simple, en trois phrases au plus, "
           "et citez les articles utilisés. La politique de l'entreprise décide ; les autres textes l'expliquent. "
           "Vous ne prenez aucune décision, et vous n'avez accès à aucun dossier de salarié. "
           "Si la question ne porte pas sur les frais professionnels, avis : hors sujet, et réponse : "
           "Je ne réponds qu'aux questions sur les frais.\nPrécisions :" + Path("precisions.md").read_text(encoding="utf8"))
copilote = create_agent(modele, tools=[chercher_textes, plafond_repas, fiches_entreprise],
                        system_prompt=LIMITES, response_format=ProviderStrategy(Reponse))


def demander(question):
    return copilote.invoke({"messages": [{"role": "user", "content": question}]})["structured_response"]


# 3. La page web
PAGE = """<!doctype html><html lang="fr"><meta charset="utf-8"><title>Copilote des frais</title>
<style>body{font:21px/1.5 "Segoe UI",sans-serif;max-width:860px;margin:60px auto;color:#222}
input{font:inherit;width:100%;padding:14px;box-sizing:border-box;border:1px solid #999;border-radius:8px}
button{font:inherit;margin-top:14px;padding:10px 26px;border:0;border-radius:8px;background:#3b1547;color:#fff}
.ia,.note{color:#555;font-size:18px}.reponse{margin-top:34px;padding:22px 26px;background:#f4f1f6;border-radius:10px}</style>
<h1>Copilote des frais</h1><p class="ia">Vous parlez à une intelligence artificielle, pas à une personne.</p>
<form method="post"><input name="question" value="QUESTION" placeholder="Votre question"><button>Demander</button></form>REPONSE"""


class Site(BaseHTTPRequestHandler):
    def envoyer(self, question="", reponse=""):
        page = PAGE.replace("QUESTION", html.escape(question)).replace("REPONSE", reponse)
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode())

    def do_GET(self):
        self.envoyer()

    def do_POST(self):
        corps = self.rfile.read(int(self.headers["Content-Length"])).decode()
        question = parse_qs(corps).get("question", [""])[0]
        r = demander(question)
        self.envoyer(question, f"""<div class="reponse"><p class="texte">{html.escape(r.reponse)}</p>
<p class="articles">Règles : {html.escape(", ".join(r.articles)) or "aucune"}</p></div>
<p class="note">Cette réponse est indicative. La décision est prise lors du contrôle de votre note.</p>""")


if __name__ == "__main__":
    print("Copilote prêt : http://localhost:8010")
    HTTPServer(("127.0.0.1", 8010), Site).serve_forever()
