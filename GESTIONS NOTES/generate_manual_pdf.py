#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Générateur du Manuel d'Utilisation Officiel en PDF (6 pages parfaitement calibrées)
pour le Système Annuel Complet de Gestion des Notes Scolaires sur Excel / Excel Online
Établissement : CES DE BILANGA-KOMBÉ / GSS BILANGA-KOMBE
Classes : Premier Cycle Complet — 6ème, 5ème, 4ème et 3ème — Année Scolaire 2026 - 2027
Personnalisé avec Logo officiel et Noms des Enseignants
"""

import subprocess
import os
import base64

def generate_pdf_manual():
    # Logo officiel en base64
    logo_path = "logo_ces_bilanga_kombe_opt.png"
    if not os.path.exists(logo_path):
        logo_path = "logo_ces_bilanga_kombe.png"

    with open(logo_path, "rb") as f:
        logo_b64 = base64.b64encode(f.read()).decode("utf-8")

    html_content = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<title>Manuel d'Utilisation — Gestion Annuelle des Notes Scolaires Excel Online</title>
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    @page {{
        size: A4 portrait;
        margin: 10mm 12mm 10mm 12mm;
    }}

    * {{
        box-sizing: border-box;
        margin: 0;
        padding: 0;
    }}

    body {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        color: #2D3748;
        background-color: #FFFFFF;
        line-height: 1.40;
        font-size: 8.8pt;
    }}

    .page {{
        min-height: 276mm;
        max-height: 276mm;
        position: relative;
        page-break-after: always;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }}

    .page:last-child {{
        page-break-after: avoid;
    }}

    .page-content {{
        flex-grow: 1;
    }}

    .page-footer {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-top: 1px solid #E2E8F0;
        padding-top: 4px;
        margin-top: 5px;
        font-size: 7.5pt;
        color: #718096;
    }}

    /* PAGE DE GARDE */
    .cover-header {{
        border-bottom: 2px solid #1A365D;
        padding-bottom: 6px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        text-align: center;
        font-size: 7.5pt;
        font-weight: 600;
        color: #1A365D;
        line-height: 1.25;
    }}

    .cover-header .col-left {{ text-align: left; width: 38%; }}
    .cover-header .col-center {{ text-align: center; width: 24%; }}
    .cover-header .col-right {{ text-align: right; width: 38%; }}
    .school-logo-cover {{
        height: 64px;
        width: 64px;
        object-fit: contain;
        display: block;
        margin: 0 auto;
    }}

    .cover-body {{
        margin: auto 0;
        text-align: center;
        padding: 12px 0;
    }}

    .badge-app {{
        display: inline-block;
        background: #EBF8FF;
        color: #2B6CB0;
        font-weight: 700;
        font-size: 8.5pt;
        padding: 4px 12px;
        border-radius: 20px;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 10px;
        border: 1px solid #BEE3F8;
    }}

    .cover-title {{
        font-size: 20pt;
        font-weight: 800;
        color: #1A365D;
        line-height: 1.22;
        margin-bottom: 8px;
    }}

    .cover-subtitle {{
        font-size: 10pt;
        font-weight: 500;
        color: #4A5568;
        max-width: 92%;
        margin: 0 auto 14px auto;
    }}

    .cover-card {{
        background: #F7FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 12px 14px;
        max-width: 92%;
        margin: 0 auto;
        text-align: left;
    }}

    .cover-card-item {{
        margin-bottom: 4px;
        font-size: 8.3pt;
    }}
    .cover-card-item:last-child {{ margin-bottom: 0; }}
    .cover-card-item strong {{ color: #1A365D; }}

    .cover-credits {{
        font-size: 8pt;
        color: #718096;
        text-align: center;
        padding-top: 6px;
        border-top: 1px solid #E2E8F0;
    }}

    /* TITRES & TYPOGRAPHIE */
    h2.section-title {{
        font-size: 12pt;
        font-weight: 700;
        color: #1A365D;
        border-left: 4px solid #2B6CB0;
        padding-left: 8px;
        margin-bottom: 6px;
    }}

    h3.sub-title {{
        font-size: 9.2pt;
        font-weight: 600;
        color: #2C5282;
        margin: 6px 0 3px 0;
    }}

    p {{
        margin-bottom: 5px;
        text-align: justify;
    }}

    /* BOÎTES D'ALERTE ET CONSEILS */
    .callout {{
        padding: 6px 10px;
        border-radius: 5px;
        margin: 5px 0;
        font-size: 7.8pt;
    }}

    .callout-info {{
        background-color: #EBF8FF;
        border-left: 3px solid #3182CE;
        color: #2B6CB0;
    }}

    .callout-tip {{
        background-color: #F0FFF4;
        border-left: 3px solid #38A169;
        color: #22543D;
    }}

    .callout-warning {{
        background-color: #FFFAF0;
        border-left: 3px solid #DD6B20;
        color: #7B341E;
    }}

    /* TABLEAUX */
    table.data-table {{
        width: 100%;
        border-collapse: collapse;
        margin: 5px 0;
        font-size: 7.6pt;
    }}

    table.data-table th, table.data-table td {{
        border: 1px solid #CBD5E0;
        padding: 3.5px 5.5px;
        text-align: left;
    }}

    table.data-table th {{
        background-color: #EDF2F7;
        color: #1A202C;
        font-weight: 700;
    }}

    table.data-table tr:nth-child(even) {{
        background-color: #F7FAFC;
    }}

    .badge-step {{
        display: inline-block;
        background: #1A365D;
        color: #FFFFFF;
        width: 16px;
        height: 16px;
        line-height: 16px;
        border-radius: 50%;
        text-align: center;
        font-size: 6.8pt;
        font-weight: 700;
        margin-right: 4px;
    }}

    /* APERÇUS D'ÉCRAN */
    .preview-box {{
        margin: 4px 0;
        text-align: center;
    }}

    .preview-box img {{
        width: 100%;
        max-height: 175px;
        object-fit: contain;
        border: 1px solid #CBD5E0;
        border-radius: 5px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    }}

    .preview-caption {{
        font-size: 6.8pt;
        color: #718096;
        margin-top: 2px;
        font-style: italic;
    }}

    ul, ol {{
        margin-left: 15px;
        margin-bottom: 5px;
        font-size: 8.1pt;
    }}

    li {{
        margin-bottom: 2px;
    }}

    .key-shortcut {{
        background: #EDF2F7;
        border: 1px solid #CBD5E0;
        border-radius: 3px;
        padding: 1px 4px;
        font-family: monospace;
        font-size: 7.2pt;
        color: #2D3748;
    }}
</style>
</head>
<body>

<!-- ============================================================== -->
<!-- PAGE 1 : COUVERTURE AVEC LOGO OFFICIEL                         -->
<!-- ============================================================== -->
<div class="page">
    <div class="page-content">
        <div class="cover-header">
            <div class="col-left">
                RÉPUBLIQUE DU CAMEROUN<br>
                Paix – Travail – Patrie<br>
                MINISTÈRE DES ENSEIGNEMENTS SECONDAIRES<br>
                DÉLÉGATION RÉGIONALE DU CENTRE<br>
                <strong>CES DE BILANGA-KOMBÉ</strong>
            </div>
            <div class="col-center">
                <img class="school-logo-cover" src="data:image/png;base64,{logo_b64}" alt="Logo CES de Bilanga-Kombé">
            </div>
            <div class="col-right">
                REPUBLIC OF CAMEROON<br>
                Peace – Work – Fatherland<br>
                MINISTRY OF SECONDARY EDUCATION<br>
                REGIONAL DELEGATION OF THE CENTRE<br>
                <strong>GSS BILANGA-KOMBE</strong>
            </div>
        </div>

        <div class="cover-body">
            <div class="badge-app">Guide Pratique Numérique • Année Scolaire 2026 - 2027</div>
            <h1 class="cover-title">MANUEL DE GESTION DES NOTES ET BULLETINS SCOLAIRES</h1>
            <div class="cover-subtitle">
                Système Complet Annuel (Séquences 1 à 6, Trimestres 1 à 3 &amp; Bilan Annuel)<br>
                Solution tout-en-un sur Excel &amp; Excel Online (Microsoft 365 / Web / Google Drive)<br>
                Conforme aux directives officielles APC du MINESEC Cameroun
            </div>

            <div class="cover-card">
                <div class="cover-card-item"><strong>Établissement :</strong> CES DE BILANGA-KOMBÉ / GSS BILANGA-KOMBE</div>
                <div class="cover-card-item"><strong>Classes Couvertes :</strong> Premier Cycle Complet — <strong>6ème, 5ème, 4ème et 3ème</strong></div>
                <div class="cover-card-item"><strong>4 Classeurs Officiels :</strong> <code>Gestion_Notes_6eme</code>, <code>5eme</code>, <code>4eme</code> &amp; <code>3eme_CES_Bilanga_Kombe.xlsx</code> (14 Feuilles chacun)</div>
                <div class="cover-card-item"><strong>Architecture Temporelle :</strong> 6 Séquences autonomes + 3 Trimestres cumulés + 1 Synthèse Annuelle</div>
                <div class="cover-card-item"><strong>Coefficients MINESEC :</strong> 6e &amp; 5e = <strong>24</strong> (12 matières)  |  4e &amp; 3e = <strong>26 + 2 LV2 = 28</strong> (14 matières)</div>
                <div class="cover-card-item"><strong>Capacité &amp; Données :</strong> 4e pré-remplie (10 élèves S1) ; 6e, 5e et 3e prêts à remplir (jusqu'à 30 élèves, synchro auto)</div>
                <div class="cover-card-item"><strong>Documents PDF :</strong> Aperçus PDF complets des 4 classeurs + 10 Bulletins PDF individuels (4e S1)</div>
            </div>
        </div>
    </div>

    <div class="cover-credits">
        CES DE BILANGA-KOMBÉ • Conception Pédagogique et Implémentation selon les Circulaires officielles MINESEC Cameroun
    </div>
</div>

<!-- ============================================================== -->
<!-- PAGE 2 : ARCHITECTURE GLOBALE ET DÉPLOIEMENT EN LIGNE          -->
<!-- ============================================================== -->
<div class="page">
    <div class="page-content">
        <h2 class="section-title">1. Architecture Annuelle Complète &amp; Déploiement en Ligne</h2>
        
        <p>Chaque classe du premier cycle (<strong>6ème, 5ème, 4ème et 3ème</strong>) dispose désormais de son propre classeur annuel (<code>Gestion_Notes_[Classe]_CES_Bilanga_Kombe.xlsx</code>) regroupant <strong>14 feuilles dynamiquement interconnectées</strong>. Il suffit de saisir les élèves et les notes pour que tous les bilans se calculent instantanément.</p>

        <h3 class="sub-title">1.1 Répertoire des 4 Classeurs du Premier Cycle (6ème à 3ème)</h3>
        <table class="data-table">
            <thead>
                <tr>
                    <th style="width: 14%;">Classe</th>
                    <th style="width: 34%;">Fichier Excel Principal (.xlsx)</th>
                    <th style="width: 24%;">Matières &amp; Coefs</th>
                    <th style="width: 28%;">Capacité &amp; Passage</th>
                </tr>
            </thead>
            <tbody>
                <tr><td><strong>6ème</strong></td><td><code>Gestion_Notes_6eme_CES_Bilanga_Kombe.xlsx</code></td><td>12 matières • Coef <strong>24</strong> (sans PCT/LV2)</td><td>30 élèves (vierge) &rarr; <strong>5ème</strong></td></tr>
                <tr><td><strong>5ème</strong></td><td><code>Gestion_Notes_5eme_CES_Bilanga_Kombe.xlsx</code></td><td>12 matières • Coef <strong>24</strong> (sans PCT/LV2)</td><td>30 élèves (vierge) &rarr; <strong>4ème</strong></td></tr>
                <tr><td><strong>4ème</strong></td><td><code>Gestion_Notes_4eme_CES_Bilanga_Kombe.xlsx</code></td><td>14 matières • Coef <strong>26 + 2 LV2</strong></td><td>10 élèves (S1 saisie) &rarr; <strong>3ème</strong></td></tr>
                <tr><td><strong>3ème</strong></td><td><code>Gestion_Notes_3eme_CES_Bilanga_Kombe.xlsx</code></td><td>14 matières • Coef <strong>26 + 2 LV2</strong></td><td>30 élèves (vierge) &rarr; <strong>2nde / BEPC</strong></td></tr>
            </tbody>
        </table>

        <h3 class="sub-title">1.2 Structure des 14 Feuilles (Identique pour chaque classe)</h3>
        <table class="data-table">
            <thead>
                <tr>
                    <th style="width: 25%;">Groupe de Feuilles</th>
                    <th style="width: 28%;">Nom des Feuilles</th>
                    <th style="width: 47%;">Rôle et Calculs Automatisés</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><strong>Séquences 1 à 6</strong><br>(Saisie continue)</td>
                    <td><code>Saisie_Notes_S1</code><br>à <code>Saisie_Notes_S6</code></td>
                    <td>Grilles de saisie par discipline (D à O en 6e/5e ; D à Q en 4e/3e). Calcul immédiat : Points, Coefs évalués, Moyenne /20, Rang et Appréciation.</td>
                </tr>
                <tr>
                    <td><strong>Trimestres 1, 2, 3</strong><br>(Bilans périodiques)</td>
                    <td><code>Bilan_Trimestre_1</code> (S1+S2)<br><code>Bilan_Trimestre_2</code> (S3+S4)<br><code>Bilan_Trimestre_3</code> (S5+S6)</td>
                    <td>Moyenne trimestrielle combinée, rang trimestriel, mention MINESEC, profil APC et décision du conseil.</td>
                </tr>
                <tr>
                    <td><strong>Synthèse Annuelle</strong><br>(Orientation &amp; Passage)</td>
                    <td><code>Bilan_Annuel</code></td>
                    <td>Synthèse des Trimestres 1, 2 et 3. Moyenne annuelle, rang annuel et <strong>décision de passage</strong> (5ème, 4ème, 3ème ou 2nde).</td>
                </tr>
                <tr>
                    <td><strong>Documents Officiels</strong></td>
                    <td><code>Palmarès_Officiel_S1</code><br><code>Bulletin_Individuel</code></td>
                    <td>Procès-Verbal classé automatiquement par mérite et Bulletin individuel officiel bilingue A4 avec Logo et sélecteur d'élève.</td>
                </tr>
                <tr>
                    <td><strong>Paramètres &amp; Stats</strong></td>
                    <td><code>Config_Coefficients</code><br><code>Graphiques_et_Analyses</code></td>
                    <td>Référentiel des enseignants (colonne E éditable), coefficients officiels, barème APC et histogrammes automatiques.</td>
                </tr>
            </tbody>
        </table>

        <h3 class="sub-title">1.3 Personnalisation des Enseignants &amp; Professeur Principal</h3>
        <p>Dans chaque classeur, ouvrez l'onglet <strong>« Config_Coefficients »</strong> et modifiez les noms dans les cellules bleues (<strong>colonne E</strong> pour les enseignants, et la section <strong>Responsables</strong> pour le Professeur Principal et le Chef d'Établissement). Tous les bulletins, relevés et bilans se mettent à jour automatiquement !</p>
    </div>

    <div class="page-footer">
        <span>CES DE BILANGA-KOMBÉ • Manuel d'Utilisation Excel</span>
        <span>Page 2</span>
    </div>
</div>

<!-- ============================================================== -->
<!-- PAGE 3 : GUIDE DE SAISIE S1 À S6 ET CALCULS AUTOMATIQUES      -->
<!-- ============================================================== -->
<div class="page">
    <div class="page-content">
        <h2 class="section-title">2. Guide de Remplissage des Séquences (S1 à S6)</h2>

        <p>Les 6 feuilles <strong>« Saisie_Notes_S1 » à « Saisie_Notes_S6 »</strong> partagent la même ergonomie rigoureuse. Les notes de la Séquence 1 (y compris le relevé manuscrit d'EPS et de Travail Manuel de M. ATOMA) y sont déjà intégrées, tandis que les feuilles <strong>S2 à S6 sont prêtes pour vos prochaines évaluations</strong>.</p>

        <div class="preview-box">
            <img src="page-01.png" alt="Aperçu de la Grille Séquentielle avec Logo">
            <div class="preview-caption">Figure 1 : Grille officielle de saisie séquentielle avec en-tête bilingue officiel, logo centré et calculs pondérés</div>
        </div>

        <h3 class="sub-title">2.1 Démarrage Rapide (6ème, 5ème, 3ème) et Saisie des Séquences</h3>
        <ul>
            <li><strong>Saisie unique des élèves (6e, 5e, 3e) :</strong> Sur l'onglet <strong>« Saisie_Notes_S1 »</strong>, renseignez une seule fois les <strong>Noms et Prénoms (Col B)</strong> et le <strong>Sexe M/F (Col C)</strong> pour vos élèves (jusqu'à 30 lignes). Les 13 autres feuilles se remplissent automatiquement !</li>
            <li><strong>Saisie des notes :</strong> Chaque professeur saisit ses notes sur 20 dans sa colonne respective (<strong>D à O</strong> en 6e/5e ; <strong>D à Q</strong> en 4e/3e).</li>
            <li><strong>Matières non évaluées :</strong> Si une discipline n'a pas été évaluée lors d'une séquence donnée, <strong>LAISSEZ LA CELLULE VIDE</strong>.
                <div class="callout callout-info" style="margin-top: 2px;">
                    <strong>Formule MINESEC intelligente :</strong> Grâce à <code>SUMPRODUCT(--(D7:Q7<>""), $D$6:$Q$6)</code>, le diviseur s'adapte en temps réel aux seules matières évaluées. L'élève n'est ni pénalisé par un zéro fictif, ni avantagé.
                </div>
            </li>
            <li><strong>Calculs instantanés :</strong> Dès qu'une note est tapée, le Total Points, le Total Coefs, la Moyenne /20, le Rang et l'Appréciation s'actualisent sans action supplémentaire !</li>
        </ul>

        <h3 class="sub-title">2.2 Chaîne de Calculs Automatisée du Classeur</h3>
        <table class="data-table">
            <thead>
                <tr>
                    <th style="width: 25%;">Étape Scolaire</th>
                    <th style="width: 35%;">Action de l'Enseignant</th>
                    <th style="width: 40%;">Réaction Automatique du Système</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><strong>Séquence 1</strong></td>
                    <td>Notes complètes saisies dans <code>Saisie_Notes_S1</code></td>
                    <td>Moyenne S1 (9.09/20), Rang S1 et Bilan T1 provisoire calculés.</td>
                </tr>
                <tr>
                    <td><strong>Séquence 2</strong></td>
                    <td>Remplir les notes dans <code>Saisie_Notes_S2</code></td>
                    <td>Moyenne S2 calculée + <code>Bilan_Trimestre_1</code> fusionne S1 et S2 !</td>
                </tr>
                <tr>
                    <td><strong>Séquences 3 &amp; 4</strong></td>
                    <td>Remplir <code>Saisie_Notes_S3</code> et <code>S4</code></td>
                    <td><code>Bilan_Trimestre_2</code> calcule la moyenne officielle du T2.</td>
                </tr>
                <tr>
                    <td><strong>Séquences 5 &amp; 6</strong></td>
                    <td>Remplir <code>Saisie_Notes_S5</code> et <code>S6</code></td>
                    <td><code>Bilan_Trimestre_3</code> calcule la moyenne officielle du T3.</td>
                </tr>
                <tr>
                    <td><strong>Fin d'Année</strong></td>
                    <td>Aucune saisie nécessaire !</td>
                    <td><code>Bilan_Annuel</code> calcule la moyenne annuelle et la décision de passage en 3ème.</td>
                </tr>
            </tbody>
        </table>
    </div>

    <div class="page-footer">
        <span>CES DE BILANGA-KOMBÉ • Manuel d'Utilisation Excel</span>
        <span>Page 3</span>
    </div>
</div>

<!-- ============================================================== -->
<!-- PAGE 4 : BILANS TRIMESTRIELS & SYNTHÈSE ANNUELLE               -->
<!-- ============================================================== -->
<div class="page">
    <div class="page-content">
        <h2 class="section-title">3. Bilans Trimestriels &amp; Synthèse Annuelle de Passage</h2>

        <p>Les feuilles <strong>« Bilan_Trimestre_1 »</strong>, <strong>« Bilan_Trimestre_2 »</strong>, <strong>« Bilan_Trimestre_3 »</strong> et <strong>« Bilan_Annuel »</strong> constituent les organes centraux de décision pour les conseils de classe et le conseil d'établissement de fin d'année.</p>

        <div class="preview-box">
            <img src="page-07.png" alt="Aperçu du Bilan Trimestriel avec Logo">
            <div class="preview-caption">Figure 2 : Bilan officiel récapitulatif de trimestre avec logo officiel, profil APC et décision du conseil</div>
        </div>

        <h3 class="sub-title">3.1 Fonctionnement des Bilans Trimestriels (T1, T2, T3)</h3>
        <ul>
            <li><strong>Combinaison dynamique des séquences :</strong> La moyenne trimestrielle applique la formule MINESEC :
                <code>=IF(AND(Sa>0, Sb>0), (Sa+Sb)/2, IF(Sa>0, Sa, IF(Sb>0, Sb, "")))</code>.
                Tant que la Séquence 2 n'est pas remplie, le Bilan T1 affiche la moyenne de la S1 à titre provisoire. Dès que la S2 est saisie, la moyenne exacte du trimestre s'affiche automatiquement.</li>
            <li><strong>Statut propre en attente :</strong> Sur les trimestres futurs non encore évalués (T2 et T3), les cellules affichent <code>En attente</code> et <code>Non délibéré</code> sans aucun message d'erreur ni fausses sanctions.</li>
        </ul>

        <h3 class="sub-title">3.2 La Feuille « Bilan_Annuel » et la Décision de Promotion</h3>
        <div class="preview-box">
            <img src="page-10.png" alt="Aperçu du Bilan Annuel avec Logo">
            <div class="preview-caption">Figure 3 : Tableau récapitulatif annuel avec orientation automatique (6e&rarr;5e, 5e&rarr;4e, 4e&rarr;3e, 3e&rarr;2nde)</div>
        </div>

        <ul>
            <li><strong>Moyenne Annuelle Générale :</strong> Moyenne automatique des trimestres effectivement clôturés.</li>
            <li><strong>Règles Officielles de Délibération Annuelle :</strong>
                <ul>
                    <li><code>Moyenne &gt;= 10,00/20</code> : <strong>Admis(e) en classe supérieure</strong> &rarr; <strong>5ème</strong> (pour 6e), <strong>4ème</strong> (pour 5e), <strong>3ème</strong> (pour 4e), ou <strong>2nde / BEPC</strong> (pour 3e).</li>
                    <li><code>08,50 &lt;= Moyenne &lt; 10,00</code> : <strong>Délibération / À surveiller</strong> (Décision soumise au conseil d'établissement).</li>
                    <li><code>Moyenne &lt; 08,50/20</code> : <strong>Redouble la classe</strong> &rarr; Maintien dans la classe actuelle.</li>
                </ul>
            </li>
        </ul>
    </div>

    <div class="page-footer">
        <span>CES DE BILANGA-KOMBÉ • Manuel d'Utilisation Excel</span>
        <span>Page 4</span>
    </div>
</div>

<!-- ============================================================== -->
<!-- PAGE 5 : LE BULLETIN INDIVIDUEL & LE PALMARÈS                  -->
<!-- ============================================================== -->
<div class="page">
    <div class="page-content">
        <h2 class="section-title">4. Bulletin Individuel Imprimable &amp; Palmarès Officiel</h2>

        <p>Le classeur fournit un modèle officiel de <strong>Bulletin Individuel</strong> bilingue, mis en page au millimètre près pour tenir sur <strong>exactement 1 page A4 portrait</strong>, avec le logo central de l'école et les noms des professeurs, prêt pour signature et remise aux parents.</p>

        <div class="preview-box">
            <img src="page-12.png" alt="Aperçu du Bulletin Individuel Officiel">
            <div class="preview-caption">Figure 4 : Bulletin individuel officiel bilingue A4 avec Logo officiel et noms des professeurs</div>
        </div>

        <h3 class="sub-title">4.1 Comment éditer le bulletin d'un élève en 1 seconde ?</h3>
        <ol>
            <li>Ouvrez la feuille <strong>« Bulletin_Individuel »</strong>.</li>
            <li>Cliquez sur la case bleue en <strong>cellule C4</strong> (<em>« Choisir le N° de l'élève »</em> : 1 à 10 en 4e, ou 1 à 30 en 6e/5e/3e).</li>
            <li>Tapez le numéro d'ordre de l'élève (ex : <code>1</code> pour ATOMA MBALLA, <code>9</code> pour NGAH ATOMA, etc.) et validez par <span class="key-shortcut">Entrée</span>.</li>
            <li><strong>Mise à jour magique et totale :</strong>
                <ul>
                    <li>Le nom, le prénom et le sexe sont automatiquement importés.</li>
                    <li>Toutes les notes par matière, totaux (Note × Coef), moyennes de classe et extrêmes [Min - Max] s'actualisent.</li>
                    <li>La moyenne séquentielle, le rang, l'appréciation et la décision du conseil s'affichent instantanément.</li>
                </ul>
            </li>
            <li><strong>Impression rapide :</strong> Appuyez sur <span class="key-shortcut">Ctrl + P</span> pour imprimer ou exporter en PDF.</li>
        </ol>

        <h3 class="sub-title">4.2 Dossier des 10 Bulletins PDF Déjà Générés</h3>
        <p>Pour vous faire gagner un temps précieux, les <strong>10 bulletins PDF individuels</strong> de la Séquence 1 ont déjà été compilés en haute fidélité dans le dossier <code>Bulletins_Individuels_PDF/</code>. Vous pouvez les imprimer directement en 1 clic !</p>
    </div>

    <div class="page-footer">
        <span>CES DE BILANGA-KOMBÉ • Manuel d'Utilisation Excel</span>
        <span>Page 5</span>
    </div>
</div>

<!-- ============================================================== -->
<!-- PAGE 6 : BARÈME APC MINESEC, SÉCURITÉ & COLLABORATION           -->
<!-- ============================================================== -->
<div class="page">
    <div class="page-content">
        <h2 class="section-title">5. Barème Officiel APC MINESEC, Sécurité &amp; Bonnes Pratiques</h2>

        <h3 class="sub-title">5.1 Échelle Officielle des Mentions et Compétences APC (Circulaire MINESEC)</h3>
        <table class="data-table">
            <thead>
                <tr>
                    <th style="width: 20%;">Moyenne /20</th>
                    <th style="width: 24%;">Mention Officielle</th>
                    <th style="width: 32%;">Profil d'Acquisition (APC)</th>
                    <th style="width: 24%;">Sanction / Distinction</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><strong>[ 16,00 - 20,00 ]</strong></td>
                    <td>Très Bien</td>
                    <td>Compétence Très Bien Acquise (CTBA)</td>
                    <td>Tableau d'Honneur + Félicitations</td>
                </tr>
                <tr>
                    <td><strong>[ 14,00 - 15,99 ]</strong></td>
                    <td>Bien</td>
                    <td>Compétence Bien Acquise (CBA)</td>
                    <td>Tableau d'Honneur + Félicitations</td>
                </tr>
                <tr>
                    <td><strong>[ 12,00 - 13,99 ]</strong></td>
                    <td>Assez Bien</td>
                    <td>Compétence Acquise (CA)</td>
                    <td>Tableau d'Honneur</td>
                </tr>
                <tr>
                    <td><strong>[ 10,00 - 11,99 ]</strong></td>
                    <td>Passable</td>
                    <td>Compétence Moyennement Acquise (CMA)</td>
                    <td>Encouragements</td>
                </tr>
                <tr>
                    <td><strong>[ 08,50 - 09,99 ]</strong></td>
                    <td>Médiocre / Insuffisant</td>
                    <td>En Cours d'Acquisition (ECA)</td>
                    <td>Avertissement Travail</td>
                </tr>
                <tr>
                    <td><strong>[ 00,00 - 08,49 ]</strong></td>
                    <td>Faible / Très Faible</td>
                    <td>Non Acquise (NA)</td>
                    <td>Blâme Travail</td>
                </tr>
            </tbody>
        </table>

        <h3 class="sub-title">5.2 Protection du Classeur contre les Fausses Manipulations</h3>
        <p>Pour éviter qu'un enseignant n'écrase par erreur une formule de calcul :</p>
        <ol>
            <li>Les zones autorisées à la saisie sont strictement limitées aux notes des élèves (cellules <code>D7:Q16</code>).</li>
            <li>Toutes les colonnes de calcul (R, S, T, U, V) et les lignes de statistiques (17 à 34) sont protégées.</li>
            <li>En cas de fausse manipulation sous Excel Online : cliquez sur <strong>Fichier &gt; Informations &gt; Historique des versions</strong> pour restaurer l'état antérieur en 1 clic.</li>
        </ol>

        <h3 class="sub-title">5.3 Guide de Dépannage Rapide</h3>
        <table class="data-table">
            <thead>
                <tr>
                    <th style="width: 22%;">Symptôme</th>
                    <th style="width: 38%;">Cause Probable</th>
                    <th style="width: 40%;">Solution Immédiate</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><code>#VALEUR!</code></td>
                    <td>Un caractère textuel ou une double virgule a été saisi.</td>
                    <td>Effacez la cellule et ressaisissez un nombre décimal (ex : <code>12.5</code>).</td>
                </tr>
                <tr>
                    <td><code>#####</code></td>
                    <td>La colonne apparaît trop étroite sur certains écrans.</td>
                    <td>Ajustez le zoom à 100% ou élargissez légèrement la colonne.</td>
                </tr>
                <tr>
                    <td>Note non comptée</td>
                    <td>Note saisie en dehors des colonnes D à Q.</td>
                    <td>Placez la note sous la matière correspondante (Orthographe à Espagnol).</td>
                </tr>
            </tbody>
        </table>

        <div class="callout callout-tip" style="margin-top: 5px;">
            <strong>Fichiers Prêts à l'Emploi (Premier Cycle Complet) :</strong> Les 4 classeurs Excel (<code>Gestion_Notes_6eme</code>, <code>5eme</code>, <code>4eme</code> et <code>3eme_CES_Bilanga_Kombe.xlsx</code>), leurs 4 aperçus PDF complets et les 10 bulletins individuels PDF de 4e sont immédiatement disponibles dans le répertoire du projet.
        </div>
    </div>

    <div class="page-footer">
        <span>CES DE BILANGA-KOMBÉ • Document Administratif &amp; Pédagogique Officiel</span>
        <span>Page 6</span>
    </div>
</div>

</body>
</html>
"""
    html_filename = "manuel_utilisation.html"
    pdf_filename = "Manuel_Utilisation_Gestion_Notes_Excel.pdf"

    with open(html_filename, "w", encoding="utf-8") as f:
        f.write(html_content)

    print("HTML du manuel calibré avec succès.")

    cmd = [
        "google-chrome",
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_filename}",
        html_filename
    ]
    subprocess.run(cmd, check=True)
    print(f"Manuel PDF professionnel généré avec succès : {pdf_filename}")

if __name__ == "__main__":
    generate_pdf_manual()
