#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Générateur des 10 Bulletins Scolaires Individuels en PDF
Établissement : CES DE BILANGA-KOMBÉ / GSS BILANGA-KOMBE
Année Scolaire : 2026 - 2027 | Classe : 4ème (4e Espagnol) | Séquence N°1
Personnalisé avec Logo officiel et Noms des Enseignants titulaires
"""

import os
import base64
import subprocess

# Chargement du Logo Officiel en Base64
logo_path = "logo_ces_bilanga_kombe_opt.png"
if not os.path.exists(logo_path):
    logo_path = "logo_ces_bilanga_kombe.png"

with open(logo_path, "rb") as f:
    logo_b64 = base64.b64encode(f.read()).decode("utf-8")

# Référentiel des Matières, Coefficients et Enseignants
matieres_config = [
    {"code": "ortho", "nom": "Orthographe (Dictée)", "prof": "Mr GUEBAMA", "coef": 1},
    {"code": "etude", "nom": "Étude de texte", "prof": "Mr GUEBAMA", "coef": 1},
    {"code": "expr", "nom": "Expression écrite", "prof": "Mr GUEBAMA", "coef": 2},
    {"code": "anglais", "nom": "Anglais", "prof": "Mme NTUBE", "coef": 3},
    {"code": "hist", "nom": "Histoire", "prof": "MR BATOUMBOUK", "coef": 2},
    {"code": "geo", "nom": "Géographie", "prof": "MR BATOUMBOUK", "coef": 2},
    {"code": "ecm", "nom": "ECM", "prof": "MR BATOUMBOUK", "coef": 2},
    {"code": "maths", "nom": "Mathématiques", "prof": "Mr BIKAL", "coef": 4},
    {"code": "svt", "nom": "SVTEEHB", "prof": "Mme NYEMBA", "coef": 2},
    {"code": "info", "nom": "Informatique", "prof": "Mr EYA", "coef": 2},
    {"code": "pct", "nom": "PCT", "prof": "Mr THOM", "coef": 2},
    {"code": "eps", "nom": "EPS", "prof": "Mr ATOMA", "coef": 2},
    {"code": "tm", "nom": "Travail Manuel (TM)", "prof": "Mr ATOMA", "coef": 1},
    {"code": "esp", "nom": "Espagnol (LV2 - Option)", "prof": "Mr ATOMA", "coef": 2},
]

# Données des 10 élèves avec notes réelles de la Séquence 1 (y compris EPS et TM)
eleves = [
    {"num": 1, "nom": "ATOMA MBALLA Lionelle Achille", "sexe": "F", 
     "ortho": 0.0, "etude": 7.5, "expr": 6.0, "anglais": 14.0, "hist": 10.0, "geo": None, 
     "ecm": 7.0, "maths": 9.5, "svt": None, "info": 17.0, "pct": 5.0, "eps": 18.0, "tm": 19.0, "esp": 18.0},
    
    {"num": 2, "nom": "AWONO NDZANA Urbain Roméo", "sexe": "M", 
     "ortho": 0.0, "etude": 10.0, "expr": 7.0, "anglais": 6.0, "hist": 7.0, "geo": None, 
     "ecm": 4.0, "maths": 5.0, "svt": None, "info": 10.5, "pct": 4.25, "eps": 20.0, "tm": 19.0, "esp": 10.0},
    
    {"num": 3, "nom": "BETSI MIMBANGA Hélène Vanessa", "sexe": "F", 
     "ortho": 0.0, "etude": 7.5, "expr": 6.0, "anglais": 12.0, "hist": 6.0, "geo": None, 
     "ecm": 8.0, "maths": 4.5, "svt": None, "info": 13.0, "pct": 4.5, "eps": 17.0, "tm": 19.0, "esp": 18.0},
    
    {"num": 4, "nom": "BILA ENAMA Joseph Joël", "sexe": "M", 
     "ortho": 0.0, "etude": 14.0, "expr": 4.5, "anglais": 9.0, "hist": 8.0, "geo": None, 
     "ecm": 4.0, "maths": 4.0, "svt": None, "info": 13.5, "pct": 8.25, "eps": 11.0, "tm": 14.0, "esp": 13.0},
    
    {"num": 5, "nom": "CHANGKWI KINGSLEY NEMLACK", "sexe": "M", 
     "ortho": 2.5, "etude": 8.5, "expr": 5.5, "anglais": 14.0, "hist": 12.5, "geo": None, 
     "ecm": 9.0, "maths": 6.0, "svt": None, "info": 10.0, "pct": 5.0, "eps": 18.0, "tm": 19.0, "esp": 9.0},
    
    {"num": 6, "nom": "MADOH Émilienne", "sexe": "F", 
     "ortho": 0.0, "etude": 10.0, "expr": 6.0, "anglais": 9.0, "hist": 7.0, "geo": None, 
     "ecm": 7.0, "maths": 6.0, "svt": None, "info": 10.0, "pct": 4.5, "eps": 16.0, "tm": 19.0, "esp": 16.0},
    
    {"num": 7, "nom": "MVONDO BILOA Rodrigue", "sexe": "M", 
     "ortho": 0.0, "etude": 0.0, "expr": 10.0, "anglais": 5.0, "hist": 8.5, "geo": None, 
     "ecm": 15.0, "maths": 6.0, "svt": None, "info": 14.0, "pct": 6.5, "eps": 11.0, "tm": 14.0, "esp": 13.0},
    
    {"num": 8, "nom": "NDJOUA Grâce", "sexe": "F", 
     "ortho": 0.0, "etude": 6.5, "expr": 7.0, "anglais": 8.0, "hist": 9.0, "geo": None, 
     "ecm": 8.0, "maths": 8.0, "svt": None, "info": 6.5, "pct": 6.5, "eps": 18.0, "tm": 19.0, "esp": 13.0},
    
    {"num": 9, "nom": "NGAH ATOMA Jacqueline Andreina", "sexe": "F", 
     "ortho": 0.0, "etude": 10.0, "expr": 8.0, "anglais": 12.0, "hist": 12.0, "geo": None, 
     "ecm": 8.0, "maths": 6.5, "svt": None, "info": 12.5, "pct": 3.5, "eps": 18.0, "tm": 19.0, "esp": 19.0},
    
    {"num": 10, "nom": "TSALA MIMBANGA Brenda", "sexe": "F", 
     "ortho": 0.0, "etude": 0.0, "expr": 5.0, "anglais": 10.0, "hist": 5.0, "geo": None, 
     "ecm": 8.0, "maths": 4.5, "svt": None, "info": 1.5, "pct": 1.0, "eps": 17.0, "tm": 19.0, "esp": 15.0},
]

# Calcul des statistiques par matière
for m in matieres_config:
    vals = [e[m["code"]] for e in eleves if e[m["code"]] is not None]
    if vals:
        m["moy_cl"] = f"{sum(vals) / len(vals):.2f}"
        m["min"] = f"{min(vals):.2f}"
        m["max"] = f"{max(vals):.2f}"
    else:
        m["moy_cl"] = "-"
        m["min"] = "-"
        m["max"] = "-"

# Calcul des totaux et moyennes individuelles
for e in eleves:
    pts = 0.0
    c_tot = 0
    for m in matieres_config:
        val = e[m["code"]]
        if val is not None:
            pts += val * m["coef"]
            c_tot += m["coef"]
    e["pts_tot"] = pts
    e["coef_tot"] = c_tot
    e["moyenne"] = pts / c_tot if c_tot > 0 else 0.0

# Classement par ordre de mérite
sorted_eleves = sorted(eleves, key=lambda x: x["moyenne"], reverse=True)
for idx, e in enumerate(sorted_eleves, start=1):
    suffix = "ère" if idx == 1 and e["sexe"] == "F" else ("er" if idx == 1 else "e")
    e["rang"] = f"{idx}{suffix} / 10"
    
    # Décision officielle MINESEC
    moy = e["moyenne"]
    if moy >= 14.0:
        e["decision"] = "Tableau d'Honneur + Félicitations"
    elif moy >= 12.0:
        e["decision"] = "Tableau d'Honneur + Encouragements"
    elif moy >= 10.0:
        e["decision"] = "Encouragements (Tableau d'Honneur)"
    elif moy >= 8.5:
        e["decision"] = "Avertissement Travail"
    else:
        e["decision"] = "Blâme Travail"

# Statistiques générales de la classe
all_moys = [e["moyenne"] for e in eleves]
classe_moy = sum(all_moys) / len(all_moys)
classe_max = max(all_moys)
classe_min = min(all_moys)

def get_mention(note):
    if note is None: return "Non Évalué"
    if note >= 16: return "Très Bien"
    if note >= 14: return "Bien"
    if note >= 12: return "Assez Bien"
    if note >= 10: return "Passable"
    if note >= 8.5: return "Insuffisant"
    if note >= 6: return "Faible"
    return "Médiocre"

def generate_bulletin_html(e):
    rows_html = ""
    for m in matieres_config:
        val = e.get(m["code"])
        c = m["coef"]
        if val is not None:
            tot_nc = val * c
            val_str = f"{val:.2f}"
            tot_str = f"{tot_nc:.2f}"
            app_str = get_mention(val)
        else:
            val_str = ""
            tot_str = ""
            app_str = "Non Évalué"

        ext_str = f"{m['min']} - {m['max']}" if m['min'] != "-" else "-"
        moy_str = m['moy_cl']

        rows_html += f"""
        <tr>
            <td style="font-weight: 600;">{m['nom']}</td>
            <td style="font-style: italic; font-size: 8pt; color: #2D3748; font-weight: 500;">{m['prof']}</td>
            <td style="text-align: center; font-weight: 700; color: #1A365D;">{val_str}</td>
            <td style="text-align: center; font-weight: 600;">{c}</td>
            <td style="text-align: center; font-weight: 700;">{tot_str}</td>
            <td style="text-align: center;">{moy_str}</td>
            <td style="text-align: center; font-size: 8pt;">{ext_str}</td>
            <td style="text-align: center; font-weight: 600;">{app_str}</td>
        </tr>
        """

    mention_gen = get_mention(e["moyenne"])
    
    # Couleur du badge de décision
    decision_bg = "#C6F6D5" if e["moyenne"] >= 10.0 else ("#FEFCBF" if e["moyenne"] >= 8.5 else "#FED7D7")
    decision_color = "#22543D" if e["moyenne"] >= 10.0 else ("#744210" if e["moyenne"] >= 8.5 else "#742A2A")

    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<style>
    @page {{
        size: A4 portrait;
        margin: 8mm 12mm 8mm 12mm;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        color: #1A202C;
        background: #FFFFFF;
        font-size: 9pt;
        line-height: 1.35;
    }}
    .header-bilingual {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        text-align: center;
        font-size: 7.5pt;
        font-weight: 600;
        color: #1A365D;
        line-height: 1.25;
        border-bottom: 2px solid #1A365D;
        padding-bottom: 5px;
        margin-bottom: 6px;
    }}
    .col-left {{ text-align: left; width: 38%; }}
    .col-center {{ text-align: center; width: 24%; }}
    .col-right {{ text-align: right; width: 38%; }}
    .school-logo {{
        height: 64px;
        width: 64px;
        object-fit: contain;
        display: block;
        margin: 0 auto;
    }}
    
    .title-banner {{
        background: #1A365D;
        color: #FFFFFF;
        text-align: center;
        font-size: 11pt;
        font-weight: 800;
        padding: 5px 0;
        border-radius: 4px;
        margin-bottom: 6px;
        letter-spacing: 0.5px;
    }}

    .student-cartridge {{
        display: flex;
        justify-content: space-between;
        background: #F7FAFC;
        border: 1px solid #CBD5E0;
        border-radius: 4px;
        padding: 6px 12px;
        margin-bottom: 6px;
        font-size: 9pt;
    }}
    .student-cartridge strong {{ color: #1A365D; }}

    table.bulletin-table {{
        width: 100%;
        border-collapse: collapse;
        margin-bottom: 6px;
        font-size: 8pt;
    }}
    table.bulletin-table th, table.bulletin-table td {{
        border: 1px solid #CBD5E0;
        padding: 3.5px 6px;
    }}
    table.bulletin-table th {{
        background: #EDF2F7;
        color: #1A202C;
        font-weight: 700;
        text-align: center;
        font-size: 8pt;
    }}
    table.bulletin-table tr:nth-child(even) {{
        background: #F7FAFC;
    }}
    .total-row td {{
        background: #FEFCBF !important;
        font-weight: 800;
        border-top: 2px solid #1A365D !important;
    }}

    .bottom-container {{
        display: flex;
        gap: 10px;
        margin-top: 4px;
    }}
    .bottom-box {{
        flex: 1;
        border: 1px solid #CBD5E0;
        border-radius: 4px;
        overflow: hidden;
    }}
    .box-header {{
        background: #1A365D;
        color: #FFFFFF;
        font-size: 8.5pt;
        font-weight: 700;
        text-align: center;
        padding: 3px;
    }}
    .box-body {{
        padding: 6px 10px;
        font-size: 8.5pt;
    }}
    .kpi-row {{
        display: flex;
        justify-content: space-between;
        margin-bottom: 4px;
        padding-bottom: 2px;
        border-bottom: 1px dashed #E2E8F0;
    }}
    .kpi-row:last-child {{ border-bottom: none; margin-bottom: 0; }}
    .kpi-row strong {{ color: #1A365D; }}

    .signatures {{
        display: flex;
        justify-content: space-between;
        margin-top: 10px;
        text-align: center;
        font-size: 8pt;
    }}
    .sig-block {{
        width: 46%;
        padding-top: 24px;
        border-top: 1px solid #CBD5E0;
        font-style: italic;
        color: #718096;
    }}
</style>
</head>
<body>

<div class="header-bilingual">
    <div class="col-left">
        RÉPUBLIQUE DU CAMEROUN<br>
        Paix – Travail – Patrie<br>
        MINISTÈRE DES ENSEIGNEMENTS SECONDAIRES<br>
        DÉLÉGATION RÉGIONALE DU CENTRE<br>
        <strong>CES DE BILANGA-KOMBÉ</strong>
    </div>
    <div class="col-center">
        <img class="school-logo" src="data:image/png;base64,{logo_b64}" alt="Logo CES Bilanga-Kombé">
    </div>
    <div class="col-right">
        REPUBLIC OF CAMEROON<br>
        Peace – Work – Fatherland<br>
        MINISTRY OF SECONDARY EDUCATION<br>
        REGIONAL DELEGATION OF THE CENTRE<br>
        <strong>GSS BILANGA-KOMBE</strong>
    </div>
</div>

<div class="title-banner">
    BULLETIN DE NOTES SÉQUENTIEL — SÉQUENCE N°1
</div>

<div class="student-cartridge">
    <div><strong>Nom &amp; Prénom :</strong> <span style="font-size: 10pt; font-weight: 700; color: #1A365D;">{e['nom']}</span></div>
    <div><strong>Sexe :</strong> {e['sexe']}</div>
    <div><strong>Classe :</strong> 4ème (4e Espagnol)</div>
    <div><strong>Effectif :</strong> 10 élèves</div>
    <div><strong>Année :</strong> 2026 - 2027</div>
</div>

<table class="bulletin-table">
    <thead>
        <tr>
            <th style="width: 25%;">DISCIPLINE / MATIÈRE</th>
            <th style="width: 25%;">ENSEIGNANT</th>
            <th style="width: 8%;">NOTE /20</th>
            <th style="width: 6%;">COEF</th>
            <th style="width: 9%;">TOTAL (N×C)</th>
            <th style="width: 8%;">MOY CL.</th>
            <th style="width: 9%;">EXTRÊMES</th>
            <th>APPRÉCIATION</th>
        </tr>
    </thead>
    <tbody>
        {rows_html}
        <tr class="total-row">
            <td colspan="3" style="text-align: left; font-weight: 800; background: #EDF2F7 !important;">TOTAL GÉNÉRAL ÉVALUÉ</td>
            <td style="text-align: center; font-weight: 800;">{e['coef_tot']}</td>
            <td style="text-align: center; font-weight: 800;">{e['pts_tot']:.2f}</td>
            <td colspan="3" style="background: #EDF2F7 !important;"></td>
        </tr>
    </tbody>
</table>

<div class="bottom-container">
    <div class="bottom-box">
        <div class="box-header">BILAN SCOLAIRE DE L'ÉLÈVE</div>
        <div class="box-body">
            <div class="kpi-row">
                <span>Moyenne Séquentielle :</span>
                <span style="font-size: 11pt; font-weight: 800; color: #1A365D; background: #FEFCBF; padding: 1px 7px; border-radius: 4px;">{e['moyenne']:.2f} / 20</span>
            </div>
            <div class="kpi-row">
                <span>Rang de l'Élève :</span>
                <span style="font-weight: 700; font-size: 10pt;">{e['rang']}</span>
            </div>
            <div class="kpi-row">
                <span>Moyenne Générale Classe :</span>
                <span>{classe_moy:.2f} / 20</span>
            </div>
            <div class="kpi-row">
                <span>Extrêmes de la Classe :</span>
                <span>{classe_max:.2f} / {classe_min:.2f}</span>
            </div>
            <div class="kpi-row">
                <span>Appréciation Générale :</span>
                <span style="font-weight: 700; color: #2B6CB0;">{mention_gen}</span>
            </div>
        </div>
    </div>

    <div class="bottom-box">
        <div class="box-header">DÉCISION DU CONSEIL &amp; VISAS OFFICIELS</div>
        <div class="box-body">
            <div style="background: {decision_bg}; color: {decision_color}; padding: 5px; border-radius: 4px; text-align: center; font-weight: 700; margin-bottom: 6px;">
                DÉCISION : {e['decision']}
            </div>
            <div class="signatures">
                <div class="sig-block">
                    Le Professeur Principal<br>
                    <strong style="color: #1A365D;">Mr ATOMA</strong><br>
                    <span style="font-size: 7pt;">(Date &amp; Signature)</span>
                </div>
                <div class="sig-block">
                    Le Chef d'Établissement<br>
                    <strong style="color: #1A365D;">Le Chef d'Établissement</strong><br>
                    <span style="font-size: 7pt;">(Sceau &amp; Signature)</span>
                </div>
            </div>
        </div>
    </div>
</div>

</body>
</html>
"""
    return html

def main():
    output_dir = "Bulletins_Individuels_PDF"
    os.makedirs(output_dir, exist_ok=True)
    temp_html = "temp_bulletin.html"

    print("Génération des 10 bulletins scolaires individuels personnalisés...")
    for e in eleves:
        html = generate_bulletin_html(e)
        with open(temp_html, "w", encoding="utf-8") as f:
            f.write(html)
        
        # Nom de fichier propre
        clean_name = e["nom"].replace(" ", "_").replace("É", "E").replace("é", "e")
        pdf_name = f"{output_dir}/Bulletin_{e['num']:02d}_{clean_name}.pdf"

        cmd = [
            "google-chrome",
            "--headless",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_name}",
            temp_html
        ]
        subprocess.run(cmd, check=True)
        print(f"-> {pdf_name} généré.")

    if os.path.exists(temp_html):
        os.remove(temp_html)

    print("Tous les 10 bulletins ont été générés avec succès avec le logo et les noms des enseignants !")

if __name__ == "__main__":
    main()
