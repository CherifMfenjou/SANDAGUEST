#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Générateur des Classeurs Scolaires Annuels Complets (Séquences 1 à 6, Trimestres 1 à 3, Bilan Annuel)
Établissement : CES DE BILANGA-KOMBÉ / GSS BILANGA-KOMBE
Classes : 6ème, 5ème et 3ème — Année Scolaire 2026 - 2027
Modèles vierges prêts à remplir (capacité 30 élèves, liaisons dynamiques 100% automatisées)
Conforme aux normes officielles du MINESEC (Cameroun)
"""

import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference
from openpyxl.drawing.image import Image as OpenpyxlImage
from openpyxl.utils import column_index_from_string

MAX_ELEVES = 30
START_ROW = 7
END_ROW = START_ROW + MAX_ELEVES - 1  # 36

# Référentiel des matières 6ème et 5ème (Programme officiel MINESEC : sans PCT ni LV2, 12 disciplines, Coef 24)
SUBJECTS_6E_5E = [
    {"col": "D", "code": "FR-ORTHO", "nom": "Orthographe\n(Dictée)", "nom_long": "Orthographe (Dictée)", "coef": 1, "grp": "G1", "grp_label": "Groupe 1 : Littéraire", "prof": "Mr GUEBAMA"},
    {"col": "E", "code": "FR-ETUDE", "nom": "Étude de\ntexte", "nom_long": "Étude de texte", "coef": 1, "grp": "G1", "grp_label": "Groupe 1 : Littéraire", "prof": "Mr GUEBAMA"},
    {"col": "F", "code": "FR-EXPR", "nom": "Expression\nécrite", "nom_long": "Expression écrite", "coef": 2, "grp": "G1", "grp_label": "Groupe 1 : Littéraire", "prof": "Mr GUEBAMA"},
    {"col": "G", "code": "ANG", "nom": "Anglais", "nom_long": "Anglais", "coef": 3, "grp": "G1", "grp_label": "Groupe 1 : Littéraire", "prof": "Mme NTUBE"},
    {"col": "H", "code": "HIST", "nom": "Histoire", "nom_long": "Histoire", "coef": 2, "grp": "G1", "grp_label": "Groupe 1 : Littéraire", "prof": "MR BATOUMBOUK"},
    {"col": "I", "code": "GEO", "nom": "Géographie", "nom_long": "Géographie", "coef": 2, "grp": "G1", "grp_label": "Groupe 1 : Littéraire", "prof": "MR BATOUMBOUK"},
    {"col": "J", "code": "ECM", "nom": "ECM", "nom_long": "Éducation à la Citoyenneté et à la Morale", "coef": 2, "grp": "G1", "grp_label": "Groupe 1 : Littéraire", "prof": "MR BATOUMBOUK"},
    {"col": "K", "code": "MATH", "nom": "Maths", "nom_long": "Mathématiques", "coef": 4, "grp": "G2", "grp_label": "Groupe 2 : Scientifique", "prof": "Mr BIKAL"},
    {"col": "L", "code": "SVTEEHB", "nom": "SVTEEHB", "nom_long": "SVTEEHB", "coef": 2, "grp": "G2", "grp_label": "Groupe 2 : Scientifique", "prof": "Mme NYEMBA"},
    {"col": "M", "code": "INFO", "nom": "Informatique", "nom_long": "Informatique", "coef": 2, "grp": "G2", "grp_label": "Groupe 2 : Scientifique", "prof": "Mr EYA"},
    {"col": "N", "code": "EPS", "nom": "EPS", "nom_long": "Éducation Physique et Sportive", "coef": 2, "grp": "G3", "grp_label": "Groupe 3 : Développement", "prof": "Mr ATOMA"},
    {"col": "O", "code": "TM", "nom": "Travail\nManuel", "nom_long": "Travail Manuel (TM)", "coef": 1, "grp": "G3", "grp_label": "Groupe 3 : Développement", "prof": "Mr ATOMA"},
]

# Référentiel des matières 3ème (Programme officiel MINESEC : identique à 4e avec PCT + LV2, 14 disciplines, Coef 26 + 2)
SUBJECTS_3E = [
    {"col": "D", "code": "FR-ORTHO", "nom": "Orthographe\n(Dictée)", "nom_long": "Orthographe (Dictée)", "coef": 1, "grp": "G1", "grp_label": "Groupe 1 : Littéraire", "prof": "Mr GUEBAMA"},
    {"col": "E", "code": "FR-ETUDE", "nom": "Étude de\ntexte", "nom_long": "Étude de texte", "coef": 1, "grp": "G1", "grp_label": "Groupe 1 : Littéraire", "prof": "Mr GUEBAMA"},
    {"col": "F", "code": "FR-EXPR", "nom": "Expression\nécrite", "nom_long": "Expression écrite", "coef": 2, "grp": "G1", "grp_label": "Groupe 1 : Littéraire", "prof": "Mr GUEBAMA"},
    {"col": "G", "code": "ANG", "nom": "Anglais", "nom_long": "Anglais", "coef": 3, "grp": "G1", "grp_label": "Groupe 1 : Littéraire", "prof": "Mme NTUBE"},
    {"col": "H", "code": "HIST", "nom": "Histoire", "nom_long": "Histoire", "coef": 2, "grp": "G1", "grp_label": "Groupe 1 : Littéraire", "prof": "MR BATOUMBOUK"},
    {"col": "I", "code": "GEO", "nom": "Géographie", "nom_long": "Géographie", "coef": 2, "grp": "G1", "grp_label": "Groupe 1 : Littéraire", "prof": "MR BATOUMBOUK"},
    {"col": "J", "code": "ECM", "nom": "ECM", "nom_long": "Éducation à la Citoyenneté et à la Morale", "coef": 2, "grp": "G1", "grp_label": "Groupe 1 : Littéraire", "prof": "MR BATOUMBOUK"},
    {"col": "K", "code": "MATH", "nom": "Maths", "nom_long": "Mathématiques", "coef": 4, "grp": "G2", "grp_label": "Groupe 2 : Scientifique", "prof": "Mr BIKAL"},
    {"col": "L", "code": "SVTEEHB", "nom": "SVTEEHB", "nom_long": "SVTEEHB", "coef": 2, "grp": "G2", "grp_label": "Groupe 2 : Scientifique", "prof": "Mme NYEMBA"},
    {"col": "M", "code": "INFO", "nom": "Informatique", "nom_long": "Informatique", "coef": 2, "grp": "G2", "grp_label": "Groupe 2 : Scientifique", "prof": "Mr EYA"},
    {"col": "N", "code": "PCT", "nom": "PCT", "nom_long": "Physique - Chimie - Technologie (PCT)", "coef": 2, "grp": "G2", "grp_label": "Groupe 2 : Scientifique", "prof": "Mr THOM"},
    {"col": "O", "code": "EPS", "nom": "EPS", "nom_long": "Éducation Physique et Sportive", "coef": 2, "grp": "G3", "grp_label": "Groupe 3 : Développement", "prof": "Mr ATOMA"},
    {"col": "P", "code": "TM", "nom": "Travail\nManuel", "nom_long": "Travail Manuel (TM)", "coef": 1, "grp": "G3", "grp_label": "Groupe 3 : Développement", "prof": "Mr ATOMA"},
    {"col": "Q", "code": "LV2", "nom": "LV2\n(Esp / All)", "nom_long": "LV2 (Espagnol / Allemand)", "coef": 2, "grp": "LV2", "grp_label": "Langue Vivante 2", "prof": "Mr ATOMA / Mr NOFE"},
]

CLASSES_CONFIG = [
    {
        "filepath": "Gestion_Notes_6eme_CES_Bilanga_Kombe.xlsx",
        "label_court": "6ème",
        "label_complet": "6ème (Sous-cycle d'Observation)",
        "classe_future": "5ème",
        "classe_redouble": "6ème",
        "titre_annuel": "BILAN ANNUEL DES RÉSULTATS SCOLAIRES  —  DÉCISION D'ORIENTATION EN CLASSE DE 5ème",
        "subjects": SUBJECTS_6E_5E,
        "has_lv2": False,
        "tronc_commun_coef": 24,
        "coef_note": "Conforme à la circulaire MINESEC 6e/5e (Total 24)",
        "prof_principal": "À renseigner (Config_Coefficients)",
    },
    {
        "filepath": "Gestion_Notes_5eme_CES_Bilanga_Kombe.xlsx",
        "label_court": "5ème",
        "label_complet": "5ème (Sous-cycle d'Observation)",
        "classe_future": "4ème",
        "classe_redouble": "5ème",
        "titre_annuel": "BILAN ANNUEL DES RÉSULTATS SCOLAIRES  —  DÉCISION D'ORIENTATION EN CLASSE DE 4ème",
        "subjects": SUBJECTS_6E_5E,
        "has_lv2": False,
        "tronc_commun_coef": 24,
        "coef_note": "Conforme à la circulaire MINESEC 6e/5e (Total 24)",
        "prof_principal": "À renseigner (Config_Coefficients)",
    },
    {
        "filepath": "Gestion_Notes_3eme_CES_Bilanga_Kombe.xlsx",
        "label_court": "3ème",
        "label_complet": "3ème (Espagnol / Allemand — Préparation BEPC)",
        "classe_future": "2nde (Seconde)",
        "classe_redouble": "3ème",
        "titre_annuel": "BILAN ANNUEL DES RÉSULTATS SCOLAIRES  —  ORIENTATION EN SECONDE (BEPC)",
        "subjects": SUBJECTS_3E,
        "has_lv2": True,
        "tronc_commun_coef": 26,
        "coef_note": "Conforme à la circulaire MINESEC 4e/3e (26 + 2 LV2 = 28)",
        "prof_principal": "À renseigner (Config_Coefficients)",
    },
]


def create_class_workbook(cfg):
    wb = openpyxl.Workbook()
    subject_columns = cfg["subjects"]
    has_lv2 = cfg["has_lv2"]
    label_court = cfg["label_court"]
    label_complet = cfg["label_complet"]

    # Détermination dynamique des colonnes de synthèse
    if has_lv2:
        last_subj_col = "Q"
        col_pts, col_coef, col_moy, col_rang, col_app = "R", "S", "T", "U", "V"
        last_col = "V"
        cols_all = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T", "U", "V"]
        widths_seq = {
            "A": 4, "B": 32, "C": 6, "D": 11, "E": 11, "F": 11, "G": 10,
            "H": 10, "I": 11, "J": 9, "K": 10, "L": 11, "M": 12, "N": 9,
            "O": 8, "P": 11, "Q": 12, "R": 13, "S": 12, "T": 13, "U": 8, "V": 15
        }
        logo_seq_cell = "K1"
        left_hdr_end, right_hdr_start = "H1", "O1"
    else:
        last_subj_col = "O"
        col_pts, col_coef, col_moy, col_rang, col_app = "P", "Q", "R", "S", "T"
        last_col = "T"
        cols_all = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T"]
        widths_seq = {
            "A": 4, "B": 34, "C": 6, "D": 11, "E": 11, "F": 11, "G": 10,
            "H": 10, "I": 11, "J": 9, "K": 10, "L": 11, "M": 12, "N": 9,
            "O": 11, "P": 13, "Q": 12, "R": 14, "S": 8, "T": 15
        }
        logo_seq_cell = "J1"
        left_hdr_end, right_hdr_start = "G1", "N1"

    col_names = ["N°", "NOMS ET PRÉNOMS", "SEXE"] + [s["nom"] for s in subject_columns] + [
        "Total Points\nÉvalués", "Total Coefs\nÉvalués",
        "Moyenne /20", "Rang", "Appréciation\nMINESEC"
    ]

    # Lignes de statistiques & config
    r_stat_avg = END_ROW + 1   # 37
    r_stat_max = END_ROW + 2   # 38
    r_stat_min = END_ROW + 3   # 39
    r_stat_cnt = END_ROW + 4   # 40
    r_stat_pct = END_ROW + 5   # 41
    r_dash_hdr = END_ROW + 7   # 43

    # Lignes des responsables dans Config_Coefficients
    tot_c_row = 4 + len(subject_columns)  # 16 pour 6e/5e, 18 pour 3e
    r_resp_hdr = tot_c_row + 2            # 18 ou 20
    pp_row = r_resp_hdr + 1               # 19 ou 21
    chef_row = r_resp_hdr + 2             # 20 ou 22

    # --- STYLES GRAPHIQUES (identiques à la 4ème) ---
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

    # =========================================================================
    # FONCTION DE CRÉATION D'UNE FEUILLE DE SÉQUENCE (S1 à S6)
    # =========================================================================
    def build_sequence_sheet(sheet_title, seq_num, trim_num):
        ws = wb.create_sheet(title=sheet_title)
        ws.views.sheetView[0].showGridLines = True
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0

        # En-tête officiel bilingue avec Logo
        ws.merge_cells(f"A1:{left_hdr_end}")
        ws["A1"] = "RÉPUBLIQUE DU CAMEROUN\nPaix – Travail – Patrie\nMINISTÈRE DES ENSEIGNEMENTS SECONDAIRES\nDÉLÉGATION RÉGIONALE DU CENTRE\nCES DE BILANGA-KOMBÉ"
        ws["A1"].font = Font(name="Calibri", size=8.5, bold=True, color="1A365D")
        ws["A1"].alignment = align_center

        ws.merge_cells(f"{right_hdr_start}:{last_col}1")
        ws[right_hdr_start] = "REPUBLIC OF CAMEROON\nPeace – Work – Fatherland\nMINISTRY OF SECONDARY EDUCATION\nREGIONAL DELEGATION OF THE CENTRE\nGSS BILANGA-KOMBE"
        ws[right_hdr_start].font = Font(name="Calibri", size=8.5, bold=True, color="1A365D")
        ws[right_hdr_start].alignment = align_center
        ws.row_dimensions[1].height = 54

        if os.path.exists("logo_ces_bilanga_kombe_opt.png"):
            img = OpenpyxlImage("logo_ces_bilanga_kombe_opt.png")
            img.width = 54
            img.height = 54
            ws.add_image(img, logo_seq_cell)

        ws.merge_cells(f"A2:{last_col}2")
        ws["A2"] = f"RELEVÉ GÉNÉRAL DES NOTES — SÉQUENCE N°{seq_num} (TRIMESTRE {trim_num})"
        ws["A2"].font = font_main_title
        ws["A2"].fill = fill_navy
        ws["A2"].alignment = align_center
        ws.row_dimensions[2].height = 22

        ws.merge_cells(f"A3:{last_col}3")
        ws["A3"] = f'="CES DE BILANGA-KOMBÉ  |  ANNÉE SCOLAIRE 2026 - 2027  |  CLASSE : {label_complet}  |  EFFECTIF : " & COUNTIF(Saisie_Notes_S1!B7:B36,"?*") & " ÉLÈVES (CAPACITÉ {MAX_ELEVES})"'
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

        if has_lv2:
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
        else:
            ws.merge_cells("K4:M4")
            ws["K4"] = "GROUPE 2 : SCIENCES ET TECHNOLOGIES (COEF 8)"
            ws["K4"].font = font_section_header
            ws["K4"].fill = fill_teal_g2
            ws["K4"].alignment = align_center

            ws.merge_cells("N4:O4")
            ws["N4"] = "GROUPE 3 (COEF 3)"
            ws["N4"].font = font_section_header
            ws["N4"].fill = fill_purple_g3
            ws["N4"].alignment = align_center

        ws.merge_cells(f"{col_pts}4:{col_app}4")
        ws[f"{col_pts}4"] = f"RÉSULTATS SÉQUENCE {seq_num} (SYNTHÈSE ET RANG)"
        ws[f"{col_pts}4"].font = font_section_header
        ws[f"{col_pts}4"].fill = fill_navy
        ws[f"{col_pts}4"].alignment = align_center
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

        for s in subject_columns:
            cell = ws[f"{s['col']}6"]
            cell.value = s["coef"]
            cell.font = font_bold
            cell.alignment = align_center
            cell.fill = fill_highlight

        ws[f"{col_pts}6"] = "Points Max"
        ws[f"{col_pts}6"].font = font_bold
        ws[f"{col_pts}6"].alignment = align_center
        ws[f"{col_coef}6"] = sum(s["coef"] for s in subject_columns)
        ws[f"{col_coef}6"].font = font_bold
        ws[f"{col_coef}6"].alignment = align_center
        ws[f"{col_moy}6"] = "/20"
        ws[f"{col_moy}6"].font = font_bold
        ws[f"{col_moy}6"].alignment = align_center
        ws[f"{col_rang}6"] = "-"
        ws[f"{col_rang}6"].alignment = align_center
        ws[f"{col_app}6"] = "Profil"
        ws[f"{col_app}6"].font = font_bold
        ws[f"{col_app}6"].alignment = align_center

        for c in cols_all:
            ws[f"{c}6"].border = header_border
        ws.row_dimensions[6].height = 20

        # Lignes 7 à 36 : 30 élèves vierges prêts à remplir
        for idx in range(MAX_ELEVES):
            r = START_ROW + idx
            ws.row_dimensions[r].height = 20
            row_fill = fill_zebra if (idx % 2 == 1) else None

            ws[f"A{r}"] = idx + 1
            ws[f"A{r}"].alignment = align_center

            if seq_num == 1:
                ws[f"B{r}"] = None
                ws[f"C{r}"] = None
            else:
                ws[f"B{r}"] = f'=IF(Saisie_Notes_S1!B{r}="","",Saisie_Notes_S1!B{r})'
                ws[f"C{r}"] = f'=IF(Saisie_Notes_S1!C{r}="","",Saisie_Notes_S1!C{r})'

            ws[f"B{r}"].alignment = align_left
            ws[f"B{r}"].font = font_bold
            ws[f"C{r}"].alignment = align_center

            for s in subject_columns:
                cell = ws[f"{s['col']}{r}"]
                cell.value = None
                cell.number_format = "0.00"
                cell.alignment = align_center
                if row_fill:
                    cell.fill = row_fill
                cell.border = box_border

            # Formules de synthèse (gèrent proprement les lignes vides)
            ws[f"{col_pts}{r}"] = f'=IF(B{r}="","",SUMPRODUCT(D{r}:{last_subj_col}{r},$D$6:${last_subj_col}$6))'
            ws[f"{col_pts}{r}"].number_format = "0.00"
            ws[f"{col_pts}{r}"].alignment = align_center
            ws[f"{col_pts}{r}"].font = font_bold

            ws[f"{col_coef}{r}"] = f'=IF(B{r}="","",SUMPRODUCT(--(D{r}:{last_subj_col}{r}<>""),$D$6:${last_subj_col}$6))'
            ws[f"{col_coef}{r}"].number_format = "0"
            ws[f"{col_coef}{r}"].alignment = align_center
            ws[f"{col_coef}{r}"].font = font_bold

            ws[f"{col_moy}{r}"] = f'=IF(AND(ISNUMBER({col_coef}{r}),{col_coef}{r}>0),{col_pts}{r}/{col_coef}{r},"")'
            ws[f"{col_moy}{r}"].number_format = "0.00"
            ws[f"{col_moy}{r}"].alignment = align_center
            ws[f"{col_moy}{r}"].font = font_score
            ws[f"{col_moy}{r}"].fill = fill_highlight

            ws[f"{col_rang}{r}"] = f'=IF(ISNUMBER({col_moy}{r}),RANK({col_moy}{r},${col_moy}${START_ROW}:${col_moy}${END_ROW},0),"")'
            ws[f"{col_rang}{r}"].alignment = align_center
            ws[f"{col_rang}{r}"].font = font_bold

            ws[f"{col_app}{r}"] = (
                f'=IF(B{r}="","",IF(NOT(ISNUMBER({col_moy}{r})),"En attente",'
                f'IF({col_moy}{r}>=16,"Très Bien",IF({col_moy}{r}>=14,"Bien",'
                f'IF({col_moy}{r}>=12,"Assez Bien",IF({col_moy}{r}>=10,"Passable",'
                f'IF({col_moy}{r}>=8.5,"Médiocre",IF({col_moy}{r}>=6,"Faible","Très Faible"))))))))'
            )
            ws[f"{col_app}{r}"].alignment = align_center
            ws[f"{col_app}{r}"].font = font_bold

            # Colonne technique cachée Z sur S1 pour tri sans doublons du Palmarès
            if seq_num == 1:
                ws[f"Z{r}"] = f'=IF(ISNUMBER({col_moy}{r}),{col_moy}{r}-ROW()*0.000001,"")'

            for c in ["A", "B", "C", col_pts, col_coef, col_moy, col_rang, col_app]:
                ws[f"{c}{r}"].border = box_border
                if row_fill and c != col_moy:
                    ws[f"{c}{r}"].fill = row_fill

        if seq_num == 1:
            ws.column_dimensions["Z"].hidden = True

        # Lignes 37 à 41 : Statistiques par discipline
        stat_specs = [
            (r_stat_avg, "MOYENNE DE LA CLASSE", "AVERAGE", font_bold, fill_header, "0.00"),
            (r_stat_max, "NOTE MAXIMALE (MAX)", "MAX", font_bold, fill_success, "0.00"),
            (r_stat_min, "NOTE MINIMALE (MIN)", "MIN", font_bold, fill_warning, "0.00"),
            (r_stat_cnt, "NB D'ÉLÈVES AYANT LA MOYENNE (>= 10)", "COUNTIF_GE10", font_bold, None, "0"),
            (r_stat_pct, "TAUX DE RÉUSSITE PAR MATIÈRE (%)", "SUCCESS_RATE", font_bold, fill_highlight, "0.0%"),
        ]
        eval_cols = [s["col"] for s in subject_columns]

        for r_num, label, op, f_font, f_fill, num_fmt in stat_specs:
            ws.row_dimensions[r_num].height = 19
            ws.merge_cells(f"A{r_num}:C{r_num}")
            ws[f"A{r_num}"] = label
            ws[f"A{r_num}"].font = f_font
            ws[f"A{r_num}"].alignment = align_left
            ws[f"A{r_num}"].border = box_border
            ws[f"B{r_num}"].border = box_border
            ws[f"C{r_num}"].border = box_border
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

                rng = f"{c_let}{START_ROW}:{c_let}{END_ROW}"
                if op == "AVERAGE":
                    cell.value = f'=IF(COUNT({rng})>0,AVERAGE({rng}),"-")'
                elif op == "MAX":
                    cell.value = f'=IF(COUNT({rng})>0,MAX({rng}),"-")'
                elif op == "MIN":
                    cell.value = f'=IF(COUNT({rng})>0,MIN({rng}),"-")'
                elif op == "COUNTIF_GE10":
                    cell.value = f'=COUNTIF({rng},">=10")'
                elif op == "SUCCESS_RATE":
                    cell.value = f'=IF(COUNT({rng})>0,COUNTIF({rng},">=10")/COUNT({rng}),"-")'

            # Synthèse col_pts, col_coef, col_moy
            rng_pts = f"{col_pts}{START_ROW}:{col_pts}{END_ROW}"
            rng_coef = f"{col_coef}{START_ROW}:{col_coef}{END_ROW}"
            rng_moy = f"{col_moy}{START_ROW}:{col_moy}{END_ROW}"

            if op == "AVERAGE":
                ws[f"{col_pts}{r_num}"] = f'=IF(COUNT({rng_pts})>0,AVERAGE({rng_pts}),"-")'
                ws[f"{col_coef}{r_num}"] = f'=IF(COUNT({rng_coef})>0,AVERAGE({rng_coef}),"-")'
                ws[f"{col_moy}{r_num}"] = f'=IF(COUNT({rng_moy})>0,AVERAGE({rng_moy}),"-")'
                ws[f"{col_moy}{r_num}"].fill = fill_highlight
                ws[f"{col_moy}{r_num}"].font = font_score
            elif op == "MAX":
                ws[f"{col_pts}{r_num}"] = f'=IF(COUNT({rng_pts})>0,MAX({rng_pts}),"-")'
                ws[f"{col_coef}{r_num}"] = f'=IF(COUNT({rng_coef})>0,MAX({rng_coef}),"-")'
                ws[f"{col_moy}{r_num}"] = f'=IF(COUNT({rng_moy})>0,MAX({rng_moy}),"-")'
                ws[f"{col_moy}{r_num}"].font = font_bold
            elif op == "MIN":
                ws[f"{col_pts}{r_num}"] = f'=IF(COUNT({rng_pts})>0,MIN({rng_pts}),"-")'
                ws[f"{col_coef}{r_num}"] = f'=IF(COUNT({rng_coef})>0,MIN({rng_coef}),"-")'
                ws[f"{col_moy}{r_num}"] = f'=IF(COUNT({rng_moy})>0,MIN({rng_moy}),"-")'
                ws[f"{col_moy}{r_num}"].font = font_bold
            elif op == "COUNTIF_GE10":
                ws[f"{col_moy}{r_num}"] = f'=COUNTIF({rng_moy},">=10")'
                ws[f"{col_moy}{r_num}"].font = font_bold
            elif op == "SUCCESS_RATE":
                ws[f"{col_moy}{r_num}"] = f'=IF(COUNT({rng_moy})>0,COUNTIF({rng_moy},">=10")/COUNT({rng_moy}),"-")'
                ws[f"{col_moy}{r_num}"].font = font_bold
                ws[f"{col_moy}{r_num}"].number_format = "0.0%"
                ws[f"{col_moy}{r_num}"].fill = fill_success

            for col_end in [col_pts, col_coef, col_moy, col_rang, col_app]:
                ws[f"{col_end}{r_num}"].border = box_border
                ws[f"{col_end}{r_num}"].alignment = align_center
                if col_end in [col_pts, col_coef, col_moy]:
                    ws[f"{col_end}{r_num}"].number_format = num_fmt

        # Tableau récapitulatif MINESEC (à partir de r_dash_hdr = 43)
        ws.merge_cells(f"B{r_dash_hdr}:G{r_dash_hdr}")
        ws[f"B{r_dash_hdr}"] = f"BILAN OFFICIEL DE LA SÉQUENCE {seq_num} — STATISTIQUES MINESEC"
        ws[f"B{r_dash_hdr}"].font = font_section_header
        ws[f"B{r_dash_hdr}"].fill = fill_navy
        ws[f"B{r_dash_hdr}"].alignment = align_center
        ws.row_dimensions[r_dash_hdr].height = 22

        rng_nom = f"B{START_ROW}:B{END_ROW}"
        rng_sex = f"C{START_ROW}:C{END_ROW}"
        rng_moy = f"{col_moy}{START_ROW}:{col_moy}{END_ROW}"

        dash_items = [
            ("Effectif Total de la classe", f'=COUNTIF({rng_nom},"?*")', "élèves"),
            ("Effectif Garçons (M)", f'=COUNTIF({rng_sex},"M")', "garçons"),
            ("Effectif Filles (F)", f'=COUNTIF({rng_sex},"F")', "filles"),
            ("Moyenne Générale de la Classe", f'=IF(COUNT({rng_moy})>0,AVERAGE({rng_moy}),"-")', "/20"),
            ("Plus Forte Moyenne de la classe", f'=IF(COUNT({rng_moy})>0,MAX({rng_moy}),"-")', "/20"),
            ("Plus Faible Moyenne de la classe", f'=IF(COUNT({rng_moy})>0,MIN({rng_moy}),"-")', "/20"),
            ("Nombre d'Admis (Moyenne >= 10/20)", f'=COUNTIF({rng_moy},">=10")', "élèves"),
            ("Nombre d'Échoués (Moyenne < 10/20)", f'=IF(COUNT({rng_moy})>0,COUNTIF({rng_moy},"<10"),"-")', "élèves"),
            ("Taux Global de Réussite (%)", f'=IF(COUNT({rng_moy})>0,COUNTIF({rng_moy},">=10")/COUNT({rng_moy}),"-")', "%"),
            ("Taux de Réussite des Garçons", f'=IF(COUNTIFS({rng_sex},"M",{rng_moy},">=0")>0,COUNTIFS({rng_sex},"M",{rng_moy},">=10")/COUNTIFS({rng_sex},"M",{rng_moy},">=0"),"-")', "%"),
            ("Taux de Réussite des Filles", f'=IF(COUNTIFS({rng_sex},"F",{rng_moy},">=0")>0,COUNTIFS({rng_sex},"F",{rng_moy},">=10")/COUNTIFS({rng_sex},"F",{rng_moy},">=0"),"-")', "%"),
        ]

        for d_idx, (label, form, unit) in enumerate(dash_items):
            r_idx = r_dash_hdr + 1 + d_idx
            ws.row_dimensions[r_idx].height = 19
            ws.merge_cells(f"B{r_idx}:E{r_idx}")
            ws.merge_cells(f"F{r_idx}:G{r_idx}")

            ws[f"B{r_idx}"] = label
            ws[f"B{r_idx}"].font = font_bold
            ws[f"B{r_idx}"].alignment = align_left
            ws[f"B{r_idx}"].fill = fill_header

            ws[f"F{r_idx}"] = form
            ws[f"F{r_idx}"].font = font_bold
            ws[f"F{r_idx}"].alignment = align_center

            if "%" in unit:
                ws[f"F{r_idx}"].number_format = "0.0%"
                ws[f"F{r_idx}"].fill = fill_success
            elif "/20" in unit:
                ws[f"F{r_idx}"].number_format = "0.00"
                ws[f"F{r_idx}"].fill = fill_highlight
            else:
                ws[f"F{r_idx}"].number_format = "0"

            for col_l in ["B", "C", "D", "E", "F", "G"]:
                ws[f"{col_l}{r_idx}"].border = box_border

        # Tableau de l'Équipe Pédagogique (à droite du bilan MINESEC)
        ws.merge_cells(f"I{r_dash_hdr}:N{r_dash_hdr}")
        ws[f"I{r_dash_hdr}"] = "ÉQUIPE PÉDAGOGIQUE — PROFESSEURS (Modifiable dans 'Config_Coefficients')"
        ws[f"I{r_dash_hdr}"].font = font_section_header
        ws[f"I{r_dash_hdr}"].fill = fill_navy
        ws[f"I{r_dash_hdr}"].alignment = align_center

        r_prof_hdr = r_dash_hdr + 1
        ws[f"I{r_prof_hdr}"] = "DISCIPLINE / MATIÈRE"
        ws[f"I{r_prof_hdr}"].font = font_col_header
        ws[f"I{r_prof_hdr}"].fill = fill_header
        ws[f"I{r_prof_hdr}"].alignment = align_left
        ws[f"I{r_prof_hdr}"].border = header_border

        ws[f"J{r_prof_hdr}"] = "COEF"
        ws[f"J{r_prof_hdr}"].font = font_col_header
        ws[f"J{r_prof_hdr}"].fill = fill_header
        ws[f"J{r_prof_hdr}"].alignment = align_center
        ws[f"J{r_prof_hdr}"].border = header_border

        ws.merge_cells(f"K{r_prof_hdr}:N{r_prof_hdr}")
        ws[f"K{r_prof_hdr}"] = "ENSEIGNANT TITULAIRE (Liaison dynamique)"
        ws[f"K{r_prof_hdr}"].font = font_col_header
        ws[f"K{r_prof_hdr}"].fill = fill_selector
        ws[f"K{r_prof_hdr}"].alignment = align_left
        for col_l in ["K", "L", "M", "N"]:
            ws[f"{col_l}{r_prof_hdr}"].border = header_border

        for p_idx, s in enumerate(subject_columns):
            r_prof = r_prof_hdr + 1 + p_idx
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
            for col_l in ["K", "L", "M", "N"]:
                ws[f"{col_l}{r_prof}"].border = box_border

        r_pp_seq = r_prof_hdr + 1 + len(subject_columns)
        ws.row_dimensions[r_pp_seq].height = 20
        ws.merge_cells(f"I{r_pp_seq}:J{r_pp_seq}")
        ws[f"I{r_pp_seq}"] = "Professeur Principal :"
        ws[f"I{r_pp_seq}"].font = font_bold
        ws[f"I{r_pp_seq}"].alignment = align_left
        ws[f"I{r_pp_seq}"].border = box_border
        ws[f"J{r_pp_seq}"].border = box_border

        ws.merge_cells(f"K{r_pp_seq}:N{r_pp_seq}")
        ws[f"K{r_pp_seq}"] = f"=Config_Coefficients!D{pp_row}"
        ws[f"K{r_pp_seq}"].font = font_bold
        ws[f"K{r_pp_seq}"].fill = fill_highlight
        ws[f"K{r_pp_seq}"].alignment = align_left
        for col_l in ["K", "L", "M", "N"]:
            ws[f"{col_l}{r_pp_seq}"].border = box_border

        for c_letter, w in widths_seq.items():
            ws.column_dimensions[c_letter].width = w

        return ws

    # =========================================================================
    # CRÉATION DES 6 FEUILLES DE SÉQUENCES
    # =========================================================================
    ws_s1 = build_sequence_sheet("Saisie_Notes_S1", seq_num=1, trim_num=1)
    build_sequence_sheet("Saisie_Notes_S2", seq_num=2, trim_num=1)
    build_sequence_sheet("Saisie_Notes_S3", seq_num=3, trim_num=2)
    build_sequence_sheet("Saisie_Notes_S4", seq_num=4, trim_num=2)
    build_sequence_sheet("Saisie_Notes_S5", seq_num=5, trim_num=3)
    build_sequence_sheet("Saisie_Notes_S6", seq_num=6, trim_num=3)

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
        ws["A3"] = f'="Calcul combiné : Séquence {s_a_num} et Séquence {s_b_num}  |  Année : 2026-2027  |  Classe : {label_complet}  |  Effectif : " & COUNTIF(Saisie_Notes_S1!B7:B36,"?*") & " Élèves"'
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

        for idx in range(MAX_ELEVES):
            r = START_ROW + idx
            ws.row_dimensions[r].height = 19
            row_fill = fill_zebra if (idx % 2 == 1) else None

            ws[f"A{r}"] = idx + 1
            ws[f"A{r}"].alignment = align_center

            ws[f"B{r}"] = f'=IF(Saisie_Notes_S1!B{r}="","",Saisie_Notes_S1!B{r})'
            ws[f"B{r}"].alignment = align_left
            ws[f"B{r}"].font = font_bold

            ws[f"C{r}"] = f'=IF(Saisie_Notes_S1!C{r}="","",Saisie_Notes_S1!C{r})'
            ws[f"C{r}"].alignment = align_center

            ws[f"D{r}"] = f'=IF(ISNUMBER({s_a_name}!{col_moy}{r}),{s_a_name}!{col_moy}{r},"")'
            ws[f"D{r}"].number_format = "0.00"
            ws[f"D{r}"].alignment = align_center

            ws[f"E{r}"] = f'=IF(ISNUMBER({s_b_name}!{col_moy}{r}),{s_b_name}!{col_moy}{r},"")'
            ws[f"E{r}"].number_format = "0.00"
            ws[f"E{r}"].alignment = align_center

            ws[f"F{r}"] = f'=IF(AND(ISNUMBER(D{r}),ISNUMBER(E{r})),(D{r}+E{r})/2,IF(ISNUMBER(D{r}),D{r},IF(ISNUMBER(E{r}),E{r},"")))'
            ws[f"F{r}"].number_format = "0.00"
            ws[f"F{r}"].alignment = align_center
            ws[f"F{r}"].font = font_score
            ws[f"F{r}"].fill = fill_highlight

            ws[f"G{r}"] = f'=IF(ISNUMBER(F{r}),RANK(F{r},$F${START_ROW}:$F${END_ROW},0),"")'
            ws[f"G{r}"].font = font_bold
            ws[f"G{r}"].alignment = align_center

            ws[f"H{r}"] = (
                f'=IF(B{r}="","",IF(NOT(ISNUMBER(F{r})),"En attente",'
                f'IF(F{r}>=16,"Très Bien",IF(F{r}>=14,"Bien",IF(F{r}>=12,"Assez Bien",'
                f'IF(F{r}>=10,"Passable",IF(F{r}>=8.5,"Médiocre",IF(F{r}>=6,"Faible","Très Faible"))))))))'
            )
            ws[f"H{r}"].alignment = align_center
            ws[f"H{r}"].font = font_bold

            ws[f"I{r}"] = (
                f'=IF(B{r}="","",IF(NOT(ISNUMBER(F{r})),"-",'
                f'IF(F{r}>=16,"CTBA",IF(F{r}>=14,"CBA",IF(F{r}>=12,"CA",'
                f'IF(F{r}>=10,"CMA",IF(F{r}>=8.5,"ECA","NA")))))))'
            )
            ws[f"I{r}"].alignment = align_center

            ws[f"J{r}"] = (
                f'=IF(B{r}="","",IF(NOT(ISNUMBER(F{r})),"Non délibéré",'
                f'IF(F{r}>=14,"Tableau d\'Honneur + Félicitations",'
                f'IF(F{r}>=12,"Tableau d\'Honneur",'
                f'IF(F{r}>=10,"Encouragements",'
                f'IF(F{r}>=8.5,"Avertissement Travail","Blâme Travail"))))))'
            )
            ws[f"J{r}"].alignment = align_center
            ws[f"J{r}"].font = font_bold

            for col_l in ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"]:
                ws[f"{col_l}{r}"].border = box_border
                if row_fill and col_l != "F":
                    ws[f"{col_l}{r}"].fill = row_fill

        ws.row_dimensions[r_stat_avg].height = 20
        ws.merge_cells(f"A{r_stat_avg}:C{r_stat_avg}")
        ws[f"A{r_stat_avg}"] = "MOYENNE DE LA CLASSE"
        ws[f"A{r_stat_avg}"].font = font_bold
        ws[f"A{r_stat_avg}"].fill = fill_header
        ws[f"A{r_stat_avg}"].border = box_border
        ws[f"B{r_stat_avg}"].border = box_border
        ws[f"C{r_stat_avg}"].border = box_border

        ws[f"D{r_stat_avg}"] = f'=IF(COUNT(D{START_ROW}:D{END_ROW})>0,AVERAGE(D{START_ROW}:D{END_ROW}),"-")'
        ws[f"D{r_stat_avg}"].number_format = "0.00"
        ws[f"D{r_stat_avg}"].alignment = align_center

        ws[f"E{r_stat_avg}"] = f'=IF(COUNT(E{START_ROW}:E{END_ROW})>0,AVERAGE(E{START_ROW}:E{END_ROW}),"-")'
        ws[f"E{r_stat_avg}"].number_format = "0.00"
        ws[f"E{r_stat_avg}"].alignment = align_center

        ws[f"F{r_stat_avg}"] = f'=IF(COUNT(F{START_ROW}:F{END_ROW})>0,AVERAGE(F{START_ROW}:F{END_ROW}),"-")'
        ws[f"F{r_stat_avg}"].number_format = "0.00"
        ws[f"F{r_stat_avg}"].font = font_score
        ws[f"F{r_stat_avg}"].fill = fill_highlight
        ws[f"F{r_stat_avg}"].alignment = align_center

        for col_l in ["D", "E", "F", "G", "H", "I", "J"]:
            ws[f"{col_l}{r_stat_avg}"].border = box_border

        r_sig = r_stat_avg + 3
        ws[f"B{r_sig}"] = f'="Le Professeur Principal : " & Config_Coefficients!D{pp_row}'
        ws[f"B{r_sig}"].font = font_bold
        ws[f"C{r_sig+1}"] = "(Date & Signature)"
        ws[f"C{r_sig+1}"].font = font_small

        ws[f"H{r_sig}"] = f'="Le Chef d\'Établissement : " & Config_Coefficients!D{chef_row}'
        ws[f"H{r_sig}"].font = font_bold
        ws[f"I{r_sig+1}"] = "(Sceau & Signature)"
        ws[f"I{r_sig+1}"].font = font_small

        widths_trim = {"A": 5, "B": 34, "C": 7, "D": 13, "E": 13, "F": 15, "G": 9, "H": 16, "I": 14, "J": 28}
        for c_let, w in widths_trim.items():
            ws.column_dimensions[c_let].width = w

        return ws

    build_trimestre_sheet("Bilan_Trimestre_1", 1, "Saisie_Notes_S1", "Saisie_Notes_S2", 1, 2)
    build_trimestre_sheet("Bilan_Trimestre_2", 2, "Saisie_Notes_S3", "Saisie_Notes_S4", 3, 4)
    build_trimestre_sheet("Bilan_Trimestre_3", 3, "Saisie_Notes_S5", "Saisie_Notes_S6", 5, 6)

    # =========================================================================
    # FEUILLE : Bilan_Annuel
    # =========================================================================
    ws_annuel = wb.create_sheet(title="Bilan_Annuel")
    ws_annuel.views.sheetView[0].showGridLines = True
    ws_annuel.page_setup.orientation = ws_annuel.ORIENTATION_LANDSCAPE
    ws_annuel.page_setup.paperSize = ws_annuel.PAPERSIZE_A4
    ws_annuel.sheet_properties.pageSetUpPr.fitToPage = True
    ws_annuel.page_setup.fitToWidth = 1
    ws_annuel.page_setup.fitToHeight = 1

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
    ws_annuel["A2"] = cfg["titre_annuel"]
    ws_annuel["A2"].font = font_main_title
    ws_annuel["A2"].fill = fill_navy
    ws_annuel["A2"].alignment = align_center
    ws_annuel.row_dimensions[2].height = 22

    ws_annuel.merge_cells("A3:K3")
    ws_annuel["A3"] = f'="Synthèse des Trimestres 1, 2 et 3  |  Classe : {label_complet}  |  Année : 2026 - 2027  |  Effectif : " & COUNTIF(Saisie_Notes_S1!B7:B36,"?*") & " Élèves"'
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

    for idx in range(MAX_ELEVES):
        r = START_ROW + idx
        ws_annuel.row_dimensions[r].height = 19
        row_fill = fill_zebra if (idx % 2 == 1) else None

        ws_annuel[f"A{r}"] = idx + 1
        ws_annuel[f"A{r}"].alignment = align_center

        ws_annuel[f"B{r}"] = f'=IF(Saisie_Notes_S1!B{r}="","",Saisie_Notes_S1!B{r})'
        ws_annuel[f"B{r}"].alignment = align_left
        ws_annuel[f"B{r}"].font = font_bold

        ws_annuel[f"C{r}"] = f'=IF(Saisie_Notes_S1!C{r}="","",Saisie_Notes_S1!C{r})'
        ws_annuel[f"C{r}"].alignment = align_center

        ws_annuel[f"D{r}"] = f'=IF(ISNUMBER(Bilan_Trimestre_1!F{r}),Bilan_Trimestre_1!F{r},"")'
        ws_annuel[f"D{r}"].number_format = "0.00"
        ws_annuel[f"D{r}"].alignment = align_center

        ws_annuel[f"E{r}"] = f'=IF(ISNUMBER(Bilan_Trimestre_2!F{r}),Bilan_Trimestre_2!F{r},"")'
        ws_annuel[f"E{r}"].number_format = "0.00"
        ws_annuel[f"E{r}"].alignment = align_center

        ws_annuel[f"F{r}"] = f'=IF(ISNUMBER(Bilan_Trimestre_3!F{r}),Bilan_Trimestre_3!F{r},"")'
        ws_annuel[f"F{r}"].number_format = "0.00"
        ws_annuel[f"F{r}"].alignment = align_center

        ws_annuel[f"G{r}"] = f'=IF(COUNT(D{r}:F{r})>0,AVERAGE(D{r}:F{r}),"")'
        ws_annuel[f"G{r}"].number_format = "0.00"
        ws_annuel[f"G{r}"].alignment = align_center
        ws_annuel[f"G{r}"].font = font_score
        ws_annuel[f"G{r}"].fill = fill_highlight

        ws_annuel[f"H{r}"] = f'=IF(ISNUMBER(G{r}),RANK(G{r},$G${START_ROW}:$G${END_ROW},0),"")'
        ws_annuel[f"H{r}"].alignment = align_center
        ws_annuel[f"H{r}"].font = font_bold

        ws_annuel[f"I{r}"] = (
            f'=IF(B{r}="","",IF(NOT(ISNUMBER(G{r})),"En attente",'
            f'IF(G{r}>=16,"Très Bien",IF(G{r}>=14,"Bien",IF(G{r}>=12,"Assez Bien",'
            f'IF(G{r}>=10,"Passable",IF(G{r}>=8.5,"Médiocre","Faible")))))))'
        )
        ws_annuel[f"I{r}"].alignment = align_center
        ws_annuel[f"I{r}"].font = font_bold

        ws_annuel[f"J{r}"] = (
            f'=IF(B{r}="","",IF(AND(ISNUMBER(D{r}),ISNUMBER(E{r}),ISNUMBER(F{r})),'
            f'IF(G{r}>=10,"Admis(e) en classe supérieure",IF(G{r}>=8.5,"Délibération / À surveiller","Redouble la classe")),'
            f'IF(ISNUMBER(G{r}),"En cours d\'année (Provisoire)","Non évalué")))'
        )
        ws_annuel[f"J{r}"].alignment = align_center
        ws_annuel[f"J{r}"].font = font_bold

        ws_annuel[f"K{r}"] = (
            f'=IF(B{r}="","",IF(AND(ISNUMBER(D{r}),ISNUMBER(E{r}),ISNUMBER(F{r})),'
            f'IF(G{r}>=10,"{cfg["classe_future"]}","{cfg["classe_redouble"]}"),"En cours d\'évaluation"))'
        )
        ws_annuel[f"K{r}"].alignment = align_center
        ws_annuel[f"K{r}"].font = font_bold

        for col_l in ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K"]:
            ws_annuel[f"{col_l}{r}"].border = box_border
            if row_fill and col_l != "G":
                ws_annuel[f"{col_l}{r}"].fill = row_fill

    ws_annuel.row_dimensions[r_stat_avg].height = 20
    ws_annuel.merge_cells(f"A{r_stat_avg}:C{r_stat_avg}")
    ws_annuel[f"A{r_stat_avg}"] = "MOYENNE DE LA CLASSE"
    ws_annuel[f"A{r_stat_avg}"].font = font_bold
    ws_annuel[f"A{r_stat_avg}"].fill = fill_header
    for c_l in ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K"]:
        ws_annuel[f"{c_l}{r_stat_avg}"].border = box_border
    for c_l in ["D", "E", "F", "G"]:
        ws_annuel[f"{c_l}{r_stat_avg}"] = f'=IF(COUNT({c_l}{START_ROW}:{c_l}{END_ROW})>0,AVERAGE({c_l}{START_ROW}:{c_l}{END_ROW}),"-")'
        ws_annuel[f"{c_l}{r_stat_avg}"].number_format = "0.00"
        ws_annuel[f"{c_l}{r_stat_avg}"].alignment = align_center
    ws_annuel[f"G{r_stat_avg}"].font = font_score
    ws_annuel[f"G{r_stat_avg}"].fill = fill_highlight

    r_sig_an = r_stat_avg + 3
    ws_annuel[f"B{r_sig_an}"] = f'="Le Président du Conseil : " & Config_Coefficients!D{pp_row}'
    ws_annuel[f"B{r_sig_an}"].font = font_bold
    ws_annuel[f"I{r_sig_an}"] = f'="Le Chef d\'Établissement : " & Config_Coefficients!D{chef_row}'
    ws_annuel[f"I{r_sig_an}"].font = font_bold

    widths_annuel = {"A": 5, "B": 34, "C": 7, "D": 13, "E": 13, "F": 13, "G": 15, "H": 9, "I": 14, "J": 26, "K": 16}
    for c_let, w in widths_annuel.items():
        ws_annuel.column_dimensions[c_let].width = w

    # =========================================================================
    # FEUILLE : Palmarès_Officiel_S1 (Classement automatique par mérite)
    # =========================================================================
    ws_palmares = wb.create_sheet(title="Palmarès_Officiel_S1")
    ws_palmares.views.sheetView[0].showGridLines = True
    ws_palmares.page_setup.orientation = ws_palmares.ORIENTATION_LANDSCAPE
    ws_palmares.page_setup.paperSize = ws_palmares.PAPERSIZE_A4
    ws_palmares.sheet_properties.pageSetUpPr.fitToPage = True
    ws_palmares.page_setup.fitToWidth = 1
    ws_palmares.page_setup.fitToHeight = 1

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
    ws_palmares["A3"] = f'="Classe : {label_complet}  |  Année Scolaire : 2026-2027  |  Effectif : " & COUNTIF(Saisie_Notes_S1!B7:B36,"?*") & " élèves (Classement automatique)"'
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

    z_rng = f"Saisie_Notes_S1!$Z${START_ROW}:$Z${END_ROW}"
    for k in range(1, MAX_ELEVES + 1):
        r_dest = 5 + k
        ws_palmares.row_dimensions[r_dest].height = 19
        idx_match = f"MATCH(LARGE({z_rng},{k}),{z_rng},0)"

        ws_palmares[f"A{r_dest}"] = f'=IF(ISNUMBER(G{r_dest}),RANK(G{r_dest},$G$6:$G${5+MAX_ELEVES},0)&IF(RANK(G{r_dest},$G$6:$G${5+MAX_ELEVES},0)=1,"er","e"),"")'
        ws_palmares[f"A{r_dest}"].font = font_bold
        ws_palmares[f"A{r_dest}"].alignment = align_center
        if k <= 3:
            ws_palmares[f"A{r_dest}"].fill = fill_highlight

        ws_palmares[f"B{r_dest}"] = f'=IF(COUNT({z_rng})>={k},INDEX(Saisie_Notes_S1!$A${START_ROW}:$A${END_ROW},{idx_match}),"")'
        ws_palmares[f"B{r_dest}"].alignment = align_center

        ws_palmares[f"C{r_dest}"] = f'=IF(COUNT({z_rng})>={k},INDEX(Saisie_Notes_S1!$B${START_ROW}:$B${END_ROW},{idx_match}),"")'
        ws_palmares[f"C{r_dest}"].font = font_bold
        ws_palmares[f"C{r_dest}"].alignment = align_left

        ws_palmares[f"D{r_dest}"] = f'=IF(COUNT({z_rng})>={k},INDEX(Saisie_Notes_S1!$C${START_ROW}:$C${END_ROW},{idx_match}),"")'
        ws_palmares[f"D{r_dest}"].alignment = align_center

        ws_palmares[f"E{r_dest}"] = f'=IF(COUNT({z_rng})>={k},INDEX(Saisie_Notes_S1!${col_pts}${START_ROW}:${col_pts}${END_ROW},{idx_match}),"")'
        ws_palmares[f"E{r_dest}"].number_format = "0.00"
        ws_palmares[f"E{r_dest}"].alignment = align_center

        ws_palmares[f"F{r_dest}"] = f'=IF(COUNT({z_rng})>={k},INDEX(Saisie_Notes_S1!${col_coef}${START_ROW}:${col_coef}${END_ROW},{idx_match}),"")'
        ws_palmares[f"F{r_dest}"].alignment = align_center

        ws_palmares[f"G{r_dest}"] = f'=IF(COUNT({z_rng})>={k},INDEX(Saisie_Notes_S1!${col_moy}${START_ROW}:${col_moy}${END_ROW},{idx_match}),"")'
        ws_palmares[f"G{r_dest}"].font = font_score
        ws_palmares[f"G{r_dest}"].number_format = "0.00"
        ws_palmares[f"G{r_dest}"].alignment = align_center
        ws_palmares[f"G{r_dest}"].fill = fill_highlight

        ws_palmares[f"H{r_dest}"] = f'=IF(COUNT({z_rng})>={k},INDEX(Saisie_Notes_S1!${col_app}${START_ROW}:${col_app}${END_ROW},{idx_match}),"")'
        ws_palmares[f"H{r_dest}"].alignment = align_center
        ws_palmares[f"H{r_dest}"].font = font_bold

        ws_palmares[f"I{r_dest}"] = (
            f'=IF(NOT(ISNUMBER(G{r_dest})),"",'
            f'IF(G{r_dest}>=14,"Tableau d\'Honneur + Félicitations",'
            f'IF(G{r_dest}>=12,"Tableau d\'Honneur",'
            f'IF(G{r_dest}>=10,"Encouragements",'
            f'IF(G{r_dest}>=8.5,"Avertissement Travail","Blâme Travail")))))'
        )
        ws_palmares[f"I{r_dest}"].alignment = align_center
        ws_palmares[f"I{r_dest}"].font = font_bold

        for col_l in ["A", "B", "C", "D", "E", "F", "G", "H", "I"]:
            ws_palmares[f"{col_l}{r_dest}"].border = box_border

    r_sig_pv = 5 + MAX_ELEVES + 3
    ws_palmares[f"B{r_sig_pv}"] = f'="Le Professeur Principal : " & Config_Coefficients!D{pp_row}'
    ws_palmares[f"B{r_sig_pv}"].font = font_bold
    ws_palmares[f"G{r_sig_pv}"] = f'="Le Chef d\'Établissement : " & Config_Coefficients!D{chef_row}'
    ws_palmares[f"G{r_sig_pv}"].font = font_bold

    widths_pv = {"A": 8, "B": 6, "C": 34, "D": 8, "E": 14, "F": 13, "G": 15, "H": 18, "I": 30}
    for col_l, w in widths_pv.items():
        ws_palmares.column_dimensions[col_l].width = w

    # =========================================================================
    # FEUILLE : Bulletin_Individuel (Format Officiel A4 Imprimable)
    # =========================================================================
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
    ws_bulletin["A4"] = f"Choisir le N° de l'élève (1 à {MAX_ELEVES}) :"
    ws_bulletin["A4"].font = font_bold
    ws_bulletin["A4"].fill = fill_highlight

    ws_bulletin["C4"] = 1
    ws_bulletin["C4"].font = Font(name="Calibri", size=12, bold=True, color="1A365D")
    ws_bulletin["C4"].alignment = align_center
    ws_bulletin["C4"].fill = fill_selector
    ws_bulletin["C4"].border = Border(left=border_thick, right=border_thick, top=border_thick, bottom=border_thick)

    ws_bulletin.merge_cells("E4:H4")
    ws_bulletin["E4"] = f"Année Scolaire : 2026 - 2027  |  Classe : {label_court}"
    ws_bulletin["E4"].font = font_bold
    ws_bulletin["E4"].alignment = align_right

    ws_bulletin["A5"] = "Nom et Prénom :"
    ws_bulletin["A5"].font = font_bold
    ws_bulletin.merge_cells("B5:E5")
    ws_bulletin["B5"] = f'=IF(INDEX(Saisie_Notes_S1!B{START_ROW}:B{END_ROW},$C$4)="","(Saisir les élèves dans Saisie_Notes_S1)",INDEX(Saisie_Notes_S1!B{START_ROW}:B{END_ROW},$C$4))'
    ws_bulletin["B5"].font = Font(name="Calibri", size=10, bold=True, color="1A365D")

    ws_bulletin["F5"] = "Sexe :"
    ws_bulletin["F5"].font = font_bold
    ws_bulletin["G5"] = f'=IF(INDEX(Saisie_Notes_S1!C{START_ROW}:C{END_ROW},$C$4)="","-",INDEX(Saisie_Notes_S1!C{START_ROW}:C{END_ROW},$C$4))'
    ws_bulletin["G5"].font = font_bold
    ws_bulletin["G5"].alignment = align_center

    ws_bulletin["H5"] = f'="Effectif : " & COUNTIF(Saisie_Notes_S1!B{START_ROW}:B{END_ROW},"?*") & " élèves"'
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

    for idx, s in enumerate(subject_columns):
        r = 8 + idx
        col_s = s["col"]
        ws_bulletin.row_dimensions[r].height = 19

        ws_bulletin[f"A{r}"] = s["nom_long"]
        ws_bulletin[f"A{r}"].font = font_bold
        ws_bulletin[f"A{r}"].alignment = align_left

        ws_bulletin[f"B{r}"] = f"=Config_Coefficients!E{4 + idx}"
        ws_bulletin[f"B{r}"].font = font_small
        ws_bulletin[f"B{r}"].alignment = align_left

        ws_bulletin[f"C{r}"] = f'=IF(INDEX(Saisie_Notes_S1!{col_s}{START_ROW}:{col_s}{END_ROW},$C$4)="","",INDEX(Saisie_Notes_S1!{col_s}{START_ROW}:{col_s}{END_ROW},$C$4))'
        ws_bulletin[f"C{r}"].font = font_bold
        ws_bulletin[f"C{r}"].alignment = align_center
        ws_bulletin[f"C{r}"].number_format = "0.00"

        ws_bulletin[f"D{r}"] = s["coef"]
        ws_bulletin[f"D{r}"].font = font_bold
        ws_bulletin[f"D{r}"].alignment = align_center

        ws_bulletin[f"E{r}"] = f'=IF(ISNUMBER(C{r}),C{r}*D{r},"")'
        ws_bulletin[f"E{r}"].font = font_bold
        ws_bulletin[f"E{r}"].alignment = align_center
        ws_bulletin[f"E{r}"].number_format = "0.00"

        ws_bulletin[f"F{r}"] = f"=Saisie_Notes_S1!{col_s}{r_stat_avg}"
        ws_bulletin[f"F{r}"].alignment = align_center
        ws_bulletin[f"F{r}"].number_format = "0.00"

        ws_bulletin[f"G{r}"] = f'=IF(ISNUMBER(Saisie_Notes_S1!{col_s}{r_stat_max}),TEXT(Saisie_Notes_S1!{col_s}{r_stat_min},"0.0")&" - "&TEXT(Saisie_Notes_S1!{col_s}{r_stat_max},"0.0"),"-")'
        ws_bulletin[f"G{r}"].alignment = align_center

        ws_bulletin[f"H{r}"] = f'=IF(NOT(ISNUMBER(C{r})),"Non Évalué",IF(C{r}>=16,"Très Bien",IF(C{r}>=14,"Bien",IF(C{r}>=12,"Assez Bien",IF(C{r}>=10,"Passable",IF(C{r}>=8,"Insuffisant","Médiocre"))))))'
        ws_bulletin[f"H{r}"].alignment = align_center
        ws_bulletin[f"H{r}"].font = font_bold

        for col_l in ["A", "B", "C", "D", "E", "F", "G", "H"]:
            ws_bulletin[f"{col_l}{r}"].border = box_border

    tot_row = 8 + len(subject_columns)
    ws_bulletin.row_dimensions[tot_row].height = 22
    ws_bulletin.merge_cells(f"A{tot_row}:C{tot_row}")
    ws_bulletin[f"A{tot_row}"] = "TOTAL DES POINTS ÉVALUÉS"
    ws_bulletin[f"A{tot_row}"].font = font_bold
    ws_bulletin[f"A{tot_row}"].alignment = align_left
    ws_bulletin[f"A{tot_row}"].fill = fill_header

    ws_bulletin[f"D{tot_row}"] = f'=IF(ISNUMBER(INDEX(Saisie_Notes_S1!{col_coef}{START_ROW}:{col_coef}{END_ROW},$C$4)),INDEX(Saisie_Notes_S1!{col_coef}{START_ROW}:{col_coef}{END_ROW},$C$4),"-")'
    ws_bulletin[f"D{tot_row}"].font = font_bold
    ws_bulletin[f"D{tot_row}"].alignment = align_center
    ws_bulletin[f"D{tot_row}"].fill = fill_highlight

    ws_bulletin[f"E{tot_row}"] = f'=IF(ISNUMBER(INDEX(Saisie_Notes_S1!{col_pts}{START_ROW}:{col_pts}{END_ROW},$C$4)),INDEX(Saisie_Notes_S1!{col_pts}{START_ROW}:{col_pts}{END_ROW},$C$4),"-")'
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
    ws_bulletin[f"C{r_res+1}"] = f'=IF(ISNUMBER(INDEX(Saisie_Notes_S1!{col_moy}{START_ROW}:{col_moy}{END_ROW},$C$4)),INDEX(Saisie_Notes_S1!{col_moy}{START_ROW}:{col_moy}{END_ROW},$C$4),"-")'
    ws_bulletin[f"C{r_res+1}"].font = Font(name="Calibri", size=11, bold=True, color="1A365D")
    ws_bulletin[f"C{r_res+1}"].number_format = "0.00 / 20"
    ws_bulletin[f"C{r_res+1}"].alignment = align_center
    ws_bulletin[f"C{r_res+1}"].fill = fill_highlight

    ws_bulletin.merge_cells(f"A{r_res+2}:B{r_res+2}")
    ws_bulletin[f"A{r_res+2}"] = "RANG DE L'ÉLÈVE :"
    ws_bulletin[f"A{r_res+2}"].font = font_bold
    ws_bulletin.merge_cells(f"C{r_res+2}:D{r_res+2}")
    ws_bulletin[f"C{r_res+2}"] = f'=IF(ISNUMBER(INDEX(Saisie_Notes_S1!{col_rang}{START_ROW}:{col_rang}{END_ROW},$C$4)),INDEX(Saisie_Notes_S1!{col_rang}{START_ROW}:{col_rang}{END_ROW},$C$4)&" e / "&COUNTIF(Saisie_Notes_S1!B{START_ROW}:B{END_ROW},"?*"),"-")'
    ws_bulletin[f"C{r_res+2}"].font = font_bold
    ws_bulletin[f"C{r_res+2}"].alignment = align_center

    ws_bulletin.merge_cells(f"A{r_res+3}:B{r_res+3}")
    ws_bulletin[f"A{r_res+3}"] = "MOYENNE GÉNÉRALE CLASSE :"
    ws_bulletin.merge_cells(f"C{r_res+3}:D{r_res+3}")
    ws_bulletin[f"C{r_res+3}"] = f"=Saisie_Notes_S1!{col_moy}{r_stat_avg}"
    ws_bulletin[f"C{r_res+3}"].number_format = "0.00 / 20"
    ws_bulletin[f"C{r_res+3}"].alignment = align_center

    ws_bulletin.merge_cells(f"A{r_res+4}:B{r_res+4}")
    ws_bulletin[f"A{r_res+4}"] = "PLUS FORTE / PLUS FAIBLE :"
    ws_bulletin.merge_cells(f"C{r_res+4}:D{r_res+4}")
    ws_bulletin[f"C{r_res+4}"] = f'=IF(ISNUMBER(Saisie_Notes_S1!{col_moy}{r_stat_max}),TEXT(Saisie_Notes_S1!{col_moy}{r_stat_max},"0.00")&" / "&TEXT(Saisie_Notes_S1!{col_moy}{r_stat_min},"0.00"),"-")'
    ws_bulletin[f"C{r_res+4}"].alignment = align_center

    ws_bulletin.merge_cells(f"A{r_res+5}:B{r_res+5}")
    ws_bulletin[f"A{r_res+5}"] = "APPRÉCIATION GÉNÉRALE :"
    ws_bulletin.merge_cells(f"C{r_res+5}:D{r_res+5}")
    ws_bulletin[f"C{r_res+5}"] = f'=IF(INDEX(Saisie_Notes_S1!{col_app}{START_ROW}:{col_app}{END_ROW},$C$4)="","En attente",INDEX(Saisie_Notes_S1!{col_app}{START_ROW}:{col_app}{END_ROW},$C$4))'
    ws_bulletin[f"C{r_res+5}"].font = font_bold
    ws_bulletin[f"C{r_res+5}"].alignment = align_center

    ws_bulletin.merge_cells(f"E{r_res+1}:H{r_res+2}")
    ws_bulletin[f"E{r_res+1}"] = (
        f'="DÉCISION DU CONSEIL : "&IF(NOT(ISNUMBER(C{r_res+1})),"En attente de notes",'
        f'IF(C{r_res+1}>=14,"Tableau d\'Honneur + Félicitations",'
        f'IF(C{r_res+1}>=12,"Tableau d\'Honneur",'
        f'IF(C{r_res+1}>=10,"Encouragements",'
        f'IF(C{r_res+1}>=8.5,"Avertissement Travail","Blâme Travail")))))'
    )
    ws_bulletin[f"E{r_res+1}"].font = Font(name="Calibri", size=10, bold=True, color="1A365D")
    ws_bulletin[f"E{r_res+1}"].alignment = align_center
    ws_bulletin[f"E{r_res+1}"].fill = fill_success

    ws_bulletin.merge_cells(f"E{r_res+3}:F{r_res+3}")
    ws_bulletin[f"E{r_res+3}"] = f'="Le Professeur Principal"&CHAR(10)&"("&Config_Coefficients!D{pp_row}&")"'
    ws_bulletin[f"E{r_res+3}"].font = font_bold
    ws_bulletin[f"E{r_res+3}"].alignment = align_center

    ws_bulletin.merge_cells(f"G{r_res+3}:H{r_res+3}")
    ws_bulletin[f"G{r_res+3}"] = f'="Le Chef d\'Établissement"&CHAR(10)&"("&Config_Coefficients!D{chef_row}&")"'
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

    for sub_r in range(r_res + 1, r_res + 6):
        ws_bulletin.row_dimensions[sub_r].height = 19
        for col_l in ["A", "B", "C", "D", "E", "F", "G", "H"]:
            ws_bulletin[f"{col_l}{sub_r}"].border = box_border

    widths_ws3 = {"A": 25, "B": 22, "C": 10, "D": 7, "E": 13, "F": 11, "G": 16, "H": 22}
    for col_l, w in widths_ws3.items():
        ws_bulletin.column_dimensions[col_l].width = w

    # =========================================================================
    # FEUILLE : Config_Coefficients
    # =========================================================================
    ws4 = wb.create_sheet(title="Config_Coefficients")
    ws4.views.sheetView[0].showGridLines = True
    ws4.page_setup.orientation = ws4.ORIENTATION_LANDSCAPE
    ws4.page_setup.paperSize = ws4.PAPERSIZE_A4
    ws4.sheet_properties.pageSetUpPr.fitToPage = True
    ws4.page_setup.fitToWidth = 1
    ws4.page_setup.fitToHeight = 1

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
    ws4["A2"] = f"RÉFÉRENTIEL DES ENSEIGNANTS, COEFFICIENTS ET BARÈME OFFICIEL (MINESEC) — CLASSE DE {label_court.upper()}"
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

    for idx, s in enumerate(subject_columns):
        r = 4 + idx
        ws4.row_dimensions[r].height = 20
        ws4[f"A{r}"] = s["code"]
        ws4[f"A{r}"].alignment = align_center
        ws4[f"B{r}"] = s["grp_label"]
        ws4[f"B{r}"].alignment = align_left
        ws4[f"C{r}"] = s["nom_long"]
        ws4[f"C{r}"].alignment = align_left
        ws4[f"C{r}"].font = font_bold
        ws4[f"D{r}"] = s["coef"]
        ws4[f"D{r}"].alignment = align_center
        ws4[f"D{r}"].font = font_bold

        ws4[f"E{r}"] = s["prof"]
        ws4[f"E{r}"].alignment = align_left
        ws4[f"E{r}"].font = Font(name="Calibri", size=10, bold=True, color="1A365D")
        ws4[f"E{r}"].fill = fill_selector

        ws4[f"F{r}"] = "Prêt pour saisie Séquences 1 à 6"
        ws4[f"F{r}"].alignment = align_left
        for col_l in ["A", "B", "C", "D", "E", "F"]:
            ws4[f"{col_l}{r}"].border = box_border

    ws4.row_dimensions[tot_c_row].height = 22
    ws4.merge_cells(f"A{tot_c_row}:C{tot_c_row}")
    ws4[f"A{tot_c_row}"] = f"TOTAL DES COEFFICIENTS OFFICIELS ({label_court})"
    ws4[f"A{tot_c_row}"].font = font_bold
    ws4[f"A{tot_c_row}"].alignment = align_left
    ws4[f"A{tot_c_row}"].fill = fill_highlight

    ws4[f"D{tot_c_row}"] = f"=SUM(D4:D{tot_c_row - 1})"
    ws4[f"D{tot_c_row}"].font = font_score
    ws4[f"D{tot_c_row}"].alignment = align_center
    ws4[f"D{tot_c_row}"].fill = fill_highlight

    ws4[f"E{tot_c_row}"] = f"{len(subject_columns)} Disciplines au total"
    ws4[f"E{tot_c_row}"].font = font_bold
    ws4[f"E{tot_c_row}"].alignment = align_center

    ws4[f"F{tot_c_row}"] = cfg["coef_note"]
    ws4[f"F{tot_c_row}"].font = font_bold

    for col_l in ["A", "B", "C", "D", "E", "F"]:
        ws4[f"{col_l}{tot_c_row}"].border = total_border

    # Section Responsables
    ws4.merge_cells(f"A{r_resp_hdr}:F{r_resp_hdr}")
    ws4[f"A{r_resp_hdr}"] = "RESPONSABLES PÉDAGOGIQUES ET ADMINISTRATIFS DE LA CLASSE (Saisie / Modification en ligne)"
    ws4[f"A{r_resp_hdr}"].font = font_section_header
    ws4[f"A{r_resp_hdr}"].fill = fill_navy
    ws4[f"A{r_resp_hdr}"].alignment = align_center
    ws4.row_dimensions[r_resp_hdr].height = 20

    ws4.merge_cells(f"A{pp_row}:C{pp_row}")
    ws4[f"A{pp_row}"] = f"Professeur Principal de {label_court} :"
    ws4[f"A{pp_row}"].font = font_bold
    ws4[f"A{pp_row}"].alignment = align_left
    ws4.merge_cells(f"D{pp_row}:F{pp_row}")
    ws4[f"D{pp_row}"] = cfg["prof_principal"]
    ws4[f"D{pp_row}"].font = Font(name="Calibri", size=10, bold=True, color="1A365D")
    ws4[f"D{pp_row}"].fill = fill_selector
    ws4[f"D{pp_row}"].alignment = align_left
    ws4.row_dimensions[pp_row].height = 20
    for col in ["A", "B", "C", "D", "E", "F"]:
        ws4[f"{col}{pp_row}"].border = box_border

    ws4.merge_cells(f"A{chef_row}:C{chef_row}")
    ws4[f"A{chef_row}"] = "Chef d'Établissement :"
    ws4[f"A{chef_row}"].font = font_bold
    ws4[f"A{chef_row}"].alignment = align_left
    ws4.merge_cells(f"D{chef_row}:F{chef_row}")
    ws4[f"D{chef_row}"] = "Le Chef d'Établissement"
    ws4[f"D{chef_row}"].font = Font(name="Calibri", size=10, bold=True, color="1A365D")
    ws4[f"D{chef_row}"].fill = fill_selector
    ws4[f"D{chef_row}"].alignment = align_left
    ws4.row_dimensions[chef_row].height = 20
    for col in ["A", "B", "C", "D", "E", "F"]:
        ws4[f"{col}{chef_row}"].border = box_border

    r_scale = chef_row + 2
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

    widths_ws4 = {"A": 15, "B": 24, "C": 32, "D": 12, "E": 30, "F": 36}
    for col_l, w in widths_ws4.items():
        ws4.column_dimensions[col_l].width = w

    # =========================================================================
    # FEUILLE : Graphiques_et_Analyses
    # =========================================================================
    ws5 = wb.create_sheet(title="Graphiques_et_Analyses")
    ws5.views.sheetView[0].showGridLines = True
    ws5.page_setup.orientation = ws5.ORIENTATION_LANDSCAPE
    ws5.page_setup.paperSize = ws5.PAPERSIZE_A4
    ws5.sheet_properties.pageSetUpPr.fitToPage = True
    ws5.page_setup.fitToWidth = 1

    ws5.merge_cells("A1:K1")
    ws5["A1"] = f"ANALYSE VISUELLE DES PERFORMANCES — CLASSE DE {label_court.upper()}"
    ws5["A1"].font = font_main_title
    ws5["A1"].fill = fill_navy
    ws5["A1"].alignment = align_center
    ws5.row_dimensions[1].height = 24

    col_moy_idx = column_index_from_string(col_moy)
    last_subj_idx = column_index_from_string(last_subj_col)

    chart1 = BarChart()
    chart1.type = "col"
    chart1.style = 10
    chart1.title = f"Moyennes Générales des Élèves /20 (Séquence 1 — {label_court})"
    chart1.y_axis.title = "Moyenne /20"
    chart1.x_axis.title = f"Élèves de {label_court}"
    chart1.width = 20
    chart1.height = 10

    data1 = Reference(ws_s1, min_col=col_moy_idx, min_row=6, max_row=END_ROW)
    cats1 = Reference(ws_s1, min_col=2, min_row=START_ROW, max_row=END_ROW)
    chart1.add_data(data1, titles_from_data=True)
    chart1.set_categories(cats1)
    chart1.legend = None
    ws5.add_chart(chart1, "B3")

    chart2 = BarChart()
    chart2.type = "bar"
    chart2.style = 11
    chart2.title = f"Comparatif des Moyennes de la Classe par Discipline /20 ({label_court})"
    chart2.x_axis.title = "Moyenne /20"
    chart2.y_axis.title = "Discipline"
    chart2.width = 20
    chart2.height = 12

    data2 = Reference(ws_s1, min_col=4, min_row=r_stat_avg, max_col=last_subj_idx)
    cats2 = Reference(ws_s1, min_col=4, min_row=5, max_col=last_subj_idx)
    chart2.add_data(data2, from_rows=True, titles_from_data=False)
    chart2.set_categories(cats2)
    chart2.legend = None
    ws5.add_chart(chart2, "B24")

    if "Sheet" in wb.sheetnames:
        del wb["Sheet"]

    wb.save(cfg["filepath"])
    print(f"[OK] {cfg['filepath']} généré ({len(wb.sheetnames)} feuilles, {len(subject_columns)} matières, capacité {MAX_ELEVES} élèves)")


def main():
    for cfg in CLASSES_CONFIG:
        create_class_workbook(cfg)


if __name__ == "__main__":
    main()

