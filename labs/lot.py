"""Traiter un lot de dossiers en parallèle. Exemple : uv run --env-file ../.env lot.py 5"""
import asyncio
import sqlite3
import sys
import time
from pathlib import Path

from agent_jour2 import *

EN_PARALLELE = int(sys.argv[1])
BUDGET = 1.00  # en dollars, pour tout le lot

base = sqlite3.connect("lot.db")
base.execute("CREATE TABLE IF NOT EXISTS dossiers (numero TEXT PRIMARY KEY, statut TEXT, decision TEXT, cout REAL)")

modele = modele.model_copy(update={"max_retries": 0})
agent = create_agent(modele, tools=[lire_article, plafond_repas, chercher_doublons],
                     system_prompt=consigne, response_format=ProviderStrategy(Decision))


# 1. Le sémaphore : au maximum N dossiers en même temps
places = asyncio.Semaphore(EN_PARALLELE)


# 2. Le réessai : trois essais, avec une attente qui double
async def decider(texte):
    for essai in range(3):
        try:
            return await agent.ainvoke({"messages": [{"role": "user", "content": texte}]})
        except Exception as erreur:
            if essai == 2:
                raise
            attente = 2 ** (essai + 1)
            print(f"\nErreur {getattr(erreur, 'status_code', type(erreur).__name__)} : nouvel essai dans {attente} s")
            await asyncio.sleep(attente)


async def traiter(fichier, suivi):
    async with places:
        # 3. Le budget : on ne commence plus de dossier au-delà du plafond
        depense = base.execute("SELECT TOTAL(cout) FROM dossiers").fetchone()[0]
        if depense >= BUDGET:
            return
        try:
            sortie = await decider(fichier.read_text(encoding="utf8"))
            tokens = [m.usage_metadata for m in sortie["messages"] if getattr(m, "usage_metadata", None)]
            cout = sum(t["input_tokens"] * 0.10 + t["output_tokens"] * 0.50 for t in tokens) / 1e6
            resultat = ("terminé", sortie["structured_response"].decision, cout)
        except Exception:
            resultat = ("à reprendre", None, 0)
        base.execute("REPLACE INTO dossiers VALUES (?, ?, ?, ?)", (fichier.stem, *resultat))
        base.commit()
        suivi["faits"] += 1
        avance = suivi["faits"] * 40 // suivi["total"]
        print(f"\r{'█' * avance}{'░' * (40 - avance)} {suivi['faits']} / {suivi['total']}", end="", flush=True)


async def main():
    # 4. Le filtre : les dossiers terminés ne sont jamais refaits
    termines = {n for (n,) in base.execute("SELECT numero FROM dossiers WHERE statut = 'terminé'")}
    fichiers = [f for f in sorted(Path("../donnees/lot_mars").glob("*.json")) if f.stem not in termines]
    print(f"{len(fichiers)} dossiers à traiter, {EN_PARALLELE} en parallèle")
    suivi = {"faits": 0, "total": len(fichiers)}
    await asyncio.gather(*(traiter(f, suivi) for f in fichiers))


debut = time.time()
try:
    asyncio.run(main())
except KeyboardInterrupt:
    print("\nArrêté.")
    sys.exit()

duree = time.time() - debut
print(f"\n\nDurée : {duree // 60:.0f} min {duree % 60:.0f} s")
for statut, nombre, cout in base.execute("SELECT statut, COUNT(*), SUM(cout) FROM dossiers GROUP BY statut"):
    print(f"{statut} : {nombre} dossiers, {cout:.3f} $ au total, {cout / nombre:.5f} $ par dossier")
