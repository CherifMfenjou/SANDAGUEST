#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Convertisseur Markdown vers PDF institutionnel (DNCM / MINFI Cameroun)
Mise en page éditoriale sobre et professionnelle via Google Chrome Headless.
"""

from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path
import markdown

BASE_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = BASE_DIR / "docs"

DOCS_TO_RENDER = [
    (
        "01_Manuel_Utilisation_Dashboard_DNCM.md",
        "01_Manuel_Utilisation_Dashboard_DNCM.pdf",
        "Manuel d'utilisation du tableau de bord décisionnel",
        "Direction de la Normalisation et de la Comptabilité-Matières (DNCM)",
        "Guide opérationnel destiné aux responsables, chefs de cellules et inspecteurs de la Brigade de contrôle (BD_BCOGM).",
        "Réf. DNCM / BI-01 / 2026",
        "Mfenjou Anas Cherif, Ing. DevOps & Étudiant Chercheur en IA",
    ),
    (
        "02_Guide_Appropriation_Technique_DNCM_A_a_Z.md",
        "02_Guide_Appropriation_Technique_DNCM_A_a_Z.pdf",
        "Guide complet d'appropriation technique et méthodologique",
        "Architecture ETL, modélisation Power BI et automatisation des collectes 2026",
        "Document de référence détaillant le traitement des données, la structure du modèle décisionnel, les procédures de mise à jour et l'intégration des formulaires en ligne.",
        "Réf. DNCM / BI-02 / 2026",
        "",
    ),
    (
        "03_Dossier_Presentation_Soutenance_DNCM.md",
        "03_Dossier_Presentation_Soutenance_DNCM.pdf",
        "Dossier de présentation et de soutenance",
        "Restitution devant la Direction de la DNCM (Ministère des Finances)",
        "Plan structuré de présentation orale, scénario de démonstration en direct sous Power BI et préparation aux questions de la Direction.",
        "Réf. DNCM / BI-03 / 2026",
        "",
    ),
]

CSS = """
@page {
    size: A4;
    margin: 20mm 18mm 20mm 18mm;
    @top-right {
        content: "MINFI / DNCM Cameroun";
        font-family: "Liberation Sans", "Segoe UI", Arial, sans-serif;
        font-size: 8pt;
        color: #7F8C8D;
    }
    @bottom-left {
        content: "Solution décisionnelle de la Comptabilité-Matières";
        font-family: "Liberation Sans", "Segoe UI", Arial, sans-serif;
        font-size: 8pt;
        color: #7F8C8D;
    }
    @bottom-right {
        content: "Page " counter(page) " sur " counter(pages);
        font-family: "Liberation Sans", "Segoe UI", Arial, sans-serif;
        font-size: 8pt;
        font-weight: 600;
        color: #0F2942;
    }
}
@page :first {
    margin: 0;
    @top-right { content: none; }
    @bottom-left { content: none; }
    @bottom-right { content: none; }
}
* { box-sizing: border-box; }
body {
    font-family: "Liberation Sans", "Segoe UI", "DejaVu Sans", Arial, sans-serif;
    font-size: 10pt;
    line-height: 1.58;
    color: #212F3C;
    margin: 0;
    padding: 0;
}

/* Couverture éditoriale sobre de type rapport ministériel */
.cover {
    page-break-after: always;
    height: 297mm;
    width: 210mm;
    background: #FFFFFF;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 22mm 22mm 20mm 26mm;
    position: relative;
}
.cover::before {
    content: "";
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    width: 10mm;
    background: #0B5345;
}
.cover::after {
    content: "";
    position: absolute;
    left: 10mm;
    top: 0;
    bottom: 0;
    width: 1.5mm;
    background: #C99700;
}
.cover-header {
    display: flex;
    justify-content: space-between;
    border-bottom: 1px solid #BDC3C7;
    padding-bottom: 12px;
    font-size: 8.5pt;
    line-height: 1.45;
    color: #2C3E50;
    text-transform: uppercase;
    letter-spacing: 0.3px;
}
.cover-header strong {
    color: #0F2942;
    font-size: 9pt;
}
.cover-body {
    margin-top: 38mm;
    margin-bottom: auto;
}
.cover-ref {
    font-size: 9pt;
    font-weight: 700;
    color: #0B5345;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    margin-bottom: 14px;
}
.cover h1 {
    font-family: "Liberation Serif", Georgia, "Times New Roman", serif;
    font-size: 25pt;
    line-height: 1.2;
    color: #0F2942;
    margin: 0 0 14px 0;
    font-weight: 700;
}
.cover-rule {
    width: 45mm;
    height: 3px;
    background: #C99700;
    margin: 16px 0 18px 0;
}
.cover-sub {
    font-size: 12.5pt;
    color: #0B5345;
    font-weight: 600;
    margin-bottom: 14px;
}
.cover-desc {
    font-size: 10.5pt;
    color: #4A5568;
    max-width: 150mm;
    line-height: 1.65;
}
.cover-footer {
    border-top: 1px solid #BDC3C7;
    padding-top: 10px;
    font-size: 8.8pt;
    color: #5D6D7E;
    display: flex;
    justify-content: space-between;
}

/* Corps de texte sobre et structuré */
.content h1 {
    font-family: "Liberation Serif", Georgia, serif;
    font-size: 16.5pt;
    color: #0F2942;
    border-bottom: 2px solid #0B5345;
    padding-bottom: 6px;
    margin: 0 0 14px 0;
}
.content h2 {
    font-size: 12.5pt;
    color: #0F2942;
    border-bottom: 1.5px solid #0B5345;
    padding-bottom: 4px;
    margin-top: 22px;
    margin-bottom: 10px;
    page-break-after: avoid;
}
.content h3 {
    font-size: 10.8pt;
    color: #0B5345;
    margin-top: 15px;
    margin-bottom: 6px;
    page-break-after: avoid;
}
.content h4 {
    font-size: 10pt;
    color: #0F2942;
    margin-top: 11px;
    margin-bottom: 4px;
    page-break-after: avoid;
}
p {
    margin: 6px 0 9px 0;
    text-align: justify;
}
ul, ol {
    margin: 5px 0 10px 0;
    padding-left: 20px;
}
li {
    margin-bottom: 5px;
    text-align: justify;
}
hr {
    border: none;
    border-top: 1px solid #D5D8DC;
    margin: 14px 0;
}
code {
    font-family: "Liberation Mono", "DejaVu Sans Mono", Consolas, monospace;
    font-size: 8.6pt;
    background: #F4F6F7;
    color: #0F2942;
    padding: 1px 4px;
    border-radius: 2px;
}
pre {
    background: #F4F6F7;
    color: #0F2942;
    border-left: 3px solid #0B5345;
    padding: 9px 12px;
    font-size: 8.5pt;
    overflow-x: auto;
    page-break-inside: avoid;
}
pre code {
    background: transparent;
    padding: 0;
}
blockquote {
    margin: 10px 0 12px 0;
    padding: 9px 14px;
    background: #F8F9F9;
    border-left: 3px solid #0F2942;
    color: #212F3C;
    font-style: italic;
    page-break-inside: avoid;
}
table {
    width: 100%;
    border-collapse: collapse;
    margin: 11px 0 15px 0;
    font-size: 8.8pt;
    page-break-inside: auto;
}
thead { display: table-header-group; }
tr { page-break-inside: avoid; }
th {
    background: #0F2942;
    color: #FFFFFF;
    text-align: left;
    padding: 6.5px 8px;
    font-weight: 600;
    border: 1px solid #0F2942;
}
td {
    padding: 6px 8px;
    border: 1px solid #D5D8DC;
    vertical-align: top;
}
tbody tr:nth-child(even) {
    background: #F8FAFC;
}
.flow-diagram {
    border: 1px solid #BDC3C7;
    border-top: 3px solid #0B5345;
    background: #F8FAFC;
    padding: 12px 14px;
    margin: 12px 0 14px 0;
    page-break-inside: avoid;
}
.flow-diagram-title {
    font-size: 8.5pt;
    font-weight: 700;
    text-transform: uppercase;
    color: #0B5345;
    margin-bottom: 8px;
}
.flow-steps {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
    font-size: 8.5pt;
    text-align: center;
}
.flow-step {
    flex: 1;
    background: #FFFFFF;
    border: 1px solid #D5D8DC;
    padding: 7px 6px;
    color: #0F2942;
    font-weight: 600;
}
.flow-sep {
    color: #0B5345;
    font-weight: 700;
    font-size: 11pt;
}
"""


def preprocess_mermaid(md_text: str) -> str:
    pattern = re.compile(r"```mermaid\s+.*?```", re.DOTALL)
    replacement = (
        '<div class="flow-diagram">'
        '<div class="flow-diagram-title">Chaîne d\'automatisation de la collecte terrain</div>'
        '<div class="flow-steps">'
        '<div class="flow-step">1. Formulaire en ligne<br/><span style="font-weight:400;color:#5D6D7E;">JotForm, KoboToolbox ou Google Forms</span></div>'
        '<div class="flow-sep">&gt;</div>'
        '<div class="flow-step">2. Tableur de réception<br/><span style="font-weight:400;color:#5D6D7E;">Google Sheets sécurisé</span></div>'
        '<div class="flow-sep">&gt;</div>'
        '<div class="flow-step">3. Connecteur Power Query<br/><span style="font-weight:400;color:#5D6D7E;">Normalisation et typage</span></div>'
        '<div class="flow-sep">&gt;</div>'
        '<div class="flow-step">4. Tableau de bord Power BI<br/><span style="font-weight:400;color:#5D6D7E;">Actualisation locale ou planifiée</span></div>'
        '</div></div>'
    )
    return pattern.sub(replacement, md_text)


def render_pdf(md_name: str, pdf_name: str, title: str, sub: str, desc: str, ref: str, author: str = "") -> Path:
    md_path = DOCS_DIR / md_name
    pdf_path = DOCS_DIR / pdf_name

    md_text = preprocess_mermaid(md_path.read_text(encoding="utf-8"))
    html_body = markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "sane_lists"],
    )

    author_html = (
        f'<div style="margin-top:24mm;padding-top:10px;border-top:1px solid #D5D8DC;'
        f'font-size:9.5pt;color:#0F2942;">'
        f'<span style="color:#5D6D7E;font-size:8.5pt;text-transform:uppercase;letter-spacing:0.5px;">Auteur</span><br/>'
        f'<strong>{author}</strong></div>'
        if author
        else ""
    )

    full_html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8" />
<title>{title}</title>
<style>{CSS}</style>
</head>
<body>
  <section class="cover">
    <div class="cover-header">
      <div>
        <strong>République du Cameroun</strong><br/>
        Paix - Travail - Patrie
      </div>
      <div style="text-align:right;">
        <strong>Ministère des Finances (MINFI)</strong><br/>
        Direction de la Normalisation et de la Comptabilité-Matières
      </div>
    </div>
    <div class="cover-body">
      <div class="cover-ref">{ref}</div>
      <h1>{title}</h1>
      <div class="cover-rule"></div>
      <div class="cover-sub">{sub}</div>
      <div class="cover-desc">{desc}</div>
      {author_html}
    </div>
    <div class="cover-footer">
      <span>Direction de la Normalisation et de la Comptabilité-Matières (DNCM)</span>
      <span>Édition 2026</span>
    </div>
  </section>
  <main class="content">
    {html_body}
  </main>
</body>
</html>
"""
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp.write(full_html)
        tmp_html = Path(tmp.name)

    try:
        cmd = [
            "google-chrome",
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            f"file://{tmp_html}",
        ]
        subprocess.run(cmd, capture_output=True, text=True, check=True)
    finally:
        tmp_html.unlink(missing_ok=True)

    return pdf_path


if __name__ == "__main__":
    for md_name, pdf_name, title, sub, desc, ref, author in DOCS_TO_RENDER:
        out = render_pdf(md_name, pdf_name, title, sub, desc, ref, author)
        size_kb = out.stat().st_size / 1024
        print(f"[OK] {out.name} généré ({size_kb:.1f} Ko)")
