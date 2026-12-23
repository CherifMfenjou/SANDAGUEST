"""Génération de :
2. AIBC_Cahier_du_Participant.docx (26–30 pages, mise en page calibrée sans débordement)
Cahier d'exercices complet sur les 2 jours : résumés par module, fiches d'atelier,
tableaux à remplir, grilles R-C-O-I-C-F-E et V.É.R.I.F., mémo outils, portfolio et charte.
"""
import os
from docs_kit import (
    OUT_PART, NAVY, PURPLE, VIOLET, GOLD, LIGHT, GREY,
    new_doc, cover, spacer, h1, h2, h3, para, bullets, numbered,
    prompt_box, callout, table, blank_table, lines, checklist,
    atelier, page_break, signature_block, rich, save
)


def build_cahier():
    doc = new_doc("Cahier du Participant — Exercices & Fiches d'Atelier", margins_cm=1.65)

    # =========================================================================
    # PAGE 1 : COUVERTURE, FICHE PARTICIPANT & GUIDE DU PORTFOLIO
    # =========================================================================
    cover(
        doc,
        "CAHIER DU PARTICIPANT",
        "Exercices pratiques, fiches d'atelier, canevas méthodologiques et suivi du portfolio",
        kind="Support participant · Manuel d'atelier (Jours 1 & 2)",
        extra="AI BOOST CAMP – SMART STUDENT 2.0 · AEFAS – Université de Yaoundé I · CUTI, 13–14 novembre 2026",
    )

    h2(doc, "1. Fiche d'identification du participant")
    blank_table(
        doc,
        ["Information", "À compléter par le participant", "Information", "À compléter par le participant"],
        n_rows=3,
        widths=[3.6, 5.2, 3.6, 5.2],
        height_cm=0.8,
        size=8.6,
    )
    t_id = doc.tables[-1]
    id_labels = [
        ("Nom et prénom :", "Filière / Département :"),
        ("Niveau (L1–M2) & Matricule :", "Compte Gmail (Google AI Plus) :"),
        ("Téléphone / WhatsApp :", "Équipe Challenge (Jour 2) :"),
    ]
    for r_idx, (l1, l2) in enumerate(id_labels, start=1):
        p1 = t_id.rows[r_idx].cells[0].paragraphs[0]
        p1.text = l1
        p1.runs[0].bold = True
        p2 = t_id.rows[r_idx].cells[2].paragraphs[0]
        p2.text = l2
        p2.runs[0].bold = True

    h2(doc, "2. Comment utiliser ce cahier pendant les deux journées")
    callout(
        doc,
        "Bienvenue au **AI BOOST CAMP — SMART STUDENT 2.0** ! Ce cahier est votre compagnon de travail pratique (approche **30 % théorie / 70 % pratique**). À chaque module correspondent un **résumé de l'essentiel** et une **fiche d'atelier guidée** qui alimente directement votre Portfolio numérique sur Google Drive.",
        kind="purple",
        title="VOTRE FEUILLE DE ROUTE PÉDAGOGIQUE",
        items=[
            "**Pendant les démonstrations :** notez les astuces propres à votre filière (Mathématiques, Physique, Chimie, Biologie, Biochimie/Microbiologie, Géosciences, Informatique).",
            "**Pendant les ateliers pratiques :** remplissez les grilles de ce cahier et sauvegardez vos productions numériques dans votre dossier Google Drive **`SMART STUDENT 2.0 – [Nom Prénom]`**.",
            "**Modalités d'évaluation du séminaire :** Exercices pratiques individuels (**30 %**) · Participation active aux ateliers (**20 %**) · Challenge final en équipe (**50 %**).",
        ],
        size=8.6,
    )

    h2(doc, "3. Les 6 livrables de votre Portfolio à constituer au fil des modules")
    table(
        doc,
        ["#", "Livrable attendu dans votre Portfolio", "Sous-dossier Google Drive", "Modules"],
        [
            ["1", "Une **bibliothèque personnelle d'au moins 10 prompts R-C-O-I-C-F-E** réutilisables", "`01_Bibliotheque_Prompts`", "M2 & M3"],
            ["2", "Une **fiche de révision intelligente** (synthèse, 10 questions, 5 exercices) + **1 Gem**", "`02_Revision_et_Gems`", "M4"],
            ["3", "Une **synthèse critique d'un document PDF** (NotebookLM) + **5 sources vérifiées**", "`03_Recherche_et_Analyse_PDF`", "M6 & M7"],
            ["4", "Un **plan d'exposé et support de présentation** académique (8–10 diapositives)", "`04_Expose_et_Presentation`", "M8"],
            ["5", "Un **problème scientifique de votre filière** résolu et vérifié en 6 étapes", "`05_Resolution_Scientifique`", "M9"],
            ["6", "Un **plan personnel d'organisation** + votre **Charte d'usage responsable** signée", "`06_Organisation_et_Charte`", "M10 & M11"],
        ],
        widths=[0.9, 8.7, 5.2, 2.8],
        size=8.3,
        align_center_cols=(0, 3),
    )

    # =========================================================================
    # PAGE 2 : PROGRAMME HORAIRE OFFICIEL DES DEUX JOURNÉES
    # =========================================================================
    h1(doc, "PROGRAMME HORAIRE OFFICIEL DES DEUX JOURNÉES", page_break=True)

    h2(doc, "Jour 1 — Vendredi 13 novembre 2026 : Comprendre l'IA et maîtriser le Prompt Engineering")
    table(
        doc,
        ["Horaire", "Module / Activité", "Durée", "Livrable / Atelier du cahier"],
        [
            ["08h00 – 08h45", "Accueil, émargement, Wi-Fi + **Module 0 : Desk Google AI Plus**", "45 min", "Activation + Dossier Drive Portfolio"],
            ["08h45 – 09h00", "Cérémonie d'ouverture (mot AEFAS, présentation, règles du camp)", "15 min", "Quiz de positionnement initial"],
            ["09h00 – 10h15", "**Module 1 :** Introduction à l'IA générative", "1 h 15", "Atelier 1 : Radiographie d'un LLM"],
            ["10h15 – 10h30", "Pause café", "15 min", "—"],
            ["10h30 – 11h45", "**Module 2 :** Prise en main des assistants IA (Gemini, NotebookLM…)", "1 h 15", "Atelier 2 : Comparatif de 3 assistants"],
            ["11h45 – 12h45", "**Module 3A :** Prompt Engineering — fondamentaux (R-C-O-I-C-F-E)", "1 h 00", "Grille d'anatomie R-C-O-I-C-F-E"],
            ["12h45 – 13h30", "Pause déjeuner", "45 min", "—"],
            ["13h30 – 14h15", "**Module 3B :** Techniques avancées & atelier « du prompt faible au pro »", "45 min", "Atelier 3 : 3 prompts transformés"],
            ["14h15 – 15h30", "**Module 4 :** L'IA comme assistant personnel d'apprentissage", "1 h 15", "Atelier 4 : Mon Gem + Fiche révision"],
            ["15h30 – 15h45", "Pause", "15 min", "—"],
            ["15h45 – 16h15", "**Module 5 :** Défi pratique & synthèse de fin de Journée 1", "30 min", "Atelier 5 : Défi express J1"],
            ["16h15 – 16h30", "Quiz de fin de Journée 1, questions & clôture J1", "15 min", "Auto-évaluation J1 (15 QCM)"],
        ],
        widths=[2.7, 7.6, 1.6, 5.7],
        size=8.2,
    )

    h2(doc, "Jour 2 — Samedi 14 novembre 2026 : Productivité, recherche et applications scientifiques")
    table(
        doc,
        ["Horaire", "Module / Activité", "Durée", "Livrable / Atelier du cahier"],
        [
            ["08h00 – 08h30", "Accueil, émargement, récapitulatif J1 (quiz flash)", "30 min", "Réactivation des acquis J1"],
            ["08h30 – 09h45", "**Module 6 :** Recherche documentaire avec l'IA (Deep Research, Perplexity…)", "1 h 15", "Atelier 6 : 5 sources vérifiées"],
            ["09h45 – 10h45", "**Module 7 :** Analyse intelligente de documents (NotebookLM)", "1 h 00", "Atelier 7 : Fiche de lecture PDF"],
            ["10h45 – 11h00", "Pause café", "15 min", "—"],
            ["11h00 – 12h00", "**Module 8 :** Rédaction académique & communication scientifique", "1 h 00", "Atelier 8 : Plan d'exposé & slides"],
            ["12h00 – 12h45", "Pause déjeuner", "45 min", "—"],
            ["12h45 – 14h00", "**Module 9 :** IA et résolution de problèmes scientifiques (Wolfram, Colab)", "1 h 15", "Atelier 9 : Problème en 6 étapes"],
            ["14h00 – 14h45", "**Module 10 :** Productivité académique & organisation personnelle", "45 min", "Atelier 10 : Mon système hebdo"],
            ["14h45 – 15h30", "**Module 11 :** Éthique, limites et utilisation responsable", "45 min", "Atelier 11 : Audit V.É.R.I.F."],
            ["15h30 – 16h15", "**Module 12 :** Challenge SMART STUDENT 2.0 — production en équipes", "45 min", "Atelier 12 : Livrable d'équipe"],
            ["16h15 – 17h00", "Challenge : pitchs (3 min/équipe) & délibération du jury", "45 min", "Présentation orale devant le jury"],
            ["17h00 – 17h30", "Évaluation à chaud, remise des attestations, photo de famille & clôture", "30 min", "Validation du Portfolio complet"],
        ],
        widths=[2.7, 7.6, 1.6, 5.7],
        size=8.2,
    )

    # =========================================================================
    # PAGE 3 : LES 2 MÉTHODES FIL ROUGE (R-C-O-I-C-F-E & V.É.R.I.F.)
    # =========================================================================
    h1(doc, "REPÈRES MÉTHODOLOGIQUES — R-C-O-I-C-F-E & V.É.R.I.F.", page_break=True)
    para(
        doc,
        "Ces deux cadres constituent la colonne vertébrale de votre méthode de travail pendant et après le séminaire. Gardez cette page comme référence permanente lors de tous les ateliers.",
        9.1,
    )

    h2(doc, "1. La méthode R-C-O-I-C-F-E : anatomie d'un prompt professionnel")
    table(
        doc,
        ["Code", "Composante", "Question clé à se poser", "Exemple concret (Faculté des Sciences – UY1)"],
        [
            ["R", "**Rôle**", "Quelle expertise l'IA doit-elle adopter ?", "« Agis comme un professeur de chimie analytique à l'Université de Yaoundé I… »"],
            ["C", "**Contexte**", "Qui suis-je et dans quelle situation ?", "« Je suis étudiant en L2 Chimie et je prépare mon TP sur les titrages acido-basiques… »"],
            ["O", "**Objectif**", "Quel est le résultat final attendu ?", "« Explique-moi le choix de l'indicateur coloré et prépare-moi aux questions du chargé de TP. »"],
            ["I", "**Instructions**", "Quelles étapes précises effectuer ?", "« 1) Rappelle le principe d'équivalence ; 2) Compare hélianthine, BBT et phénolphtaléine ; 3) Donne 2 calculs types. »"],
            ["C", "**Contraintes**", "Quelles limites respecter (niveau, rigueur) ?", "« Niveau L2, utilise les notations IUPAC, n'invente aucune valeur de pKa, reste sous 400 mots. »"],
            ["F", "**Format**", "Sous quelle forme présenter la sortie ?", "« Présente un tableau comparatif suivi d'une liste numérotée et d'un encadré récapitulatif. »"],
            ["E", "**Exemples**", "Quel modèle ou style imiter (few-shot) ?", "« Voici le format attendu pour chaque couple : [Acide/Base] → [pH équivalence] → [Indicateur]. »"],
        ],
        widths=[1.2, 2.8, 5.4, 8.2],
        size=8.4,
        bold_first_col=True,
        align_center_cols=(0,),
    )

    h2(doc, "2. La méthode V.É.R.I.F. : contrôle qualité scientifique en 5 réflexes")
    table(
        doc,
        ["Étape", "Signification", "Action concrète de vérification par l'étudiant"],
        [
            ["V", "**Vérifier les sources**", "Tester chaque titre d'article, auteur et DOI dans Google Scholar, PubMed ou Crossref (tolérance zéro pour les références inventées)."],
            ["É", "**Évaluer la cohérence**", "Contrôler l'homogénéité des unités (analyse dimensionnelle), les ordres de grandeur physiques/biologiques et la logique des étapes."],
            ["R", "**Recouper (≥ 2 sources)**", "Comparer la réponse avec le polycopié de cours UY1, un manuel de référence ou un second outil spécialisé (Wolfram Alpha, Perplexity)."],
            ["I", "**Identifier les biais**", "Repérer les généralisations abusives, la confusion corrélation/causalité et l'inadaptation au contexte camerounais ou tropical."],
            ["F", "**Finaliser soi-même**", "Reformuler avec son propre vocabulaire scientifique, corriger les imprécisions et s'assurer de pouvoir tout démontrer au tableau."],
        ],
        widths=[1.2, 4.0, 12.4],
        size=8.4,
        bold_first_col=True,
        align_center_cols=(0,),
    )

    callout(
        doc,
        "Règle d'or du séminaire : **On ne copie jamais un prompt sans l'adapter (R-C-O-I-C-F-E), et on ne valide jamais une sortie sans l'auditer (V.É.R.I.F.).**",
        kind="purple",
        title="DEVISE SMART STUDENT 2.0",
    )

    # =========================================================================
    # PAGE 4 : MODULE 0 — ONBOARDING GOOGLE AI PLUS & PORTFOLIO DRIVE
    # =========================================================================
    h1(doc, "MODULE 0 — Onboarding Google AI Plus & Espace de Travail", page_break=True)
    para(
        doc,
        "**Durée :** 45 min (08h00 – 08h45, Jour 1) · **Objectif :** Disposer d'un environnement opérationnel (Google AI Plus ou Plan B gratuit) et créer l'arborescence de son Portfolio numérique.",
        9.1,
    )

    h2(doc, "Check-list de configuration initiale (à valider avec un facilitateur)")
    checklist(
        doc,
        [
            "Je suis connecté(e) au Wi-Fi de la salle du CUTI (ou partage de connexion fonctionnel).",
            "Mon compte Google personnel (`@gmail.com`) est ouvert sur le navigateur.",
            "J'ai activé l'offre étudiante **Google AI Plus** sur `one.google.com/ai-student?g1_landing_page=75` __(ou je suis prêt(e) avec le Plan B gratuit sur gemini.google.com et notebooklm.google.com)__.",
            "J'ai programmé un rappel dans mon agenda pour vérifier/désactiver le renouvellement automatique avant la fin des 12 mois.",
            "J'ai ouvert **Google Drive** (`drive.google.com`) et créé mon dossier principal : **`SMART STUDENT 2.0 – [Mon Nom et Prénom]`**.",
            "À l'intérieur de ce dossier, j'ai créé les 6 sous-dossiers de mon Portfolio :",
        ],
        size=8.9,
    )

    table(
        doc,
        ["Sous-dossier Google Drive à créer", "Contenu attendu d'ici la fin du Jour 2", "Module associé", "Créé ?"],
        [
            ["`01_Bibliotheque_Prompts`", "Document Google Docs contenant ≥ 10 prompts R-C-O-I-C-F-E testés dans ma filière", "Modules 2 & 3", "☐"],
            ["`02_Revision_et_Gems`", "Instructions de mon Gem tuteur + Fiche de révision complète d'un chapitre + QCM", "Module 4", "☐"],
            ["`03_Recherche_et_Analyse_PDF`", "Tableau de 5 références vérifiées + Synthèse critique d'un article via NotebookLM", "Modules 6 & 7", "☐"],
            ["`04_Expose_et_Presentation`", "Plan structuré d'exposé + Support de présentation (Slides / Gamma / Canva)", "Module 8", "☐"],
            ["`05_Resolution_Scientifique`", "Problème de ma filière résolu et vérifié en 6 étapes (+ notebook Colab si applicable)", "Module 9", "☐"],
            ["`06_Organisation_et_Charte`", "Planning hebdomadaire SMART STUDENT 2.0 + Charte d'usage responsable signée", "Modules 10 & 11", "☐"],
        ],
        widths=[4.8, 8.2, 2.8, 1.8],
        size=8.4,
        align_center_cols=(2, 3),
    )

    lines(doc, 3, "Notes techniques personnelles (identifiants de session, astuces Wi-Fi, rappels) :")

    # =========================================================================
    # PAGE 5 : MODULE 1 — INTRODUCTION À L'IA GÉNÉRATIVE
    # =========================================================================
    h1(doc, "MODULE 1 — Introduction à l'Intelligence Artificielle Générative", page_break=True)
    h2(doc, "L'essentiel à retenir (1/2 page)")
    bullets(
        doc,
        [
            "**De l'IA classique à l'IA générative :** L'IA symbolique suit des règles programmées explicitement ; le __Machine Learning__ (apprentissage automatique) et le __Deep Learning__ (réseaux de neurones profonds) apprennent des régularités statistiques à partir de données pour classer ou prédire ; l'**IA générative** produit des contenus nouveaux (texte, code, images, audio) par prédiction probabiliste.",
            "**Comment fonctionne un Grand Modèle de Langage (LLM) ?** Un LLM (comme Gemini, GPT ou Claude) découpe le texte en **tokens** (fragments de mots, environ 1 token ≈ 3/4 de mot) et prédit le token suivant le plus probable compte tenu de la **fenêtre de contexte** (la mémoire de travail de la conversation).",
            "**Conséquence fondamentale :** Un LLM **ne « sait » pas** au sens humain et ne consulte pas une base de vérités absolues par défaut. Il calcule une suite linguistiquement plausible : c'est pourquoi il peut produire avec assurance une information fausse (**hallucination**).",
            "**Intelligence augmentée :** L'étudiant performant n'utilise pas l'IA à sa place ; il combine sa rigueur disciplinaire (maths, physique, chimie, bio, géosciences, info) avec la vitesse de structuration de l'IA.",
        ],
        size=8.7,
    )

    table(
        doc,
        ["Concept clé", "Définition opérationnelle pour l'étudiant", "Impact pratique sur vos prompts"],
        [
            ["**Token**", "Unité élémentaire de texte traitée par le modèle.", "Les textes très longs consomment la mémoire ; soyez dense et précis."],
            ["**Fenêtre de contexte**", "Quantité maximale d'information que le modèle garde en mémoire dans un échange.", "Fournissez le cours ou les données directement dans la conversation."],
            ["**Hallucination**", "Réponse fluide et grammaticalement parfaite mais factuellement fausse.", "Toujours appliquer V.É.R.I.F. sur les formules, dates et citations."],
            ["**Multimodalité**", "Capacité à traiter texte, image, audio, PDF et code simultanément.", "Vous pouvez photographier un schéma de cours ou importer un PDF."],
        ],
        widths=[3.4, 7.2, 7.0],
        size=8.2,
    )

    atelier(
        doc,
        "Atelier 1 — Radiographie d'une réponse d'IA : forces et angles morts",
        duree="25 min",
        outil="Google Gemini",
        objectif="Observer concrètement comment un LLM répond à une question scientifique de votre filière et identifier ses forces ainsi que ses imprécisions.",
        consignes=[
            "Choisissez un concept étudié cette semaine dans votre filière à l'UY1.",
            "Posez d'abord une question très courte à Gemini (ex. __« Explique [CONCEPT] »__) puis une question exigeant un exemple numérique ou local au Cameroun.",
            "Analysez la réponse dans le tableau ci-dessous en distinguant ce qui est exact, ce qui est superficiel et ce qui mérite vérification.",
        ],
        livrable="Observation consignée dans le tableau ci-dessous.",
    )

    blank_table(
        doc,
        ["Critère d'observation", "Ce que l'IA a généré (résumé)", "Mon évaluation critique (Exact / Incomplet / À vérifier)"],
        n_rows=5,
        widths=[4.5, 7.5, 5.6],
        height_cm=0.92,
        first_col=[
            "1. Concept testé & filière",
            "2. Exactitude des définitions",
            "3. Qualité des formules / exemples",
            "4. Pertinence du cas pratique",
            "5. Point flou ou erreur détectée",
        ],
        size=8.4,
    )
    lines(doc, 1, "Conclusion personnelle : dans quelles situations de mon cursus l'IA me fera gagner le plus de temps ?")

    # =========================================================================
    # PAGES 6 & 7 : MODULE 2 — PRISE EN MAIN DES ASSISTANTS IA
    # =========================================================================
    h1(doc, "MODULE 2 — Prise en Main des Principaux Assistants IA", page_break=True)
    h2(doc, "L'essentiel à retenir : choisir le bon outil pour la bonne tâche")
    para(
        doc,
        "Aucun assistant n'est le meilleur partout. L'étudiant **SMART STUDENT 2.0** place **Google AI Plus (Gemini + NotebookLM)** au cœur de son flux de travail quotidien et mobilise des outils complémentaires spécialisés selon le besoin.",
        8.7,
    )
    table(
        doc,
        ["Outil", "Force principale", "Cas d'usage idéal à la Faculté des Sciences", "Point de vigilance"],
        [
            ["**Google Gemini**\n__(Google AI Plus)__", "Multimodalité, modèles Pro, Deep Research, Gems, écosystème Google.", "Explication de cours, résolution pas-à-pas, génération de code, rapports d'exploration, analyse d'images/schémas.", "Vérifier les calculs longs et les références hors mode recherche."],
            ["**NotebookLM**\n__(Google AI Plus)__", "Travail **exclusivement** ancré sur vos propres documents (PDF, cours, notes).", "Réviser un polycopié UY1, interroger 5 articles scientifiques avec citations exactes du passage, générer un résumé audio.", "Ne cherche pas sur le Web en dehors des sources que vous importez."],
            ["**Perplexity**", "Moteur de réponse connecté au Web avec sources numérotées cliquables.", "Vérifier un fait récent, trouver des articles ou données statistiques officielles, cadrer un sujet.", "Ouvrir les liens cités pour vérifier la qualité de la source."],
            ["**ChatGPT**", "Polyvalence conversationnelle, raisonnement, structuration et rédaction.", "Brainstorming, reformulation, exercices d'entraînement, comparaison d'approches.", "Quotas limités sur les modèles avancés en version gratuite."],
            ["**Claude**", "Qualité rédactionnelle, nuance stylistique et analyse fine de longs textes.", "Structuration de rapports de TP, synthèse de textes denses, revue de code propre.", "Non connecté à votre Drive par défaut en version gratuite."],
        ],
        widths=[3.2, 4.4, 5.8, 4.2],
        size=8.0,
    )

    atelier(
        doc,
        "Atelier 2 — Banc d'essai comparatif : 1 question scientifique, 3 assistants",
        duree="35 min",
        outil="Gemini, Perplexity, ChatGPT ou Claude (+ NotebookLM)",
        objectif="Comparer rigoureusement la réponse de trois assistants différents soumis exactement à la même requête académique.",
        consignes=[
            "Formulez une question précise portant sur votre filière (ex. mécanisme réactionnel, théorème, cycle parasitaire, tectonique, algorithme).",
            "Soumettez **exactement la même requête** à **Gemini**, à **Perplexity** et à un troisième assistant (**ChatGPT** ou **Claude**).",
            "Évaluez chaque réponse dans la grille comparative ci-dessous et déterminez quel outil est le plus pertinent pour cet usage.",
        ],
        livrable="Capture ou synthèse comparative enregistrée dans `01_Bibliotheque_Prompts`.",
    )

    blank_table(
        doc,
        [
            "Critère de comparaison",
            "Assistant 1 : Google Gemini",
            "Assistant 2 : Perplexity",
            "Assistant 3 : ChatGPT / Claude",
        ],
        n_rows=6,
        widths=[3.8, 4.6, 4.6, 4.6],
        height_cm=0.78,
        first_col=[
            "Clarté pédagogique (/5)",
            "Rigueur scientifique & formules (/5)",
            "Présence de sources vérifiables",
            "Qualité de la mise en forme",
            "Point fort majeur observé",
            "Limite ou erreur relevée",
        ],
        size=8.2,
    )
    lines(doc, 1, "Mon verdict : quel outil je choisis en priorité pour a) comprendre mon cours, b) chercher des sources, c) rédiger ?")

    # =========================================================================
    # PAGES 8 & 9 : MODULE 3 (3A & 3B) — PROMPT ENGINEERING
    # =========================================================================
    h1(doc, "MODULE 3 (3A & 3B) — Prompt Engineering : Communiquer avec l'IA", page_break=True)
    h2(doc, "L'essentiel à retenir : du prompt naïf à l'ingénierie de requête")
    bullets(
        doc,
        [
            "**Loi fondamentale du Prompt Engineering :** __Sortie médiocre = Entrée vague__. Plus vous réduisez l'ambiguïté sur votre niveau, votre objectif et le format attendu, plus la réponse est exploitable dès le premier essai.",
            "**Panorama des 9 techniques essentielles :**",
            ("1. **Zero-shot** : instruction directe sans exemple (rapide pour les tâches simples).", 1),
            ("2. **Few-shot** : fournir 1 à 3 exemples du couple `[Entrée → Sortie attendue]` (idéal pour imposer un format strict).", 1),
            ("3. **Role prompting** : attribuer une posture d'expert ou de pédagogue (__« Agis comme un examinateur de jury de Master… »__).", 1),
            ("4. **Contextual prompting** : préciser la filière, le niveau (L1, L3, M1) et les prérequis déjà acquis.", 1),
            ("5. **Step-by-step (Chaîne de pensée)** : exiger __« Raisonne étape par étape en justifiant chaque passage mathématique »__.", 1),
            ("6. **Structured & Constraint prompting** : imposer des balises, une longueur maximale, des interdictions explicites.", 1),
            ("7. **Comparative prompting** : demander un tableau confrontant plusieurs méthodes, théories ou ordres de grandeur.", 1),
            ("8. **Iterative prompting** : affiner par relances successives (__« Approfondis le point 2 », « Ajoute un contre-exemple »__).", 1),
            ("9. **Self-critique (Auto-critique)** : demander à l'IA d'identifier elle-même les faiblesses ou hypothèses implicites de sa réponse.", 1),
        ],
        size=8.6,
    )

    h2(doc, "Grille de conception R-C-O-I-C-F-E (canevas vierge réutilisable)")
    blank_table(
        doc,
        ["Lettre", "Élément du prompt", "Ce que j'écris pour ma tâche actuelle"],
        n_rows=7,
        widths=[1.4, 4.2, 12.0],
        height_cm=0.95,
        first_col=["R", "C", "O", "I", "C", "F", "E"],
        size=8.5,
    )
    t_rco = doc.tables[-1]
    rco_titles = [
        "**Rôle** (posture de l'IA)",
        "**Contexte** (mon niveau, mon UE)",
        "**Objectif** (résultat précis visé)",
        "**Instructions** (étapes 1, 2, 3…)",
        "**Contraintes** (rigueur, longueur)",
        "**Format** (tableau, liste, LaTeX)",
        "**Exemples** (modèle de sortie)",
    ]
    for idx, title_ in enumerate(rco_titles, start=1):
        p_ = t_rco.rows[idx].cells[1].paragraphs[0]
        rich(p_, title_, 8.5)

    page_break(doc)
    atelier(
        doc,
        "Atelier 3 — Du prompt faible au prompt professionnel (3 transformations)",
        duree="45 min",
        outil="Google Gemini",
        objectif="Transformer 3 requêtes vagues de votre filière en prompts structurés R-C-O-I-C-F-E et mesurer la différence de qualité des réponses.",
        consignes=[
            "Notez 3 questions courtes que vous auriez habituellement posées en une phrase (1 pour comprendre un cours, 1 pour préparer des exercices, 1 pour un TP ou exposé).",
            "Réécrivez chacune en mobilisant la structure **R-C-O-I-C-F-E**.",
            "Testez la version faible puis la version R-C-O-I-C-F-E dans Gemini et notez l'amélioration obtenue.",
        ],
        livrable="Vos 3 prompts professionnels sauvegardés dans `01_Bibliotheque_Prompts`.",
    )

    for num_p, theme_p in (
        (1, "Transformation n° 1 — Compréhension approfondie d'un chapitre difficile"),
        (2, "Transformation n° 2 — Génération d'exercices progressifs avec corrigés détaillés"),
        (3, "Transformation n° 3 — Préparation d'un TP, d'un code ou d'une analyse scientifique"),
    ):
        h3(doc, theme_p)
        blank_table(
            doc,
            ["Étape", "Contenu rédigé par le participant"],
            n_rows=3,
            widths=[4.2, 13.4],
            height_cm=1.30 if num_p < 3 else 1.20,
            first_col=[
                "Prompt initial (faible)",
                "Prompt professionnel\n(R-C-O-I-C-F-E)",
                "Gain observé sur la réponse\n(note /10 avant → après)",
            ],
            size=8.4,
        )

    # =========================================================================
    # PAGES 10 & 11 : MODULE 4 — L'IA COMME ASSISTANT D'APPRENTISSAGE
    # =========================================================================
    h1(doc, "MODULE 4 — L'IA comme Assistant Personnel d'Apprentissage", page_break=True)
    h2(doc, "L'essentiel à retenir : neurosciences de l'apprentissage & IA")
    bullets(
        doc,
        [
            "**Relire passivement son cours est une illusion de compétence.** Les sciences cognitives montrent que la mémorisation durable repose sur deux piliers : le **rappel actif** (__Active Recall__ : se tester sans regarder le cours) et la **répétition espacée** (__Spaced Repetition__ : J+1, J+3, J+7, J+15, J+30).",
            "**La méthode Feynman assistée par l'IA :** 1) Choisissez un concept ; 2) Expliquez-le avec vos propres mots à Gemini comme si vous l'enseigniez à un étudiant de L1 ; 3) Demandez à Gemini d'identifier vos angles morts, confusions ou raccourcis ; 4) Simplifiez et consolidez.",
            "**Les Gems dans Google Gemini :** Un **Gem** est un assistant personnalisé doté d'instructions permanentes (votre filière, votre niveau à l'UY1, votre programme et son comportement pédagogique socratique) et de fichiers de référence.",
        ],
        size=8.8,
    )

    atelier(
        doc,
        "Atelier 4A — Concevoir mon Gem « Tuteur Personnel UY1 »",
        duree="25 min",
        outil="Google Gemini (menu Gems)",
        objectif="Configurer un assistant pédagogique permanent adapté à votre filière et à votre niveau.",
        consignes=[
            "Dans Gemini, ouvrez le **Gestionnaire de Gems** (__Gem Manager__) → **Nouveau Gem**.",
            "Rédigez sa fiche de configuration ci-dessous avant de la copier dans Gemini.",
        ],
        livrable="Gem fonctionnel + instructions enregistrées dans `02_Revision_et_Gems`.",
    )

    blank_table(
        doc,
        ["Paramètre du Gem", "Ma configuration personnalisée"],
        n_rows=5,
        widths=[4.8, 12.8],
        height_cm=1.05,
        first_col=[
            "Nom du Gem",
            "Ma filière, mon niveau & mes UE cibles",
            "Posture pédagogique exigée\n(ex. socratique, progressif)",
            "Règles strictes (ex. poser 1 question\navant de donner la solution)",
            "Fichiers de cours joints au Gem",
        ],
        size=8.4,
    )

    page_break(doc)
    atelier(
        doc,
        "Atelier 4B — Transformer un chapitre de cours en kit de révision active",
        duree="35 min",
        outil="Google Gemini ou NotebookLM",
        objectif="Transformer un chapitre réel de votre programme universitaire en fiche de synthèse, 10 questions de révision, 5 exercices progressifs et mini-test.",
        consignes=[
            "Sélectionnez un chapitre de cours que vous devez maîtriser ce semestre.",
            "Générez avec votre Gem ou NotebookLM les 4 composantes du kit de révision et synthétisez-les dans la fiche ci-dessous.",
        ],
        livrable="Document complet exporté dans `02_Revision_et_Gems`.",
    )

    blank_table(
        doc,
        ["Élément de la fiche de révision", "Synthèse produite et vérifiée par l'étudiant"],
        n_rows=6,
        widths=[5.0, 12.6],
        height_cm=1.40,
        first_col=[
            "Titre du chapitre & UE",
            "Prérequis indispensables identifiés",
            "3 à 5 définitions / théorèmes / lois\nfondamentales à connaître par cœur",
            "Mon analogie Feynman\n(explication simple en 3 phrases)",
            "Sélection des 5 meilleures questions\nde rappel actif / flashcards",
            "Structure des 5 exercices progressifs\n(Niveaux : 2 faciles, 2 moyens, 1 examen)",
        ],
        size=8.4,
    )

    lines(doc, 2, "Résultat à mon mini-test d'autoévaluation (score /10 et notions à retravailler d'urgence) :")

    # =========================================================================
    # PAGE 12 : MODULE 5 — SYNTHÈSE ET DÉFI PRATIQUE DE FIN DU JOUR 1
    # =========================================================================
    h1(doc, "MODULE 5 — Synthèse et Défi Pratique de Fin de Journée 1", page_break=True)
    h2(doc, "Récapitulatif des acquis du Jour 1")
    callout(
        doc,
        "Au terme de cette première journée, vous savez : 1) expliquer le fonctionnement et les limites d'un LLM ; 2) choisir entre Gemini, NotebookLM, Perplexity, ChatGPT et Claude ; 3) structurer un prompt professionnel avec **R-C-O-I-C-F-E** ; 4) utiliser l'IA pour apprendre activement (Feynman, Gems, quiz).",
        kind="info",
        title="BILAN DE COMPÉTENCES — JOUR 1",
    )

    atelier(
        doc,
        "Atelier 5 — Défi Express Jour 1 : Résoudre une mission académique en 20 minutes",
        duree="25 min",
        outil="Gemini + NotebookLM ou Perplexity",
        objectif="Mobiliser une séquence de 3 prompts enchaînés (cadrage → production → auto-critique) sur un défi concret.",
        consignes=[
            "Choisissez l'un des sujets de défi proposés par le formateur (voir aussi le __Corpus d'exercices__).",
            "Concevez une chaîne de 3 prompts complémentaires plutôt qu'une seule requête isolée.",
            "Consignez votre stratégie et auto-évaluez la qualité du résultat obtenu.",
        ],
        livrable="Fiche défi validée.",
    )

    blank_table(
        doc,
        ["Étape de la séquence", "Objectif de l'étape & outil choisi", "Résumé du prompt utilisé et du résultat obtenu"],
        n_rows=4,
        widths=[3.6, 4.8, 9.2],
        height_cm=1.35,
        first_col=[
            "Sujet du défi choisi",
            "Prompt #1 : Cadrage\n& structuration (R-C-O-I-C-F-E)",
            "Prompt #2 : Approfondissement\n& exemples chiffrés",
            "Prompt #3 : Auto-critique\n& vérification des erreurs",
        ],
        size=8.4,
    )

    h2(doc, "Mon journal de bord de fin de Journée 1")
    lines(doc, 3, "Les 3 pépites que je retiens aujourd'hui et la question que je veux approfondir demain :")

    # =========================================================================
    # PAGES 13 & 14 : MODULE 6 — RECHERCHE DOCUMENTAIRE AVEC L'IA
    # =========================================================================
    h1(doc, "MODULE 6 — Recherche Documentaire & Exploration Scientifique", page_break=True)
    h2(doc, "L'essentiel à retenir : orienter sans jamais inventer")
    bullets(
        doc,
        [
            "**L'entonnoir de la recherche documentaire :** Thème général → Problématique ciblée → Question de recherche précise → Équation de mots-clés (français **et anglais**, car > 90 % de la littérature scientifique primaire est en anglais) → Sélection et vérification des sources.",
            "**Panorama des moteurs de recherche scientifiques assistés par IA :**",
            ("• **Gemini Deep Research** : génère un rapport structuré multi-sources en explorant des dizaines de pages web scientifiques.", 1),
            ("• **Perplexity** (`perplexity.ai`, mode __Focus: Academic__ ou standard) : réponses synthétiques ancrées dans des sources numérotées cliquables.", 1),
            ("• **Elicit** (`elicit.com`) : extrait automatiquement des tableaux comparatifs d'articles scientifiques (population, méthode, résultats, limites).", 1),
            ("• **Consensus** (`consensus.app`) : interroge les publications revues par les pairs et affiche un indicateur de consensus scientifique.", 1),
            ("• **Google Scholar** (`scholar.google.com`) & **PubMed** : le juge de paix obligatoire pour vérifier qu'un article, ses auteurs et son **DOI** existent réellement.", 1),
        ],
        size=8.7,
    )

    callout(
        doc,
        "Ne copiez **jamais** une bibliographie générée par un LLM conversationnel sans avoir vérifié chaque titre et chaque DOI dans Google Scholar. Un modèle peut combiner un vrai nom de chercheur, une vraie revue et une année plausible pour fabriquer un article 100 % fictif.",
        kind="warn",
        title="ALERTE ROUGE : LES RÉFÉRENCES FANTÔMES (HALLUCINATIONS BIBLIOGRAPHIQUES)",
    )

    h2(doc, "Exemple de construction d'équations de recherche booléennes (FR / EN)")
    table(
        doc,
        ["Étape", "Exemple appliqué (Biologie / Biochimie / Santé publique au Cameroun)"],
        [
            ["**Thème général**", "La résistance aux antipaludiques au Cameroun."],
            ["**Question de recherche**", "Quelle est la prévalence des mutations du gène `pfkelch13` associées à la tolérance à l'artémisinine chez __Plasmodium falciparum__ au Cameroun entre 2020 et 2026 ?"],
            ["**Mots-clés FR**", "`Plasmodium falciparum` ET `résistance artémisinine` ET `kelch13` ET `Cameroun`"],
            ["**Équation booléenne EN**", "`(\"Plasmodium falciparum\") AND (\"artemisinin resistance\" OR \"pfkelch13\" OR \"k13\") AND (Cameroon OR \"Central Africa\")`"],
        ],
        widths=[4.2, 13.4],
        size=8.3,
    )

    page_break(doc)
    atelier(
        doc,
        "Atelier 6 — Construire une bibliographie préliminaire 100 % vérifiée",
        duree="40 min",
        outil="Gemini Deep Research / Perplexity + Elicit / Consensus + Google Scholar",
        objectif="Partir d'un thème scientifique de votre filière, formuler une question de recherche et réunir 5 publications réelles et vérifiées.",
        consignes=[
            "Définissez votre thème et transformez-le en question de recherche précise (idéalement appliquée à une problématique scientifique ou camerounaise).",
            "Listez vos mots-clés en français et en anglais (opérateurs `AND`, `OR`).",
            "Identifiez 5 articles pertinents via Perplexity/Elicit/Consensus et vérifiez leur existence réelle sur Google Scholar avant de remplir le tableau.",
        ],
        livrable="Tableau bibliographique enregistré dans `03_Recherche_et_Analyse_PDF`.",
    )

    blank_table(
        doc,
        ["Étape de cadrage", "Ma formulation"],
        n_rows=3,
        widths=[4.5, 13.1],
        height_cm=0.95,
        first_col=[
            "Thème général",
            "Question de recherche précise",
            "Mots-clés (FR & EN)",
        ],
        size=8.4,
    )

    blank_table(
        doc,
        ["#", "Auteurs & Année", "Titre de la publication & Revue", "Outil de découverte", "Vérifié sur Scholar ? (DOI / Lien)", "Résultat clé utile à mon sujet"],
        n_rows=5,
        widths=[0.8, 2.8, 4.8, 2.4, 3.0, 3.8],
        height_cm=1.45,
        first_col=["1", "2", "3", "4", "5"],
        size=8.0,
    )

    # =========================================================================
    # PAGES 15 & 16 : MODULE 7 — ANALYSE INTELLIGENTE DE DOCUMENTS (NOTEBOOKLM)
    # =========================================================================
    h1(doc, "MODULE 7 — Analyse Intelligente de Documents & PDF (NotebookLM)", page_break=True)
    h2(doc, "L'essentiel à retenir : la puissance du RAG sur vos sources")
    bullets(
        doc,
        [
            "**Pourquoi NotebookLM change la donne :** Contrairement à un chatbot généraliste, NotebookLM fonctionne par __Retrieval-Augmented Generation__ (RAG) strictement limité aux documents que vous importez (PDF de cours, articles scientifiques, rapports, notes). Chaque affirmation est accompagnée d'une **puce numérotée cliquable** qui surligne le passage exact dans le document original.",
            "**La grille de lecture scientifique IMRaD :** Pour analyser un article scientifique avec l'IA, interrogez systématiquement : **I**ntroduction (quel problème et quelle hypothèse ?), **M**éthodes (quel protocole, quel échantillon, quel modèle ?), **R**ésultats (quelles valeurs chiffrées, quelles courbes, quelle significativité statistique ?) **a**nd **D**iscussion (quelles limites, quels biais, quelles perspectives ?).",
            "**Comparer plusieurs documents :** En important 3 à 5 articles dans un même carnet NotebookLM, vous pouvez demander un **tableau de synthèse comparatif** confrontant leurs méthodologies et leurs conclusions.",
        ],
        size=8.7,
    )

    atelier(
        doc,
        "Atelier 7 — Radiographie complète d'un document scientifique en PDF",
        duree="35 min",
        outil="Google NotebookLM (notebooklm.google.com)",
        objectif="Importer un article ou support de cours en PDF (ou le texte scientifique pédagogique fourni dans le Corpus d'exercices) et en extraire une fiche d'analyse critique vérifiée.",
        consignes=[
            "Créez un nouveau carnet dans NotebookLM et importez votre PDF (ou le texte pédagogique du Module 7).",
            "Interrogez la source pour extraire les composantes ci-dessous en cliquant sur les puces de citation pour vérifier l'exactitude dans le texte d'origine.",
        ],
        livrable="Fiche de lecture enregistrée dans `03_Recherche_et_Analyse_PDF`.",
    )

    blank_table(
        doc,
        ["Rubrique d'analyse documentaire", "Contenu extrait avec NotebookLM (+ n° de citation vérifiée)"],
        n_rows=7,
        widths=[5.2, 12.4],
        height_cm=1.18,
        first_col=[
            "1. Référence du document analysé\n(Titre, auteurs, année, type)",
            "2. Résumé structuré en 4 points\n(Objectif, Méthode, Résultats, Conclusion)",
            "3. Les 5 concepts ou définitions\nfondamentaux du document",
            "4. Données chiffrées clés\n(valeurs, marges d'erreur, unités)",
            "5. Cinq questions pertinentes\nposées par ou au document",
            "6. Limites méthodologiques\nou angles morts de l'étude",
            "7. Éléments vérifiés directement\ndans le PDF original (V.É.R.I.F.)",
        ],
        size=8.3,
    )

    # =========================================================================
    # PAGES 17 & 18 : MODULE 8 — RÉDACTION ACADÉMIQUE & COMMUNICATION
    # =========================================================================
    h1(doc, "MODULE 8 — Rédaction Académique & Communication Scientifique", page_break=True)
    h2(doc, "L'essentiel à retenir : co-piloter sans jamais déléguer sa plume")
    bullets(
        doc,
        [
            "**Le flux de rédaction assistée en 4 temps :** 1) **Idéation & Plan détaillé** (avec Gemini/Claude à partir de vos notes) → 2) **Rédaction personnelle du premier jet** (vos idées, vos résultats de TP) → 3) **Amélioration stylistique, clarté et correction** par l'IA → 4) **Relecture finale et vérification des sources**.",
            "**Règle de lisibilité des diapositives scientifiques (1 idée par slide) :** Une diapositive n'est pas un polycopié collé à l'écran ! Maximum **5 à 6 puces courtes** par diapositive, un titre affirmatif qui annonce le message clé (ex. __« Le rendement photovoltaïque chute de 14 % sous poussière d'harmattan »__ plutôt que __« Résultats »__), et un visuel ou tableau lisible.",
            "**Outils de présentation :** **Gemini** construit le storyboard détaillé slide par slide ; **Gamma** (`gamma.app`) et **Canva** (`canva.com`) transforment ce plan structuré en support visuel moderne qu'il faut ensuite relire et épurer.",
        ],
        size=8.7,
    )

    atelier(
        doc,
        "Atelier 8 — Concevoir le plan d'un exposé scientifique et son storyboard de 8 diapositives",
        duree="35 min",
        outil="Google Gemini + Gamma ou Canva",
        objectif="Préparer la structure complète d'un exposé académique ou d'une soutenance de projet et anticiper les questions critiques du jury.",
        consignes=[
            "Choisissez un sujet d'exposé, de rapport de TP ou de mini-projet dans votre filière.",
            "Utilisez Gemini avec un prompt R-C-O-I-C-F-E pour générer le storyboard en 8 diapositives ainsi que 3 questions pièges qu'un enseignant pourrait vous poser.",
            "Complétez le storyboard ci-dessous puis générez une première version visuelle dans Gamma, Canva ou Google Slides.",
        ],
        livrable="Support de présentation sauvegardé dans `04_Expose_et_Presentation`.",
    )

    blank_table(
        doc,
        ["Diapo #", "Titre d'accroche de la diapositive", "3 points clés (texte court à l'écran)", "Visuel / Schéma / Graphique prévu"],
        n_rows=8,
        widths=[1.5, 5.1, 6.2, 4.8],
        height_cm=0.74,
        first_col=[f"Slide {i}" for i in range(1, 9)],
        size=8.1,
    )

    h3(doc, "Préparation à la soutenance : 3 questions difficiles du jury et mes éléments de réponse")
    blank_table(
        doc,
        ["#", "Question critique anticipée du jury / enseignant", "Ma réponse argumentée et chiffrée"],
        n_rows=3,
        widths=[0.9, 7.7, 9.0],
        height_cm=0.76,
        first_col=["Q1", "Q2", "Q3"],
        size=8.1,
    )

    # =========================================================================
    # PAGES 19 & 20 : MODULE 9 — IA ET RÉSOLUTION DE PROBLÈMES SCIENTIFIQUES
    # =========================================================================
    h1(doc, "MODULE 9 — IA et Résolution de Problèmes Scientifiques", page_break=True)
    h2(doc, "L'essentiel à retenir : l'IA au service des sciences exactes et expérimentales")
    para(
        doc,
        "L'IA générative ne sert pas qu'à rédiger du texte : bien guidée et couplée à des outils de calcul formel (**Wolfram Alpha**) ou d'exécution Python (**Google Colab**), elle devient un laboratoire d'exploration puissant pour les 6 grands domaines de la Faculté des Sciences.",
        8.8,
    )

    table(
        doc,
        ["Filière UY1", "Ce que l'IA fait très bien", "Piège fréquent de l'IA", "Outil de vérification"],
        [
            ["**Mathématiques**", "Expliquer l'idée d'une preuve, suggérer une piste (récurrence, DL, diagonalisation), générer des contre-exemples.", "Erreurs de signe dans un calcul long, oubli d'hypothèse de régularité ou de convergence.", "Wolfram Alpha / Calcul manuel des cas limites."],
            ["**Physique**", "Poser le bilan des forces/énergies, expliquer un phénomène, écrire les équations différentielles.", "Confusion d'unités (mW vs W, °C vs K), erreur d'application numérique en puissance de 10.", "Analyse dimensionnelle systématique."],
            ["**Chimie**", "Équilibrer des réactions rédox/organiques, expliquer un mécanisme (SN1/SN2), structurer un tableau d'avancement.", "Oubli de la dilution ou du facteur stœchiométrique dans les calculs de pH/concentration.", "Vérification conservation de la masse et de la charge."],
            ["**Biologie / Biochimie**", "Synthétiser des voies métaboliques, analyser des croisements génétiques, interpréter des protocoles PCR/ELISA.", "Généralisation d'un modèle animal à un autre, confusion entre corrélation et causalité.", "Cours de référence, NCBI, PubMed."],
            ["**Géosciences**", "Interpréter des séries stratigraphiques ou climatiques, bilans hydrologiques, risques d'érosion/glissement.", "Méconnaissance des spécificités géologiques locales (socle précambrien camerounais) sans contexte fourni.", "Cartes géologiques locales & données de terrain."],
            ["**Informatique / Data**", "Générer des scripts Python/pandas/matplotlib, expliquer un algorithme et sa complexité, déboguer une erreur.", "Code qui s'exécute mais utilise une mauvaise colonne ou fuit les données de test (__data leakage__).", "Exécution réelle dans Google Colab + jeu de test."],
        ],
        widths=[3.1, 5.2, 5.1, 4.2],
        size=8.0,
    )

    callout(
        doc,
        "**Ne demandez jamais « Résous cet exercice » en une phrase.** Exigez une résolution décomposée : __1) Rappel des lois et hypothèses → 2) Expression littérale pure (sans chiffres) → 3) Vérification de l'homogénéité dimensionnelle → 4) Application numérique détaillée → 5) Test de vraisemblance physique/biologique.__",
        kind="tip",
        title="SECRET DE RÉUSSITE EN SCIENCES : EXIGER L'EXPRESSION LITTÉRALE AVANT L'APPLICATION NUMÉRIQUE",
    )

    page_break(doc)
    atelier(
        doc,
        "Atelier 9 — Résolution méthodique d'un problème scientifique en 6 étapes",
        duree="45 min",
        outil="Google Gemini + Wolfram Alpha / Google Colab",
        objectif="Résoudre un problème de votre filière (issu du Corpus d'exercices ou de vos TD) en suivant le protocole scientifique en 6 étapes.",
        consignes=[
            "Choisissez l'un des problèmes de votre filière dans le document `AIBC_Corpus_Exercices`.",
            "Appliquez rigoureusement les 6 étapes ci-dessous sans brûler l'étape de formulation littérale ni celle de vérification.",
        ],
        livrable="Fiche de résolution enregistrée dans `05_Resolution_Scientifique`.",
    )

    blank_table(
        doc,
        ["Étape du protocole scientifique", "Travail réalisé par l'étudiant / le groupe (avec assistance IA)"],
        n_rows=6,
        widths=[5.2, 12.4],
        height_cm=2.25,
        first_col=[
            "Étape 1 — Comprendre le problème\n(Données connues, unités SI,\ninconnue cherchée, schéma)",
            "Étape 2 — Identifier les connaissances\n(Théorèmes, lois physiques/chimiques,\nmodèle biologique ou algorithmique)",
            "Étape 3 — Démarche & Prompt R-C-O-I-C-F-E\n(Formulation littérale exigée avant\ntoute application numérique)",
            "Étape 4 — Solution détaillée produite\n(Étapes de calcul, équations littérales\npuis valeurs numériques avec unités)",
            "Étape 5 — Vérification indépendante\n(Analyse dimensionnelle, ordre de\ngrandeur, Wolfram Alpha / Colab)",
            "Étape 6 — Limites de la réponse IA\n(Erreurs ou raccourcis commis par l'IA\net comment nous les avons corrigés)",
        ],
        size=8.4,
    )

    # =========================================================================
    # PAGE 21 : MODULE 10 — PRODUCTIVITÉ ACADÉMIQUE & ORGANISATION
    # =========================================================================
    h1(doc, "MODULE 10 — Productivité Académique & Organisation Personnelle", page_break=True)
    h2(doc, "L'essentiel à retenir : bâtir son système SMART STUDENT 2.0")
    bullets(
        doc,
        [
            "**L'IA comme architecte de votre temps :** Plutôt que de subir le calendrier des contrôles continus et examens de fin de semestre, utilisez Gemini pour transformer la liste de vos UE, vos créneaux de cours au campus de Ngoa-Ekellé et vos contraintes personnelles (transport, travail, vie associative) en un **plan de révision rétro-planifié**.",
            "**La matrice d'Eisenhower académique :**",
            ("• **Urgent & Important** : examen ou remise de TP dans < 72 h → exécution immédiate.", 1),
            ("• **Important mais Non Urgent** : révision active J+3/J+7, constitution des fiches NotebookLM → **le cœur de la réussite universitaire**.", 1),
            ("• **Urgent mais Peu Important** : tâches administratives/mise en page → à accélérer ou automatiser avec l'IA.", 1),
            "**Standardiser ses modèles :** Créez une fois pour toutes vos modèles de compte rendu de réunion de groupe, de rapport de TP et de suivi des UE.",
        ],
        size=8.8,
    )

    atelier(
        doc,
        "Atelier 10 — Construire mon système hebdomadaire d'organisation universitaire",
        duree="25 min",
        outil="Google Gemini + Google Agenda / Sheets",
        objectif="Générer et personnaliser votre emploi du temps de révision et votre routine SMART STUDENT 2.0 pour les 4 prochaines semaines.",
        consignes=[
            "Listez vos 4 à 6 UE principales du semestre en indiquant leur niveau de difficulté personnel (Facile / Moyen / Difficile).",
            "Demandez à Gemini de vous proposer un planning hebdomadaire intégrant des blocs de 45 min de rappel actif et des sessions de synthèse NotebookLM.",
            "Recopiez votre architecture hebdomadaire retenue ci-dessous.",
        ],
        livrable="Planning personnalisé enregistré dans `06_Organisation_et_Charte`.",
    )

    blank_table(
        doc,
        ["Code & Intitulé de l'UE", "Crédits / Coeff.", "Mon niveau actuel (/10)", "Objectif de note", "Créneau hebdo de révision active + Outil IA associé"],
        n_rows=5,
        widths=[4.6, 2.2, 2.6, 2.4, 5.8],
        height_cm=0.85,
        size=8.3,
    )

    h3(doc, "Ma routine hebdomadaire type (blocs d'étude profonde hors heures de cours)")
    blank_table(
        doc,
        ["Créneau", "Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi / Dimanche"],
        n_rows=3,
        widths=[2.6, 2.5, 2.5, 2.5, 2.5, 2.5, 2.5],
        height_cm=1.0,
        first_col=["Matin", "Après-midi", "Soir (45 min)"],
        size=8.0,
    )

    # =========================================================================
    # PAGE 22 : MODULE 11 — ÉTHIQUE, LIMITES ET UTILISATION RESPONSABLE
    # =========================================================================
    h1(doc, "MODULE 11 — Éthique, Limites et Utilisation Responsable de l'IA", page_break=True)
    h2(doc, "L'essentiel à retenir : les 6 pièges majeurs à déjouer")
    bullets(
        doc,
        [
            "**1. Hallucinations bibliographiques :** invention de titres, d'auteurs ou de DOI inexistants.",
            "**2. Erreurs de calcul et de facteurs d'échelle :** raisonnement verbalement convaincant mais numériquement faux.",
            "**3. Incohérences d'unités et de dimensions :** mélange entre puissance (kW) et énergie (kWh), ou oubli de conversion.",
            "**4. Confusion corrélation / causalité :** conclure qu'un facteur A cause B simplement parce qu'ils varient ensemble.",
            "**5. Biais géographiques et de données d'entraînement :** transposition aveugle de normes européennes/nord-américaines aux réalités climatiques, épidémiologiques ou géologiques du Cameroun.",
            "**6. Paresse cognitive et plagiat :** déléguer la réflexion jusqu'à devenir incapable de résoudre un exercice sur feuille le jour de l'examen.",
        ],
        size=8.7,
    )

    atelier(
        doc,
        "Atelier 11 — Chasse aux erreurs : audit critique V.É.R.I.F. de 6 réponses d'IA piégées",
        duree="30 min",
        outil="Corpus d'exercices (Module 11) + Google Scholar / Calculatrice",
        objectif="Examiner les 6 réponses d'IA volontairement fautives du Corpus d'exercices, identifier la faille exacte de chacune et formuler la correction rigoureuse.",
        consignes=[
            "Ouvrez la section **Module 11** du document `AIBC_Corpus_Exercices`.",
            "Pour chacun des 6 cas, identifiez la nature de l'erreur, la lettre de la méthode **V.É.R.I.F.** qui permet de la bloquer et la correction exacte.",
        ],
        livrable="Grille d'audit complétée ci-dessous.",
    )

    blank_table(
        doc,
        ["Cas inspecté", "Nature du piège identifié", "Indice qui trahit l'erreur", "Lettre V.É.R.I.F. mobilisée & correction exacte"],
        n_rows=6,
        widths=[2.6, 4.2, 5.0, 5.8],
        height_cm=1.10,
        first_col=[f"Cas n° {i}" for i in range(1, 7)],
        size=8.2,
    )

    h3(doc, "Ma check-list V.É.R.I.F. avant chaque remise de devoir, TP ou mémoire")
    checklist(
        doc,
        [
            "**[V] Sources vérifiées :** J'ai ouvert personnellement chaque article cité (Scholar/PubMed) et vérifié qu'il soutient bien mon affirmation.",
            "**[É] Cohérence évaluée :** J'ai refait les applications numériques et vérifié les unités du Système International.",
            "**[R] Recoupement effectué :** J'ai confronté les points clés avec mon cours magistral UY1 ou une seconde source fiable.",
            "**[I] Biais identifiés :** J'ai vérifié que les hypothèses sont adaptées au contexte scientifique et local de mon étude.",
            "**[F] Finalisation personnelle :** J'ai tout rédigé avec mes mots, ajouté ma déclaration d'usage de l'IA si requise, et je peux tout défendre à l'oral.",
        ],
        size=8.5,
    )

    # =========================================================================
    # PAGE 23 : MODULE 12 — CHALLENGE FINAL SMART STUDENT 2.0
    # =========================================================================
    h1(doc, "MODULE 12 — Challenge Final SMART STUDENT 2.0", page_break=True)
    h2(doc, "Règles du Challenge et barème officiel du jury (50 % de l'évaluation)")
    para(
        doc,
        "En équipes de 3 à 5 étudiants (interdisciplinaires ou par filière), vous disposez de **45 minutes de production** pour résoudre un défi académique ou scientifique concret, suivies d'un **pitch de 3 minutes chrono** devant le jury.",
        8.6,
        after=2,
    )

    table(
        doc,
        ["Critère officiel du jury (Syllabus)", "Ce que le jury évalue concrètement", "Poids"],
        [
            ["1. Pertinence du problème choisi", "Intérêt académique/scientifique, ancrage concret (UY1 / Cameroun), clarté de l'objectif.", "5 pts"],
            ["2. Qualité du prompt (R-C-O-I-C-F-E)", "Structure complète, contraintes précises, itération ou chaîne de prompts démontrée.", "10 pts"],
            ["3. Maîtrise et complémentarité des outils", "Combinaison intelligente d'au moins 2 outils (ex. Gemini + NotebookLM / Perplexity / Colab).", "8 pts"],
            ["4. Qualité et fiabilité scientifique du livrable", "Exactitude des contenus, calculs justes, pertinence disciplinaire.", "10 pts"],
            ["5. Démarche de vérification (V.É.R.I.F.)", "Preuve concrète qu'une erreur/limite de l'IA a été détectée, recoupée et corrigée.", "7 pts"],
            ["6. Clarté et impact du pitch (3 min)", "Respect strict du temps, structuration, implication de l'équipe, réponses au jury.", "5 pts"],
            ["7. Originalité et utilité concrète", "Valeur ajoutée réelle pour les étudiants de la Faculté des Sciences.", "5 pts"],
        ],
        widths=[5.2, 10.2, 2.2],
        size=7.9,
        align_center_cols=(2,),
    )

    atelier(
        doc,
        "Atelier 12 — Feuille de route de notre équipe & Canevas du Pitch (3 min)",
        duree="45 min production + 3 min pitch",
        outil="Écosystème complet SMART STUDENT 2.0",
        objectif="Structurer le travail de l'équipe, documenter le prompt maître et le contrôle V.É.R.I.F., et préparer un pitch percutant.",
        consignes=[
            "Répartissez les rôles : __Architecte Prompt__, __Analyste Sources__, __Vérificateur V.É.R.I.F.__, __Designer Livrable__, __Orateur Pitch__.",
            "Complétez ce canevas qui servira de support à votre présentation devant le jury.",
        ],
        livrable="Livrable d'équipe + pitch de 3 minutes.",
    )

    blank_table(
        doc,
        ["Rubrique du projet d'équipe", "Détails de notre solution SMART STUDENT 2.0"],
        n_rows=6,
        widths=[4.8, 12.8],
        height_cm=0.72,
        first_col=[
            "Nom de l'équipe & Membres (Filières)",
            "Problème choisi & Objectif du livrable",
            "Outils IA combinés (et rôle de chacun)",
            "Notre Prompt Maître (R-C-O-I-C-F-E)\net nos relances d'amélioration",
            "Notre contrôle V.É.R.I.F. :\nquelle erreur/limite avons-nous corrigée ?",
            "Nature du livrable final présenté",
        ],
        size=8.0,
    )

    h3(doc, "Chronométrage de notre Pitch de 3 minutes (180 secondes)")
    table(
        doc,
        ["Temps", "Séquence du pitch", "Message clé que nous prononçons (à compléter)"],
        [
            ["0:00 – 0:30", "**1. Accroche & Problème**", "Quel problème concret des étudiants/chercheurs résolvons-nous ?"],
            ["0:30 – 1:15", "**2. Stratégie IA & Prompt**", "Quels outils avons-nous combinés et quelle est l'astuce clé de notre prompt R-C-O-I-C-F-E ?"],
            ["1:15 – 2:15", "**3. Démonstration du Livrable**", "Voici le résultat concret produit (fiche, synthèse, code, tableau, présentation)."],
            ["2:15 – 3:00", "**4. Preuve V.É.R.I.F. & Impact**", "Comment avons-nous vérifié la fiabilité scientifique et comment réutiliser cet outil dès lundi ?"],
        ],
        widths=[2.4, 4.4, 10.8],
        size=7.9,
    )

    # =========================================================================
    # PAGES 24 & 25 : ANNEXES PARTICIPANT — MÉMO OUTILS, PORTFOLIO, PLAN & CHARTE
    # =========================================================================
    h1(doc, "MÉMO DES OUTILS, PORTFOLIO & PLAN D'ACTION PERSONNEL", page_break=True)
    h2(doc, "1. Mémo récapitulatif de la boîte à outils SMART STUDENT 2.0")
    table(
        doc,
        ["Outil", "Catégorie", "Usage académique principal", "Lien d'accès", "Accès gratuit / Offre"],
        [
            ["**Google Gemini**", "Assistant multimodal", "Compréhension de cours, prompts R-C-O-I-C-F-E, Gems, Deep Research, code.", "`gemini.google.com`", "Gratuit + **Google AI Plus** (12 mois étudiants)"],
            ["**NotebookLM**", "Analyse de sources PDF", "Interroger ses cours/articles PDF avec citations exactes, guides d'étude, audio.", "`notebooklm.google.com`", "Gratuit + limites étendues **Google AI Plus**"],
            ["**Perplexity**", "Moteur de recherche IA", "Recherche documentaire sourcée sur le Web et mode __Academic__.", "`perplexity.ai`", "Version gratuite très complète"],
            ["**ChatGPT**", "Assistant polyvalent", "Raisonnement, reformulation, brainstorming, exercices.", "`chatgpt.com`", "Version gratuite (quotas sur modèles avancés)"],
            ["**Claude**", "Rédaction & analyse", "Structuration de textes longs, qualité rédactionnelle, code.", "`claude.ai`", "Version gratuite avec quotas journaliers"],
            ["**Elicit**", "Exploration scientifique", "Extraction de tableaux comparatifs à partir d'articles de recherche.", "`elicit.com`", "Crédits gratuits à l'inscription"],
            ["**Consensus**", "Littérature scientifique", "Synthèse de réponses issues de publications revues par les pairs.", "`consensus.app`", "Recherches gratuites mensuelles"],
            ["**Google Scholar**", "Base bibliographique", "Vérification d'existence réelle des articles, citations et DOI.", "`scholar.google.com`", "100 % gratuit"],
            ["**Wolfram Alpha**", "Calcul formel & sciences", "Calcul symbolique exact, intégrales, EDO, constantes physiques/chimiques.", "`wolframalpha.com`", "Version web gratuite"],
            ["**Google Colab**", "Programmation & Data", "Exécution de notebooks Python dans le navigateur avec assistance Gemini.", "`colab.research.google.com`", "Gratuit avec compte Google"],
            ["**Gamma**", "Présentations IA", "Génération rapide de supports de diapositives à partir d'un plan structuré.", "`gamma.app`", "Crédits gratuits à l'inscription"],
            ["**Canva**", "Design & supports", "Conception visuelle de présentations, posters scientifiques et infographies.", "`canva.com`", "Version gratuite très riche"],
            ["**DeepL**", "Traduction scientifique", "Traduction précise d'articles anglais ↔ français et amélioration stylistique (`Write`).", "`deepl.com`", "Version gratuite disponible"],
        ],
        widths=[2.8, 3.0, 5.6, 3.3, 2.9],
        size=7.9,
    )

    h2(doc, "2. Tableau de contrôle de mon Portfolio numérique (Google Drive)")
    table(
        doc,
        ["#", "Livrable du Portfolio SMART STUDENT 2.0", "Sous-dossier Drive", "Statut", "Auto-évaluation (/5)"],
        [
            ["1", "Ma bibliothèque personnelle d'au moins **10 prompts R-C-O-I-C-F-E** réutilisables", "`01_Bibliotheque_Prompts`", "☐ Fait", "___ / 5"],
            ["2", "Ma **fiche de révision intelligente** (synthèse + 10 questions + 5 exercices + Gem)", "`02_Revision_et_Gems`", "☐ Fait", "___ / 5"],
            ["3", "Ma **synthèse critique d'un document scientifique** (NotebookLM) + 5 sources vérifiées", "`03_Recherche_et_Analyse_PDF`", "☐ Fait", "___ / 5"],
            ["4", "Mon **plan d'exposé et support de présentation** académique", "`04_Expose_et_Presentation`", "☐ Fait", "___ / 5"],
            ["5", "Mon **exercice scientifique de filière** résolu et vérifié en 6 étapes", "`05_Resolution_Scientifique`", "☐ Fait", "___ / 5"],
            ["6", "Mon **planning d'organisation** + ma **Charte d'usage responsable** signée", "`06_Organisation_et_Charte`", "☐ Fait", "___ / 5"],
        ],
        widths=[0.8, 7.8, 4.4, 2.2, 2.4],
        size=8.2,
        align_center_cols=(0, 3, 4),
    )

    page_break(doc)
    h2(doc, "3. Mon plan personnel d'intégration de l'IA après le séminaire")
    blank_table(
        doc,
        ["Horizon temporel", "Actions concrètes que je m'engage à mettre en place", "Indicateur de réussite"],
        n_rows=3,
        widths=[3.8, 9.2, 4.6],
        height_cm=1.65,
        first_col=[
            "Dès les 7 prochains jours\n(Semaine du 16 nov. 2026)",
            "Dans les 30 prochains jours\n(Préparation des CC)",
            "D'ici la fin du semestre\n(Examens & projets)",
        ],
        size=8.4,
    )

    h2(doc, "4. Charte d'engagement personnel du participant SMART STUDENT 2.0")
    callout(
        doc,
        "« L'intelligence artificielle ne dispense pas de comprendre. Elle offre de nouvelles possibilités à ceux qui savent l'interroger, l'exploiter et vérifier ses résultats. »",
        kind="purple",
        title="ENGAGEMENT ÉTHIQUE & SCIENTIFIQUE",
        items=[
            "Je m'engage à utiliser l'IA générative pour **approfondir ma compréhension** et structurer mon travail, jamais pour frauder ou plagier.",
            "Je m'engage à appliquer systématiquement la méthode **V.É.R.I.F.** sur chaque référence bibliographique, chaque calcul et chaque affirmation scientifique.",
            "Je m'engage à respecter la confidentialité des données et les règles fixées par mes enseignants à l'Université de Yaoundé I.",
            "Je m'engage à partager ces bonnes pratiques avec mes camarades de promotion au sein de la Faculté des Sciences.",
        ],
        size=8.7,
    )

    signature_block(doc, labels=("Nom et prénom du participant", "Filière & Niveau (UY1)", "Date (14 nov. 2026)", "Signature"))

    out = os.path.join(OUT_PART, "AIBC_Cahier_du_Participant.docx")
    return save(doc, out)
