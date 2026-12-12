"""Créer la fiche de conformité : le modèle vide, et la version remplie pour Atelier Varenne (entreprise fictive)."""
from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

RUBRIQUES = [
    ("1. Finalité", "À quoi sert l'agent ? Et à quoi ne sert-il pas ?",
     "Contrôler et rembourser les frais professionnels. Interdit : évaluer ou classer les salariés."),
    ("2. Données", "Quelles données personnelles ? Que masque-t-on ?",
     "Matricule, lieux, dates, repas et invités. Le nom du salarié et le RIB sont masqués."),
    ("3. Base légale", "Laquelle ? Qui la confirme ?",
     "Obligation légale (comptabilité) et intérêt légitime. À confirmer par la DPO."),
    ("4. Conservation", "Une durée par type de données",
     "Pièces comptables : 10 ans. Traces et mémoire : durée courte, fixée avec la DPO."),
    ("5. Sous-traitants", "Qui voit les données ?",
     "Voir le tableau de revue fournisseur : modèle, traces, base de données, hébergement."),
    ("6. Décisions et recours", "Qui décide ? Comment contester ?",
     "Un humain revoit tout refus contesté. Le salarié reçoit une explication. Journal d'audit."),
    ("7. AI Act", "Quel classement ?",
     "A priori hors haut risque : contrôle de frais, avec revue humaine. À valider par un juriste."),
    ("8. Sécurité et biais", "Quelles protections ? Quelles mesures ?",
     "Garde-fous, passerelle, jeu d'attaques à chaque version, taux de refus suivi par site."),
]


def creer(nom, remplie):
    document = Document()
    page = document.sections[0]
    page.page_width, page.page_height = Cm(21), Cm(29.7)
    page.left_margin = page.right_margin = Cm(1.5)
    page.top_margin = page.bottom_margin = Cm(1.5)
    document.styles["Normal"].font.name = "Calibri"
    document.styles["Normal"].font.size = Pt(13)
    titre = document.add_paragraph().add_run("Fiche de conformité")
    titre.bold, titre.font.size, titre.font.color.rgb = True, Pt(24), RGBColor(0x3B, 0x10, 0x48)
    document.add_paragraph("Projet : contrôle des notes de frais. Client : Atelier Varenne (fictif)." if remplie
                           else "Projet :                               Client :                               Date :")
    table = document.add_table(rows=0, cols=2, style="Table Grid")
    for nom_rubrique, question, reponse in RUBRIQUES:
        gauche, droite = table.add_row().cells
        gauche.width, droite.width = Cm(6), Cm(12)
        fond = OxmlElement("w:shd")
        for cle, valeur in (("val", "clear"), ("fill", "FFE3D1")):
            fond.set(qn(f"w:{cle}"), valeur)
        gauche._tc.get_or_add_tcPr().append(fond)
        gauche.paragraphs[0].add_run(nom_rubrique).bold = True
        texte = droite.paragraphs[0].add_run(reponse if remplie else question)
        texte.italic = not remplie
        if not remplie:
            texte.font.color.rgb = RGBColor(0x80, 0x80, 0x80)
        for case in (gauche, droite):
            case.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        table.rows[-1].height = Cm(1.9)
    document.save(f"../donnees/{nom}.docx")


if __name__ == "__main__":
    creer("modele_fiche_conformite", False)
    creer("fiche_conformite_atelier_varenne", True)
    print("2 fiches créées")
