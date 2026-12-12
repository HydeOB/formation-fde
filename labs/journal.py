"""Le journal d'audit : une ligne par décision, en ajout seulement."""
import hashlib
import sqlite3
from datetime import datetime

from agent_jour2 import consigne, donnees, modele

base = sqlite3.connect("journal.db")

# 1. La table : quoi, quand, sur quoi, quel article, quelle version, et qui
base.executescript("""
CREATE TABLE IF NOT EXISTS journal_decisions (
    dossier        TEXT,
    date           TEXT,
    decision       TEXT,
    motif          TEXT,
    articles       TEXT,
    empreinte      TEXT,   -- prouve que le dossier n'a pas changé
    version_agent  TEXT,
    modele         TEXT,
    validateur     TEXT
);

-- 2. Ajout seulement : ni modification, ni suppression
CREATE TRIGGER IF NOT EXISTS pas_de_modification BEFORE UPDATE ON journal_decisions
BEGIN SELECT RAISE(ABORT, 'Journal en ajout seulement : modification interdite'); END;

CREATE TRIGGER IF NOT EXISTS pas_de_suppression BEFORE DELETE ON journal_decisions
BEGIN SELECT RAISE(ABORT, 'Journal en ajout seulement : suppression interdite'); END;
""")


def empreinte(contenu):
    return hashlib.sha256(contenu).hexdigest()[:16]


# 3. L'enregistrement : tout est déjà dans l'état du graphe
def enregistrer_decision(etat):
    fichier = donnees / "dossiers" / f"dossier_{etat['numero']:02d}.json"
    ligne = (f"dossier-{etat['numero']}",
             datetime.now().isoformat(" ", "seconds"),
             etat["decision"],
             etat["proposition"]["motif"],
             etat["proposition"]["article"],
             empreinte(fichier.read_bytes()),
             "graphe-1, consigne " + empreinte(consigne.encode())[:8],
             modele.model_name,
             "manager" if etat.get("validation") else "aucun : sous le seuil")
    base.execute("INSERT INTO journal_decisions VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", ligne)
    base.commit()
