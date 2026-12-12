"""Créer 300 dossiers fictifs pour tester le volume, à partir des 40 dossiers de référence."""
import json
import random
import sys
from pathlib import Path

NOMBRE = int(sys.argv[1]) if len(sys.argv) > 1 else 300
random.seed(3)

modeles = [p.read_text(encoding="utf8") for p in sorted(Path("../donnees/dossiers").glob("*.json"))]
sortie = Path("../donnees/lot_mars")
sortie.mkdir(exist_ok=True)

for n in range(1, NOMBRE + 1):
    dossier = json.loads(random.choice(modeles).replace("2026-11-", "2026-03-"))
    numero = f"NDF-2026-03-{n:04d}"
    dossier["dossier"] = numero
    dossier["salarie"]["matricule"] = f"AV-{random.randint(100, 499)}"
    variation = random.uniform(0.85, 1.10)
    for depense in dossier["depenses"]:
        depense["montant"] = round(depense["montant"] * variation, 2)
    dossier["total"] = round(sum(d["montant"] for d in dossier["depenses"]), 2)
    (sortie / f"{numero}.json").write_text(json.dumps(dossier, ensure_ascii=False, indent=2), encoding="utf8")

print(f"{NOMBRE} dossiers créés dans donnees/lot_mars/")
