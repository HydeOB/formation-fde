"""Écrire la page « Pourquoi cette décision ? ». Exemple : uv run pourquoi.py 17"""
import html
import re
import sqlite3
import sys
from pathlib import Path

PHRASES = {"approuver": "Votre dépense est remboursée.", "refuser": "Votre dépense n'est pas remboursée.",
           "demander une précision": "Il nous manque une information.", "escalader": "Votre manager doit donner son avis."}

base = sqlite3.connect("file:journal.db?mode=ro", uri=True)
base.row_factory = sqlite3.Row
d = base.execute("SELECT * FROM journal_decisions WHERE dossier = ? ORDER BY rowid DESC", (f"dossier-{sys.argv[1]}",)).fetchone()

politique = Path("../donnees/politique_depenses.md").read_text(encoding="utf8").split("## ")[1:]
cites = [a for a in politique if re.match(r"Article (\d\.\d)", a)[1] in re.findall(r"\d\.\d", d["articles"])]
regles = "".join(f"<h3>{html.escape(a.split(chr(10))[0])}</h3><p>{html.escape(' '.join(a.split(chr(10))[1:]))}</p>" for a in cites)

page = f"""<!doctype html><html lang="fr"><meta charset="utf-8"><title>Pourquoi cette décision ?</title>
<style>body{{font:18px/1.55 Segoe UI,Arial;max-width:860px;margin:48px auto;color:#222}} h1{{font-size:34px;margin:0}}
.phrase{{font-size:24px;font-weight:600;margin:6px 0 28px}} h2{{font-size:21px;margin:30px 0 6px}} h3{{font-size:18px;margin:14px 0 2px}}
p{{margin:0}} .fin{{margin-top:34px;padding-top:14px;border-top:1px solid #ccc;color:#555;font-size:16px}}</style>
<p>{d['dossier'].replace('-', ' ').capitalize()}</p><h1>Pourquoi cette décision ?</h1>
<p class="phrase">{PHRASES[d['decision']]}</p>
<h2>Le motif</h2><p>{html.escape(d['motif'])}</p>
<h2>Les règles appliquées</h2>{regles}
<h2>Vous n'êtes pas d'accord ?</h2><p>Répondez à votre comptable. Une personne relira votre dossier.</p>
<p class="fin">Décision du {d['date']}. Agent : {d['version_agent']}. Modèle : {d['modele']}. Validation humaine : {d['validateur']}.</p></html>"""
Path(f"pourquoi_{sys.argv[1]}.html").write_text(page, encoding="utf8")
print(f"Page créée : pourquoi_{sys.argv[1]}.html")
