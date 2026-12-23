#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Générateur du Classeur Scolaire Annuel Complet (Séquences 1 à 6, Trimestres 1 à 3, et Bilan Annuel)
Établissement : CES DE BILANGA-KOMBÉ
Classe : 4ème (4e Espagnol) — Année Scolaire 2026 - 2027
Conforme aux normes officielles du MINESEC (Cameroun)
"""

import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference
from openpyxl.drawing.image import Image as OpenpyxlImage

def create_annual_school_workbook(filepath="Gestion_Notes_4eme_CES_Bilanga_Kombe.xlsx"):
    wb = openpyxl.Workbook()

    # --- STYLES GRAPHIQUES ---
    font_main_title = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
    font_sub_title = Font(name="Calibri", size=10, italic=True, color="E2E8F0")
    font_section_header = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    font_col_header = Font(name="Calibri", size=9, bold=True, color="1A202C")
    font_bold = Font(name="Calibri", size=9, bold=True)
    font_score = Font(name="Calibri", size=10, bold=True, color="1A365D")
    font_small = Font(name="Calibri", size=8, italic=True, color="4A5568")

    fill_navy = PatternFill(start_color="1A365D", end_color="1A365D", fill_type="solid")
    fill_blue_g1 = PatternFill(start_color="2B6CB0", end_color="2B6CB0", fill_type="solid")
    fill_teal_g2 = PatternFill(start_color="2C7A7B", end_color="2C7A7B", fill_type="solid")
    fill_purple_g3 = PatternFill(start_color="553C9A", end_color="553C9A", fill_type="solid")
    fill_gray_opt = PatternFill(start_color="4A5568", end_color="4A5568", fill_type="solid")
    
    fill_header = PatternFill(start_color="EDF2F7", end_color="EDF2F7", fill_type="solid")
    fill_highlight = PatternFill(start_color="FEFCBF", end_color="FEFCBF", fill_type="solid")
    fill_success = PatternFill(start_color="C6F6D5", end_color="C6F6D5", fill_type="solid")
    fill_warning = PatternFill(start_color="FED7D7", end_color="FED7D7", fill_type="solid")
    fill_zebra = PatternFill(start_color="F7FAFC", end_color="F7FAFC", fill_type="solid")
    fill_selector = PatternFill(start_color="BEE3F8", end_color="BEE3F8", fill_type="solid")

    border_thin = Side(style="thin", color="CBD5E0")
    border_thick = Side(style="medium", color="1A365D")
    border_double = Side(style="double", color="1A365D")

    box_border = Border(left=border_thin, right=border_thin, top=border_thin, bottom=border_thin)
    header_border = Border(left=border_thin, right=border_thin, top=border_thick, bottom=border_thick)
    total_border = Border(left=border_thin, right=border_thin, top=border_thin, bottom=border_double)

    align_center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    align_left = Alignment(horizontal="left", vertical="center")
    align_right = Alignment(horizontal="right", vertical="center")

    # Données des élèves
    eleves_base = [
        {"num": 1, "nom": "ATOMA MBALLA Lionelle Achille", "sexe": "F"},
        {"num": 2, "nom": "AWONO NDZANA Urbain Roméo", "sexe": "M"},
        {"num": 3, "nom": "BETSI MIMBANGA Hélène Vanessa", "sexe": "F"},
        {"num": 4, "nom": "BILA ENAMA Joseph Joël", "sexe": "M"},
        {"num": 5, "nom": "CHANGKWI KINGSLEY NEMLACK", "sexe": "M"},
        {"num": 6, "nom": "MADOH Émilienne", "sexe": "F"},
        {"num": 7, "nom": "MVONDO BILOA Rodrigue", "sexe": "M"},
        {"num": 8, "nom": "NDJOUA Grâce", "sexe": "F"},
        {"num": 9, "nom": "NGAH ATOMA Jacqueline Andreina", "sexe": "F"},
        {"num": 10, "nom": "TSALA MIMBANGA Brenda", "sexe": "F"},
    ]

    # Notes spécifiques Séquence 1 (déjà saisies)
    notes_s1 = [
        {"ortho": 0.0, "etude": 7.5, "expr": 6.0, "anglais": 14.0, "hist": 10.0, "geo": None, "ecm": 7.0, "maths": 9.5, "svt": None, "info": 17.0, "pct": 5.0, "eps": 18.0, "tm": 19.0, "esp": 18.0},
        {"ortho": 0.0, "etude": 10.0, "expr": 7.0, "anglais": 6.0, "hist": 7.0, "geo": None, "ecm": 4.0, "maths": 5.0, "svt": None, "info": 10.5, "pct": 4.25, "eps": 20.0, "tm": 19.0, "esp": 10.0},
        {"ortho": 0.0, "etude": 7.5, "expr": 6.0, "anglais": 12.0, "hist": 6.0, "geo": None, "ecm": 8.0, "maths": 4.5, "svt": None, "info": 13.0, "pct": 4.5, "eps": 17.0, "tm": 19.0, "esp": 18.0},
        {"ortho": 0.0, "etude": 14.0, "expr": 4.5, "anglais": 9.0, "hist": 8.0, "geo": None, "ecm": 4.0, "maths": 4.0, "svt": None, "info": 13.5, "pct": 8.25, "eps": 11.0, "tm": 14.0, "esp": 13.0},
        {"ortho": 2.5, "etude": 8.5, "expr": 5.5, "anglais": 14.0, "hist": 12.5, "geo": None, "ecm": 9.0, "maths": 6.0, "svt": None, "info": 10.0, "pct": 5.0, "eps": 18.0, "tm": 19.0, "esp": 9.0},
        {"ortho": 0.0, "etude": 10.0, "expr": 6.0, "anglais": 9.0, "hist": 7.0, "geo": None, "ecm": 7.0, "maths": 6.0, "svt": None, "info": 10.0, "pct": 4.5, "eps": 16.0, "tm": 19.0, "esp": 16.0},
        {"ortho": 0.0, "etude": 0.0, "expr": 10.0, "anglais": 5.0, "hist": 8.5, "geo": None, "ecm": 15.0, "maths": 6.0, "svt": None, "info": 14.0, "pct": 6.5, "eps": 11.0, "tm": 14.0, "esp": 13.0},
        {"ortho": 0.0, "etude": 6.5, "expr": 7.0, "anglais": 8.0, "hist": 9.0, "geo": None, "ecm": 8.0, "maths": 8.0, "svt": None, "info": 6.5, "pct": 6.5, "eps": 18.0, "tm": 19.0, "esp": 13.0},
        {"ortho": 0.0, "etude": 10.0, "expr": 8.0, "anglais": 12.0, "hist": 12.0, "geo": None, "ecm": 8.0, "maths": 6.5, "svt": None, "info": 12.5, "pct": 3.5, "eps": 18.0, "tm": 19.0, "esp": 19.0},
        {"ortho": 0.0, "etude": 0.0, "expr": 5.0, "anglais": 10.0, "hist": 5.0, "geo": None, "ecm": 8.0, "maths": 4.5, "svt": None, "info": 1.5, "pct": 1.0, "eps": 17.0, "tm": 19.0, "esp": 15.0},
    ]

    subject_columns = [
        {"col": "D", "code": "ortho", "nom": "Orthographe\n(Dictée)", "coef": 1, "grp": "G1"},
        {"col": "E", "code": "etude", "nom": "Étude de\ntexte", "coef": 1, "grp": "G1"},
        {"col": "F", "code": "expr", "nom": "Expression\nécrite", "coef": 2, "grp": "G1"},
        {"col": "G", "code": "anglais", "nom": "Anglais", "coef": 3, "grp": "G1"},
        {"col": "H", "code": "hist", "nom": "Histoire", "coef": 2, "grp": "G1"},
        {"col": "I", "code": "geo", "nom": "Géographie", "coef": 2, "grp": "G1"},
        {"col": "J", "code": "ecm", "nom": "ECM", "coef": 2, "grp": "G1"},
        {"col": "K", "code": "maths", "nom": "Maths", "coef": 4, "grp": "G2"},
        {"col": "L", "code": "svt", "nom": "SVTEEHB", "coef": 2, "grp": "G2"},
        {"col": "M", "code": "info", "nom": "Informatique", "coef": 2, "grp": "G2"},
        {"col": "N", "code": "pct", "nom": "PCT", "coef": 2, "grp": "G2"},
        {"col": "O", "code": "eps", "nom": "EPS", "coef": 2, "grp": "G3"},
        {"col": "P", "code": "tm", "nom": "Travail\nManuel", "coef": 1, "grp": "G3"},
        {"col": "Q", "code": "esp", "nom": "Espagnol\n(LV2)", "coef": 2, "grp": "LV2"},
    ]

    cols_all = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T", "U", "V"]
    col_names = [
        "N°", "NOMS ET PRÉNOMS", "SEXE",
        "Orthographe\n(Dictée)", "Étude de\ntexte", "Expression\nécrite",
        "Anglais", "Histoire", "Géographie", "ECM",
        "Maths", "SVTEEHB", "Informatique", "PCT",
        "EPS", "Travail\nManuel", "Espagnol\n(LV2)",
        "Total Points\nÉvalués", "Total Coefs\nÉvalués",
        "Moyenne /20", "Rang", "Appréciation\nMINESEC"
    ]

    widths_seq = {
        "A": 4, "B": 34, "C": 6, "D": 11, "E": 11, "F": 11, "G": 10,
        "H": 10, "I": 11, "J": 9, "K": 10, "L": 11, "M": 12, "N": 9,
        "O": 8, "P": 11, "Q": 12, "R": 13, "S": 12, "T": 14, "U": 8, "V": 15
    }

    # =========================================================================
    # FONCTION DE CRÉATION D'UNE FEUILLE DE SÉQUENCE (S1 à S6)
    # =========================================================================
    def build_sequence_sheet(sheet_title, seq_num, trim_num, notes_data=None):
        ws = wb.create_sheet(title=sheet_title)
        ws.views.sheetView[0].showGridLines = True
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0

        # En-tête officiel bilingue avec Logo au centre (conforme au bulletin)
        ws.merge_cells("A1:H1")
        ws["A1"] = "RÉPUBLIQUE DU CAMEROUN\nPaix – Travail – Patrie\nMINISTÈRE DES ENSEIGNEMENTS SECONDAIRES\nDÉLÉGATION RÉGIONALE DU CENTRE\nCES DE BILANGA-KOMBÉ"
        ws["A1"].font = Font(name="Calibri", size=8.5, bold=True, color="1A365D")
        ws["A1"].alignment = align_center

        ws.merge_cells("O1:V1")
        ws["O1"] = "REPUBLIC OF CAMEROON\nPeace – Work – Fatherland\nMINISTRY OF SECONDARY EDUCATION\nREGIONAL DELEGATION OF THE CENTRE\nGSS BILANGA-KOMBE"
        ws["O1"].font = Font(name="Calibri", size=8.5, bold=True, color="1A365D")
        ws["O1"].alignment = align_center
        ws.row_dimensions[1].height = 54

        if os.path.exists("logo_ces_bilanga_kombe_opt.png"):
            img = OpenpyxlImage("logo_ces_bilanga_kombe_opt.png")
            img.width = 54
            img.height = 54
            ws.add_image(img, "K1")

        ws.merge_cells("A2:V2")
        ws["A2"] = f"RELEVÉ GÉNÉRAL DES NOTES — SÉQUENCE N°{seq_num} (TRIMESTRE {trim_num})"
        ws["A2"].font = font_main_title
        ws["A2"].fill = fill_navy
        ws["A2"].alignment = align_center
        ws.row_dimensions[2].height = 22

        ws.merge_cells("A3:V3")
        ws["A3"] = f"CES DE BILANGA-KOMBÉ  |  ANNÉE SCOLAIRE 2026 - 2027  |  CLASSE : 4ème (4e Espagnol)  |  EFFECTIF : 10 ÉLÈVES"
        ws["A3"].font = font_sub_title
        ws["A3"].fill = fill_blue_g1
        ws["A3"].alignment = align_center
        ws.row_dimensions[3].height = 18

        # Ligne 4 : Bannière des Groupes
        ws.merge_cells("A4:C4")
        ws["A4"] = "IDENTIFICATION DE L'ÉLÈVE"
        ws["A4"].font = font_section_header
        ws["A4"].fill = fill_gray_opt
        ws["A4"].alignment = align_center

        ws.merge_cells("D4:J4")
        ws["D4"] = "GROUPE 1 : LETTRES, LANGUES ET SCIENCES HUMAINES (COEF 13)"
        ws["D4"].font = font_section_header
        ws["D4"].fill = fill_blue_g1
        ws["D4"].alignment = align_center

        ws.merge_cells("K4:N4")
        ws["K4"] = "GROUPE 2 : SCIENCES ET TECHNOLOGIES (COEF 10)"
        ws["K4"].font = font_section_header
        ws["K4"].fill = fill_teal_g2
        ws["K4"].alignment = align_center

        ws.merge_cells("O4:P4")
        ws["O4"] = "GROUPE 3 (COEF 3)"
        ws["O4"].font = font_section_header
        ws["O4"].fill = fill_purple_g3
        ws["O4"].alignment = align_center

        ws["Q4"] = "LV2 OPT."
        ws["Q4"].font = font_section_header
        ws["Q4"].fill = fill_gray_opt
        ws["Q4"].alignment = align_center

        ws.merge_cells("R4:V4")
        ws["R4"] = f"RÉSULTATS SÉQUENCE {seq_num} (SYNTHÈSE ET RANG)"
        ws["R4"].font = font_section_header
        ws["R4"].fill = fill_navy
        ws["R4"].alignment = align_center
        ws.row_dimensions[4].height = 20

        # Ligne 5 : Intitulés de colonnes
        for c_letter, c_name in zip(cols_all, col_names):
            cell = ws[f"{c_letter}5"]
            cell.value = c_name
            cell.font = font_col_header
            cell.fill = fill_header
            cell.alignment = align_center
            cell.border = header_border
        ws.row_dimensions[5].height = 30

        # Ligne 6 : Coefficients
        ws["A6"] = ""
        ws["B6"] = "COEFFICIENTS OFFICIELS"
        ws["B6"].font = font_bold
        ws["B6"].alignment = align_left
        ws["C6"] = "-"
        ws["C6"].alignment = align_center

        coef_dict = {s["col"]: s["coef"] for s in subject_columns}
        for c_letter, c_val in coef_dict.items():
            cell = ws[f"{c_letter}6"]
            cell.value = c_val
            cell.font = font_bold
            cell.alignment = align_center
            cell.fill = fill_highlight

        ws["R6"] = "Points Max"
        ws["R6"].font = font_bold
        ws["R6"].alignment = align_center
        ws["S6"] = 26
        ws["S6"].font = font_bold
        ws["S6"].alignment = align_center
        ws["T6"] = "/20"
        ws["T6"].font = font_bold
        ws["T6"].alignment = align_center
        ws["U6"] = "-"
        ws["U6"].alignment = align_center
        ws["V6"] = "Profil"
        ws["V6"].font = font_bold
        ws["V6"].alignment = align_center

        for c in cols_all:
            ws[f"{c}6"].border = header_border
        ws.row_dimensions[6].height = 20

        # Lignes 7 à 16 : Données des élèves
        for idx, e in enumerate(eleves_base):
            r = 7 + idx
            ws.row_dimensions[r].height = 21
            row_fill = fill_zebra if (idx % 2 == 1) else None

            ws[f"A{r}"] = e["num"]
            ws[f"A{r}"].alignment = align_center

            ws[f"B{r}"] = e["nom"]
            ws[f"B{r}"].alignment = align_left
            ws[f"B{r}"].font = font_bold

            ws[f"C{r}"] = e["sexe"]
            ws[f"C{r}"].alignment = align_center

            # Notes
            for s in subject_columns:
                cell = ws[f"{s['col']}{r}"]
                if notes_data and idx < len(notes_data):
                    val = notes_data[idx].get(s["code"])
                    if val is not None:
                        cell.value = val
                        cell.number_format = "0.00"
                    else:
                        cell.value = None
                else:
                    cell.value = None

                cell.alignment = align_center
                if row_fill:
                    cell.fill = row_fill
                cell.border = box_border

            # Formules R, S, T, U, V
            # Inclusion de la colonne Q (Espagnol) dans la somme pondérée
            ws[f"R{r}"] = f"=SUMPRODUCT(D{r}:Q{r}, $D$6:$Q$6)"
            ws[f"R{r}"].number_format = "0.00"
            ws[f"R{r}"].alignment = align_center
            ws[f"R{r}"].font = font_bold

            ws[f"S{r}"] = f'=SUMPRODUCT(--(D{r}:Q{r}<>""), $D$6:$Q$6)'
            ws[f"S{r}"].number_format = "0"
            ws[f"S{r}"].alignment = align_center
            ws[f"S{r}"].font = font_bold

            ws[f"T{r}"] = f'=IF(S{r}>0, R{r}/S{r}, "")'
            ws[f"T{r}"].number_format = "0.00"
            ws[f"T{r}"].alignment = align_center
            ws[f"T{r}"].font = font_score
            ws[f"T{r}"].fill = fill_highlight

            ws[f"U{r}"] = f'=IF(ISNUMBER(T{r}), RANK(T{r}, $T$7:$T$16, 0), "-")'
            ws[f"U{r}"].alignment = align_center
            ws[f"U{r}"].font = font_bold

            ws[f"V{r}"] = f'=IF(NOT(ISNUMBER(T{r})), "En attente", IF(T{r}>=16, "Très Bien", IF(T{r}>=14, "Bien", IF(T{r}>=12, "Assez Bien", IF(T{r}>=10, "Passable", IF(T{r}>=8.5, "Médiocre", IF(T{r}>=6, "Faible", "Très Faible")))))))'
            ws[f"V{r}"].alignment = align_center
            ws[f"V{r}"].font = font_bold

            for c in ["A", "B", "C", "R", "S", "T", "U", "V"]:
                ws[f"{c}{r}"].border = box_border
                if row_fill and c not in ["T"]:
                    ws[f"{c}{r}"].fill = row_fill

        # Lignes 17 à 21 : Statistiques
        stat_specs = [
            (17, "MOYENNE DE LA CLASSE", "AVERAGE", font_bold, fill_header, "0.00"),
            (18, "NOTE MAXIMALE (MAX)", "MAX", font_bold, fill_success, "0.00"),
            (19, "NOTE MINIMALE (MIN)", "MIN", font_bold, fill_warning, "0.00"),
            (20, "NB D'ÉLÈVES AYANT LA MOYENNE (>= 10)", "COUNTIF_GE10", font_bold, None, "0"),
            (21, "TAUX DE RÉUSSITE PAR MATIÈRE (%)", "SUCCESS_RATE", font_bold, fill_highlight, "0.0%"),
        ]
        eval_cols = [s["col"] for s in subject_columns]

        for r_num, label, op, f_font, f_fill, num_fmt in stat_specs:
            ws.row_dimensions[r_num].height = 19
            ws.merge_cells(f"A{r_num}:C{r_num}")
            ws[f"A{r_num}"] = label
            ws[f"A{r_num}"].font = f_font
            ws[f"A{r_num}"].alignment = align_left
            ws[f"A{r_num}"].border = box_border
            if f_fill:
                ws[f"A{r_num}"].fill = f_fill

            for c_let in eval_cols:
                cell = ws[f"{c_let}{r_num}"]
                cell.font = f_font
                cell.alignment = align_center
                cell.border = box_border
                cell.number_format = num_fmt
                if f_fill:
                    cell.fill = f_fill

                if op == "AVERAGE":
                    cell.value = f'=IFERROR(AVERAGE({c_let}7:{c_let}16), "-")'
                elif op == "MAX":
                    cell.value = f'=IF(COUNT({c_let}7:{c_let}16)>0, MAX({c_let}7:{c_let}16), "-")'
                elif op == "MIN":
                    cell.value = f'=IF(COUNT({c_let}7:{c_let}16)>0, MIN({c_let}7:{c_let}16), "-")'
                elif op == "COUNTIF_GE10":
                    cell.value = f'=COUNTIF({c_let}7:{c_let}16, ">=10")'
                elif op == "SUCCESS_RATE":
                    cell.value = f'=IF(COUNT({c_let}7:{c_let}16)>0, COUNTIF({c_let}7:{c_let}16, ">=10")/COUNT({c_let}7:{c_let}16), "-")'

            # Synthèse R, S, T
            if op == "AVERAGE":
                ws[f"R{r_num}"] = '=IFERROR(AVERAGE(R7:R16), "-")'
                ws[f"S{r_num}"] = '=IFERROR(AVERAGE(S7:S16), "-")'
                ws[f"T{r_num}"] = '=IFERROR(AVERAGE(T7:T16), "-")'
                ws[f"T{r_num}"].fill = fill_highlight
                ws[f"T{r_num}"].font = font_score
            elif op == "MAX":
                ws[f"R{r_num}"] = '=IF(COUNT(R7:R16)>0, MAX(R7:R16), "-")'
                ws[f"S{r_num}"] = '=IF(COUNT(S7:S16)>0, MAX(S7:S16), "-")'
                ws[f"T{r_num}"] = '=IF(COUNT(T7:T16)>0, MAX(T7:T16), "-")'
                ws[f"T{r_num}"].font = font_bold
            elif op == "MIN":
                ws[f"R{r_num}"] = '=IF(COUNT(R7:R16)>0, MIN(R7:R16), "-")'
                ws[f"S{r_num}"] = '=IF(COUNT(S7:S16)>0, MIN(S7:S16), "-")'
                ws[f"T{r_num}"] = '=IF(COUNT(T7:T16)>0, MIN(T7:T16), "-")'
                ws[f"T{r_num}"].font = font_bold
            elif op == "COUNTIF_GE10":
                ws[f"T{r_num}"] = '=COUNTIF(T7:T16, ">=10")'
                ws[f"T{r_num}"].font = font_bold
            elif op == "SUCCESS_RATE":
                ws[f"T{r_num}"] = '=IF(COUNT(T7:T16)>0, COUNTIF(T7:T16, ">=10")/COUNT(T7:T16), "-")'
                ws[f"T{r_num}"].font = font_bold
                ws[f"T{r_num}"].number_format = "0.0%"
                ws[f"T{r_num}"].fill = fill_success

            for col_end in ["R", "S", "T", "U", "V"]:
                ws[f"{col_end}{r_num}"].border = box_border
                if col_end in ["R", "S", "T"]:
                    ws[f"{col_end}{r_num}"].number_format = num_fmt

        # Tableau récapitulatif MINESEC
        ws.merge_cells("B23:G23")
        ws["B23"] = f"BILAN OFFICIEL DE LA SÉQUENCE {seq_num} — STATISTIQUES MINESEC"
        ws["B23"].font = font_section_header
        ws["B23"].fill = fill_navy
        ws["B23"].alignment = align_center
        ws.row_dimensions[23].height = 22

        dash_items = [
            ("Effectif Total de la classe", "=COUNTA(B7:B16)", "élèves", "B24:E24", "F24:G24"),
            ("Effectif Garçons (M)", '=COUNTIF(C7:C16, "M")', "garçons", "B25:E25", "F25:G25"),
            ("Effectif Filles (F)", '=COUNTIF(C7:C16, "F")', "filles", "B26:E26", "F26:G26"),
            ("Moyenne Générale de la Classe", '=IFERROR(AVERAGE(T7:T16), "-")', "/20", "B27:E27", "F27:G27"),
            ("Plus Forte Moyenne de la classe", '=IF(COUNT(T7:T16)>0, MAX(T7:T16), "-")', "/20", "B28:E28", "F28:G28"),
            ("Plus Faible Moyenne de la classe", '=IF(COUNT(T7:T16)>0, MIN(T7:T16), "-")', "/20", "B29:E29", "F29:G29"),
            ("Nombre d'Admis (Moyenne >= 10/20)", '=COUNTIF(T7:T16, ">=10")', "élèves", "B30:E30", "F30:G30"),
            ("Nombre d'Échoués (Moyenne < 10/20)", '=IF(COUNT(T7:T16)>0, COUNTIF(T7:T16, "<10"), "-")', "élèves", "B31:E31", "F31:G31"),
            ("Taux Global de Réussite (%)", '=IF(COUNT(T7:T16)>0, COUNTIF(T7:T16, ">=10")/COUNT(T7:T16), "-")', "%", "B32:E32", "F32:G32"),
            ("Taux de Réussite des Garçons", '=IF(COUNTIFS(C7:C16, "M", S7:S16, ">0")>0, COUNTIFS(C7:C16, "M", T7:T16, ">=10")/COUNTIFS(C7:C16, "M", S7:S16, ">0"), "-")', "%", "B33:E33", "F33:G33"),
            ("Taux de Réussite des Filles", '=IF(COUNTIFS(C7:C16, "F", S7:S16, ">0")>0, COUNTIFS(C7:C16, "F", T7:T16, ">=10")/COUNTIFS(C7:C16, "F", S7:S16, ">0"), "-")', "%", "B34:E34", "F34:G34"),
        ]

        for label, form, unit, m_label, m_val in dash_items:
            r_idx = int(m_label.split(":")[0][1:])
            ws.row_dimensions[r_idx].height = 19
            ws.merge_cells(m_label)
            ws.merge_cells(m_val)
            
            lbl_cell = ws[m_label.split(":")[0]]
            lbl_cell.value = label
            lbl_cell.font = font_bold
            lbl_cell.alignment = align_left
            lbl_cell.fill = fill_header
            
            val_cell = ws[m_val.split(":")[0]]
            val_cell.value = form
            val_cell.font = font_bold
            val_cell.alignment = align_center

            if "%" in unit:
                val_cell.number_format = "0.0%"
                val_cell.fill = fill_success
            elif "/20" in unit:
                val_cell.number_format = "0.00"
                val_cell.fill = fill_highlight
            else:
                val_cell.number_format = "0"

            for col_l in ["B", "C", "D", "E", "F", "G"]:
                ws[f"{col_l}{r_idx}"].border = box_border

        # Tableau de l'Équipe Pédagogique (à droite du tableau statistique)
        ws.merge_cells("I23:N23")
        ws["I23"] = "ÉQUIPE PÉDAGOGIQUE — PROFESSEURS DE LA CLASSE (Modifiable sur l'onglet 'Config_Coefficients')"
        ws["I23"].font = font_section_header
        ws["I23"].fill = fill_navy
        ws["I23"].alignment = align_center

        ws["I24"] = "DISCIPLINE / MATIÈRE"
        ws["I24"].font = font_col_header
        ws["I24"].fill = fill_header
        ws["I24"].alignment = align_left
        ws["I24"].border = header_border

        ws["J24"] = "COEF"
        ws["J24"].font = font_col_header
        ws["J24"].fill = fill_header
        ws["J24"].alignment = align_center
        ws["J24"].border = header_border

        ws.merge_cells("K24:N24")
        ws["K24"] = "ENSEIGNANT TITULAIRE (Liaison dynamique)"
        ws["K24"].font = font_col_header
        ws["K24"].fill = fill_selector
        ws["K24"].alignment = align_left
        ws["K24"].border = header_border
        for col_l in ["L", "M", "N"]:
            ws[f"{col_l}24"].border = header_border
        ws.row_dimensions[24].height = 20

        for p_idx, s in enumerate(subject_columns):
            r_prof = 25 + p_idx
            ws.row_dimensions[r_prof].height = 19
            ws.merge_cells(f"K{r_prof}:N{r_prof}")

            ws[f"I{r_prof}"] = s["nom"].replace("\n", " ")
            ws[f"I{r_prof}"].font = font_bold
            ws[f"I{r_prof}"].alignment = align_left
            ws[f"I{r_prof}"].border = box_border

            ws[f"J{r_prof}"] = s["coef"]
            ws[f"J{r_prof}"].alignment = align_center
            ws[f"J{r_prof}"].border = box_border

            ws[f"K{r_prof}"] = f"=Config_Coefficients!E{4 + p_idx}"
            ws[f"K{r_prof}"].font = font_score
            ws[f"K{r_prof}"].alignment = align_left
            ws[f"K{r_prof}"].border = box_border
            for col_l in ["L", "M", "N"]:
                ws[f"{col_l}{r_prof}"].border = box_border

        # Professeur Principal en ligne 39
        ws.row_dimensions[39].height = 20
        ws.merge_cells("I39:J39")
        ws["I39"] = "Professeur Principal :"
        ws["I39"].font = font_bold
        ws["I39"].alignment = align_left
        ws["I39"].border = box_border
        ws["J39"].border = box_border

        ws.merge_cells("K39:N39")
        ws["K39"] = "=Config_Coefficients!D21"
        ws["K39"].font = font_bold
        ws["K39"].fill = fill_highlight
        ws["K39"].alignment = align_left
        for col_l in ["K", "L", "M", "N"]:
            ws[f"{col_l}39"].border = box_border

        for c_letter, w in widths_seq.items():
            ws.column_dimensions[c_letter].width = w

        return ws

    # =========================================================================
    # CRÉATION DES 6 FEUILLES DE SÉQUENCES
    # =========================================================================
    print("Création des 6 feuilles de séquences...")
    ws_s1 = build_sequence_sheet("Saisie_Notes_S1", seq_num=1, trim_num=1, notes_data=notes_s1)
    ws_s2 = build_sequence_sheet("Saisie_Notes_S2", seq_num=2, trim_num=1, notes_data=None)
    ws_s3 = build_sequence_sheet("Saisie_Notes_S3", seq_num=3, trim_num=2, notes_data=None)
    ws_s4 = build_sequence_sheet("Saisie_Notes_S4", seq_num=4, trim_num=2, notes_data=None)
    ws_s5 = build_sequence_sheet("Saisie_Notes_S5", seq_num=5, trim_num=3, notes_data=None)
    ws_s6 = build_sequence_sheet("Saisie_Notes_S6", seq_num=6, trim_num=3, notes_data=None)

    # =========================================================================
    # FONCTION DE CRÉATION D'UNE FEUILLE DE BILAN TRIMESTRIEL (T1, T2, T3)
    # =========================================================================
    def build_trimestre_sheet(sheet_title, trim_num, s_a_name, s_b_name, s_a_num, s_b_num):
        ws = wb.create_sheet(title=sheet_title)
        ws.views.sheetView[0].showGridLines = True
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 1

        # En-tête officiel bilingue avec Logo au centre (conforme au bulletin)
        ws.merge_cells("A1:D1")
        ws["A1"] = "RÉPUBLIQUE DU CAMEROUN\nPaix – Travail – Patrie\nMINISTÈRE DES ENSEIGNEMENTS SECONDAIRES\nDÉLÉGATION RÉGIONALE DU CENTRE\nCES DE BILANGA-KOMBÉ"
        ws["A1"].font = Font(name="Calibri", size=8, bold=True, color="1A365D")
        ws["A1"].alignment = align_center

        ws.merge_cells("G1:J1")
        ws["G1"] = "REPUBLIC OF CAMEROON\nPeace – Work – Fatherland\nMINISTRY OF SECONDARY EDUCATION\nREGIONAL DELEGATION OF THE CENTRE\nGSS BILANGA-KOMBE"
        ws["G1"].font = Font(name="Calibri", size=8, bold=True, color="1A365D")
        ws["G1"].alignment = align_center
        ws.row_dimensions[1].height = 54

        if os.path.exists("logo_ces_bilanga_kombe_opt.png"):
            img = OpenpyxlImage("logo_ces_bilanga_kombe_opt.png")
            img.width = 54
            img.height = 54
            ws.add_image(img, "E1")

        ws.merge_cells("A2:J2")
        ws["A2"] = f"BILAN RÉCAPITULATIF OFFICIEL DU TRIMESTRE {trim_num}"
        ws["A2"].font = font_main_title
        ws["A2"].fill = fill_navy
        ws["A2"].alignment = align_center
        ws.row_dimensions[2].height = 22

        ws.merge_cells("A3:J3")
        ws["A3"] = f"Calcul combiné : Séquence {s_a_num} et Séquence {s_b_num}  |  Année Scolaire : 2026-2027  |  Classe : 4ème (4e Espagnol)  |  Effectif : 10 Élèves"
        ws["A3"].font = font_sub_title
        ws["A3"].fill = fill_blue_g1
        ws["A3"].alignment = align_center
        ws.row_dimensions[3].height = 18

        t_headers = [
            ("A5", "N°"), ("B5", "NOMS ET PRÉNOMS"), ("C5", "SEXE"),
            ("D5", f"Moyenne\nSéquence {s_a_num}"), ("E5", f"Moyenne\nSéquence {s_b_num}"),
            ("F5", f"MOYENNE /20\n(TRIMESTRE {trim_num})"), ("G5", f"RANG\nT{trim_num}"),
            ("H5", "MENTION MINESEC"), ("I5", "PROFIL ACQUISITION (APC)"), ("J5", "DÉCISION DU CONSEIL")
        ]
        for c_ref, text in t_headers:
            ws[c_ref] = text
            ws[c_ref].font = font_col_header
            ws[c_ref].fill = fill_header
            ws[c_ref].alignment = align_center
            ws[c_ref].border = header_border
        ws.row_dimensions[5].height = 28

        for idx, e in enumerate(eleves_base):
            r = 7 + idx
            ws.row_dimensions[r].height = 21
            row_fill = fill_zebra if (idx % 2 == 1) else None

            ws[f"A{r}"] = e["num"]
            ws[f"A{r}"].alignment = align_center

            ws[f"B{r}"] = e["nom"]
            ws[f"B{r}"].alignment = align_left
            ws[f"B{r}"].font = font_bold

            ws[f"C{r}"] = e["sexe"]
            ws[f"C{r}"].alignment = align_center

            # Moyenne Séq A
            ws[f"D{r}"] = f"={s_a_name}!T{r}"
            ws[f"D{r}"].number_format = "0.00"
            ws[f"D{r}"].alignment = align_center

            # Moyenne Séq B
            ws[f"E{r}"] = f"={s_b_name}!T{r}"
            ws[f"E{r}"].number_format = "0.00"
            ws[f"E{r}"].alignment = align_center

            # Moyenne Trimestrielle : formule intelligente MINESEC
            # Si les deux séquences ont des notes : (Sa + Sb)/2
            # Si seulement Sa est évaluée : Sa
            # Si aucune : vide ("")
            ws[f"F{r}"] = f'=IF(AND({s_a_name}!S{r}>0, {s_b_name}!S{r}>0), (D{r}+E{r})/2, IF({s_a_name}!S{r}>0, D{r}, IF({s_b_name}!S{r}>0, E{r}, "")))'
            ws[f"F{r}"].number_format = "0.00"
            ws[f"F{r}"].alignment = align_center
            ws[f"F{r}"].font = font_score
            ws[f"F{r}"].fill = fill_highlight

            # Rang Trimestre
            ws[f"G{r}"] = f'=IF(ISNUMBER(F{r}), RANK(F{r}, $F$7:$F$16, 0), "-")'
            ws[f"G{r}"].font = font_bold
            ws[f"G{r}"].alignment = align_center

            # Mention MINESEC
            ws[f"H{r}"] = f'=IF(NOT(ISNUMBER(F{r})), "En attente", IF(F{r}>=16, "Très Bien", IF(F{r}>=14, "Bien", IF(F{r}>=12, "Assez Bien", IF(F{r}>=10, "Passable", IF(F{r}>=8.5, "Médiocre", IF(F{r}>=6, "Faible", "Très Faible")))))))'
            ws[f"H{r}"].alignment = align_center
            ws[f"H{r}"].font = font_bold

            # Profil APC
            ws[f"I{r}"] = f'=IF(NOT(ISNUMBER(F{r})), "-", IF(F{r}>=16, "CTBA", IF(F{r}>=14, "CBA", IF(F{r}>=12, "CA", IF(F{r}>=10, "CMA", IF(F{r}>=8.5, "ECA", "NA"))))))'
            ws[f"I{r}"].alignment = align_center

            # Décision
            ws[f"J{r}"] = f'=IF(NOT(ISNUMBER(F{r})), "Non délibéré", IF(F{r}>=14, "Tableau d\'Honneur + Félicitations", IF(F{r}>=12, "Tableau d\'Honneur", IF(F{r}>=10, "Encouragements", IF(F{r}>=8.5, "Avertissement Travail", "Blâme Travail")))))'
            ws[f"J{r}"].alignment = align_center
            ws[f"J{r}"].font = font_bold

            for col_l in ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"]:
                ws[f"{col_l}{r}"].border = box_border
                if row_fill and col_l != "F":
                    ws[f"{col_l}{r}"].fill = row_fill

        # Ligne Statistiques du trimestre
        ws.row_dimensions[17].height = 20
        ws.merge_cells("A17:C17")
        ws["A17"] = "MOYENNE DE LA CLASSE"
        ws["A17"].font = font_bold
        ws["A17"].fill = fill_header
        ws["A17"].border = box_border
        ws["D17"] = f'=IFERROR(AVERAGE(D7:D16), "-")'
        ws["D17"].number_format = "0.00"
        ws["D17"].alignment = align_center
        ws["E17"] = f'=IFERROR(AVERAGE(E7:E16), "-")'
        ws["E17"].number_format = "0.00"
        ws["E17"].alignment = align_center
        ws["F17"] = f'=IFERROR(AVERAGE(F7:F16), "-")'
        ws["F17"].number_format = "0.00"
        ws["F17"].font = font_score
        ws["F17"].fill = fill_highlight
        ws["F17"].alignment = align_center
        for col_l in ["D", "E", "F", "G", "H", "I", "J"]:
            ws[f"{col_l}{17}"].border = box_border

        # Bloc signatures
        ws.row_dimensions[19].height = 22
        ws["B20"] = '="Le Professeur Principal : " & Config_Coefficients!D21'
        ws["B20"].font = font_bold
        ws["C21"] = "(Date & Signature)"
        ws["C21"].font = font_small

        ws["H20"] = '="Le Chef d\'Établissement : " & Config_Coefficients!D22'
        ws["H20"].font = font_bold
        ws["I21"] = "(Sceau & Signature)"
        ws["I21"].font = font_small

        widths_trim = {"A": 5, "B": 34, "C": 7, "D": 13, "E": 13, "F": 15, "G": 9, "H": 16, "I": 14, "J": 28}
        for c_let, w in widths_trim.items():
            ws.column_dimensions[c_let].width = w

        return ws

    print("Création des 3 feuilles de bilans trimestriels...")
    ws_t1 = build_trimestre_sheet("Bilan_Trimestre_1", 1, "Saisie_Notes_S1", "Saisie_Notes_S2", 1, 2)
    ws_t2 = build_trimestre_sheet("Bilan_Trimestre_2", 2, "Saisie_Notes_S3", "Saisie_Notes_S4", 3, 4)
    ws_t3 = build_trimestre_sheet("Bilan_Trimestre_3", 3, "Saisie_Notes_S5", "Saisie_Notes_S6", 5, 6)

    # =========================================================================
    # FEUILLE : Bilan_Annuel (Synthèse Générale Annuelle et Décision de Passage)
    # =========================================================================
    print("Création de la feuille de synthèse annuelle...")
    ws_annuel = wb.create_sheet(title="Bilan_Annuel")
    ws_annuel.views.sheetView[0].showGridLines = True
    ws_annuel.page_setup.orientation = ws_annuel.ORIENTATION_LANDSCAPE
    ws_annuel.page_setup.paperSize = ws_annuel.PAPERSIZE_A4
    ws_annuel.sheet_properties.pageSetUpPr.fitToPage = True
    ws_annuel.page_setup.fitToWidth = 1
    ws_annuel.page_setup.fitToHeight = 1

    # En-tête officiel bilingue avec Logo au centre (conforme au bulletin)
    ws_annuel.merge_cells("A1:D1")
    ws_annuel["A1"] = "RÉPUBLIQUE DU CAMEROUN\nPaix – Travail – Patrie\nMINISTÈRE DES ENSEIGNEMENTS SECONDAIRES\nDÉLÉGATION RÉGIONALE DU CENTRE\nCES DE BILANGA-KOMBÉ"
    ws_annuel["A1"].font = Font(name="Calibri", size=8, bold=True, color="1A365D")
    ws_annuel["A1"].alignment = align_center

    ws_annuel.merge_cells("H1:K1")
    ws_annuel["H1"] = "REPUBLIC OF CAMEROON\nPeace – Work – Fatherland\nMINISTRY OF SECONDARY EDUCATION\nREGIONAL DELEGATION OF THE CENTRE\nGSS BILANGA-KOMBE"
    ws_annuel["H1"].font = Font(name="Calibri", size=8, bold=True, color="1A365D")
    ws_annuel["H1"].alignment = align_center
    ws_annuel.row_dimensions[1].height = 54

    if os.path.exists("logo_ces_bilanga_kombe_opt.png"):
        img = OpenpyxlImage("logo_ces_bilanga_kombe_opt.png")
        img.width = 54
        img.height = 54
        ws_annuel.add_image(img, "F1")

    ws_annuel.merge_cells("A2:K2")
    ws_annuel["A2"] = "BILAN ANNUEL DES RÉSULTATS SCOLAIRES  —  DÉCISION D'ORIENTATION EN CLASSE DE 3ème"
    ws_annuel["A2"].font = font_main_title
    ws_annuel["A2"].fill = fill_navy
    ws_annuel["A2"].alignment = align_center
    ws_annuel.row_dimensions[2].height = 22

    ws_annuel.merge_cells("A3:K3")
    ws_annuel["A3"] = "Synthèse des Trimestres 1, 2 et 3  |  Classe : 4ème (4e Espagnol)  |  Année : 2026 - 2027  |  Effectif : 10 Élèves"
    ws_annuel["A3"].font = font_sub_title
    ws_annuel["A3"].fill = fill_blue_g1
    ws_annuel["A3"].alignment = align_center
    ws_annuel.row_dimensions[3].height = 18

    annuel_headers = [
        ("A5", "N°"), ("B5", "NOMS ET PRÉNOMS"), ("C5", "SEXE"),
        ("D5", "Moyenne\nTrimestre 1"), ("E5", "Moyenne\nTrimestre 2"), ("F5", "Moyenne\nTrimestre 3"),
        ("G5", "MOYENNE /20\nANNUELLE"), ("H5", "RANG\nANNUEL"), ("I5", "MENTION"),
        ("J5", "DÉCISION DU CONSEIL DE FIN D'ANNÉE"), ("K5", "CLASSE FUTURE")
    ]
    for c_ref, text in annuel_headers:
        ws_annuel[c_ref] = text
        ws_annuel[c_ref].font = font_col_header
        ws_annuel[c_ref].fill = fill_header
        ws_annuel[c_ref].alignment = align_center
        ws_annuel[c_ref].border = header_border
    ws_annuel.row_dimensions[5].height = 28

    for idx, e in enumerate(eleves_base):
        r = 7 + idx
        ws_annuel.row_dimensions[r].height = 21
        row_fill = fill_zebra if (idx % 2 == 1) else None

        ws_annuel[f"A{r}"] = e["num"]
        ws_annuel[f"A{r}"].alignment = align_center

        ws_annuel[f"B{r}"] = e["nom"]
        ws_annuel[f"B{r}"].alignment = align_left
        ws_annuel[f"B{r}"].font = font_bold

        ws_annuel[f"C{r}"] = e["sexe"]
        ws_annuel[f"C{r}"].alignment = align_center

        # Moyenne T1
        ws_annuel[f"D{r}"] = f"=Bilan_Trimestre_1!F{r}"
        ws_annuel[f"D{r}"].number_format = "0.00"
        ws_annuel[f"D{r}"].alignment = align_center

        # Moyenne T2
        ws_annuel[f"E{r}"] = f"=Bilan_Trimestre_2!F{r}"
        ws_annuel[f"E{r}"].number_format = "0.00"
        ws_annuel[f"E{r}"].alignment = align_center

        # Moyenne T3
        ws_annuel[f"F{r}"] = f"=Bilan_Trimestre_3!F{r}"
        ws_annuel[f"F{r}"].number_format = "0.00"
        ws_annuel[f"F{r}"].alignment = align_center

        # Moyenne Annuelle : moyenne des trimestres disponibles
        # Formule robuste : prend en compte les trimestres validés avec des notes
        ws_annuel[f"G{r}"] = f'=IF(AND(ISNUMBER(D{r}), ISNUMBER(E{r}), ISNUMBER(F{r})), (D{r}+E{r}+F{r})/3, IF(AND(ISNUMBER(D{r}), ISNUMBER(E{r})), (D{r}+E{r})/2, IF(ISNUMBER(D{r}), D{r}, "")))'
        ws_annuel[f"G{r}"].number_format = "0.00"
        ws_annuel[f"G{r}"].alignment = align_center
        ws_annuel[f"G{r}"].font = font_score
        ws_annuel[f"G{r}"].fill = fill_highlight

        # Rang Annuel
        ws_annuel[f"H{r}"] = f'=IF(ISNUMBER(G{r}), RANK(G{r}, $G$7:$G$16, 0), "-")'
        ws_annuel[f"H{r}"].alignment = align_center
        ws_annuel[f"H{r}"].font = font_bold

        # Mention
        ws_annuel[f"I{r}"] = f'=IF(NOT(ISNUMBER(G{r})), "En attente", IF(G{r}>=16, "Très Bien", IF(G{r}>=14, "Bien", IF(G{r}>=12, "Assez Bien", IF(G{r}>=10, "Passable", IF(G{r}>=8.5, "Médiocre", "Faible"))))))'
        ws_annuel[f"I{r}"].alignment = align_center
        ws_annuel[f"I{r}"].font = font_bold

        # Décision de Fin d'Année MINESEC
        # Si les 3 trimestres sont terminés : décision définitive (Admis, Délibération, Redouble)
        # En cours d'année : affiche le statut provisoire
        ws_annuel[f"J{r}"] = f'=IF(AND(ISNUMBER(D{r}), ISNUMBER(E{r}), ISNUMBER(F{r})), IF(G{r}>=10, "Admis(e) en classe supérieure", IF(G{r}>=8.5, "Délibération / À surveiller", "Redouble la classe")), IF(ISNUMBER(G{r}), "En cours d\'année (Provisoire)", "Non évalué"))'
        ws_annuel[f"J{r}"].alignment = align_center
        ws_annuel[f"J{r}"].font = font_bold

        # Classe future
        ws_annuel[f"K{r}"] = f'=IF(AND(ISNUMBER(D{r}), ISNUMBER(E{r}), ISNUMBER(F{r})), IF(G{r}>=10, "3ème (3e Esp)", "4ème (4e Esp)"), "En cours d\'évaluation")'
        ws_annuel[f"K{r}"].alignment = align_center
        ws_annuel[f"K{r}"].font = font_bold

        for col_l in ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K"]:
            ws_annuel[f"{col_l}{r}"].border = box_border
            if row_fill and col_l != "G":
                ws_annuel[f"{col_l}{r}"].fill = row_fill

    # Signatures Fin d'année
    ws_annuel.row_dimensions[19].height = 22
    ws_annuel["B20"] = '="Le Président du Conseil : " & Config_Coefficients!D21'
    ws_annuel["B20"].font = font_bold
    ws_annuel["I20"] = '="Le Chef d\'Établissement : " & Config_Coefficients!D22'
    ws_annuel["I20"].font = font_bold

    widths_annuel = {"A": 5, "B": 34, "C": 7, "D": 13, "E": 13, "F": 13, "G": 15, "H": 9, "I": 14, "J": 26, "K": 14}
    for c_let, w in widths_annuel.items():
        ws_annuel.column_dimensions[c_let].width = w

    # =========================================================================
    # FEUILLE : Palmarès_Officiel_S1 (Ordre de Mérite Séquence 1)
    # =========================================================================
    ws_palmares = wb.create_sheet(title="Palmarès_Officiel_S1")
    ws_palmares.views.sheetView[0].showGridLines = True
    ws_palmares.page_setup.orientation = ws_palmares.ORIENTATION_LANDSCAPE
    ws_palmares.page_setup.paperSize = ws_palmares.PAPERSIZE_A4
    ws_palmares.sheet_properties.pageSetUpPr.fitToPage = True
    ws_palmares.page_setup.fitToWidth = 1
    ws_palmares.page_setup.fitToHeight = 1

    # En-tête officiel bilingue avec Logo au centre (conforme au bulletin)
    ws_palmares.merge_cells("A1:C1")
    ws_palmares["A1"] = "RÉPUBLIQUE DU CAMEROUN\nPaix – Travail – Patrie\nMINISTÈRE DES ENSEIGNEMENTS SECONDAIRES\nDÉLÉGATION RÉGIONALE DU CENTRE\nCES DE BILANGA-KOMBÉ"
    ws_palmares["A1"].font = Font(name="Calibri", size=8, bold=True, color="1A365D")
    ws_palmares["A1"].alignment = align_center

    ws_palmares.merge_cells("G1:I1")
    ws_palmares["G1"] = "REPUBLIC OF CAMEROON\nPeace – Work – Fatherland\nMINISTRY OF SECONDARY EDUCATION\nREGIONAL DELEGATION OF THE CENTRE\nGSS BILANGA-KOMBE"
    ws_palmares["G1"].font = Font(name="Calibri", size=8, bold=True, color="1A365D")
    ws_palmares["G1"].alignment = align_center
    ws_palmares.row_dimensions[1].height = 54

    if os.path.exists("logo_ces_bilanga_kombe_opt.png"):
        img = OpenpyxlImage("logo_ces_bilanga_kombe_opt.png")
        img.width = 54
        img.height = 54
        ws_palmares.add_image(img, "E1")

    ws_palmares.merge_cells("A2:I2")
    ws_palmares["A2"] = "PROCÈS-VERBAL DE DÉLIBÉRATION & PALMARÈS OFFICIEL (ORDRE DE MÉRITE) — SÉQUENCE 1"
    ws_palmares["A2"].font = font_main_title
    ws_palmares["A2"].fill = fill_navy
    ws_palmares["A2"].alignment = align_center
    ws_palmares.row_dimensions[2].height = 22

    ws_palmares.merge_cells("A3:I3")
    ws_palmares["A3"] = "Classe : 4ème (4e Espagnol)  |  Année Scolaire : 2026-2027  |  Effectif : 10 élèves (4 Garçons, 6 Filles)"
    ws_palmares["A3"].font = font_sub_title
    ws_palmares["A3"].fill = fill_blue_g1
    ws_palmares["A3"].alignment = align_center
    ws_palmares.row_dimensions[3].height = 18

    pv_headers = [
        ("A5", "RANG"), ("B5", "N°"), ("C5", "NOMS ET PRÉNOMS"), ("D5", "SEXE"),
        ("E5", "TOTAL POINTS"), ("F5", "TOTAL COEFS"), ("G5", "MOYENNE /20"), 
        ("H5", "MENTION MINESEC"), ("I5", "DÉCISION DU CONSEIL DE CLASSE")
    ]
    for c_ref, text in pv_headers:
        ws_palmares[c_ref] = text
        ws_palmares[c_ref].font = font_col_header
        ws_palmares[c_ref].fill = fill_header
        ws_palmares[c_ref].alignment = align_center
        ws_palmares[c_ref].border = header_border
    ws_palmares.row_dimensions[5].height = 25

    ordre_merite_lignes = [7, 15, 11, 9, 14, 12, 13, 10, 8, 16]
    for rang_idx, src_row in enumerate(ordre_merite_lignes, start=1):
        r_dest = 5 + rang_idx
        ws_palmares.row_dimensions[r_dest].height = 21

        suffixe = "er" if rang_idx == 1 else "e"
        ws_palmares[f"A{r_dest}"] = f"{rang_idx}{suffixe}"
        ws_palmares[f"A{r_dest}"].font = font_bold
        ws_palmares[f"A{r_dest}"].alignment = align_center
        if rang_idx <= 3:
            ws_palmares[f"A{r_dest}"].fill = fill_highlight

        ws_palmares[f"B{r_dest}"] = f"=Saisie_Notes_S1!A{src_row}"
        ws_palmares[f"B{r_dest}"].alignment = align_center

        ws_palmares[f"C{r_dest}"] = f"=Saisie_Notes_S1!B{src_row}"
        ws_palmares[f"C{r_dest}"].font = font_bold
        ws_palmares[f"C{r_dest}"].alignment = align_left

        ws_palmares[f"D{r_dest}"] = f"=Saisie_Notes_S1!C{src_row}"
        ws_palmares[f"D{r_dest}"].alignment = align_center

        ws_palmares[f"E{r_dest}"] = f"=Saisie_Notes_S1!R{src_row}"
        ws_palmares[f"E{r_dest}"].number_format = "0.00"
        ws_palmares[f"E{r_dest}"].alignment = align_center

        ws_palmares[f"F{r_dest}"] = f"=Saisie_Notes_S1!S{src_row}"
        ws_palmares[f"F{r_dest}"].alignment = align_center

        ws_palmares[f"G{r_dest}"] = f"=Saisie_Notes_S1!T{src_row}"
        ws_palmares[f"G{r_dest}"].font = font_score
        ws_palmares[f"G{r_dest}"].number_format = "0.00"
        ws_palmares[f"G{r_dest}"].alignment = align_center
        ws_palmares[f"G{r_dest}"].fill = fill_highlight

        ws_palmares[f"H{r_dest}"] = f"=Saisie_Notes_S1!V{src_row}"
        ws_palmares[f"H{r_dest}"].alignment = align_center
        ws_palmares[f"H{r_dest}"].font = font_bold

        ws_palmares[f"I{r_dest}"] = f'=IF(G{r_dest}>=14, "Tableau d\'Honneur + Félicitations", IF(G{r_dest}>=12, "Tableau d\'Honneur", IF(G{r_dest}>=10, "Encouragements", IF(G{r_dest}>=8.5, "Avertissement Travail", "Blâme Travail"))))'
        ws_palmares[f"I{r_dest}"].alignment = align_center
        ws_palmares[f"I{r_dest}"].font = font_bold

        for col_l in ["A", "B", "C", "D", "E", "F", "G", "H", "I"]:
            ws_palmares[f"{col_l}{r_dest}"].border = box_border

    ws_palmares.row_dimensions[18].height = 22
    ws_palmares["B19"] = '="Le Professeur Principal : " & Config_Coefficients!D21'
    ws_palmares["B19"].font = font_bold
    ws_palmares["G19"] = '="Le Chef d\'Établissement : " & Config_Coefficients!D22'
    ws_palmares["G19"].font = font_bold

    widths_pv = {"A": 8, "B": 6, "C": 34, "D": 8, "E": 14, "F": 13, "G": 15, "H": 18, "I": 30}
    for col_l, w in widths_pv.items():
        ws_palmares.column_dimensions[col_l].width = w

    # =========================================================================
    # FEUILLE : Bulletin_Individuel (Format Officiel A4 Imprimable)
    # =========================================================================
    print("Création du modèle officiel de Bulletin Individuel...")
    ws_bulletin = wb.create_sheet(title="Bulletin_Individuel")
    ws_bulletin.views.sheetView[0].showGridLines = True
    ws_bulletin.page_setup.orientation = ws_bulletin.ORIENTATION_PORTRAIT
    ws_bulletin.page_setup.paperSize = ws_bulletin.PAPERSIZE_A4
    ws_bulletin.sheet_properties.pageSetUpPr.fitToPage = True
    ws_bulletin.page_setup.fitToWidth = 1
    ws_bulletin.page_setup.fitToHeight = 1
    ws_bulletin.page_margins.top = 0.35
    ws_bulletin.page_margins.bottom = 0.35
    ws_bulletin.page_margins.left = 0.4
    ws_bulletin.page_margins.right = 0.4

    ws_bulletin.merge_cells("A1:C1")
    ws_bulletin["A1"] = "RÉPUBLIQUE DU CAMEROUN\nPaix - Travail - Patrie\nMINISTÈRE DES ENSEIGNEMENTS SECONDAIRES\nCES DE BILANGA-KOMBÉ"
    ws_bulletin["A1"].font = Font(name="Calibri", size=8, bold=True)
    ws_bulletin["A1"].alignment = align_center

    ws_bulletin.merge_cells("F1:H1")
    ws_bulletin["F1"] = "REPUBLIC OF CAMEROON\nPeace - Work - Fatherland\nMINISTRY OF SECONDARY EDUCATION\nGSS BILANGA-KOMBE"
    ws_bulletin["F1"].font = Font(name="Calibri", size=8, bold=True)
    ws_bulletin["F1"].alignment = align_center
    ws_bulletin.row_dimensions[1].height = 54

    # Insertion du Logo Officiel du CES de Bilanga-Kombé au centre
    if os.path.exists("logo_ces_bilanga_kombe_opt.png"):
        img_logo = OpenpyxlImage("logo_ces_bilanga_kombe_opt.png")
        img_logo.width = 54
        img_logo.height = 54
        ws_bulletin.add_image(img_logo, "D1")

    ws_bulletin.merge_cells("A2:H2")
    ws_bulletin["A2"] = "BULLETIN DE NOTES SÉQUENTIEL — SÉQUENCE N°1"
    ws_bulletin["A2"].font = Font(name="Calibri", size=12, bold=True, color="FFFFFF")
    ws_bulletin["A2"].fill = fill_navy
    ws_bulletin["A2"].alignment = align_center
    ws_bulletin.row_dimensions[2].height = 22

    ws_bulletin.merge_cells("A4:B4")
    ws_bulletin["A4"] = "Choisir le N° de l'élève (1 à 10) :"
    ws_bulletin["A4"].font = font_bold
    ws_bulletin["A4"].fill = fill_highlight

    ws_bulletin["C4"] = 1
    ws_bulletin["C4"].font = Font(name="Calibri", size=12, bold=True, color="1A365D")
    ws_bulletin["C4"].alignment = align_center
    ws_bulletin["C4"].fill = fill_selector
    ws_bulletin["C4"].border = Border(left=border_thick, right=border_thick, top=border_thick, bottom=border_thick)

    ws_bulletin.merge_cells("E4:H4")
    ws_bulletin["E4"] = "Année Scolaire : 2026 - 2027  |  Classe : 4ème (4e Espagnol)"
    ws_bulletin["E4"].font = font_bold
    ws_bulletin["E4"].alignment = align_right

    ws_bulletin["A5"] = "Nom et Prénom :"
    ws_bulletin["A5"].font = font_bold
    ws_bulletin.merge_cells("B5:E5")
    ws_bulletin["B5"] = '=VLOOKUP(C4, Saisie_Notes_S1!A7:B16, 2, FALSE)'
    ws_bulletin["B5"].font = Font(name="Calibri", size=10, bold=True, color="1A365D")

    ws_bulletin["F5"] = "Sexe :"
    ws_bulletin["F5"].font = font_bold
    ws_bulletin["G5"] = '=VLOOKUP(C4, Saisie_Notes_S1!A7:C16, 3, FALSE)'
    ws_bulletin["G5"].font = font_bold
    ws_bulletin["G5"].alignment = align_center

    ws_bulletin["H5"] = "Effectif : 10 élèves"
    ws_bulletin["H5"].font = font_bold
    ws_bulletin["H5"].alignment = align_right
    ws_bulletin.row_dimensions[5].height = 20

    for col_l in ["A", "B", "C", "D", "E", "F", "G", "H"]:
        ws_bulletin[f"{col_l}5"].border = box_border

    b_headers = [
        ("A7", "DISCIPLINE / MATIÈRE"),
        ("B7", "ENSEIGNANT"),
        ("C7", "NOTE /20"),
        ("D7", "COEF"),
        ("E7", "TOTAL (N x C)"),
        ("F7", "MOY CLASSE"),
        ("G7", "EXTRÊMES [MIN - MAX]"),
        ("H7", "APPRÉCIATION DU PROFESSEUR")
    ]
    for c_ref, text in b_headers:
        ws_bulletin[c_ref] = text
        ws_bulletin[c_ref].font = font_col_header
        ws_bulletin[c_ref].fill = fill_header
        ws_bulletin[c_ref].alignment = align_center
        ws_bulletin[c_ref].border = header_border
    ws_bulletin.row_dimensions[7].height = 24

    bulletin_disciplines = [
        ("Orthographe (Dictée)", "Mr GUEBAMA", "D", 1),
        ("Étude de texte", "Mr GUEBAMA", "E", 1),
        ("Expression écrite", "Mr GUEBAMA", "F", 2),
        ("Anglais", "Mme NTUBE", "G", 3),
        ("Histoire", "MR BATOUMBOUK", "H", 2),
        ("Géographie", "MR BATOUMBOUK", "I", 2),
        ("ECM", "MR BATOUMBOUK", "J", 2),
        ("Mathématiques", "Mr BIKAL", "K", 4),
        ("SVTEEHB", "Mme NYEMBA", "L", 2),
        ("Informatique", "Mr EYA", "M", 2),
        ("PCT", "Mr THOM", "N", 2),
        ("EPS", "Mr ATOMA", "O", 2),
        ("Travail Manuel (TM)", "Mr ATOMA", "P", 1),
        ("Espagnol (LV2 - Option)", "Mr ATOMA", "Q", 2),
    ]

    for idx, (m_nom, prof_nom, col_s, coef) in enumerate(bulletin_disciplines):
        r = 8 + idx
        ws_bulletin.row_dimensions[r].height = 18

        ws_bulletin[f"A{r}"] = m_nom
        ws_bulletin[f"A{r}"].font = font_bold
        ws_bulletin[f"A{r}"].alignment = align_left

        ws_bulletin[f"B{r}"] = f"=Config_Coefficients!E{4 + idx}"
        ws_bulletin[f"B{r}"].font = font_small
        ws_bulletin[f"B{r}"].alignment = align_left

        ws_bulletin[f"C{r}"] = f'=IF(INDEX(Saisie_Notes_S1!{col_s}7:{col_s}16, $C$4)="", "", INDEX(Saisie_Notes_S1!{col_s}7:{col_s}16, $C$4))'
        ws_bulletin[f"C{r}"].font = font_bold
        ws_bulletin[f"C{r}"].alignment = align_center
        ws_bulletin[f"C{r}"].number_format = "0.00"

        ws_bulletin[f"D{r}"] = coef
        ws_bulletin[f"D{r}"].font = font_bold
        ws_bulletin[f"D{r}"].alignment = align_center

        ws_bulletin[f"E{r}"] = f'=IF(ISNUMBER(C{r}), C{r}*D{r}, "")'
        ws_bulletin[f"E{r}"].font = font_bold
        ws_bulletin[f"E{r}"].alignment = align_center
        ws_bulletin[f"E{r}"].number_format = "0.00"

        ws_bulletin[f"F{r}"] = f"=Saisie_Notes_S1!{col_s}17"
        ws_bulletin[f"F{r}"].alignment = align_center
        ws_bulletin[f"F{r}"].number_format = "0.00"

        ws_bulletin[f"G{r}"] = f'=IF(ISNUMBER(Saisie_Notes_S1!{col_s}18), TEXT(Saisie_Notes_S1!{col_s}19,"0.0") & " - " & TEXT(Saisie_Notes_S1!{col_s}18,"0.0"), "-")'
        ws_bulletin[f"G{r}"].alignment = align_center

        ws_bulletin[f"H{r}"] = f'=IF(NOT(ISNUMBER(C{r})), "Non Évalué", IF(C{r}>=16, "Très Bien", IF(C{r}>=14, "Bien", IF(C{r}>=12, "Assez Bien", IF(C{r}>=10, "Passable", IF(C{r}>=8, "Insuffisant", "Médiocre"))))))'
        ws_bulletin[f"H{r}"].alignment = align_center
        ws_bulletin[f"H{r}"].font = font_bold

        for col_l in ["A", "B", "C", "D", "E", "F", "G", "H"]:
            ws_bulletin[f"{col_l}{r}"].border = box_border

    tot_row = 8 + len(bulletin_disciplines)
    ws_bulletin.row_dimensions[tot_row].height = 22
    ws_bulletin.merge_cells(f"A{tot_row}:C{tot_row}")
    ws_bulletin[f"A{tot_row}"] = "TOTAL DES POINTS ÉVALUÉS (Tronc Commun)"
    ws_bulletin[f"A{tot_row}"].font = font_bold
    ws_bulletin[f"A{tot_row}"].alignment = align_left
    ws_bulletin[f"A{tot_row}"].fill = fill_header

    ws_bulletin[f"D{tot_row}"] = "=INDEX(Saisie_Notes_S1!S7:S16, $C$4)"
    ws_bulletin[f"D{tot_row}"].font = font_bold
    ws_bulletin[f"D{tot_row}"].alignment = align_center
    ws_bulletin[f"D{tot_row}"].fill = fill_highlight

    ws_bulletin[f"E{tot_row}"] = "=INDEX(Saisie_Notes_S1!R7:R16, $C$4)"
    ws_bulletin[f"E{tot_row}"].font = font_score
    ws_bulletin[f"E{tot_row}"].alignment = align_center
    ws_bulletin[f"E{tot_row}"].fill = fill_highlight
    ws_bulletin[f"E{tot_row}"].number_format = "0.00"

    ws_bulletin.merge_cells(f"F{tot_row}:H{tot_row}")
    ws_bulletin[f"F{tot_row}"] = ""
    ws_bulletin[f"F{tot_row}"].fill = fill_header

    for col_l in ["A", "B", "C", "D", "E", "F", "G", "H"]:
        ws_bulletin[f"{col_l}{tot_row}"].border = total_border

    r_res = tot_row + 2
    ws_bulletin.merge_cells(f"A{r_res}:D{r_res}")
    ws_bulletin[f"A{r_res}"] = "BILAN DU TRAVAIL DE L'ÉLÈVE"
    ws_bulletin[f"A{r_res}"].font = font_section_header
    ws_bulletin[f"A{r_res}"].fill = fill_navy
    ws_bulletin[f"A{r_res}"].alignment = align_center

    ws_bulletin.merge_cells(f"E{r_res}:H{r_res}")
    ws_bulletin[f"E{r_res}"] = "DÉCISION DU CONSEIL & VISAS OFFICIELS"
    ws_bulletin[f"E{r_res}"].font = font_section_header
    ws_bulletin[f"E{r_res}"].fill = fill_navy
    ws_bulletin[f"E{r_res}"].alignment = align_center
    ws_bulletin.row_dimensions[r_res].height = 20

    ws_bulletin.merge_cells(f"A{r_res+1}:B{r_res+1}")
    ws_bulletin[f"A{r_res+1}"] = "MOYENNE SÉQUENTIELLE :"
    ws_bulletin[f"A{r_res+1}"].font = font_bold
    ws_bulletin.merge_cells(f"C{r_res+1}:D{r_res+1}")
    ws_bulletin[f"C{r_res+1}"] = "=INDEX(Saisie_Notes_S1!T7:T16, $C$4)"
    ws_bulletin[f"C{r_res+1}"].font = Font(name="Calibri", size=11, bold=True, color="1A365D")
    ws_bulletin[f"C{r_res+1}"].number_format = "0.00 / 20"
    ws_bulletin[f"C{r_res+1}"].alignment = align_center
    ws_bulletin[f"C{r_res+1}"].fill = fill_highlight

    ws_bulletin.merge_cells(f"A{r_res+2}:B{r_res+2}")
    ws_bulletin[f"A{r_res+2}"] = "RANG DE L'ÉLÈVE :"
    ws_bulletin[f"A{r_res+2}"].font = font_bold
    ws_bulletin.merge_cells(f"C{r_res+2}:D{r_res+2}")
    ws_bulletin[f"C{r_res+2}"] = '=INDEX(Saisie_Notes_S1!U7:U16, $C$4) & " e / 10"'
    ws_bulletin[f"C{r_res+2}"].font = font_bold
    ws_bulletin[f"C{r_res+2}"].alignment = align_center

    ws_bulletin.merge_cells(f"A{r_res+3}:B{r_res+3}")
    ws_bulletin[f"A{r_res+3}"] = "MOYENNE GÉNÉRALE CLASSE :"
    ws_bulletin.merge_cells(f"C{r_res+3}:D{r_res+3}")
    ws_bulletin[f"C{r_res+3}"] = "=Saisie_Notes_S1!T17"
    ws_bulletin[f"C{r_res+3}"].number_format = "0.00 / 20"
    ws_bulletin[f"C{r_res+3}"].alignment = align_center

    ws_bulletin.merge_cells(f"A{r_res+4}:B{r_res+4}")
    ws_bulletin[f"A{r_res+4}"] = "PLUS FORTE / PLUS FAIBLE :"
    ws_bulletin.merge_cells(f"C{r_res+4}:D{r_res+4}")
    ws_bulletin[f"C{r_res+4}"] = '=TEXT(Saisie_Notes_S1!T18,"0.00") & " / " & TEXT(Saisie_Notes_S1!T19,"0.00")'
    ws_bulletin[f"C{r_res+4}"].alignment = align_center

    ws_bulletin.merge_cells(f"A{r_res+5}:B{r_res+5}")
    ws_bulletin[f"A{r_res+5}"] = "APPRÉCIATION GÉNÉRALE :"
    ws_bulletin.merge_cells(f"C{r_res+5}:D{r_res+5}")
    ws_bulletin[f"C{r_res+5}"] = "=INDEX(Saisie_Notes_S1!V7:V16, $C$4)"
    ws_bulletin[f"C{r_res+5}"].font = font_bold
    ws_bulletin[f"C{r_res+5}"].alignment = align_center

    ws_bulletin.merge_cells(f"E{r_res+1}:H{r_res+2}")
    ws_bulletin[f"E{r_res+1}"] = '= "DÉCISION DU CONSEIL : " & IF(C' + str(r_res+1) + '>=14, "Tableau d\'Honneur + Félicitations", IF(C' + str(r_res+1) + '>=12, "Tableau d\'Honneur", IF(C' + str(r_res+1) + '>=10, "Encouragements", IF(C' + str(r_res+1) + '>=8.5, "Avertissement Travail", "Blâme Travail"))))'
    ws_bulletin[f"E{r_res+1}"].font = Font(name="Calibri", size=10, bold=True, color="1A365D")
    ws_bulletin[f"E{r_res+1}"].alignment = align_center
    ws_bulletin[f"E{r_res+1}"].fill = fill_success

    ws_bulletin.merge_cells(f"E{r_res+3}:F{r_res+3}")
    ws_bulletin[f"E{r_res+3}"] = '="Le Professeur Principal" & CHAR(10) & "(" & Config_Coefficients!D21 & ")"'
    ws_bulletin[f"E{r_res+3}"].font = font_bold
    ws_bulletin[f"E{r_res+3}"].alignment = align_center

    ws_bulletin.merge_cells(f"G{r_res+3}:H{r_res+3}")
    ws_bulletin[f"G{r_res+3}"] = '="Le Chef d\'Établissement" & CHAR(10) & "(" & Config_Coefficients!D22 & ")"'
    ws_bulletin[f"G{r_res+3}"].font = font_bold
    ws_bulletin[f"G{r_res+3}"].alignment = align_center

    ws_bulletin.merge_cells(f"E{r_res+4}:F{r_res+5}")
    ws_bulletin[f"E{r_res+4}"] = "(Date & Signature)"
    ws_bulletin[f"E{r_res+4}"].font = font_small
    ws_bulletin[f"E{r_res+4}"].alignment = align_center

    ws_bulletin.merge_cells(f"G{r_res+4}:H{r_res+5}")
    ws_bulletin[f"G{r_res+4}"] = "(Sceau & Signature)"
    ws_bulletin[f"G{r_res+4}"].font = font_small
    ws_bulletin[f"G{r_res+4}"].alignment = align_center

    for sub_r in range(r_res+1, r_res+6):
        ws_bulletin.row_dimensions[sub_r].height = 18
        for col_l in ["A", "B", "C", "D", "E", "F", "G", "H"]:
            ws_bulletin[f"{col_l}{sub_r}"].border = box_border

    widths_ws3 = {"A": 23, "B": 22, "C": 10, "D": 7, "E": 13, "F": 11, "G": 16, "H": 22}
    for col_l, w in widths_ws3.items():
        ws_bulletin.column_dimensions[col_l].width = w

    # =========================================================================
    # =========================================================================
    # FEUILLE : Config_Coefficients (Référentiel Enseignants & Coefficients)
    # =========================================================================
    print("Création du référentiel des enseignants et des coefficients...")
    ws4 = wb.create_sheet(title="Config_Coefficients")
    ws4.views.sheetView[0].showGridLines = True
    ws4.page_setup.orientation = ws4.ORIENTATION_LANDSCAPE
    ws4.page_setup.paperSize = ws4.PAPERSIZE_A4
    ws4.sheet_properties.pageSetUpPr.fitToPage = True
    ws4.page_setup.fitToWidth = 1
    ws4.page_setup.fitToHeight = 1

    # En-tête officiel bilingue avec Logo au centre (conforme au bulletin)
    ws4.merge_cells("A1:B1")
    ws4["A1"] = "RÉPUBLIQUE DU CAMEROUN\nPaix – Travail – Patrie\nMINISTÈRE DES ENSEIGNEMENTS SECONDAIRES\nDÉLÉGATION RÉGIONALE DU CENTRE\nCES DE BILANGA-KOMBÉ"
    ws4["A1"].font = Font(name="Calibri", size=7.5, bold=True, color="1A365D")
    ws4["A1"].alignment = align_center

    ws4.merge_cells("E1:F1")
    ws4["E1"] = "REPUBLIC OF CAMEROON\nPeace – Work – Fatherland\nMINISTRY OF SECONDARY EDUCATION\nREGIONAL DELEGATION OF THE CENTRE\nGSS BILANGA-KOMBE"
    ws4["E1"].font = Font(name="Calibri", size=7.5, bold=True, color="1A365D")
    ws4["E1"].alignment = align_center
    ws4.row_dimensions[1].height = 54

    if os.path.exists("logo_ces_bilanga_kombe_opt.png"):
        img = OpenpyxlImage("logo_ces_bilanga_kombe_opt.png")
        img.width = 54
        img.height = 54
        ws4.add_image(img, "C1")

    ws4.merge_cells("A2:F2")
    ws4["A2"] = "RÉFÉRENTIEL DES ENSEIGNANTS, COEFFICIENTS ET BARÈME OFFICIEL (MINESEC)"
    ws4["A2"].font = font_main_title
    ws4["A2"].fill = fill_navy
    ws4["A2"].alignment = align_center
    ws4.row_dimensions[2].height = 22

    ref_headers = [
        ("A3", "CODE"), ("B3", "GROUPE DISCIPLINAIRE"), ("C3", "INTITULÉ DE LA MATIÈRE"),
        ("D3", "COEFFICIENT"), ("E3", "NOM DE L'ENSEIGNANT TITULAIRE\n(Saisie / Modification en ligne)"),
        ("F3", "STATUT & OBSERVATION")
    ]
    for c_ref, text in ref_headers:
        ws4[c_ref] = text
        ws4[c_ref].font = font_col_header
        ws4[c_ref].fill = fill_header if "ENSEIGNANT" not in text else fill_selector
        ws4[c_ref].alignment = align_center
        ws4[c_ref].border = header_border
    ws4.row_dimensions[3].height = 28

    coef_data = [
        ("FR-ORTHO", "Groupe 1 : Littéraire", "Orthographe (Dictée)", 1, "Mr GUEBAMA", "Évaluée en Séquence 1 (Notes 0 à 2,5)"),
        ("FR-ETUDE", "Groupe 1 : Littéraire", "Étude de texte", 1, "Mr GUEBAMA", "Évaluée en Séquence 1 (Max 14/20)"),
        ("FR-EXPR", "Groupe 1 : Littéraire", "Expression écrite", 2, "Mr GUEBAMA", "Évaluée en Séquence 1 (Max 10/20)"),
        ("ANG", "Groupe 1 : Littéraire", "Anglais", 3, "Mme NTUBE", "Évaluée en Séquence 1 (Relevé 4e/5e manuscrit)"),
        ("HIST", "Groupe 1 : Littéraire", "Histoire", 2, "MR BATOUMBOUK", "Évaluée en Séquence 1 (Max 12,5/20)"),
        ("GEO", "Groupe 1 : Littéraire", "Géographie", 2, "MR BATOUMBOUK", "Prêt pour les séquences suivantes"),
        ("ECM", "Groupe 1 : Littéraire", "Éducation à la Citoyenneté et à la Morale", 2, "MR BATOUMBOUK", "Évaluée en Séquence 1 (Max 15/20)"),
        ("MATH", "Groupe 2 : Scientifique", "Mathématiques", 4, "Mr BIKAL", "Évaluée en Séquence 1 (Max 9,5/20)"),
        ("SVTEEHB", "Groupe 2 : Scientifique", "SVTEEHB", 2, "Mme NYEMBA", "Prêt pour les séquences suivantes"),
        ("INFO", "Groupe 2 : Scientifique", "Informatique", 2, "Mr EYA", "Évaluée en Séquence 1 (Max 17/20)"),
        ("PCT", "Groupe 2 : Scientifique", "Physique - Chimie - Technologie", 2, "Mr THOM", "Évaluée en Séquence 1 (Max 8,25/20)"),
        ("EPS", "Groupe 3 : Développement", "Éducation Physique et Sportive", 2, "Mr ATOMA", "Évaluée en Séquence 1 (Relevé Prof. Mr ATOMA)"),
        ("TM", "Groupe 3 : Développement", "Travail Manuel", 1, "Mr ATOMA", "Évaluée en Séquence 1 (Relevé Prof. Mr ATOMA)"),
        ("ESP", "Langue Vivante 2", "Espagnol", 2, "Mr ATOMA", "Évaluée en Séquence 1 (Relevé Prof. Mr ATOMA)"),
    ]

    for idx, (code, grp, mat, coef, prof, rem) in enumerate(coef_data):
        r = 4 + idx
        ws4.row_dimensions[r].height = 20
        ws4[f"A{r}"] = code
        ws4[f"A{r}"].alignment = align_center
        ws4[f"B{r}"] = grp
        ws4[f"B{r}"].alignment = align_left
        ws4[f"C{r}"] = mat
        ws4[f"C{r}"].alignment = align_left
        ws4[f"C{r}"].font = font_bold
        ws4[f"D{r}"] = coef
        ws4[f"D{r}"].alignment = align_center
        ws4[f"D{r}"].font = font_bold
        
        # Zone de saisie en ligne pour les professeurs (fond bleu distinctif)
        ws4[f"E{r}"] = prof
        ws4[f"E{r}"].alignment = align_left
        ws4[f"E{r}"].font = Font(name="Calibri", size=10, bold=True, color="1A365D")
        ws4[f"E{r}"].fill = fill_selector
        
        ws4[f"F{r}"] = rem
        ws4[f"F{r}"].alignment = align_left
        for col_l in ["A", "B", "C", "D", "E", "F"]:
            ws4[f"{col_l}{r}"].border = box_border

    tot_c_row = 4 + len(coef_data)
    ws4.row_dimensions[tot_c_row].height = 22
    ws4.merge_cells(f"A{tot_c_row}:C{tot_c_row}")
    ws4[f"A{tot_c_row}"] = "TOTAL COEFFICIENTS TRONC COMMUN OFFICIEL (Classes de 4e et 3e)"
    ws4[f"A{tot_c_row}"].font = font_bold
    ws4[f"A{tot_c_row}"].alignment = align_left
    ws4[f"A{tot_c_row}"].fill = fill_highlight

    ws4[f"D{tot_c_row}"] = "=SUM(D4:D16)"
    ws4[f"D{tot_c_row}"].font = font_score
    ws4[f"D{tot_c_row}"].alignment = align_center
    ws4[f"D{tot_c_row}"].fill = fill_highlight

    ws4[f"E{tot_c_row}"] = "14 Disciplines au total"
    ws4[f"E{tot_c_row}"].font = font_bold
    ws4[f"E{tot_c_row}"].alignment = align_center

    ws4[f"F{tot_c_row}"] = "Conforme à la circulaire MINESEC (Total 26)"
    ws4[f"F{tot_c_row}"].font = font_bold

    for col_l in ["A", "B", "C", "D", "E", "F"]:
        ws4[f"{col_l}{tot_c_row}"].border = total_border

    # Section Responsables de la classe (Saisie en ligne)
    ws4.merge_cells("A20:F20")
    ws4["A20"] = "RESPONSABLES PÉDAGOGIQUES ET ADMINISTRATIFS DE LA CLASSE (Saisie / Modification en ligne)"
    ws4["A20"].font = font_section_header
    ws4["A20"].fill = fill_navy
    ws4["A20"].alignment = align_center
    ws4.row_dimensions[20].height = 20

    ws4.merge_cells("A21:C21")
    ws4["A21"] = "Professeur Principal de 4ème :"
    ws4["A21"].font = font_bold
    ws4["A21"].alignment = align_left
    ws4.merge_cells("D21:F21")
    ws4["D21"] = "Mr ATOMA"
    ws4["D21"].font = Font(name="Calibri", size=10, bold=True, color="1A365D")
    ws4["D21"].fill = fill_selector
    ws4["D21"].alignment = align_left
    ws4.row_dimensions[21].height = 20
    for col in ["A", "B", "C", "D", "E", "F"]:
        ws4[f"{col}21"].border = box_border

    ws4.merge_cells("A22:C22")
    ws4["A22"] = "Chef d'Établissement :"
    ws4["A22"].font = font_bold
    ws4["A22"].alignment = align_left
    ws4.merge_cells("D22:F22")
    ws4["D22"] = "Le Chef d'Établissement"
    ws4["D22"].font = Font(name="Calibri", size=10, bold=True, color="1A365D")
    ws4["D22"].fill = fill_selector
    ws4["D22"].alignment = align_left
    ws4.row_dimensions[22].height = 20
    for col in ["A", "B", "C", "D", "E", "F"]:
        ws4[f"{col}22"].border = box_border

    ws4.merge_cells("A23:C23")
    ws4["A23"] = "Enseignant d'Allemand (Option LV2) :"
    ws4["A23"].font = font_bold
    ws4["A23"].alignment = align_left
    ws4.merge_cells("D23:F23")
    ws4["D23"] = "Mr NOFE"
    ws4["D23"].font = Font(name="Calibri", size=10, bold=True, color="1A365D")
    ws4["D23"].fill = fill_selector
    ws4["D23"].alignment = align_left
    ws4.row_dimensions[23].height = 20
    for col in ["A", "B", "C", "D", "E", "F"]:
        ws4[f"{col}23"].border = box_border

    r_scale = 24
    ws4.merge_cells(f"A{r_scale}:F{r_scale}")
    ws4[f"A{r_scale}"] = "BARÈME OFFICIEL DES MENTIONS ET DÉCISIONS DU CONSEIL (MINESEC)"
    ws4[f"A{r_scale}"].font = font_section_header
    ws4[f"A{r_scale}"].fill = fill_navy
    ws4[f"A{r_scale}"].alignment = align_center
    ws4.row_dimensions[r_scale].height = 20

    scale_headers = [("A", "INTERVALLE NOTE /20"), ("B", "MENTION MINESEC"), ("C", "NIVEAU D'ACQUISITION (APC)"), ("D", "DÉCISION DU CONSEIL")]
    for col_l, text in scale_headers:
        cell = ws4[f"{col_l}{r_scale+1}"]
        cell.value = text
        cell.font = font_col_header
        cell.fill = fill_header
        cell.alignment = align_center
        cell.border = header_border
    ws4.merge_cells(f"D{r_scale+1}:F{r_scale+1}")
    for col_l in ["E", "F"]:
        ws4[f"{col_l}{r_scale+1}"].border = header_border
    ws4.row_dimensions[r_scale+1].height = 20

    scale_data = [
        ("[ 18,00 - 20,00 ]", "Parfait / Excellent", "Compétence Parfaitement Acquise (CPA)", "Tableau d'Honneur + Félicitations"),
        ("[ 16,00 - 17,99 ]", "Très Bien", "Compétence Très Bien Acquise (CTBA)", "Tableau d'Honneur + Félicitations"),
        ("[ 14,00 - 15,99 ]", "Bien", "Compétence Bien Acquise (CBA)", "Tableau d'Honneur + Félicitations"),
        ("[ 12,00 - 13,99 ]", "Assez Bien", "Compétence Acquise (CA)", "Tableau d'Honneur"),
        ("[ 10,00 - 11,99 ]", "Passable", "Compétence Moyennement Acquise (CMA)", "Encouragements"),
        ("[ 08,50 - 09,99 ]", "Médiocre / Insuffisant", "En Cours d'Acquisition (ECA)", "Avertissement Travail"),
        ("[ 06,00 - 08,49 ]", "Faible", "Non Acquise (NA)", "Blâme Travail"),
        ("[ 00,00 - 05,99 ]", "Très Faible / Nul", "Non Acquise (NA)", "Blâme Travail"),
    ]

    for idx, (inter, app, prof, dec) in enumerate(scale_data):
        r_item = r_scale + 2 + idx
        ws4.row_dimensions[r_item].height = 19
        ws4[f"A{r_item}"] = inter
        ws4[f"A{r_item}"].alignment = align_center
        ws4[f"B{r_item}"] = app
        ws4[f"B{r_item}"].alignment = align_center
        ws4[f"B{r_item}"].font = font_bold
        ws4[f"C{r_item}"] = prof
        ws4[f"C{r_item}"].alignment = align_left
        ws4.merge_cells(f"D{r_item}:F{r_item}")
        ws4[f"D{r_item}"] = dec
        ws4[f"D{r_item}"].alignment = align_left

        for col_l in ["A", "B", "C", "D", "E", "F"]:
            ws4[f"{col_l}{r_item}"].border = box_border

    widths_ws4 = {"A": 15, "B": 24, "C": 30, "D": 10, "E": 30, "F": 34}
    for col_l, w in widths_ws4.items():
        ws4.column_dimensions[col_l].width = w

    # =========================================================================
    # FEUILLE : Graphiques_et_Analyses
    # =========================================================================
    print("Création des visualisations graphiques...")
    ws5 = wb.create_sheet(title="Graphiques_et_Analyses")
    ws5.views.sheetView[0].showGridLines = True
    ws5.page_setup.orientation = ws5.ORIENTATION_LANDSCAPE
    ws5.page_setup.paperSize = ws5.PAPERSIZE_A4
    ws5.sheet_properties.pageSetUpPr.fitToPage = True
    ws5.page_setup.fitToWidth = 1

    ws5.merge_cells("A1:K1")
    ws5["A1"] = "ANALYSE VISUELLE DES PERFORMANCES — CLASSE DE 4ème"
    ws5["A1"].font = font_main_title
    ws5["A1"].fill = fill_navy
    ws5["A1"].alignment = align_center
    ws5.row_dimensions[1].height = 24

    chart1 = BarChart()
    chart1.type = "col"
    chart1.style = 10
    chart1.title = "Moyennes Générales des Élèves /20 (Séquence 1)"
    chart1.y_axis.title = "Moyenne /20"
    chart1.x_axis.title = "Élèves de 4ème"
    chart1.width = 18
    chart1.height = 10

    data1 = Reference(ws_s1, min_col=20, min_row=6, max_row=16)
    cats1 = Reference(ws_s1, min_col=2, min_row=7, max_row=16)
    chart1.add_data(data1, titles_from_data=True)
    chart1.set_categories(cats1)
    chart1.legend = None
    ws5.add_chart(chart1, "B3")

    chart2 = BarChart()
    chart2.type = "bar"
    chart2.style = 11
    chart2.title = "Comparatif des Moyennes de la Classe par Discipline /20"
    chart2.x_axis.title = "Moyenne /20"
    chart2.y_axis.title = "Discipline"
    chart2.width = 18
    chart2.height = 12

    data2 = Reference(ws_s1, min_col=4, min_row=17, max_col=17)
    cats2 = Reference(ws_s1, min_col=4, min_row=5, max_col=17)
    chart2.add_data(data2, from_rows=True, titles_from_data=False)
    chart2.set_categories(cats2)
    chart2.legend = None
    ws5.add_chart(chart2, "B24")

    # Supprimer la feuille par défaut si existante
    if "Sheet" in wb.sheetnames:
        del wb["Sheet"]

    wb.save(filepath)
    print(f"Classeur Annuel complet généré avec succès : {filepath}")
    print(f"Nombre total de feuilles créées : {len(wb.sheetnames)}")
    print("Liste des feuilles :", wb.sheetnames)

if __name__ == "__main__":
    create_annual_school_workbook()
