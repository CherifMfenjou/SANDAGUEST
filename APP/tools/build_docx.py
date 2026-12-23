#!/usr/bin/env python3
"""Génère le CdCFT au format Word à partir du fichier Markdown maître.

Le Markdown reste la source unique de vérité : il se relit et s'annote dans le
dépôt, et il produit un .docx mis en page pour la signature de la direction.

Usage : build_docx.py <source.md> <sortie.docx> [options]
        Les valeurs par défaut reproduisent la version 1.0 soumise à validation.
"""

import argparse
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

# --------------------------------------------------------------------------
# Charte graphique : gris / blanc / #1D4ED8, Ubuntu, sans or ni vert
# --------------------------------------------------------------------------
POLICE_TEXTE = "Ubuntu"
POLICE_TITRE = "Ubuntu"

BLEU_INSTITUTIONNEL = RGBColor(0x1D, 0x4E, 0xD8)
BLEU_SECONDAIRE = RGBColor(0x3B, 0x6E, 0xEA)
GRIS_TEXTE = RGBColor(0x1F, 0x29, 0x37)
GRIS_DISCRET = RGBColor(0x6B, 0x72, 0x80)
GRIS_TITRE = RGBColor(0x11, 0x18, 0x27)

# Encadrés : (fond, bordure, couleur du libellé, libellé)
ENCADRES = {
    "REGLE": ("E8EEFC", "1D4ED8", "1D4ED8", "RÈGLE DE GESTION"),
    "ATTENTION": ("F3F4F6", "6B7280", "111827", "POINT DE VIGILANCE"),
    "DECISION": ("E8EEFC", "1D4ED8", "1D4ED8", "DÉCISION ATTENDUE DE LA DIRECTION"),
    "INFO": ("F3F4F6", "D1D5DB", "6B7280", None),
}

ENTETE_TABLEAU = "1D4ED8"
LIGNE_ALTERNEE = "F3F4F6"
BORDURE_TABLEAU = "D1D5DB"

TITRE_DOCUMENT = "Cahier des Charges Fonctionnel et Technique - NSANDA-GEST"
ETABLISSEMENT = "COLLÈGE POLYVALENT BILINGUE NSANDAMOUN"

# Métadonnées de version, remplacées par la ligne de commande.
EDITION = {
    "version": "1.0",
    "version_detail": "1.0 - soumise à validation",
    "nature": "Document de cadrage et de validation contractuelle",
    "statut": "EN ATTENTE DE VALIDATION FORMELLE",
    "mention": "Document destiné à être relu, annoté et signé par la direction de l'établissement.",
}


# --------------------------------------------------------------------------
# Utilitaires XML
# --------------------------------------------------------------------------
def _element(tag, **attrs):
    el = OxmlElement(tag)
    for cle, valeur in attrs.items():
        el.set(qn("w:" + cle), valeur)
    return el


def ombrer(cellule_ou_paragraphe, couleur):
    pr = (
        cellule_ou_paragraphe._tc.get_or_add_tcPr()
        if hasattr(cellule_ou_paragraphe, "_tc")
        else cellule_ou_paragraphe._p.get_or_add_pPr()
    )
    pr.append(_element("w:shd", val="clear", color="auto", fill=couleur))


def bordures_tableau(table, couleur=BORDURE_TABLEAU, taille="4"):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for cote in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borders.append(_element(f"w:{cote}", val="single", sz=taille, space="0", color=couleur))
    tbl_pr.append(borders)


def repeter_entete(ligne):
    tr_pr = ligne._tr.get_or_add_trPr()
    tr_pr.append(_element("w:tblHeader", val="true"))


def interdire_coupure(ligne):
    tr_pr = ligne._tr.get_or_add_trPr()
    tr_pr.append(_element("w:cantSplit", val="true"))


def hauteur_ligne(ligne, cm):
    tr_pr = ligne._tr.get_or_add_trPr()
    tr_pr.append(_element("w:trHeight", val=str(int(cm * 567)), hRule="atLeast"))


def appliquer_police(run, police=None):
    police = police or POLICE_TEXTE
    run.font.name = police
    r_pr = run._element.get_or_add_rPr()
    r_fonts = r_pr.find(qn("w:rFonts"))
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.insert(0, r_fonts)
    for cle in ("ascii", "hAnsi", "cs", "eastAsia"):
        r_fonts.set(qn("w:" + cle), police)


def nettoyer(texte):
    if not texte:
        return texte
    return texte.replace("–", "-").replace("—", "-").replace("─", "-")


def champ(paragraphe, instruction):
    """Insère un champ Word (numéro de page, nombre total de pages…)."""
    run = paragraphe.add_run()
    run._r.append(_element("w:fldChar", fldCharType="begin"))
    texte = OxmlElement("w:instrText")
    texte.set(qn("xml:space"), "preserve")
    texte.text = instruction
    run._r.append(texte)
    run._r.append(_element("w:fldChar", fldCharType="end"))
    return run


# --------------------------------------------------------------------------
# Analyse du Markdown
# --------------------------------------------------------------------------
JETON_INLINE = re.compile(r"(\*\*.+?\*\*|\*[^*]+?\*|`[^`]+?`)")


def ecrire_inline(paragraphe, texte, taille=None, couleur=None, gras_global=False):
    for morceau in JETON_INLINE.split(texte):
        if not morceau:
            continue
        gras, italique, mono = gras_global, False, False
        if morceau.startswith("**") and morceau.endswith("**"):
            morceau, gras = morceau[2:-2], True
        elif morceau.startswith("*") and morceau.endswith("*"):
            morceau, italique = morceau[1:-1], True
        elif morceau.startswith("`") and morceau.endswith("`"):
            morceau, mono = morceau[1:-1], True
        run = paragraphe.add_run(nettoyer(morceau))
        run.bold = gras
        run.italic = italique
        appliquer_police(run, "Ubuntu Mono" if mono else POLICE_TEXTE)
        if taille:
            run.font.size = Pt(taille)
        if couleur:
            run.font.color.rgb = couleur
    return paragraphe


def lire_blocs(lignes):
    """Découpe le Markdown en blocs typés, dans l'ordre du document."""
    blocs, i = [], 0
    while i < len(lignes):
        ligne = lignes[i].rstrip("\n")
        nu = ligne.strip()

        if nu == "<!-- PAGE -->":
            blocs.append(("saut", None))
            i += 1
        elif nu == "<!-- ENCART -->":
            corps, i = [], i + 1
            while i < len(lignes) and lignes[i].strip() != "<!-- FIN ENCART -->":
                corps.append(lignes[i].rstrip("\n"))
                i += 1
            blocs.append(("encart", corps))
            i += 1
        elif nu.startswith("#"):
            niveau = len(nu) - len(nu.lstrip("#"))
            blocs.append(("titre", (niveau, nu[niveau:].strip())))
            i += 1
        elif nu.startswith(">"):
            corps = []
            while i < len(lignes) and lignes[i].strip().startswith(">"):
                corps.append(lignes[i].strip().lstrip(">").strip())
                i += 1
            blocs.append(("encadre", corps))
        elif nu.startswith("|"):
            corps = []
            while i < len(lignes) and lignes[i].strip().startswith("|"):
                corps.append(lignes[i].strip())
                i += 1
            blocs.append(("tableau", corps))
        elif re.match(r"^(-|\d+\.)\s", nu):
            corps = []
            while i < len(lignes) and re.match(r"^\s*(-|\d+\.)\s", lignes[i]):
                corps.append(lignes[i].rstrip("\n"))
                i += 1
            blocs.append(("liste", corps))
        elif nu == "---":
            blocs.append(("filet", None))
            i += 1
        elif nu == "":
            i += 1
        else:
            corps = []
            while i < len(lignes) and lignes[i].strip() and not re.match(
                r"^\s*(#|>|\||-\s|\d+\.\s|<!--|---\s*$)", lignes[i]
            ):
                corps.append(lignes[i].strip())
                i += 1
            blocs.append(("paragraphe", " ".join(corps)))
    return blocs


# --------------------------------------------------------------------------
# Rendu
# --------------------------------------------------------------------------
def appliquer_police_style(style, police):
    style.font.name = police
    r_pr = style.element.get_or_add_rPr()
    r_fonts = r_pr.find(qn("w:rFonts"))
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.insert(0, r_fonts)
    for cle in ("ascii", "hAnsi", "cs", "eastAsia"):
        r_fonts.set(qn("w:" + cle), police)


def configurer_styles(doc):
    normal = doc.styles["Normal"]
    appliquer_police_style(normal, POLICE_TEXTE)
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = GRIS_TEXTE
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.12

    tailles = {1: 18, 2: 14, 3: 12, 4: 11}
    couleurs = {1: BLEU_INSTITUTIONNEL, 2: BLEU_INSTITUTIONNEL, 3: BLEU_SECONDAIRE, 4: BLEU_SECONDAIRE}
    for niveau in (1, 2, 3, 4):
        style = doc.styles[f"Heading {niveau}"]
        appliquer_police_style(style, POLICE_TITRE)
        style.font.size = Pt(tailles[niveau])
        style.font.bold = niveau <= 2
        style.font.italic = niveau == 4
        style.font.color.rgb = couleurs[niveau]
        style.paragraph_format.space_before = Pt(18 if niveau == 1 else 12)
        style.paragraph_format.space_after = Pt(8 if niveau == 1 else 4)
        style.paragraph_format.keep_with_next = True


def mise_en_page(section):
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.0)
    section.header_distance = Cm(1.1)
    section.footer_distance = Cm(1.1)


def entete_et_pied(section):
    entete = section.header.paragraphs[0]
    entete.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = entete.add_run(ETABLISSEMENT)
    run.font.size = Pt(8)
    appliquer_police(run, POLICE_TITRE)
    run.font.color.rgb = GRIS_DISCRET

    pied = section.footer.paragraphs[0]
    pied.alignment = WD_ALIGN_PARAGRAPH.CENTER
    gauche = pied.add_run(f"{TITRE_DOCUMENT}  -  Version {EDITION['version']}  -  Page ")
    gauche.font.size = Pt(8)
    appliquer_police(gauche)
    gauche.font.color.rgb = GRIS_DISCRET
    numero = champ(pied, "PAGE")
    numero.font.size = Pt(8)
    appliquer_police(numero)
    milieu = pied.add_run(" sur ")
    milieu.font.size = Pt(8)
    appliquer_police(milieu)
    milieu.font.color.rgb = GRIS_DISCRET
    total = champ(pied, "NUMPAGES")
    total.font.size = Pt(8)
    appliquer_police(total)


def sans_bordure(table):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for cote in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borders.append(_element(f"w:{cote}", val="nil", sz="0", space="0", color="auto"))
    tbl_pr.append(borders)


def barre_bleue(doc, hauteur_cm=0.08):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    sans_bordure(table)
    ligne = table.rows[0]
    hauteur_ligne(ligne, hauteur_cm)
    cellule = ligne.cells[0]
    cellule.width = Cm(16.8)
    ombrer(cellule, "1D4ED8")
    cellule.paragraphs[0].paragraph_format.space_before = Pt(0)
    cellule.paragraphs[0].paragraph_format.space_after = Pt(0)
    espace = doc.add_paragraph()
    espace.paragraph_format.space_before = Pt(0)
    espace.paragraph_format.space_after = Pt(8)


def page_de_garde(doc):
    def bloc(texte, taille, couleur, gras=False, espace_avant=0, espace_apres=6, police=POLICE_TITRE,
             majuscule=False, italique=False, alignement=WD_ALIGN_PARAGRAPH.CENTER):
        p = doc.add_paragraph()
        p.alignment = alignement
        p.paragraph_format.space_before = Pt(espace_avant)
        p.paragraph_format.space_after = Pt(espace_apres)
        run = p.add_run(nettoyer(texte.upper() if majuscule else texte))
        run.font.size = Pt(taille)
        appliquer_police(run, police)
        run.font.bold = gras
        run.font.italic = italique
        run.font.color.rgb = couleur
        return p

    bandeau = doc.add_table(rows=1, cols=2)
    bandeau.alignment = WD_TABLE_ALIGNMENT.CENTER
    sans_bordure(bandeau)
    gauche, droite = bandeau.rows[0].cells
    gauche.width, droite.width = Cm(8.4), Cm(8.4)
    for cellule, lignes, alignement in (
        (gauche, (
            "RÉPUBLIQUE DU CAMEROUN",
            "Paix - Travail - Patrie",
            "MINISTÈRE DES ENSEIGNEMENTS SECONDAIRES",
        ), WD_ALIGN_PARAGRAPH.LEFT),
        (droite, (
            "REPUBLIC OF CAMEROON",
            "Peace - Work - Fatherland",
            "MINISTRY OF SECONDARY EDUCATION",
        ), WD_ALIGN_PARAGRAPH.RIGHT),
    ):
        premier = True
        for index, ligne in enumerate(lignes):
            paragraphe = cellule.paragraphs[0] if premier else cellule.add_paragraph()
            premier = False
            paragraphe.alignment = alignement
            paragraphe.paragraph_format.space_after = Pt(1)
            run = paragraphe.add_run(ligne)
            appliquer_police(run)
            run.font.size = Pt(8)
            run.font.italic = index == 1
            run.font.color.rgb = GRIS_DISCRET

    barre_bleue(doc)

    bloc(ETABLISSEMENT, 15, BLEU_INSTITUTIONNEL, gras=True, espace_avant=18, espace_apres=2)
    bloc("Nsandamoun / Njikpara - Arrondissement de Magba - Département du Noun", 9.5, GRIS_DISCRET,
         espace_apres=2)
    bloc("Excellence - Discipline - Réussite", 10, BLEU_SECONDAIRE, italique=True, espace_apres=28)

    bloc("Cahier des Charges", 28, BLEU_INSTITUTIONNEL, gras=True, espace_apres=0)
    bloc("Fonctionnel et Technique", 28, BLEU_INSTITUTIONNEL, gras=True, espace_apres=14)
    bloc("Progiciel de gestion intégrée scolaire", 13, GRIS_TEXTE, espace_apres=2)
    bloc("NSANDA-GEST", 20, BLEU_INSTITUTIONNEL, gras=True, espace_apres=28)

    table = doc.add_table(rows=0, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    bordures_tableau(table, couleur="D1D5DB")
    for libelle, valeur in (
        ("Version du document", EDITION["version_detail"]),
        ("Nature", EDITION["nature"]),
        ("Destinataire", "Monsieur le Promoteur - Monsieur le Principal"),
        ("Statut", EDITION["statut"]),
    ):
        ligne = table.add_row()
        ligne.cells[0].width, ligne.cells[1].width = Cm(5.0), Cm(10.5)
        p0 = ligne.cells[0].paragraphs[0]
        r0 = p0.add_run(nettoyer(libelle))
        r0.bold = True
        r0.font.size = Pt(9.5)
        appliquer_police(r0)
        r0.font.color.rgb = BLEU_INSTITUTIONNEL
        p1 = ligne.cells[1].paragraphs[0]
        r1 = p1.add_run(nettoyer(valeur))
        r1.font.size = Pt(9.5)
        appliquer_police(r1)
        ombrer(ligne.cells[0], "F3F4F6")

    bloc(EDITION["mention"], 9.5, GRIS_DISCRET, italique=True, espace_avant=30, police=POLICE_TEXTE)


def sommaire(doc, titres, niveau_max=2):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    p = doc.add_paragraph()
    run = p.add_run("Sommaire")
    appliquer_police(run, POLICE_TITRE)
    run.font.size = Pt(18)
    run.bold = True
    run.font.color.rgb = BLEU_INSTITUTIONNEL
    p.paragraph_format.space_after = Pt(14)

    for niveau, texte in titres:
        if niveau > niveau_max:
            continue
        entree = doc.add_paragraph()
        entree.paragraph_format.space_after = Pt(2 if niveau == 2 else 5)
        entree.paragraph_format.left_indent = Cm(0.9 if niveau == 2 else 0)
        run = entree.add_run(nettoyer(texte))
        run.font.size = Pt(11 if niveau == 1 else 10)
        run.bold = niveau == 1
        appliquer_police(run, POLICE_TITRE if niveau == 1 else POLICE_TEXTE)
        run.font.color.rgb = BLEU_INSTITUTIONNEL if niveau == 1 else GRIS_TEXTE


def rendre_encadre(doc, corps):
    texte = " ".join(l for l in corps if l).strip()
    genre = "INFO"
    for cle in ("REGLE", "ATTENTION", "DECISION"):
        if texte.startswith(f"[{cle}]"):
            genre = cle
            texte = texte[len(cle) + 2:].strip()
            break
    fond, bordure, couleur_titre, libelle = ENCADRES[genre]

    table = doc.add_table(rows=1, cols=1)
    bordures_tableau(table, couleur=bordure, taille="8")
    cellule = table.rows[0].cells[0]
    cellule.width = Cm(16.8)
    ombrer(cellule, fond)
    for cote, marge in (("top", 140), ("bottom", 140), ("left", 160), ("right", 160)):
        cellule._tc.get_or_add_tcPr().append(_element(f"w:{cote}", w=str(marge), type="dxa"))

    premier = cellule.paragraphs[0]
    if libelle:
        marque = premier.add_run(libelle + "  ")
        marque.bold = True
        marque.font.size = Pt(8)
        appliquer_police(marque)
        marque.font.color.rgb = RGBColor.from_string(couleur_titre)
        premier.add_run("\n")

    segments = [s.strip() for s in texte.split("  ") if s.strip()] or [texte]
    cible = premier
    for index, segment in enumerate(segments):
        if index:
            cible = cellule.add_paragraph()
        cible.paragraph_format.space_after = Pt(3)
        ecrire_inline(cible, segment, taille=10)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


LARGEUR_UTILE_CM = 16.8


def calculer_largeurs(lignes, colonnes, largeur_totale=LARGEUR_UTILE_CM, mini=1.15):
    """Répartit la largeur entre les colonnes en fonction de leur contenu.

    Word et LibreOffice donnent des résultats différents en mode automatique :
    on impose donc des largeurs calculées, identiques dans les deux formats.
    L'exposant amortit l'écart entre une colonne « Nº » et une colonne de
    commentaire, sinon la première resterait inutilement large.
    """
    brut = []
    for j in range(colonnes):
        textes = [re.sub(r"[*`]", "", l[j]) for l in lignes]
        longueur = max((len(t) for t in textes), default=1)
        mot = max((len(m) for t in textes for m in t.split()), default=1)
        brut.append(max(longueur, mot * 1.6, 3) ** 0.62)

    total = sum(brut)
    largeurs = [largeur_totale * v / total for v in brut]

    # Les colonnes trop étroites sont remontées au minimum, le reste est
    # redistribué au prorata sur celles qui disposent encore de marge.
    for _ in range(colonnes):
        deficit = sum(mini - l for l in largeurs if l < mini)
        if deficit <= 0.001:
            break
        ajustables = [i for i, l in enumerate(largeurs) if l > mini]
        if not ajustables:
            break
        reserve = sum(largeurs[i] - mini for i in ajustables)
        largeurs = [
            mini if l < mini else l - (l - mini) / reserve * deficit if i in ajustables else l
            for i, l in enumerate(largeurs)
        ]
    return [Cm(round(l, 2)) for l in largeurs]


def rendre_tableau(doc, corps):
    # Une ligne de séparation Markdown contient au moins un tiret : sans cette
    # précision, une ligne de formulaire vide « | | | » serait prise pour un
    # séparateur et disparaîtrait des pages de signature.
    separateur = re.compile(r"^\|[\s:\-|]*-[\s:\-|]*\|$")
    lignes = [
        [c.strip() for c in l.strip().strip("|").split("|")]
        for l in corps
        if not separateur.match(l.strip())
    ]
    if not lignes:
        return
    colonnes = max(len(l) for l in lignes)
    lignes = [l + [""] * (colonnes - len(l)) for l in lignes]

    # Un en-tête entièrement vide n'est qu'une contrainte de syntaxe Markdown :
    # on ne l'imprime pas en bandeau bleu.
    avec_entete = any(lignes[0])
    if not avec_entete:
        lignes = lignes[1:]
        if not lignes:
            return

    table = doc.add_table(rows=0, cols=colonnes)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    bordures_tableau(table)
    table._tbl.tblPr.append(_element("w:tblLayout", type="fixed"))
    largeurs = calculer_largeurs(lignes, colonnes)
    for colonne, largeur in zip(table.columns, largeurs):
        colonne.width = largeur

    for index, valeurs in enumerate(lignes):
        ligne = table.add_row()
        interdire_coupure(ligne)
        entete = avec_entete and index == 0
        if entete:
            repeter_entete(ligne)
        elif all(not v for v in valeurs):
            hauteur_ligne(ligne, 0.95)
        for cellule, valeur, largeur in zip(ligne.cells, valeurs, largeurs):
            cellule.width = largeur
            paragraphe = cellule.paragraphs[0]
            paragraphe.paragraph_format.space_before = Pt(2)
            paragraphe.paragraph_format.space_after = Pt(2)
            if entete:
                ombrer(cellule, ENTETE_TABLEAU)
                ecrire_inline(paragraphe, valeur, taille=9, couleur=RGBColor(0xFF, 0xFF, 0xFF),
                              gras_global=True)
            elif set(valeur.strip()) == {"☐"}:
                # Case à cocher d'un formulaire : agrandie et centrée pour
                # rester confortable à remplir au stylo.
                if index % 2 == 0:
                    ombrer(cellule, LIGNE_ALTERNEE)
                paragraphe.alignment = WD_ALIGN_PARAGRAPH.CENTER
                case = paragraphe.add_run(valeur.strip())
                case.font.size = Pt(14)
                appliquer_police(case)
                case.font.color.rgb = BLEU_INSTITUTIONNEL
            else:
                if index % 2 == 0:
                    ombrer(cellule, LIGNE_ALTERNEE)
                ecrire_inline(paragraphe, valeur or " ", taille=9)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def rendre_liste(doc, corps):
    for ligne in corps:
        nu = ligne.strip()
        numerote = bool(re.match(r"^\d+\.\s", nu))
        contenu = re.sub(r"^(-|\d+\.)\s+", "", nu)
        paragraphe = doc.add_paragraph(style="List Number" if numerote else "List Bullet")
        paragraphe.paragraph_format.space_after = Pt(3)
        paragraphe.paragraph_format.left_indent = Cm(0.8)
        ecrire_inline(paragraphe, contenu)


def rendre_encart(doc, corps):
    table = doc.add_table(rows=1, cols=1)
    bordures_tableau(table, couleur="1D4ED8", taille="12")
    cellule = table.rows[0].cells[0]
    ombrer(cellule, "F9FAFB")
    for cote in ("top", "bottom", "left", "right"):
        cellule._tc.get_or_add_tcPr().append(_element(f"w:{cote}", w="280", type="dxa"))

    premier = True
    for bloc, contenu in lire_blocs(corps):
        if bloc != "paragraphe" or not contenu:
            continue
        paragraphe = cellule.paragraphs[0] if premier else cellule.add_paragraph()
        premier = False
        centre = contenu.startswith("**") and contenu.endswith("**") and len(contenu) < 90
        paragraphe.alignment = WD_ALIGN_PARAGRAPH.CENTER if centre else WD_ALIGN_PARAGRAPH.JUSTIFY
        paragraphe.paragraph_format.space_after = Pt(8)
        ecrire_inline(paragraphe, contenu, taille=11 if centre else 10.5)
    doc.add_paragraph()


def construire(source, sortie, saut_par_chapitre=True, niveau_sommaire=2):
    lignes = open(source, encoding="utf-8").read().splitlines()
    blocs = lire_blocs(lignes)

    doc = Document()
    configurer_styles(doc)
    mise_en_page(doc.sections[0])
    page_de_garde(doc)
    sommaire(doc, [c for t, c in blocs if t == "titre"], niveau_sommaire)

    section = doc.add_section(WD_SECTION.NEW_PAGE)
    mise_en_page(section)
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    entete_et_pied(section)
    doc.sections[0].different_first_page_header_footer = True

    premier_titre = True
    for genre, contenu in blocs:
        if genre == "titre":
            niveau, texte = contenu
            titre = doc.add_heading(level=min(niveau, 4))
            if niveau == 1 and not premier_titre and saut_par_chapitre:
                titre.paragraph_format.page_break_before = True
            if niveau == 1:
                premier_titre = False
            ecrire_inline(titre, texte)
            for run in titre.runs:
                appliquer_police(run, POLICE_TITRE)
        elif genre == "paragraphe":
            paragraphe = doc.add_paragraph()
            paragraphe.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            ecrire_inline(paragraphe, contenu)
        elif genre == "tableau":
            rendre_tableau(doc, contenu)
        elif genre == "encadre":
            rendre_encadre(doc, contenu)
        elif genre == "liste":
            rendre_liste(doc, contenu)
        elif genre == "encart":
            rendre_encart(doc, contenu)
        elif genre == "saut":
            doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        elif genre == "filet":
            filet = doc.add_paragraph()
            filet.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = filet.add_run("- - -")
            appliquer_police(run)
            run.font.color.rgb = GRIS_DISCRET

    doc.save(sortie)
    titres = sum(1 for t, _ in blocs if t == "titre")
    tableaux = sum(1 for t, _ in blocs if t == "tableau")
    encadres = sum(1 for t, _ in blocs if t == "encadre")
    print(f"{sortie} : {titres} titres, {tableaux} tableaux, {encadres} encadrés")


if __name__ == "__main__":
    parseur = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parseur.add_argument("source")
    parseur.add_argument("sortie")
    parseur.add_argument("--version")
    parseur.add_argument("--version-detail")
    parseur.add_argument("--nature")
    parseur.add_argument("--statut")
    parseur.add_argument("--mention")
    parseur.add_argument("--sans-saut-par-chapitre", action="store_true",
                         help="enchaîner les chapitres ; seuls les marqueurs <!-- PAGE --> coupent la page")
    parseur.add_argument("--niveau-sommaire", type=int, default=2)
    args = parseur.parse_args()

    for cle in EDITION:
        valeur = getattr(args, cle)
        if valeur:
            EDITION[cle] = valeur
    construire(args.source, args.sortie, not args.sans_saut_par_chapitre, args.niveau_sommaire)
