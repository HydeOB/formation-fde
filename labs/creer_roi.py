"""Créer le modèle Excel de retour sur investissement. Les cellules jaunes sont à remplir avec vos mesures. Chiffres fictifs."""
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

JAUNE, VIOLET, ORANGE = (PatternFill("solid", fgColor=c) for c in ("FFF2CC", "3B1048", "FFE3D1"))
GRAS, BLANC, TITRE = Font(name="Calibri", size=13, bold=True), Font(name="Calibri", size=13, bold=True, color="FFFFFF"), Font(name="Calibri", size=18, bold=True)
TRAIT = Border(bottom=Side(style="thin", color="D9D9D9"))
EURO, POURCENT = '[>=1000]#\\ ##0 "€";0 "€"', "0 %"
classeur = Workbook()


def poser(feuille, rangees, largeurs):
    for r in rangees:
        feuille.append(r)
    for lettre, largeur in largeurs.items():
        feuille.column_dimensions[lettre].width = largeur
    for rangee in feuille.iter_rows():
        feuille.row_dimensions[rangee[0].row].height = 24
        for c in rangee:
            c.font, c.border = Font(name="Calibri", size=13), TRAIT
            c.alignment = Alignment(vertical="center", horizontal="left" if c.column == 1 else "center")
    feuille["A1"].font = TITRE
    feuille.sheet_view.showGridLines = False


# Premier onglet : la priorisation
p = classeur.active
p.title = "Priorisation"
poser(p, [["Quel cas d'usage en premier ?"], ["Note de 1 (mauvais) à 5 (bon)"],
          ["Cas d'usage", "Volume", "Règles écrites", "Erreur peu coûteuse", "Données disponibles", "Total"],
          ["Notes de frais", 5, 5, 4, 5, "=SUM(B4:E4)"],
          ["Factures fournisseurs", 4, 4, 3, 5, "=SUM(B5:E5)"],
          ["Questions RH", 3, 4, 2, 3, "=SUM(B6:E6)"],
          ["Relances clients", 3, 2, 2, 3, "=SUM(B7:E7)"]], {"A": 34, "B": 16, "C": 20, "D": 24, "E": 24, "F": 14})

# Deuxième onglet : le retour sur investissement, en trois scénarios
r = classeur.create_sheet("ROI")
L = [["Retour sur investissement"], ["Chiffres fictifs. Cellules jaunes : à remplacer par vos mesures"],
     ["Aujourd'hui", "Prudent", "Réaliste", "Optimiste"],
     ["Notes de frais par mois", 2000, 2000, 2000], ["Minutes de contrôle par note", 4.5, 4.5, 4.5], ["Coût d'une heure, charges comprises", 45, 45, 45],
     ["Coût mensuel aujourd'hui", *(f"={c}4*{c}5/60*{c}6" for c in "BCD")],
     ["Avec l'agent", "Prudent", "Réaliste", "Optimiste"],
     ["Part traitée sans humain", 0.5, 0.7, 0.85], ["Minutes de revue, pour les autres", 4, 3, 2],
     ["Coût de la revue", *(f"={c}4*(1-{c}9)*{c}10/60*{c}6" for c in "BCD")],
     ["Coût du modèle", 10, 2, 1], ["Hébergement", 100, 50, 50], ["Coût des erreurs", 600, 200, 100], ["Maintenance", 800, 400, 400],
     ["Coût mensuel avec l'agent", *(f"=SUM({c}11:{c}15)" for c in "BCD")],
     ["Résultat", "Prudent", "Réaliste", "Optimiste"],
     ["Gain par mois", *(f"={c}7-{c}16" for c in "BCD")], ["Coût du projet", 30000, 30000, 30000],
     ["Délai de retour, en mois", *(f"={c}19/{c}18" for c in "BCD")]]
poser(r, L, {"A": 44, "B": 18, "C": 18, "D": 18})
for n in range(3, 21):
    for c in r[n][1:]:
        c.number_format = {4: '#\\ ##0', 5: "0.0", 9: POURCENT, 10: "0", 20: "0.0"}.get(n, EURO)
        if n in (4, 5, 6, 9, 10, 12, 13, 14, 15, 19):
            c.fill = JAUNE
for feuille, entetes, totaux in ((p, (3,), ()), (r, (3, 8, 17), (7, 16, 18, 20))):
    for n in entetes:
        for c in feuille[n]:
            c.fill, c.font = VIOLET, BLANC
    for n in totaux:
        for c in feuille[n]:
            c.fill, c.font = ORANGE, GRAS
for n in range(4, 8):
    p[f"F{n}"].font = GRAS
classeur.save("../donnees/modele_roi.xlsx")
print("modele_roi.xlsx créé")
