"""Génération de :
1. AIBC_Guide_Activation_Google_AI_Plus.docx (2 pages max, avec QR code)
4. AIBC_Charte_Usage_Responsable_IA.docx (2 pages)
"""
import os
import qrcode
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docs_kit import (
    ROOT, OUT_PART, NAVY, PURPLE, GOLD, LIGHT, WHITE, GREY,
    new_doc, cover, spacer, h2, para, numbered,
    prompt_box, callout, table, checklist, signature_block,
    usable_cm, set_col_widths, shade_cell, cell_borders, cell_margins,
    no_borders, keep_row_together, rich, save, page_break
)

STUDENT_URL = "https://one.google.com/ai-student?g1_landing_page=75"


def make_qr_code(url, out_path):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    qr = qrcode.QRCode(
        version=2,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=2,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0B1640", back_color="white")
    img.save(out_path)
    return out_path


def build_guide_activation():
    doc = new_doc("Guide d'activation Google AI Plus (Étudiants)", margins_cm=1.6)
    qr_path = os.path.join(ROOT, "build", "qr_google_ai_student.png")
    make_qr_code(STUDENT_URL, qr_path)

    cover(
        doc,
        "GUIDE PAS-À-PAS : ACTIVER GOOGLE AI PLUS",
        "Accès étudiant gratuit 12 mois (selon l'offre en vigueur) — Module 0 · Onboarding",
        kind="Support participant · Guide pratique",
        extra="AEFAS – Université de Yaoundé I · CUTI, 13–14 novembre 2026",
        compact=True,
    )

    # Bandeau supérieur 2 colonnes : présentation de l'offre + QR code
    w = usable_cm(doc)
    t = doc.add_table(1, 2)
    set_col_widths(t, [w - 4.3, 4.3])
    no_borders(t)
    c_left, c_right = t.rows[0].cells
    shade_cell(c_left, LIGHT)
    shade_cell(c_right, WHITE)
    cell_borders(c_left, left=(24, PURPLE), top=None, bottom=None, right=None)
    cell_borders(c_right, left=(8, GOLD), top=(8, GOLD), bottom=(8, GOLD), right=(8, GOLD))
    cell_margins(c_left, 80, 80, 140, 120)
    cell_margins(c_right, 60, 60, 60, 60)
    c_left.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    c_right.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

    p = c_left.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    rich(p, "POURQUOI ACTIVER L'OFFRE ÉTUDIANTE GOOGLE AI PLUS ?", 9.5, PURPLE, bold=True)
    items_offer = [
        "**Gemini avec modèles avancés (Pro)** : raisonnement scientifique, code, analyse multimodale (texte, images, PDF) avec limites étendues.",
        "**Deep Research & Gems** : rapports d'exploration bibliographique approfondis et création d'assistants pédagogiques sur mesure.",
        "**NotebookLM étendu** : carnets de révision sur vos propres cours PDF, résumés audio, guides d'étude, flashcards et quiz.",
        "**400 Go de stockage Google One** : pour sauvegarder vos cours, mémoires et votre portfolio SMART STUDENT 2.0 sur Drive.",
        "**Lien officiel :** `https://one.google.com/ai-student?g1_landing_page=75` __(ou via gemini.google.com/students)__.",
    ]
    for it in items_offer:
        q = c_left.add_paragraph()
        q.paragraph_format.space_after = Pt(1.5)
        q.paragraph_format.line_spacing = 1.05
        rich(q, "• " + it, 8.5)
    qn_ = c_left.add_paragraph()
    qn_.paragraph_format.space_after = Pt(0)
    rich(
        qn_,
        "Note de prudence : le contenu exact, les quotas et la date limite d'éligibilité dépendent de l'offre Google en vigueur au Cameroun le jour de l'activation — vérifiez toujours les conditions affichées sur la page officielle.",
        7.8,
        GREY,
        italic=True,
    )

    pr = c_right.paragraphs[0]
    pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pr.paragraph_format.space_after = Pt(2)
    pr.add_run().add_picture(qr_path, width=Cm(3.1))
    pr2 = c_right.add_paragraph()
    pr2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pr2.paragraph_format.space_after = Pt(0)
    rich(pr2, "Scannez avec votre\nsmartphone\n(Offre étudiante)", 7.8, NAVY, bold=True)
    keep_row_together(t.rows[0])
    spacer(doc, 4)

    h2(doc, "1. Check-list des 4 prérequis avant de commencer")
    checklist(
        doc,
        [
            "**Avoir 18 ans ou plus** et être inscrit à l'Université de Yaoundé I (ou autre établissement supérieur éligible).",
            "**Utiliser un compte Google personnel** (`@gmail.com`) — __ne pas utiliser un compte géré par une organisation ou un employeur__.",
            "**Préparer une photo nette d'un justificatif étudiant UY1 de l'année en cours** : carte d'étudiant, certificat de scolarité ou reçu de paiement des droits universitaires (nom complet, établissement et date lisibles).",
            "**Disposer éventuellement d'un moyen de paiement valide** (carte bancaire ou carte prépayée Visa/Mastercard) : il peut être demandé pour valider l'abonnement à **0,00 $ / 0 FCFA pendant 12 mois** (aucun débit immédiat).",
        ],
        size=8.8,
    )

    h2(doc, "2. Procédure pas-à-pas d'activation et vérification SheerID")
    steps = [
        "**Accéder à la page officielle** : ouvrez `https://one.google.com/ai-student?g1_landing_page=75` sur votre navigateur (Chrome conseillé) et connectez-vous à votre compte `@gmail.com` personnel.",
        "**Lancer la vérification d'éligibilité** : cliquez sur le bouton **« Vérifier le statut d'étudiant »** (__Verify student status__) ou **« Obtenir l'offre »**.",
        "**Remplir le formulaire SheerID** : indiquez **Pays** = __Cameroon__, **Établissement** = __University of Yaoundé I (Université de Yaoundé I)__, vos **Prénom et Nom** (exactement comme sur votre justificatif), votre **date de naissance** et votre adresse e-mail.",
        "**Téléverser votre justificatif UY1** : si SheerID demande une preuve documentaire, importez la photo nette (sans reflet ni bord coupé) de votre carte d'étudiant, certificat de scolarité ou quitus/reçu d'inscription.",
        "**Valider l'offre sur Google One** : une fois l'écran « Statut étudiant confirmé » affiché, cliquez sur **Continuer**, renseignez le moyen de paiement si demandé, vérifiez que le montant facturé aujourd'hui est bien **0** et validez.",
        "**Tester immédiatement l'accès** : ouvrez `https://gemini.google.com` et `https://notebooklm.google.com` pour vérifier que votre compte bénéficie des fonctionnalités étendues.",
    ]
    numbered(doc, steps, size=8.8)

    # Page 2
    page_break(doc)

    h2(doc, "3. Problèmes fréquents au desk d'activation et solutions immédiates")
    table(
        doc,
        ["Problème rencontré", "Cause probable", "Solution immédiate (Desk Module 0)"],
        [
            [
                "« Cette offre n'est pas disponible pour votre compte »",
                "Compte professionnel/scolaire ou âge non renseigné (< 18 ans) ou abonnement Google One déjà actif.",
                "Basculer sur un compte `@gmail.com` personnel neuf ou secondaire ; vérifier la date de naissance dans `myaccount.google.com`.",
            ],
            [
                "Université de Yaoundé I introuvable dans SheerID",
                "Saisie partielle ou accentuation différente dans la liste déroulante.",
                "Taper `Yaounde` ou `University of Yaounde` et sélectionner l'entrée officielle dans le menu déroulant (ne pas valider en texte libre).",
            ],
            [
                "Document refusé ou « Vérification en attente »",
                "Photo floue, justificatif sans date d'année académique ou nom différent du compte.",
                "Reprendre la photo à plat en pleine lumière ; joindre le certificat de scolarité ou reçu UY1. Si délai (24 h), passer immédiatement au **Plan B**.",
            ],
            [
                "Pas de carte bancaire pour l'étape finale Google Play / Google One",
                "Empreinte de paiement requise à 0 FCFA pour activer l'essai annuel.",
                "Utiliser une carte prépayée Visa/Mastercard (ex. UBA Africard, etc.) avec un solde minimal, ou suivre l'intégralité du séminaire avec le **Plan B gratuit**.",
            ],
        ],
        widths=[4.6, 5.2, 8.0],
        size=8.4,
    )

    h2(doc, "4. Important : comment désactiver le renouvellement automatique")
    callout(
        doc,
        "Selon l'offre en vigueur, la gratuité dure **12 mois**. Passé ce délai, l'abonnement peut se renouveler automatiquement au tarif standard si vous ne l'annulez pas. Vous pouvez désactiver le renouvellement automatique **sans perdre vos avantages actuels** (ou programmer une alarme 15 jours avant l'échéance).",
        kind="warn",
        title="ZÉRO FACTURATION SURPRISE — BONNE PRATIQUE",
        items=[
            "**Sur le Web :** allez sur `https://one.google.com` → menu **Paramètres** (icône engrenage) → **Gérer l'abonnement** → **Annuler l'abonnement**.",
            "**Sur Android (Google Play) :** ouvrez **Play Store** → cliquez sur votre profil → **Paiements et abonnements** → **Abonnements** → **Google One / Google AI** → **Annuler l'abonnement**.",
            "**Astuce SMART STUDENT :** créez dès aujourd'hui un rappel dans Google Agenda à **M+11** (ex. __1er octobre 2027 : Vérifier/annuler abonnement Google One__).",
        ],
        size=8.5,
    )

    h2(doc, "5. Plan B : travailler à 100 % avec les versions gratuites")
    callout(
        doc,
        "Votre vérification SheerID est en attente ou vous n'avez pas de carte bancaire aujourd'hui ? **Aucun blocage pour le séminaire !** Toutes les activités pratiques des Jours 1 et 2 ont été conçues pour fonctionner également avec les versions gratuites standards.",
        kind="ok",
        title="PLAN B IMMÉDIAT — 100 % COMPATIBLE AVEC TOUS LES ATELIERS",
        items=[
            "**Gemini (version gratuite)** : accessible sur `https://gemini.google.com` avec votre compte Gmail standard (prompts R-C-O-I-C-F-E, explications de cours, code, tableaux).",
            "**NotebookLM (version gratuite)** : accessible sur `https://notebooklm.google.com` (importation de vos PDF de cours, synthèses avec citations, guides d'étude et résumé audio).",
            "**Outils complémentaires gratuits** : **Perplexity** (`perplexity.ai`) pour la recherche sourcée, **ChatGPT** (`chatgpt.com`) et **Claude** (`claude.ai`) en comparaison, **Wolfram Alpha** (`wolframalpha.com`) pour les calculs exacts, et **Google Colab** (`colab.research.google.com`) pour Python.",
        ],
        size=8.5,
    )

    table(
        doc,
        ["Outil de l'écosystème Google", "Adresse directe", "Usage pendant le AI BOOST CAMP"],
        [
            ["Offre Google AI Plus (Étudiants)", "one.google.com/ai-student?g1_landing_page=75", "Activation de l'offre 12 mois + 400 Go Google One"],
            ["Google Gemini", "gemini.google.com", "Assistant principal, prompts R-C-O-I-C-F-E, Gems, Deep Research"],
            ["Google NotebookLM", "notebooklm.google.com", "Analyse de cours/articles PDF, fiches de révision, audio"],
            ["Google Drive (Portfolio)", "drive.google.com", "Dossier « SMART STUDENT 2.0 – Nom Prénom »"],
            ["Google Colab", "colab.research.google.com", "Exécution de code Python & analyse de données (Module 9)"],
        ],
        widths=[5.0, 6.6, 6.2],
        size=8.3,
    )

    out = os.path.join(OUT_PART, "AIBC_Guide_Activation_Google_AI_Plus.docx")
    return save(doc, out)


def build_charte():
    doc = new_doc("Charte d'Usage Responsable de l'IA Générative", margins_cm=1.6)

    cover(
        doc,
        "CHARTE D'USAGE RESPONSABLE DE L'IA",
        "Intégrité académique, esprit critique V.É.R.I.F., confidentialité et transparence",
        kind="Référentiel éthique · Étudiant SMART STUDENT 2.0",
        extra="Faculté des Sciences – Université de Yaoundé I · AI BOOST CAMP (13–14 novembre 2026)",
        compact=True,
    )

    para(
        doc,
        "L'intelligence artificielle générative est un **amplificateur intellectuel**, jamais un substitut à la pensée scientifique ni au travail personnel. En tant qu'étudiant de la Faculté des Sciences de l'Université de Yaoundé I, j'adopte les principes suivants pour conjuguer performance académique et intégrité irréprochable.",
        9.3,
        align="justify",
        after=4,
    )

    h2(doc, "1. Les 6 principes directeurs du SMART STUDENT 2.0")
    principes = [
        "**Souveraineté intellectuelle :** Je reste l'unique auteur et responsable des travaux qui portent mon nom. Je dois pouvoir expliquer, démontrer et défendre oralement chaque ligne, formule ou code que je remets.",
        "**Esprit critique systématique (V.É.R.I.F.) :** Une réponse d'IA est une hypothèse de départ, jamais une preuve scientifique. Je vérifie systématiquement les calculs, les unités et l'existence réelle des références bibliographiques.",
        "**Transparence et honnêteté :** Lorsque les consignes d'un enseignant autorisent l'usage d'outils d'IA, je déclare explicitement quels outils j'ai utilisés et pour quelles opérations.",
        "**Respect strict des règles d'évaluation :** Je respecte scrupuleusement les consignes propres à chaque unité d'enseignement (UE), travaux pratiques (TP), contrôle continu ou examen.",
        "**Protection des données et confidentialité :** Je ne soumets jamais à un outil d'IA public des données personnelles d'autrui, des sujets d'examen non publiés ou des résultats de recherche confidentiels d'un laboratoire.",
        "**Apprentissage actif plutôt que paresse cognitive :** J'utilise l'IA pour comprendre en profondeur (méthode Feynman, exercices progressifs, questionnement socratique) et non pour contourner l'effort d'apprentissage.",
    ]
    numbered(doc, principes, size=8.8)

    h2(doc, "2. Boussole des usages : ce qui est encouragé, à déclarer ou interdit")
    table(
        doc,
        [
            "🟢 USAGES ENCOURAGÉS\n(Apprentissage & préparation)",
            "🟡 USAGES À DÉCLARER\n(Assistance à la production)",
            "🔴 USAGES INTERDITS\n(Fraude académique & risques)",
        ],
        [
            [
                "• Demander des explications progressives ou des analogies sur un cours difficile.\n"
                "• Générer des quiz, QCM, flashcards et sujets d'entraînement.\n"
                "• Structurer ses notes de révision avec NotebookLM à partir de ses cours.\n"
                "• Explorer un thème de recherche et identifier des mots-clés scientifiques.\n"
                "• Comprendre un message d'erreur informatique ou vérifier les étapes d'un calcul fait à la main.",
                "• Co-construire le plan détaillé d'un exposé, rapport de TP ou mémoire.\n"
                "• Améliorer le style, l'orthographe ou la traduction d'un texte rédigé par soi-même.\n"
                "• Générer un squelette de script (Python, R, LaTeX) ensuite adapté, testé et commenté.\n"
                "• Synthétiser un corpus d'articles que l'on a effectivement lus et vérifiés.\n"
                "__(Requiert la mention de déclaration ci-dessous)__",
                "• Copier-coller un texte, une démonstration ou un rapport généré par l'IA en le présentant comme son propre travail (**plagiat**).\n"
                "• Utiliser l'IA pendant une épreuve, un contrôle ou un devoir où elle est interdite.\n"
                "• Citer des références bibliographiques générées par l'IA sans avoir ouvert et lu l'article original.\n"
                "• Inventer ou falsifier des données expérimentales de TP via l'IA.",
            ]
        ],
        widths=[5.9, 5.9, 6.0],
        size=8.3,
        zebra=False,
    )

    page_break(doc)

    h2(doc, "3. Règles d'or de confidentialité et sécurité des données")
    callout(
        doc,
        "Avant de téléverser un fichier ou de coller un texte dans un assistant IA, posez-vous toujours la question : **« Ai-je le droit de rendre cette information publique ? »**",
        kind="warn",
        title="CE QU'IL NE FAUT JAMAIS ENVOYER À UNE IA PUBLIQUE",
        items=[
            "**Données personnelles ou médicales :** listes nominatives d'étudiants, numéros de matricule/CNI, dossiers médicaux ou enquêtes de terrain non anonymisées.",
            "**Données de recherche non publiées :** résultats bruts d'un mémoire de Master/Doctorat ou d'un laboratoire de l'UY1 avant publication (sauf environnement institutionnel sécurisé et accord de l'encadreur).",
            "**Mots de passe, clés API et identifiants :** ne collez jamais de jetons d'accès ou mots de passe dans un prompt de débogage de code.",
            "**Anonymisation préalable :** remplacez toujours les noms propres et données sensibles par des variables génériques (`[Étudiant_A]`, `[Échantillon_1]`).",
        ],
        size=8.6,
    )

    h2(doc, "4. La check-list réflexe V.É.R.I.F. avant toute remise de travail")
    table(
        doc,
        ["Lettre", "Action de contrôle", "Question de validation à se poser"],
        [
            ["V", "**Vérifier les sources**", "L'article, l'auteur, la revue et le DOI existent-ils réellement sur Google Scholar ou PubMed ?"],
            ["É", "**Évaluer la cohérence**", "Les ordres de grandeur, les unités SI et le raisonnement logique tiennent-ils la route ?"],
            ["R", "**Recouper l'information**", "Ai-je confirmé ce résultat avec mon support de cours UY1 ou au moins 2 sources indépendantes ?"],
            ["I", "**Identifier les biais / oublis**", "La réponse est-elle adaptée au contexte réel (ex. climat/données du Cameroun) sans généralisation ?"],
            ["F", "**Finaliser soi-même**", "Ai-je réécrit avec mes propres mots et suis-je capable de tout refaire au tableau sans l'IA ?"],
        ],
        widths=[1.4, 4.4, 12.0],
        size=8.5,
        bold_first_col=True,
        align_center_cols=(0,),
    )

    h2(doc, "5. Modèle de « Déclaration d'usage de l'IA » à insérer dans vos travaux")
    para(
        doc,
        "Copiez et adaptez cet encadré à la fin de votre introduction, en méthodologie ou en annexe de vos rapports, mémoires et exposés :",
        8.8,
        after=3,
    )
    prompt_box(
        doc,
        "DÉCLARATION D'USAGE D'OUTILS D'INTELLIGENCE ARTIFICIELLE GÉNÉRATIVE\n"
        "Dans le cadre de la préparation de ce [RAPPORT DE TP / EXPOSÉ / MÉMOIRE], j'ai utilisé l'outil\n"
        "[NOM DE L'OUTIL : ex. Google Gemini / NotebookLM / Perplexity] aux fins suivantes :\n"
        "- [Ex. : structuration initiale du plan et reformulation linguistique des paragraphes 2 et 3] ;\n"
        "- [Ex. : assistance au débogage du script Python de représentation graphique (Figure 2)].\n"
        "Toutes les données expérimentales, démonstrations, analyses scientifiques et références\n"
        "bibliographiques ont été produites, vérifiées (méthode V.É.R.I.F.) et validées sous mon\n"
        "entière responsabilité académique.",
        label="MODÈLE DE DÉCLARATION TRANSPARENTE",
        meta="À adapter et insérer en fin de document",
        size=8.4,
    )

    h2(doc, "6. Engagement personnel de l'étudiant SMART STUDENT 2.0")
    para(
        doc,
        "Je soussigné(e), participant(e) au séminaire **AI BOOST CAMP — SMART STUDENT 2.0**, m'engage à utiliser les outils d'intelligence artificielle générative avec rigueur scientifique, esprit critique, honnêteté intellectuelle et respect des règles de l'Université de Yaoundé I.",
        8.8,
        italic=True,
        after=4,
    )
    signature_block(doc, labels=("Nom et prénom", "Département / Filière & Niveau", "Date", "Signature (« Lu et approuvé »)"))

    out = os.path.join(OUT_PART, "AIBC_Charte_Usage_Responsable_IA.docx")
    return save(doc, out)
