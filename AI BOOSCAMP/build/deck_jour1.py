# -*- coding: utf-8 -*-
"""Génération du support PowerPoint — JOUR 1
AI BOOST CAMP – SMART STUDENT 2.0 (AEFAS, Université de Yaoundé I, 13 novembre 2026)
Comprendre l'IA et maîtriser le Prompt Engineering.

Usage :
    cd build && ../.venv/bin/python deck_jour1.py
"""
import os
from theme import *

OUT_PPTX = os.path.join(
    ROOT,
    "livrables",
    "02_Presentations",
    "AIBC_Jour1_Comprendre_IA_Prompt_Engineering.pptx",
)


def build_deck():
    prs = new_deck()

    # =========================================================================
    # OUVERTURE & CADRAGE DU JOUR 1 (Slides 1 à 4)
    # =========================================================================

    # Slide 1 — Titre
    title_slide(
        prs,
        "JOUR 1 — COMPRENDRE L'IA &\nMAÎTRISER LE PROMPT ENGINEERING",
        "De l'utilisation occasionnelle à la maîtrise méthodique, critique et scientifique",
        "Vendredi 13 novembre 2026 · CUTI – Université de Yaoundé I · AEFAS",
        notes=(
            "[TIMING : 08h45 – 08h50 | 5 min]\n"
            "• Accueillir chaleureusement les étudiants de toutes les filières de la Faculté des Sciences (L1 à M2).\n"
            "• Rappeler le slogan officiel : « Pas besoin d'être informaticien ! Quelle que soit votre filière, l'IA est votre alliée. »\n"
            "• Vérifier à main levée qui a déjà activé son compte Google AI Plus au desk d'accueil (08h00-08h45).\n"
            "• Annoncer le fil conducteur du Jour 1 : Comprendre le moteur sous le capot, choisir le bon assistant, et parler à l'IA en professionnel grâce à la méthode R-C-O-I-C-F-E."
        ),
    )

    # Slide 2 — Vision & Objectifs
    cards_slide(
        prs,
        "Pourquoi « SMART STUDENT 2.0 » à la Faculté des Sciences ?",
        [
            (
                "1. COMPRENDRE",
                "Démystifier l'IA générative et les grands modèles de langage (LLM) : savoir comment ils calculent, où ils excellent et pourquoi ils peuvent halluciner.",
            ),
            (
                "2. INTERAGIR",
                "Passer d'une question vague de 5 mots à un prompt structuré (méthode R-C-O-I-C-F-E) adapté aux exigences d'un cours de Licence ou de Master à UY1.",
            ),
            (
                "3. CRÉER & APPRENDRE",
                "Transformer ses supports de cours PDF, TD et notes en fiches de synthèse, quiz interactifs, podcasts de révision et tuteurs personnalisés (Gems & NotebookLM).",
            ),
            (
                "4. INNOVER AVEC ÉTHIQUE",
                "Appliquer systématiquement le réflexe de vérification scientifique V.É.R.I.F. : l'IA augmente votre intelligence, elle ne remplace jamais votre jugement.",
            ),
        ],
        kicker="CÉRÉMONIE D'OUVERTURE · VISION DU CAMP",
        size=15,
        notes=(
            "[TIMING : 08h50 – 08h53 | 3 min]\n"
            "• Insister sur les 4 verbes de la signature de l'affiche : Comprendre, Interagir, Créer, Innover.\n"
            "• Expliquer que l'étudiant 1.0 subit ses polycopiés ou copie-colle aveuglément des réponses IA (et se fait piéger à l'examen).\n"
            "• L'étudiant SMART STUDENT 2.0 pilote l'IA comme un assistant de laboratoire et un répétiteur personnel exigeant."
        ),
    )

    # Slide 3 — Programme horaire J1
    table_slide(
        prs,
        "Programme horaire du Jour 1 — Vendredi 13 novembre 2026",
        ["Horaire", "Séance / Module", "Contenu clé & livrables", "Durée"],
        [
            ["08h00 – 08h45", "Accueil & Module 0", "Émargement, Wi-Fi CUTI & Desk d'activation Google AI Plus", "45 min"],
            ["08h45 – 09h00", "Ouverture officielle", "Mot de l'AEFAS, présentation du programme & règles du camp", "15 min"],
            ["09h00 – 10h15", "Module 1", "Introduction à l'IA générative : histoire, ML/DL, LLM, limites", "1 h 15"],
            ["10h15 – 10h30", "Pause café", "Respiration, réseautage inter-filières & dépannage comptes", "15 min"],
            ["10h30 – 11h45", "Module 2", "Prise en main : Gemini (AI Plus), NotebookLM, ChatGPT, Claude, Perplexity", "1 h 15"],
            ["11h45 – 12h45", "Module 3A", "Prompt Engineering (Fondamentaux) : méthode R-C-O-I-C-F-E & 9 techniques", "1 h 00"],
            ["12h45 – 13h30", "Pause déjeuner", "Pause repas & échanges libres", "45 min"],
            ["13h30 – 14h15", "Module 3B", "Techniques avancées & Atelier « Du prompt faible au prompt pro »", "45 min"],
            ["14h15 – 15h30", "Module 4", "L'IA comme assistant d'apprentissage : Gems, NotebookLM, révision active", "1 h 15"],
            ["15h30 – 15h45", "Pause", "Pause fraîcheur", "15 min"],
            ["15h45 – 16h15", "Module 5", "Défi pratique de fin de journée & synthèse des acquis", "30 min"],
            ["16h15 – 16h30", "Clôture Jour 1", "Quiz d'évaluation rapide (8 questions), Q&R & annonce du Jour 2", "15 min"],
        ],
        kicker="ORGANISATION DE LA JOURNÉE",
        col_widths=[1.8, 2.2, 6.8, 1.2],
        size=12,
        notes=(
            "[TIMING : 08h53 – 08h56 | 3 min]\n"
            "• Parcourir le programme de la journée pour donner des repères clairs aux participants.\n"
            "• Souligner que le Module 3 (Prompt Engineering) est découpé en deux parties (3A avant le déjeuner sur les fondamentaux, 3B juste après sur les techniques avancées et l'atelier par filière) pour maintenir une énergie maximale.\n"
            "• Rappeler la ponctualité au retour des pauses : chaque module comporte un atelier pratique noté dans le portfolio."
        ),
    )

    # Slide 4 — Règles du camp & Portfolio
    two_col_slide(
        prs,
        "Règles du camp, Portfolio & Évaluation",
        "Fonctionnement & Règles d'Or",
        [
            "Approche 30 % théorie / 70 % pratique : on teste tout en direct.",
            "Postes fixes du CUTI ou ordinateur/smartphone personnel connectés.",
            "Entraide inter-filières : Maths, Physique, Chimie, Bio, Géosciences, Info.",
            "Règle des 2 minutes : bloqué sur une manipulation ? Levez la main pour un facilitateur.",
            "Esprit critique obligatoire : aucune sortie d'IA n'est acceptée sans relecture.",
            "Respect de la charte d'intégrité académique de l'Université de Yaoundé I.",
        ],
        "Votre Portfolio & Certification (100 %)",
        [
            "Créez un dossier Google Drive : « SMART STUDENT 2.0 – Nom Prénom ».",
            "Livrables à y déposer sur les 2 jours :",
            "  1. Bibliothèque d'au moins 10 prompts réutilisables",
            "  2. Fiche de révision intelligente + questions sur un cours",
            "  3. Synthèse d'un article PDF + support de présentation",
            "  4. Exercice scientifique résolu et vérifié + charte personnelle",
            "Barème : Exercices individuels 30 % · Participation 20 % · Challenge J2 50 %.",
        ],
        kicker="CADRE PÉDAGOGIQUE",
        size=16,
        notes=(
            "[TIMING : 08h56 – 09h00 | 4 min]\n"
            "• Demander à chaque étudiant d'ouvrir dès maintenant son Google Drive et de créer le dossier « SMART STUDENT 2.0 – Nom Prénom ».\n"
            "• Expliquer que l'attestation de participation délivrée en fin de Jour 2 repose sur l'assiduité et la constitution réelle de ce portfolio.\n"
            "• Présenter les facilitateurs présents dans les rangées du CUTI."
        ),
    )

    # =========================================================================
    # MODULE 0 — ONBOARDING GOOGLE AI PLUS (Slides 5 à 9)
    # =========================================================================

    # Slide 5 — Section Module 0
    section_slide(
        prs,
        "MODULE 0 · MISE EN PLACE",
        "Onboarding Google AI Plus :\nVotre laboratoire IA étudiant",
        "45 min (Desk d'accueil 08h00–08h45 & vérification rapide)",
        [
            "Comprendre les avantages de l'écosystème Google AI Plus pour un étudiant scientifique",
            "Connaître la procédure d'activation étudiante via SheerID et les conditions d'éligibilité",
            "Savoir gérer son abonnement de manière responsable et utiliser le Plan B sans blocage",
        ],
        notes=(
            "[TIMING : Référence Desk 08h00–08h45 + Rappel 2 min en plénière]\n"
            "• Ce module sert à la fois de support projeté en boucle pendant l'accueil de 08h00 à 08h45 et de synthèse flash avant d'entrer dans le Module 1.\n"
            "• Rassurer immédiatement ceux dont la vérification SheerID est encore en attente : le Plan B gratuit permet de tout suivre."
        ),
    )

    # Slide 6 — Pourquoi Google AI Plus
    cards_slide(
        prs,
        "Pourquoi Google AI Plus comme écosystème principal ?",
        [
            (
                "GEMINI PRO & DEEP RESEARCH",
                "Accès étendu aux modèles avancés de Gemini pour le raisonnement scientifique, le code et la fonction Deep Research (rapports de recherche approfondis multi-sources), selon l'offre en vigueur.",
            ),
            (
                "GEMINI LIVE & MULTIMODALITÉ",
                "Dialogue vocal en temps réel sur smartphone pour répéter un exposé ou réviser un oral, et partage de caméra/photo sur un schéma de biologie ou un exercice de maths au tableau.",
            ),
            (
                "GEMS & NOTEBOOKLM ÉTENDU",
                "Création de « Gems » (tuteurs IA personnalisés par matière) et limites relevées dans NotebookLM : guides d'étude, quiz, flashcards, cartes mentales et résumés audio de vos cours.",
            ),
            (
                "400 Go GOOGLE ONE & WORKSPACE",
                "Jusqu'à 400 Go de stockage cloud (Drive, Gmail, Photos) pour sauvegarder tous vos polycopiés, TP et mémoires, plus l'intégration Gemini dans Docs et Gmail selon disponibilité.",
            ),
        ],
        kicker="MODULE 0 · ÉCOSYSTÈME PRINCIPAL",
        size=14,
        notes=(
            "[TIMING : Desk / Rappel 1 min]\n"
            "• Préciser systématiquement : « selon l'offre étudiante en vigueur sur la page officielle Google One ».\n"
            "• Insister sur la valeur concrète pour un étudiant de Yaoundé I : fini les clés USB perdues ou saturées grâce au stockage Drive, et un tuteur disponible 24h/24."
        ),
    )

    # Slide 7 — Conditions d'éligibilité & SheerID
    bullets_slide(
        prs,
        "Conditions d'éligibilité & pièces pour la vérification SheerID",
        [
            "Offre étudiante : gratuité pendant 12 mois pour les étudiants éligibles (selon l'offre en vigueur).",
            "Âge et statut : avoir 18 ans ou plus et être inscrit dans un établissement d'enseignement supérieur (Cameroun éligible).",
            "Compte requis : utiliser un compte Google personnel (@gmail.com) — ne pas utiliser un compte restreint.",
            "Vérification SheerID : prouver son statut d'étudiant à l'Université de Yaoundé I avec une photo nette d'un document officiel :",
            ("Carte d'étudiant UY1 de l'année académique en cours, OU", 1),
            ("Certificat de scolarité / attestation d'inscription, OU", 1),
            ("Reçu officiel de paiement des droits universitaires UY1 (avec nom complet et date visible).", 1),
            "Moyen de paiement : une carte bancaire ou virtuelle (ex. carte prépayée) peut être demandée pour valider l'activation à 0 débit initial.",
        ],
        kicker="MODULE 0 · ÉLIGIBILITÉ",
        size=18,
        notes=(
            "[TIMING : Desk / Rappel 1 min]\n"
            "• Astuce terrain pour SheerID : la photo du reçu d'inscription ou de la carte d'étudiant UY1 doit être prise bien à plat, sans reflet, avec le nom, le prénom, le nom « Université de Yaoundé I » et l'année universitaire parfaitement lisibles.\n"
            "• Le nom renseigné dans le formulaire SheerID doit correspondre exactement à celui figurant sur la pièce justificative."
        ),
    )

    # Slide 8 — Procédure pas-à-pas
    two_col_slide(
        prs,
        "Activation pas-à-pas de l'offre étudiante Google AI Plus",
        "Les 5 étapes d'activation",
        [
            "1. Ouvrir le lien officiel dans votre navigateur :",
            "   one.google.com/ai-student?g1_landing_page=75",
            "   (ou via gemini.google.com/students)",
            "2. Se connecter avec son compte Gmail personnel.",
            "3. Cliquer sur « Vérifier le statut d'étudiant » (formulaire SheerID).",
            "4. Renseigner : Cameroun, Université de Yaoundé I, nom exact, e-mail, puis téléverser le justificatif UY1.",
            "5. Une fois SheerID validé, finaliser l'activation Google One à 0 frais pour les 12 mois.",
        ],
        "Astuces & Dépannage au Desk",
        [
            "Refus photo floue : reprendre la photo près d'une fenêtre, sans flash direct sur le cachet.",
            "Établissement en français : chercher « University of Yaounde I » ou « Université de Yaoundé I » dans la liste SheerID.",
            "Validation en attente : SheerID peut prendre de quelques minutes à 24 h en cas de vérification manuelle.",
            "Pas de carte bancaire sur place ? Passez immédiatement au Plan B ci-après : vous ne perdez pas une seconde d'atelier !",
        ],
        kicker="MODULE 0 · PROCÉDURE PAS-À-PAS",
        size=15,
        notes=(
            "[TIMING : Desk / Rappel 1 min]\n"
            "• Montrer l'URL à l'écran et rappeler qu'elle a aussi été envoyée dans le groupe WhatsApp à J-2.\n"
            "• Les facilitateurs passent dans les rangs pour aider ceux qui finalisent l'étape SheerID."
        ),
    )

    # Slide 9 — Gestion responsable & Plan B
    two_col_slide(
        prs,
        "Gestion responsable de l'abonnement & Plan B",
        "Hygiène numérique : éviter toute facturation",
        [
            "Pendant les 12 mois de l'offre étudiante : aucun débit n'est effectué.",
            "À la fin des 12 mois : le renouvellement automatique devient payant si vous ne l'annulez pas.",
            "Réflexe SMART STUDENT :",
            "  • Ouvrir Google Agenda dès l'activation.",
            "  • Créer un rappel 15 jours avant la date d'échéance.",
            "  • Ou désactiver le renouvellement automatique dans one.google.com > Paramètres > Gérer l'abonnement.",
        ],
        "Plan B : 100 % opérationnel sans AI Plus",
        [
            "Si votre vérification SheerID est en attente ou si vous n'avez pas de carte de paiement aujourd'hui :",
            "• Connectez-vous simplement à gemini.google.com avec votre compte Gmail standard (version gratuite).",
            "• Connectez-vous à notebooklm.google.com avec ce même compte Gmail (gratuit).",
            "• Toutes les activités, méthodes R-C-O-I-C-F-E et ateliers du camp fonctionnent intégralement !",
            "• Vous compléterez l'activation AI Plus tranquillement après vérification.",
        ],
        kicker="MODULE 0 · SÉCURITÉ & PLAN B",
        left_color=PURPLE,
        right_color=GREEN,
        size=15,
        notes=(
            "[TIMING : 08h59 – 09h00 | 1 min]\n"
            "• Point d'attention éthique très apprécié des étudiants : leur montrer comment programmer une alerte ou couper le renouvellement automatique pour ne jamais avoir de mauvaise surprise financière.\n"
            "• Clôturer le Module 0 en vérifiant que 100 % de la salle a un onglet Gemini et un onglet NotebookLM ouverts."
        ),
    )

    # =========================================================================
    # MODULE 1 — INTRODUCTION À L'IA GÉNÉRATIVE (Slides 10 à 21)
    # =========================================================================

    # Slide 10 — Section Module 1
    section_slide(
        prs,
        "MODULE 1 · 09h00 – 10h15",
        "Introduction à l'Intelligence\nArtificielle Générative",
        "1 h 15 (Théorie illustrée 50 min + Travaux pratiques 25 min)",
        [
            "Distinguer IA symbolique, Machine Learning, Deep Learning et IA générative",
            "Comprendre comment fonctionne un LLM : tokens, prédiction, contexte, température, coupure",
            "Identifier les capacités réelles, les limites (hallucinations, biais) et appliquer V.É.R.I.F.",
            "Repérer les applications concrètes dans toutes les filières scientifiques",
        ],
        notes=(
            "[TIMING : 09h00 – 09h02 | 2 min]\n"
            "• Lancer officiellement le Module 1.\n"
            "• Poser une question brise-glace à la salle : « Selon vous, quand vous posez une question à Gemini ou ChatGPT, est-ce qu'il cherche la réponse dans une grande bibliothèque cachée, ou est-ce qu'il calcule chaque syllabe une par une ? »\n"
            "• Garder le suspense : la réponse vient dans 15 minutes."
        ),
    )

    # Slide 11 — IA, Intelligence Humaine & Intelligence Augmentée
    two_col_slide(
        prs,
        "IA, Intelligence Humaine et Intelligence Augmentée",
        "Ce qu'est l'Intelligence Artificielle",
        [
            "Ensemble de théories et de techniques informatiques visant à simuler ou reproduire certaines facultés cognitives : percevoir, classer, prédire, rédiger, raisonner formellement.",
            "L'IA n'a ni conscience, ni intention, ni vécu expérimental en laboratoire, ni responsabilité morale.",
            "Elle manipule des représentations mathématiques (vecteurs, probabilités) à très grande vitesse.",
        ],
        "Le paradigme de l'Intelligence Augmentée",
        [
            "Intelligence Humaine : intuition scientifique, sens critique, compréhension du terrain (ex. géologie au Cameroun, écosystèmes locaux), éthique.",
            "Intelligence Artificielle : vitesse de synthèse, mémoire statistique massive, exploration combinatoire.",
            "Équation gagnante : Étudiant formé + IA bien pilotée > IA seule et > Étudiant sans outil.",
        ],
        kicker="MODULE 1 · 1.1 COMPRENDRE L'IA",
        size=16,
        notes=(
            "[TIMING : 09h02 – 09h07 | 5 min]\n"
            "• Rassurez les étudiants : l'IA ne remplace pas le biologiste qui observe une coupe au microscope à Yaoundé I ni le géologue sur le terrain à Ngaoundéré ou Buea.\n"
            "• Introduire le concept clé d'« Intelligence Augmentée » (Douglas Engelbart) : l'outil démultiplie les capacités de l'esprit humain à condition que l'humain reste le pilote."
        ),
    )

    # Slide 12 — Frise historique de l'IA
    cards_slide(
        prs,
        "Frise historique : 75 ans d'évolution de l'Intelligence Artificielle",
        [
            (
                "1950 – 1956 : LES PIONNIERS",
                "1950 : Alan Turing publie « Computing Machinery and Intelligence » (Test de Turing).\n1956 : Conférence de Dartmouth (John McCarthy forge le terme « Intelligence Artificielle »).",
            ),
            (
                "1960 – 1980 : IA SYMBOLIQUE",
                "Règles logiques programmées à la main (« Si A alors B »). Systèmes experts en médecine (MYCIN) et chimie (DENDRAL). Premiers « hivers de l'IA » face à la complexité du monde réel.",
            ),
            (
                "1990 – 2010 : MACHINE LEARNING",
                "Changement de cap : la machine apprend les règles à partir des données statistiques (SVM, forêts aléatoires). 1997 : Deep Blue bat Kasparov aux échecs.",
            ),
            (
                "2012 – 2016 : DEEP LEARNING",
                "Réseaux de neurones profonds + GPU + grandes bases de données. 2012 : AlexNet révolutionne la vision par ordinateur. 2016 : AlphaGo maîtrise le jeu de Go.",
            ),
            (
                "2017 – 2020 : TRANSFORMERS",
                "2017 : Article « Attention Is All You Need » (chercheurs de Google). L'architecture Transformer permet de traiter le langage à très grande échelle (BERT, GPT-2/3). AlphaFold révolutionne la biologie structurale.",
            ),
            (
                "2022 – 2026 : LLM & MULTIMODALITÉ",
                "Démocratisation fulgurante des assistants génératifs (ChatGPT, Gemini, Claude, Perplexity, NotebookLM). Modèles multimodaux (texte, image, audio, code, vidéo) et agents de recherche.",
            ),
        ],
        kicker="MODULE 1 · 1.1 REPÈRES HISTORIQUES",
        size=13,
        notes=(
            "[TIMING : 09h07 – 09h14 | 7 min]\n"
            "• Faire remarquer deux dates capitales pour des scientifiques :\n"
            "  1) 2017 : l'architecture Transformer inventée chez Google, qui est la brique mathématique derrière Gemini, ChatGPT et Claude (le T de GPT veut dire Transformer).\n"
            "  2) AlphaFold (prix Nobel de chimie 2024) qui prédit la structure 3D de 200 millions de protéines : preuve que l'IA est une révolution pour toutes les sciences fondamentales."
        ),
    )

    # Slide 13 — IA symbolique vs IA fondée sur l'apprentissage
    two_col_slide(
        prs,
        "Deux grandes familles : IA Symbolique vs Apprentissage (ML)",
        "IA Symbolique (approche déductive)",
        [
            "Principe : l'humain écrit explicitement toutes les règles logiques et mathématiques.",
            "Schéma : Règles + Données ➔ Réponses.",
            "Forces : résultat exact, déterministe, totalement explicable étape par étape.",
            "Limites : incapable de gérer le flou (reconnaître une plante sur une photo ou résumer un texte libre).",
            "Exemple : solveur d'équations formelles (Wolfram Alpha), système expert de diagnostic.",
        ],
        "IA par Apprentissage / ML (approche inductive)",
        [
            "Principe : l'algorithme découvre lui-même les régularités statistiques dans des milliers d'exemples.",
            "Schéma : Données + Réponses connues ➔ Modèle (Règles apprises).",
            "Forces : s'adapte aux images, à la parole, au langage naturel et aux phénomènes complexes.",
            "Limites : probabiliste (peut se tromper), dépend de la qualité des données d'entraînement.",
            "Exemple : classification de cellules paludéennes sur frottis sanguin, modèles de langage (LLM).",
        ],
        kicker="MODULE 1 · 1.1 CHANGEMENT DE PARADIGME",
        size=15,
        notes=(
            "[TIMING : 09h14 – 09h18 | 4 min]\n"
            "• Insister sur les deux formules :\n"
            "  Programmation classique / IA symbolique : Règles + Données -> Résultats.\n"
            "  Machine Learning : Données + Résultats -> Règles (le modèle statistique).\n"
            "• C'est pour cela qu'un LLM est probabiliste tandis que Wolfram Alpha est symbolique/exact !"
        ),
    )

    # Slide 14 — ML vs DL vs IA Générative
    cards_slide(
        prs,
        "Hiérarchie : IA ⊃ Machine Learning ⊃ Deep Learning ⊃ GenAI",
        [
            (
                "1. INTELLIGENCE ARTIFICIELLE (IA)",
                "Le domaine global englobant tout système informatique capable d'accomplir des tâches complexes (planification, logique formelle, vision, langage, robotique).",
            ),
            (
                "2. MACHINE LEARNING (ML)",
                "Sous-domaine de l'IA où les algorithmes apprennent à prédire ou classer à partir de données structurées.\nEx. en Géosciences : prédire la perméabilité d'un sol à partir de sa granulométrie.",
            ),
            (
                "3. DEEP LEARNING (DL)",
                "Sous-domaine du ML utilisant des réseaux de neurones artificiels à nombreuses couches.\nEx. en Biologie/Médecine : détecter automatiquement Plasmodium falciparum sur des images de microscopie.",
            ),
            (
                "4. IA GÉNÉRATIVE (GenAI)",
                "Sous-domaine du Deep Learning capable de CRÉER de nouveaux contenus originaux (texte, code, image, audio, structure moléculaire) à partir des distributions apprises.",
            ),
        ],
        kicker="MODULE 1 · 1.1 CLARIFICATION DES CONCEPTS",
        size=14,
        notes=(
            "[TIMING : 09h18 – 09h23 | 5 min]\n"
            "• Dessiner mentalement (ou au tableau) les 4 cercles concentriques.\n"
            "• Montrer que chaque filière de la Faculté des Sciences touche à ces niveaux : les mathématiciens travaillent sur l'optimisation et les probabilités du ML, les informaticiens sur les architectures DL, et tous les étudiants utilisent l'IA générative au quotidien."
        ),
    )

    # Slide 15 — IA traditionnelle vs IA générative
    table_slide(
        prs,
        "IA Traditionnelle (Discriminative / Prédictive) vs IA Générative",
        ["Critère", "IA Traditionnelle (Prédictive / Classif.)", "IA Générative (LLM, Diffusion, Multimodal)"],
        [
            [
                "Objectif principal",
                "Classer, détecter une anomalie, prédire une valeur numérique ou une catégorie",
                "Produire un contenu nouveau (texte structuré, code, image, synthèse, audio)",
            ],
            [
                "Nature de la sortie",
                "Une étiquette (Oui/Non, espèce A/B) ou un nombre (probabilité, température)",
                "Une séquence ouverte : paragraphe, démonstration, script Python, schéma",
            ],
            [
                "Ex. en Biologie & Chimie",
                "Classer une molécule comme toxique ou non toxique (modèle QSAR)",
                "Rédiger un protocole de TP ou proposer de nouvelles structures de protéines",
            ],
            [
                "Ex. en Physique & Géosciences",
                "Estimer la magnitude d'un séisme à partir des ondes P/S enregistrées",
                "Expliquer le mécanisme tectonique de la Ligne du Cameroun et générer un quiz",
            ],
            [
                "Ex. en Maths & Informatique",
                "Détecter un spam ou prédire le temps d'exécution d'une requête",
                "Écrire, commenter et déboguer un script Python d'analyse numérique",
            ],
        ],
        kicker="MODULE 1 · 1.2 COMPRENDRE L'IA GÉNÉRATIVE",
        col_widths=[2.4, 4.9, 5.0],
        size=13,
        notes=(
            "[TIMING : 09h23 – 09h28 | 5 min]\n"
            "• Bien faire la distinction : une IA prédictive choisit une case existante ou calcule une régression ; une IA générative compose une réponse entière token par token.\n"
            "• Noter l'exemple local de la Ligne Volcanique du Cameroun pour parler aux étudiants en Sciences de la Terre."
        ),
    )

    # Slide 16 — Comment fonctionne un LLM ?
    bullets_slide(
        prs,
        "Sous le capot d'un Grand Modèle de Langage (LLM)",
        [
            "Définition : un LLM (Large Language Model) est un réseau de neurones profond (architecture Transformer) entraîné sur des milliards de textes scientifiques, livres, articles et codes sources.",
            "Le cœur du mécanisme : la prédiction autorégressive du jeton (token) suivant :",
            ("À chaque étape, le modèle calcule la probabilité du mot/fragment suivant le plus pertinent compte tenu de tout ce qui précède : P(token_suivant | contexte_précédent).", 1),
            "Les 3 grandes phases de fabrication d'un assistant comme Gemini, ChatGPT ou Claude :",
            ("1. Pré-entraînement (Pre-training) : lecture massive de textes pour apprendre la langue, les faits et les structures logiques.", 1),
            ("2. Ajustement par instructions (Instruction Tuning) : apprendre à répondre à des consignes (« Résume », « Démontre », « Code »).", 1),
            ("3. Alignement humain (RLHF) : des experts humains notent les réponses pour rendre le modèle utile, précis et sûr.", 1),
            "Conséquence cruciale : un LLM ne « sait » pas au sens humain ; il reconstruit la suite la plus plausible !",
        ],
        kicker="MODULE 1 · 1.2 FONCTIONNEMENT DES LLM",
        size=17,
        notes=(
            "[TIMING : 09h28 – 09h35 | 7 min]\n"
            "• Répondre à la question brise-glace du début : le LLM ne copier-colle pas une page cachée, il calcule la probabilité de chaque mot suivant !\n"
            "• Faire le test en direct avec les étudiants : dites « La dérivée de la fonction sinus est... » -> la salle répond « cosinus ». Expliquer que le modèle fait ce calcul probabiliste sur un vocabulaire de 100 000+ tokens."
        ),
    )

    # Slide 17 — Les 6 concepts techniques clés d'un LLM
    cards_slide(
        prs,
        "Les 6 notions techniques à maîtriser pour piloter un LLM",
        [
            (
                "1. TOKENS (JETONS)",
                "Unité de découpage du texte (mot, syllabe ou symbole mathématique). En français, 1 token ≈ 0,7 mot (100 tokens ≈ 70 mots). Le modèle lit et facture son effort en tokens.",
            ),
            (
                "2. PRÉDICTION DU MOT SUIVANT",
                "Le modèle attribue un score de probabilité à chaque token possible et génère la réponse de proche en proche. Si le début du prompt est flou, toute la trajectoire dérive !",
            ),
            (
                "3. FENÊTRE DE CONTEXTE",
                "La « mémoire de travail » instantanée du modèle (prompt + fichiers joints + historique de la conversation). Ex. Gemini Pro peut analyser des centaines de pages d'un coup.",
            ),
            (
                "4. TEMPÉRATURE (0 à 1+)",
                "Paramètre de créativité/aléa :\n• Basse (≈ 0) : réponses déterministes, rigoureuses (maths, code).\n• Haute (≈ 0,8+) : réponses variées et créatives (brainstorming).",
            ),
            (
                "5. DONNÉES D'ENTRAÎNEMENT",
                "Corpus massif (web, ouvrages, articles, dépôts de code) ayant façonné les poids du réseau. Si un sujet local est peu publié en ligne, le modèle sera moins précis.",
            ),
            (
                "6. DATE DE COUPURE & WEB",
                "La mémoire interne d'un modèle s'arrête à sa date d'entraînement (knowledge cutoff), sauf si l'assistant active une recherche Web ou interroge vos PDF (RAG / NotebookLM).",
            ),
        ],
        kicker="MODULE 1 · 1.2 VOCABULAIRE TECHNIQUE ESSENTIEL",
        size=13,
        notes=(
            "[TIMING : 09h35 – 09h42 | 7 min]\n"
            "• Expliquer pourquoi la « fenêtre de contexte » est vitale : si une conversation devient trop longue et change 10 fois de sujet, le modèle finit par mélanger les consignes -> astuce : ouvrir une nouvelle conversation par matière !\n"
            "• Expliquer le piège des données d'entraînement sur les réalités locales (ex. arrêtés internes UY1 ou données géologiques locales non numérisées) : d'où l'intérêt de fournir soi-même le document source dans le prompt !"
        ),
    )

    # Slide 18 — Capacités vs Limites
    two_col_slide(
        prs,
        "Capacités réelles vs Limites structurelles de l'IA générative",
        "✓ Ce que l'IA fait remarquablement bien",
        [
            "Vulgariser un concept abstrait avec des analogies sur mesure.",
            "Structurer un plan de rapport, d'exposé ou de mémoire.",
            "Résumer et extraire des informations d'un document fourni.",
            "Traduire des articles scientifiques (anglais ↔ français).",
            "Générer des exercices progressifs, QCM et flashcards.",
            "Écrire, expliquer et déboguer du code (Python, R, SQL, C, LaTeX).",
        ],
        "✗ Ses limites & pièges (Pourquoi rester vigilant)",
        [
            "Hallucinations : inventer un fait, un théorème ou une fausse référence bibliographique avec un ton très assuré.",
            "Erreurs de calcul : un LLM prédit du texte, ce n'est pas une calculatrice formelle (sauf s'il exécute Python).",
            "Raisonnement fragile sur des problèmes pièges à plusieurs étapes sans guidage.",
            "Biais : sur-représentation des contextes occidentaux/anglophones dans les données.",
            "Complaisance (sycophancy) : tendance à vous donner raison même si votre hypothèse est fausse !",
        ],
        kicker="MODULE 1 · 1.2 ESPRIT CRITIQUE",
        left_color=GREEN,
        right_color=RED,
        size=15,
        notes=(
            "[TIMING : 09h42 – 09h46 | 4 min]\n"
            "• Insister sur le biais de « complaisance » (sycophancy) : si un étudiant demande « Démontre-moi pourquoi le granite est une roche sédimentaire », un modèle mal interrogé peut parfois essayer de justifier l'erreur au lieu de la corriger ! Il faut toujours demander une analyse neutre et critique."
        ),
    )

    # Slide 19 — Méthode V.É.R.I.F.
    cards_slide(
        prs,
        "Le réflexe scientifique maison : la méthode V.É.R.I.F.",
        [
            (
                "V — VÉRIFIER LES SOURCES",
                "L'article, l'auteur, le DOI ou la loi citée existent-ils vraiment dans Google Scholar ou dans votre polycopié de cours ?",
            ),
            (
                "É — ÉVALUER LA COHÉRENCE",
                "Les ordres de grandeur physiques, les unités du Système International, l'équilibrage stœchiométrique ou la logique mathématique tiennent-ils la route ?",
            ),
            (
                "R — RECOUPER (≥ 2 SOURCES)",
                "Comparer la réponse avec une seconde source indépendante : votre support de cours UY1, un manuel de référence ou un autre outil (Perplexity, Wolfram Alpha).",
            ),
            (
                "I — IDENTIFIER LES BIAIS",
                "Repérer les généralisations abusives, les omissions, les hallucinations subtiles ou le manque d'adaptation au contexte scientifique/tropical.",
            ),
            (
                "F — FINALISER SOI-MÊME",
                "Reformuler avec ses propres mots, refaire le calcul à la main et assumer 100 % de la responsabilité intellectuelle du travail rendu.",
            ),
        ],
        kicker="MODULE 1 · FIL ROUGE MÉTHODOLOGIQUE",
        size=14,
        notes=(
            "[TIMING : 09h46 – 09h50 | 4 min]\n"
            "• Faire répéter l'acronyme V.É.R.I.F. par la salle.\n"
            "• Annoncer que la grille V.É.R.I.F. comptera dans la notation du Challenge final demain (Jour 2) : une équipe qui présente un résultat d'IA sans l'avoir vérifié perd des points."
        ),
    )

    # Slide 20 — Panorama des applications
    table_slide(
        prs,
        "Panorama des applications de l'IA générative pour vos études",
        ["Domaine d'application", "Exemples concrets à la Faculté des Sciences (UY1)", "Outils de référence"],
        [
            [
                "Génération & reformulation de textes",
                "Explication d'un théorème, structuration d'un compte rendu de TP, synthèse de chapitre",
                "Gemini, Claude, ChatGPT",
            ],
            [
                "Analyse de documents & PDF",
                "Interroger un polycopié de 80 pages, comparer deux articles scientifiques, extraire des définitions",
                "NotebookLM, Gemini, Claude",
            ],
            [
                "Recherche & exploration scientifique",
                "Trouver des publications récentes avec DOI, état de l'art pour un projet de Licence 3 ou Master",
                "Gemini Deep Research, Perplexity, Elicit, Consensus",
            ],
            [
                "Assistance à la programmation",
                "Écrire un script Python/Colab, tracer des courbes expérimentales, corriger un bug en C/Java",
                "Gemini, ChatGPT, Claude, Google Colab",
            ],
            [
                "Présentations & visuels",
                "Concevoir le plan et les diapositives d'un exposé ou d'une soutenance, schémas illustratifs",
                "Gamma, Canva, Gemini (génération d'images)",
            ],
            [
                "Traduction & calcul scientifique",
                "Traduire un article anglophone avec précision terminologique ; vérifier une intégrale ou équation",
                "DeepL, Gemini, Wolfram Alpha",
            ],
        ],
        kicker="MODULE 1 · 1.3 PANORAMA DES USAGES",
        col_widths=[2.8, 6.2, 3.3],
        size=13,
        notes=(
            "[TIMING : 09h50 – 09h53 | 3 min]\n"
            "• Montrer que l'IA ne sert pas seulement à « rédiger du texte » : elle analyse des PDF, aide à coder des graphiques de TP de physique/chimie, traduit des papiers de recherche et génère des supports d'exposé."
        ),
    )

    # Slide 21 — Atelier 1
    atelier_slide(
        prs,
        "Atelier 1 — Premier contact & Crash-test de modèles",
        [
            "Ouvrez Gemini (gemini.google.com) et un second assistant au choix (ChatGPT ou Perplexity).",
            "Posez aux deux outils une MÊME question précise de votre filière (ex. démonstration d'analyse, mécanisme de réplication, altération latéritique au Cameroun, équation différentielle).",
            "Posez ensuite une question « piège » (ex. demander la biographie ou le théorème d'un auteur imaginaire, ou un calcul mental complexe).",
            "Comparez : structure de la réponse, clarté pédagogique, présence de sources, réaction face au piège.",
            "Notez dans un document Google Docs (dans votre dossier Portfolio) 2 forces et 2 limites observées avec la grille V.É.R.I.F.",
        ],
        duree="22 min (09h53 – 10h15)",
        outils="Gemini + ChatGPT ou Perplexity + Google Docs",
        livrable="Fiche d'observation comparative n°1 (forces, limites & test d'hallucination) dans le Portfolio Drive",
        kicker="MODULE 1 · TRAVAUX PRATIQUES",
        size=16,
        notes=(
            "[TIMING : 09h53 – 10h15 | 22 min -> puis PAUSE CAFÉ 10h15 – 10h30]\n"
            "• Circuler dans la salle avec les facilitateurs.\n"
            "• Faire partager à l'oral 2 observations d'étudiants pendant les 3 dernières minutes avant d'envoyer la pause café de 10h15."
        ),
    )

    # =========================================================================
    # MODULE 2 — PRISE EN MAIN DES PRINCIPAUX ASSISTANTS IA (Slides 22 à 32)
    # =========================================================================

    # Slide 22 — Section Module 2
    section_slide(
        prs,
        "MODULE 2 · 10h30 – 11h45",
        "Prise en main des principaux\nassistants IA",
        "1 h 15 (Démonstrations guidées 45 min + Atelier comparatif 30 min)",
        [
            "Maîtriser l'environnement principal : Google Gemini (AI Plus) et NotebookLM",
            "Découvrir et positionner ChatGPT, Claude et Perplexity en complément",
            "Savoir choisir l'outil optimal selon la tâche académique à accomplir",
            "Tester une même problématique scientifique sur 3 assistants différents",
        ],
        notes=(
            "[TIMING : 10h30 – 10h32 | 2 min]\n"
            "• Reprise après la pause café.\n"
            "• Fil conducteur du Module 2 : un bon scientifique ne plante pas un clou avec un microscope. Chaque assistant IA a une spécialité bien précise."
        ),
    )

    # Slide 23 — Tableau comparatif des 5 assistants
    table_slide(
        prs,
        "Comparatif des 5 assistants IA essentiels pour l'étudiant",
        ["Assistant", "Éditeur", "Points forts majeurs", "Particularité clé", "Usage roi à la Fac des Sciences"],
        [
            [
                "Gemini\n(Google AI Plus)",
                "Google",
                "Multimodal natif (texte, image, audio, PDF), très grande fenêtre de contexte, écosystème Google",
                "Deep Research, Gemini Live (voix/caméra), Gems personnalisés, export Docs/Colab",
                "Assistant principal de cours, analyse d'énoncés en photo, recherche approfondie",
            ],
            [
                "NotebookLM",
                "Google",
                "Travail 100 % ancré dans VOS documents importés (PDF, cours, notes, vidéos YouTube)",
                "Citations exactes du passage source, Guide d'étude, Quiz, Flashcards, Podcast Audio",
                "Révision d'examens sans hallucination à partir des polycopiés officiels d'UY1",
            ],
            [
                "ChatGPT",
                "OpenAI",
                "Raisonnement polyvalent, résolution pas-à-pas, génération de code et structuration",
                "Mode raisonnement, Canvas d'édition, forte communauté d'exemples",
                "Brainstorming, exercices de logique/programmation, reformulation",
            ],
            [
                "Claude",
                "Anthropic",
                "Qualité de rédaction académique remarquable, nuance analytique, lecture de longs textes",
                "Artifacts (rendu visuel de code, schémas SVG, fiches structurées côte à côte)",
                "Rédaction de rapports de TP, amélioration stylistique, synthèse critique d'articles",
            ],
            [
                "Perplexity",
                "Perplexity AI",
                "Moteur de réponse connecté au Web temps réel et aux bases académiques",
                "Chaque phrase est liée à une source numérotée [1][2] cliquable et vérifiable",
                "Recherche bibliographique rapide, vérification des faits et des publications (V.É.R.I.F.)",
            ],
        ],
        kicker="MODULE 2 · VUE D'ENSEMBLE",
        col_widths=[1.8, 1.3, 3.2, 3.0, 3.0],
        size=12,
        notes=(
            "[TIMING : 10h32 – 10h38 | 6 min]\n"
            "• Rappel : les fonctionnalités évoluent vite ; toujours formuler selon l'offre en vigueur.\n"
            "• Insister sur le duo central de notre formation : Gemini + NotebookLM (inclus avec des limites étendues dans Google AI Plus), complétés par les versions gratuites de ChatGPT, Claude et Perplexity."
        ),
    )

    # Slide 24 — Quand utiliser lequel ?
    cards_slide(
        prs,
        "Quand utiliser quel assistant ? Le guide de décision rapide",
        [
            (
                "RÉVISER UN POLYCOPIÉ DE COURS UY1",
                "➔ NOTEBOOKLM\nImportez le PDF du professeur : obtenez un résumé fidèle à 100 % au cours, des citations exactes, des flashcards et un quiz d'entraînement.",
            ),
            (
                "COMPRENDRE UN EXERCICE EN PHOTO",
                "➔ GEMINI (ou Gemini Live)\nPrenez en photo l'énoncé au tableau ou votre brouillon de maths/physique/chimie et demandez une explication étape par étape.",
            ),
            (
                "FAIRE UN ÉTAT DE L'ART SOURCÉ",
                "➔ GEMINI DEEP RESEARCH + PERPLEXITY\nGénérez un plan d'exploration multi-sources avec liens vérifiables, puis croisez avec Google Scholar.",
            ),
            (
                "RÉDIGER / POLIR UN RAPPORT DE TP",
                "➔ CLAUDE ou GEMINI\nStructurez votre introduction, discutez vos résultats expérimentaux et améliorez la clarté du style scientifique.",
            ),
            (
                "CODER & ANALYSER DES DONNÉES",
                "➔ GEMINI + GOOGLE COLAB (ou ChatGPT)\nÉcrivez et exécutez des scripts Python (NumPy, Pandas, Matplotlib) directement dans le navigateur sans rien installer.",
            ),
            (
                "CRÉER UN TUTEUR SUR MESURE",
                "➔ GEMINI GEMS\nConfigurez une fois pour toutes un assistant réglé sur votre niveau (ex. L2 Biochimie UY1) qui vous interroge par la méthode socratique.",
            ),
        ],
        kicker="MODULE 2 · BOUSSOLE DE CHOIX",
        size=13,
        notes=(
            "[TIMING : 10h38 – 10h43 | 5 min]\n"
            "• Inviter les étudiants à photographier cette slide ou à la retrouver dans leur cahier du participant : c'est la boussole qui fait gagner des heures chaque semaine."
        ),
    )

    # Slide 25 — Focus Gemini : interface et prise en main
    bullets_slide(
        prs,
        "Découverte de Google Gemini : votre espace de travail central",
        [
            "Accès Web & Mobile : gemini.google.com sur navigateur ou application mobile Gemini (Android / iOS).",
            "Sélecteur de modèle : choisir entre le modèle rapide (tâches courantes) et le modèle de raisonnement avancé / Pro (selon l'offre en vigueur).",
            "Bouton « + » (Import multimodal) : joindre des PDF de cours, des photos de cahier, des tableaux de données CSV ou des dossiers de code.",
            "Organisation des conversations : épingler (Pin) et renommer une discussion par unité d'enseignement (ex. « MAT201 – Algèbre linéaire »).",
            "Intégration Google Workspace : exporter une réponse en un clic vers un nouveau document Google Docs ou vers une feuille Google Sheets, et ouvrir le code Python directement dans Google Colab.",
        ],
        kicker="MODULE 2 · 2.2 FOCUS GEMINI (GOOGLE AI PLUS)",
        size=17,
        notes=(
            "[TIMING : 10h43 – 10h48 | 5 min — DÉMO EN DIRECT]\n"
            "• DÉMO : Ouvrir gemini.google.com à l'écran projecteur.\n"
            "• Montrer où se trouvent : 1) le sélecteur de modèle, 2) le bouton '+' pour importer un fichier depuis l'ordinateur ou Google Drive, 3) le menu latéral avec les conversations épinglées et les Gems, 4) le bouton 'Partager et exporter -> Exporter vers Docs'."
        ),
    )

    # Slide 26 — Démo Gemini : Deep Research & Gemini Live
    two_col_slide(
        prs,
        "Démonstration Gemini : Deep Research & Gemini Live",
        "🔍 Deep Research (Recherche approfondie)",
        [
            "Qu'est-ce que c'est ? Un agent de recherche autonome intégré à Gemini (selon l'offre en vigueur).",
            "Fonctionnement en 3 temps :",
            "  1. Vous posez un sujet scientifique complexe.",
            "  2. Gemini vous propose un PLAN de recherche détaillé que vous pouvez modifier/valider.",
            "  3. Il explore des dizaines de sources web/académiques et rédige un rapport structuré avec liens sources.",
            "Idéal pour : démarrer un mémoire de Master, un exposé bibliographique ou un projet de fin d'études.",
        ],
        "🎙️ Gemini Live (Voix & Caméra temps réel)",
        [
            "Qu'est-ce que c'est ? Une conversation vocale fluide et interactive sur smartphone.",
            "On peut l'interrompre à tout moment (« Attends, réexplique cette étape plus simplement »).",
            "Partage de caméra / écran : pointez la caméra de votre téléphone sur un schéma d'anatomie, une carte géologique ou une équation au tableau et discutez-en à voix haute !",
            "Idéal pour : simuler un oral de soutenance ou débloquer une révision le soir à la maison.",
        ],
        kicker="MODULE 2 · 2.2 FONCTIONNALITÉS PHARES AI PLUS",
        size=15,
        notes=(
            "[TIMING : 10h48 – 10h54 | 6 min — DÉMO EN DIRECT]\n"
            "• DÉMO 1 (écran) : Lancer une requête Deep Research sur un thème local (ex. « Impact du changement climatique sur les ressources en eau du bassin de la Sanaga au Cameroun : synthèse hydrologique et enjeux ») pour montrer la génération du plan de recherche.\n"
            "• DÉMO 2 (smartphone au micro) : Faire 60 secondes de Gemini Live en français en lui demandant de poser une question d'oral sur la seconde loi de la thermodynamique."
        ),
    )

    # Slide 27 — Démo Gemini : Gems, Images & Fichiers
    cards_slide(
        prs,
        "Démonstration Gemini : Gems, Fichiers & Génération visuelle",
        [
            (
                "1. GEMS (ASSISTANTS SUR MESURE)",
                "Créez des mini-assistants spécialisés avec des instructions permanentes et des fichiers de référence (ex. « Tuteur Algèbre L1 », « Correcteur de rapport de TP Chimie »). Nous en créerons un complet au Module 4 !",
            ),
            (
                "2. IMPORT DE FICHIERS & PHOTOS",
                "Importez un PDF d'annales d'examen ou la photo nette d'un exercice manuscrit : demandez d'abord d'extraire l'énoncé en texte propre, puis de guider la résolution sans donner la solution brute tout de suite.",
            ),
            (
                "3. GÉNÉRATION D'IMAGES",
                "Créez des visuels de couverture pour vos exposés et présentations. Attention scientifique : ne jamais utiliser une image générée par IA comme un schéma anatomique ou moléculaire exact sans vérification !",
            ),
            (
                "4. EXPORT VERS COLAB & DOCS",
                "Quand Gemini génère un tableau comparatif ou un script Python de traitement de mesures physiques, cliquez sur « Exporter vers Sheets » ou « Ouvrir dans Colab » pour l'exécuter immédiatement.",
            ),
        ],
        kicker="MODULE 2 · 2.2 BOÎTE À OUTILS GEMINI",
        size=14,
        notes=(
            "[TIMING : 10h54 – 10h58 | 4 min]\n"
            "• Piège très important à signaler aux étudiants : la génération d'images IA est superbe pour illustrer une diapositive de titre d'exposé, mais elle invente souvent des légendes fausses sur les schémas biologiques ou chimiques (ex. cycle de Krebs avec des formules fantaisistes). Pour un schéma technique, utiliser les figures des ouvrages ou du code Python/Mermaid !"
        ),
    )

    # Slide 28 — Focus NotebookLM
    bullets_slide(
        prs,
        "Découverte de NotebookLM : l'IA ancrée dans VOS cours",
        [
            "Le problème des chatbots classiques : ils mélangent vos questions avec tout ce qu'ils ont lu sur Internet, au risque d'utiliser d'autres notations que celles de votre enseignant à UY1.",
            "La révolution NotebookLM (notebooklm.google.com) :",
            ("Vous créez un « Carnet » (Notebook) par matière et vous y importez uniquement VOS sources (polycopiés PDF, notes sur Google Docs, diapositives, liens web ou vidéos YouTube de cours).", 1),
            ("L'IA répond EXCLUSIVEMENT à partir de ces documents fournis (architecture RAG : Retrieval-Augmented Generation).", 1),
            ("Chaque affirmation comporte une bulle numérotée cliquable [1], [2] qui ouvre et surligne le passage exact dans votre PDF d'origine !", 1),
            "Confidentialité : vos documents personnels importés dans NotebookLM ne sont pas utilisés pour entraîner les modèles globaux.",
        ],
        kicker="MODULE 2 · 2.4 FOCUS NOTEBOOKLM",
        size=17,
        notes=(
            "[TIMING : 10h58 – 11h03 | 5 min]\n"
            "• Expliquer le terme RAG (Génération Augmentée par Récupération) simplement : au lieu de réciter de mémoire, l'IA garde le livre ouvert devant elle et cite la page exacte.\n"
            "• C'est l'outil numéro 1 pour préparer les contrôles continus et les examens semestriels à la Faculté des Sciences."
        ),
    )

    # Slide 29 — Démo NotebookLM : Guide d'étude, Quiz, Flashcards, Audio
    cards_slide(
        prs,
        "Démo NotebookLM : du PDF de cours au kit de révision",
        [
            (
                "1. SOURCES MULTI-FORMATS",
                "Importez jusqu'à plusieurs dizaines de sources par carnet : PDF de cours, TD corrigés, Google Docs, Google Slides, URL d'articles ou liens YouTube.",
            ),
            (
                "2. GUIDE D'ÉTUDE & BRIEFING",
                "En un clic dans le panneau « Studio », générez une synthèse structurée, un glossaire des termes clés et une carte mentale (Mind Map) interactive des concepts du chapitre.",
            ),
            (
                "3. QUIZ & FLASHCARDS",
                "Générez automatiquement un jeu de cartes mémoire (recto/verso) et des quiz interactifs basés uniquement sur votre polycopié pour pratiquer le rappel actif.",
            ),
            (
                "4. RÉSUMÉ AUDIO (PODCAST IA)",
                "Transformez votre cours aride en une discussion audio vivante entre deux animateurs IA (personnalisable en français : « Concentrez-vous sur les démonstrations du chapitre 3 ») à écouter dans le bus ou le taxi !",
            ),
        ],
        kicker="MODULE 2 · 2.4 STUDIO NOTEBOOKLM",
        size=14,
        notes=(
            "[TIMING : 11h03 – 11h08 | 5 min — DÉMO EN DIRECT]\n"
            "• DÉMO : Ouvrir notebooklm.google.com, créer un carnet « Démo Biologie Cellulaire / Thermodynamique », importer un PDF de cours, poser une question et cliquer sur la citation [1] pour montrer le surlignage dans le PDF.\n"
            "• Montrer le panneau Studio (Guide d'étude, Quiz, Flashcards, Résumé Audio)."
        ),
    )

    # Slide 30 — ChatGPT & Claude
    two_col_slide(
        prs,
        "Découverte de ChatGPT & Claude : vos alliés complémentaires",
        "ChatGPT (chatgpt.com — OpenAI)",
        [
            "Interface claire : barre de saisie, import de fichiers, recherche Web et mode Raisonnement.",
            "Points forts pour un étudiant en sciences :",
            "  • Excellente décomposition logique étape par étape.",
            "  • Très performant pour expliquer et générer du code (Python, C, R, SQL, Bash).",
            "  • Mode « Canvas » permettant de modifier un texte ou un script paragraphe par paragraphe.",
            "Bon réflexe : organiser ses discussions en dossiers / projets thématiques.",
        ],
        "Claude (claude.ai — Anthropic)",
        [
            "Réputé pour sa plume naturelle, nuancée et non robotique en français comme en anglais.",
            "Points forts pour un étudiant en sciences :",
            "  • Analyse fine de longs documents PDF ou de protocoles complexes.",
            "  • Fonctionnalité « Artifacts » : affiche dans une fenêtre dédiée à droite des schémas SVG, des tableaux interactifs, du code ou des fiches propres.",
            "  • Très pertinent pour relire, critiquer et améliorer un rapport de TP ou un mémoire.",
        ],
        kicker="MODULE 2 · 2.1 & 2.3 CHATGPT ET CLAUDE",
        size=15,
        notes=(
            "[TIMING : 11h08 – 11h12 | 4 min]\n"
            "• Montrer brièvement l'interface de ChatGPT et de Claude (notamment un Artifact Claude qui dessine un schéma explicatif ou un graphique).\n"
            "• Rappeler que leurs versions gratuites suffisent largement en complément de Google AI Plus."
        ),
    )

    # Slide 31 — Perplexity
    bullets_slide(
        prs,
        "Découverte de Perplexity : le moteur de réponse sourcé",
        [
            "Différence fondamentale : un assistant conversationnel classique génère du texte à partir de sa mémoire statistique ; Perplexity (perplexity.ai) effectue d'abord une recherche documentaire en temps réel puis synthétise les résultats.",
            "Traçabilité immédiate : chaque phrase ou donnée chiffrée est suivie d'un numéro de source [1], [2], [3] renvoyant directement à l'article ou au site d'origine.",
            "Mode Focus « Academic » : permet de restreindre la recherche aux publications scientifiques évaluées par les pairs (peer-reviewed papers).",
            "Usage réflexe au camp : dès que Gemini, ChatGPT ou Claude cite un fait scientifique précis, une statistique ou un auteur que vous ne connaissez pas, vérifiez-le dans Perplexity ou Google Scholar (étape V et R de V.É.R.I.F.) !",
        ],
        kicker="MODULE 2 · 2.5 FOCUS PERPLEXITY",
        size=17,
        notes=(
            "[TIMING : 11h12 – 11h15 | 3 min]\n"
            "• Annoncer que nous approfondirons Perplexity, Elicit, Consensus et Google Scholar demain matin (Jour 2, Module 6) pour la recherche documentaire scientifique.\n"
            "• Lancer immédiatement l'Atelier 2."
        ),
    )

    # Slide 32 — Atelier 2
    atelier_slide(
        prs,
        "Atelier 2 — Le Match des Assistants : 1 question, 3 outils",
        [
            "Choisissez un concept exigeant de votre filière (ex. théorème des résidus, équation de Nernst, cycle de Calvin, métamorphisme de haute pression, arbres binaires de recherche).",
            "Soumettez exactement la MÊME requête à 3 outils : (1) Gemini, (2) Perplexity, et (3) ChatGPT ou Claude.",
            "Comparez sur 4 critères : exactitude scientifique, clarté pédagogique, présence de références vérifiables, qualité des exemples.",
            "Bonus NotebookLM : créez votre premier carnet sur notebooklm.google.com, importez un PDF de cours et générez un Guide d'étude.",
            "Rédigez une synthèse de 5 lignes dans votre Portfolio : « Quel outil je choisis pour quel besoin dans ma filière ».",
        ],
        duree="30 min (11h15 – 11h45)",
        outils="Gemini + NotebookLM + Perplexity + ChatGPT/Claude",
        livrable="Tableau comparatif personnel (3 assistants testés) + 1er carnet NotebookLM créé",
        kicker="MODULE 2 · TRAVAUX PRATIQUES",
        size=16,
        notes=(
            "[TIMING : 11h15 – 11h45 | 30 min]\n"
            "• Passer dans les rangs pour vérifier que chaque étudiant a bien créé au moins un carnet NotebookLM et testé 3 assistants distincts.\n"
            "• À 11h42, faire un débriefing rapide de 3 minutes : demander à un étudiant de Chimie et à un étudiant d'Informatique quel outil a donné la meilleure réponse et pourquoi."
        ),
    )

    # =========================================================================
    # MODULE 3A — PROMPT ENGINEERING : FONDAMENTAUX (Slides 33 à 47)
    # =========================================================================

    # Slide 33 — Section Module 3A
    section_slide(
        prs,
        "MODULE 3A · 11h45 – 12h45",
        "Prompt Engineering :\nLes Fondamentaux (R-C-O-I-C-F-E)",
        "1 h 00 (Concepts, Anatomie R-C-O-I-C-F-E & les 9 techniques)",
        [
            "Comprendre pourquoi la qualité de la réponse dépend directement de la structure du prompt",
            "Éliminer les 7 erreurs fréquentes qui produisent des réponses vagues ou fausses",
            "Maîtriser les 7 composantes de la méthode maison R-C-O-I-C-F-E",
            "Pratiquer les 9 techniques fondamentales de prompting avec des exemples scientifiques",
        ],
        notes=(
            "[TIMING : 11h45 – 11h47 | 2 min]\n"
            "• Voici le cœur méthodologique du Jour 1.\n"
            "• Expliquer que la différence entre un étudiant qui dit « L'IA raconte n'importe quoi » et un étudiant qui obtient un cours particulier d'excellence tient en deux mots : Prompt Engineering."
        ),
    )

    # Slide 34 — Pourquoi le Prompt Engineering ?
    two_col_slide(
        prs,
        "Pourquoi la formulation du prompt détermine-t-elle tout ?",
        "Requête naïve (ce que fait 90 % des gens)",
        [
            "Prompt : « Explique la thermodynamique. »",
            "Ce qui se passe dans le LLM : l'espace de probabilités est immense (collège ? vulgarisation ? licence de physique ? ingénierie thermique ?).",
            "Résultat obtenu : un résumé encyclopédique tiède, trop général pour un examen universitaire, sans formules utiles ni exercices.",
            "Perte de temps : il faut relancer 5 fois l'outil pour obtenir enfin le bon niveau.",
        ],
        "Prompt Engineering (posture SMART STUDENT 2.0)",
        [
            "Définition : l'art et la méthode de concevoir, structurer et affiner des instructions pour guider un modèle génératif vers un résultat précis, pertinent et vérifiable.",
            "Ce qui se passe dans le LLM : chaque élément de contexte et de contrainte réduit l'ambiguïté statistique et active le bon registre scientifique.",
            "Résultat obtenu dès le 1er jet : une explication calibrée sur votre programme UY1, avec démonstrations et exercices corrigés.",
        ],
        kicker="MODULE 3A · 3.1 INTRODUCTION AU PROMPT ENGINEERING",
        left_color=RED,
        right_color=NAVY,
        size=15,
        notes=(
            "[TIMING : 11h47 – 11h51 | 4 min]\n"
            "• Faire le lien avec le Module 1 (prédiction du token suivant) : puisque le modèle calcule P(suite | prompt), plus le prompt est riche en repères scientifiques précis, plus les tokens générés appartiennent au vocabulaire universitaire rigoureux."
        ),
    )

    # Slide 35 — Les 7 erreurs fréquentes
    bullets_slide(
        prs,
        "Les 7 erreurs fréquentes qui sabotent vos prompts",
        [
            "1. Le prompt télégraphique : écrire 4 mots (« cours sur les matrices ») comme dans un moteur de recherche des années 2000.",
            "2. L'oubli du niveau d'études : ne pas préciser si l'on est en Licence 1 Biologie ou en Master 2 Mathématiques.",
            "3. Le prompt « fourre-tout » : demander dans un seul message non structuré un cours, 10 exercices, du code et un exposé.",
            "4. L'absence de format de sortie : recevoir un bloc de texte compact illisible au lieu d'un tableau ou d'une liste numérotée.",
            "5. La question orientée (biais de confirmation) : induire une fausse hypothèse dans la question au lieu de demander une vérification neutre.",
            "6. Zéro contrainte : ne pas fixer la longueur, les notations attendues ou l'interdiction d'inventer des sources.",
            "7. S'arrêter au premier jet : oublier que le prompting est un dialogue itératif où l'on ajuste et critique la réponse.",
        ],
        kicker="MODULE 3A · 3.1 PIÈGES À ÉVITER",
        size=17,
        notes=(
            "[TIMING : 11h51 – 11h55 | 4 min]\n"
            "• Demander aux participants dans quelle erreur ils se reconnaissent le plus souvent (généralement la n°1 et la n°2).\n"
            "• Enchaîner : pour ne plus jamais commettre ces 7 erreurs, nous allons utiliser une grille systématique : R-C-O-I-C-F-E."
        ),
    )

    # Slide 36 — Anatomie R-C-O-I-C-F-E
    table_slide(
        prs,
        "Anatomie d'un prompt efficace : la méthode R-C-O-I-C-F-E",
        ["Lettre", "Composante", "Question directrice", "Exemple concret (Faculté des Sciences – UY1)"],
        [
            [
                "R",
                "Rôle",
                "Quelle expertise et quelle posture pédagogique l'IA doit-elle adopter ?",
                "« Agis comme un professeur universitaire de biochimie pédagogue et rigoureux... »",
            ],
            [
                "C",
                "Contexte",
                "Qui suis-je, dans quelle filière/niveau, et sur quel cours porte ma demande ?",
                "« Je suis étudiant en Licence 2 Biochimie à l'Université de Yaoundé I, je révise l'enzymologie... »",
            ],
            [
                "O",
                "Objectif",
                "Quel est le résultat final précis que je veux obtenir ?",
                "« Je veux maîtriser l'équation de Michaelis-Menten et l'interprétation de Km et Vmax. »",
            ],
            [
                "I",
                "Instructions",
                "Quelles étapes et opérations l'IA doit-elle exécuter ?",
                "« 1) Explique les hypothèses de l'état quasi-stationnaire, 2) établis l'équation, 3) montre le tracé de Lineweaver-Burk. »",
            ],
            [
                "C",
                "Contraintes",
                "Quelles limites, exigences de rigueur ou interdictions respecter ?",
                "« Niveau L2, définis chaque symbole avec son unité SI, maximum 400 mots, n'invente aucune donnée. »",
            ],
            [
                "F",
                "Format",
                "Sous quelle forme visuelle ou structurelle présenter la réponse ?",
                "« Présente sous forme de fiche structurée avec titres, tableau comparatif des inhibiteurs et 2 exercices corrigés. »",
            ],
            [
                "E",
                "Exemples",
                "Quel modèle ou exemple illustratif guide le format attendu ?",
                "« Prends comme exemple concret une enzyme digestive (ex. amylase) et formate les exercices comme suit : [Énoncé] -> [Indice] -> [Corrigé]. »",
            ],
        ],
        kicker="MODULE 3A · 3.2 MÉTHODE MAISON R-C-O-I-C-F-E",
        col_widths=[0.9, 1.9, 3.8, 5.7],
        size=12,
        notes=(
            "[TIMING : 11h55 – 12h02 | 7 min]\n"
            "• Voici la slide la plus importante de la matinée. Laisser aux étudiants le temps de bien la lire.\n"
            "• Donner le moyen mnémotechnique du BRIEF : « Rien Ce Objectif Il Construit Facilement Ensemble » (ou simplement retenir le bloc RCO + ICFE).\n"
            "• Préciser qu'un bon prompt du quotidien utilise au minimum 4 à 5 briques (R-C-O-I-F), et qu'un prompt complexe ou réutilisable utilise les 7 briques complètes (R-C-O-I-C-F-E)."
        ),
    )

    # Slide 37 — Exemple décortiqué R-C-O-I-C-F-E
    prompt_slide(
        prs,
        "Exemple décortiqué R-C-O-I-C-F-E complet (Biochimie L2)",
        (
            "[RÔLE] Agis comme un enseignant-chercheur en biochimie structurale et métabolique à l'Université.\n"
            "[CONTEXTE] Je suis étudiant en Licence 2 de Biochimie à la Faculté des Sciences (UY1). J'étudie la cinétique enzymatique à un substrat et je confonds encore les types d'inhibition réversible.\n"
            "[OBJECTIF] M'aider à comprendre et distinguer sans erreur l'inhibition compétitive, incompétitive et non compétitive pour mon contrôle continu.\n"
            "[INSTRUCTIONS] 1) Rappelle brièvement le sens physique de Km et Vmax. 2) Explique le mécanisme moléculaire de chaque type d'inhibition. 3) Indique comment évoluent Km apparent et Vmax apparente dans chaque cas.\n"
            "[CONTRAINTES] Utilise des notations biochimiques standards ([E], [S], [ES], [I], Ki), reste rigoureux au niveau L2, et signale les pièges classiques d'examen sur la représentation de Lineweaver-Burk (1/v en fonction de 1/[S]).\n"
            "[FORMAT] 1) Résumé en puces claires, 2) Tableau récapitulatif à 4 colonnes (Type | Mécanisme | Effet sur Vmax et Km | Allure des droites 1/v = f(1/[S])), 3) Deux QCM de niveau examen avec corrigé détaillé.\n"
            "[EXEMPLE] Pour chaque QCM, suis le modèle : Question -> 4 propositions (A, B, C, D) -> Réponse exacte -> Justification biochimique en 2 phrases."
        ),
        label="R-C-O-I-C-F-E",
        caption="Astuce : garder les balises [RÔLE], [CONTEXTE], [OBJECTIF]... dans votre prompt aide aussi le LLM à structurer son attention !",
        kicker="MODULE 3A · 3.2 ANATOMIE EN ACTION",
        size=13,
        notes=(
            "[TIMING : 12h02 – 12h06 | 4 min]\n"
            "• Montrer comment chaque balise entre crochets verrouille une dimension de la réponse.\n"
            "• Faire remarquer la précision : on ne demande pas juste « les inhibiteurs », on exige l'effet sur Km apparent, Vmax apparente et l'allure des droites de Lineweaver-Burk — exactement ce qui tombe aux examens de L2 Biochimie/Biologie !"
        ),
    )

    # Slide 38 — Vue d'ensemble des 9 techniques de prompting
    table_slide(
        prs,
        "Panorama des 9 techniques fondamentales de Prompting",
        ["N°", "Technique", "Principe en une phrase", "Quand l'utiliser en Sciences ?"],
        [
            ["1", "Zero-shot prompting", "Demander directement une tâche sans donner d'exemple préalable.", "Définition rapide, traduction, question factuelle bien cadrée."],
            ["2", "Few-shot prompting", "Fournir 2 ou 3 exemples (entrée ➔ sortie) avant la vraie question.", "Imposer un format strict de fiche, de nomenclature ou de code."],
            ["3", "Role prompting", "Attribuer à l'IA une identité d'expert et une posture pédagogique.", "Obtenir le bon niveau de rigueur (professeur, examinateur, relecteur)."],
            ["4", "Contextual prompting", "Ancrer la demande dans votre filière, votre niveau et votre terrain.", "Adapter l'explication à votre programme UY1 ou au contexte camerounais."],
            ["5", "Step-by-step (Chain-of-Thought)", "Exiger un raisonnement détaillé étape par étape avant de conclure.", "Démonstration mathématique, calcul physique, équilibrage redox, algorithmique."],
            ["6", "Structured prompting", "Découper la consigne en blocs numérotés ou balisés.", "Projets complexes, protocoles de TP, analyses multi-volets."],
            ["7", "Comparative prompting", "Demander une comparaison objective selon des critères explicites.", "Distinguer deux théorèmes, deux méthodes numériques ou deux processus biologiques."],
            ["8", "Iterative prompting", "Affiner la réponse par une conversation progressive en plusieurs tours.", "Approfondir un chapitre, corriger un code, préparer un exposé."],
            ["9", "Constraint-based prompting", "Fixer des règles strictes (longueur, niveau, interdictions, unités).", "Résumés calibrés, fiches d'une page, prévention du hors-sujet."],
        ],
        kicker="MODULE 3A · 3.3 LES 9 TECHNIQUES FONDAMENTALES",
        col_widths=[0.6, 2.8, 4.5, 4.4],
        size=12,
        notes=(
            "[TIMING : 12h06 – 12h10 | 4 min]\n"
            "• Annoncer que nous allons maintenant passer en revue chacune des 9 techniques avec un prompt scientifique concret prêt à l'emploi, couvrant toutes les filières de la Faculté des Sciences."
        ),
    )

    # Slide 39 — Technique 1/9 : Zero-shot prompting
    prompt_slide(
        prs,
        "Technique 1/9 — Zero-shot Prompting (Sans exemple préalable)",
        (
            "Identifie tous les groupes fonctionnels présents dans la molécule de paracétamol (N-(4-hydroxyphényl)éthanamide).\n\n"
            "Pour chaque groupe fonctionnel identifié, indique :\n"
            "1. Son nom en nomenclature IUPAC et son nom courant.\n"
            "2. L'état d'hybridation (sp, sp2 ou sp3) des atomes de carbone, d'azote et d'oxygène impliqués.\n"
            "3. Son caractère acido-basique ou nucléophile/électrophile principal en solution aqueuse.\n\n"
            "Présente la réponse sous forme d'un tableau synthétique adapté à un étudiant de Licence 1 Chimie."
        ),
        label="1. ZERO-SHOT",
        caption="Quand l'utiliser : la tâche est standard et claire ; une consigne directe bien structurée suffit sans fournir d'exemple.",
        kicker="MODULE 3A · 3.3 TECHNIQUES DE PROMPTING (CHIMIE L1)",
        size=15,
        notes=(
            "[TIMING : 12h10 – 12h13 | 3 min]\n"
            "• Expliquer « Zero-shot » (zéro exemple) : on ne donne aucun modèle de réponse préalable au LLM, on lui donne directement la consigne.\n"
            "• Souligner que même en Zero-shot, un bon prompt reste précis sur les sous-questions (1, 2, 3) et sur le format (tableau L1 Chimie)."
        ),
    )

    # Slide 40 — Technique 2/9 : Few-shot prompting
    prompt_slide(
        prs,
        "Technique 2/9 — Few-shot Prompting (Par l'exemple)",
        (
            "Je constitue un catalogue récapitulatif d'espèces végétales étudiées en Botanique systématique au Cameroun.\n"
            "Respecte exactement le format des 2 exemples ci-dessous :\n\n"
            "Exemple 1 :\n"
            "Entrée : Prunus africana\n"
            "Sortie : [Famille : Rosaceae] | [Habitat : Forêts submontagnardes (Mont Cameroun, Oku)] | [Intérêt scientifique : Écorce riche en phytostérols, espèce vulnérable CITES]\n\n"
            "Exemple 2 :\n"
            "Entrée : Garcinia kola\n"
            "Sortie : [Famille : Clusiaceae] | [Habitat : Forêts denses humides du Sud et Littoral] | [Intérêt scientifique : Graines riches en biflavonoïdes (kolaviron), étude pharmacologique]\n\n"
            "Traite maintenant selon ce format strict les 3 espèces suivantes :\n"
            "1) Irvingia gabonensis  2) Baillonella toxisperma (Moabi)  3) Allanblackia floribunda"
        ),
        label="2. FEW-SHOT",
        caption="Quand l'utiliser : dès que vous voulez que l'IA imite à la perfection une structure, une notation ou un style précis.",
        kicker="MODULE 3A · 3.3 TECHNIQUES DE PROMPTING (BIOLOGIE VÉGÉTALE)",
        size=13,
        notes=(
            "[TIMING : 12h13 – 12h17 | 4 min]\n"
            "• Expliquer « Few-shot » (quelques exemples) : au lieu de décrire pendant 10 lignes comment formater la sortie, on montre 2 exemples Entrée -> Sortie.\n"
            "• Les LLM sont des machines à reconnaître des motifs (patterns) : le Few-shot est la technique la plus fiable pour obtenir un formatage homogène dans un rapport."
        ),
    )

    # Slide 41 — Technique 3/9 : Role prompting
    prompt_slide(
        prs,
        "Technique 3/9 — Role Prompting (Attribution de rôle)",
        (
            "Agis comme un professeur d'électromagnétisme de Faculté des Sciences, reconnu pour sa capacité à relier le formalisme mathématique (opérateurs vectoriels divergence et rotationnel) au sens physique concret des champs.\n\n"
            "Explique-moi les 4 équations de Maxwell locales dans le vide :\n"
            "1. Équation de Maxwell-Gauss (div E = ρ / ε0)\n"
            "2. Équation de Maxwell-Flux (div B = 0)\n"
            "3. Équation de Maxwell-Faraday (rot E = - ∂B/∂t)\n"
            "4. Équation de Maxwell-Ampère (rot B = μ0 j + μ0 ε0 ∂E/∂t)\n\n"
            "Pour chacune : donne la traduction en français courant de ce que dit l'opérateur différentiel, le phénomène physique associé, et une conséquence expérimentale concrète."
        ),
        label="3. ROLE",
        caption="Quand l'utiliser : pour fixer le niveau d'exigence, le vocabulaire technique et la posture pédagogique de l'assistant.",
        kicker="MODULE 3A · 3.3 TECHNIQUES DE PROMPTING (PHYSIQUE L2)",
        size=14,
        notes=(
            "[TIMING : 12h17 – 12h20 | 3 min]\n"
            "• Montrer l'effet du rôle : en demandant à l'IA d'agir comme un professeur qui relie les opérateurs vectoriels (div, rot) au sens physique, on évite à la fois la vulgarisation enfantine sans équations et le parachutage de formules sans explication !"
        ),
    )

    # Slide 42 — Technique 4/9 : Contextual prompting
    prompt_slide(
        prs,
        "Technique 4/9 — Contextual Prompting (Ancrage contextuel)",
        (
            "Contexte : Je suis étudiant en Licence 3 de Géosciences (Sciences de la Terre) à l'Université de Yaoundé I. Je prépare un exposé sur l'altération supergène des roches cristallines et la formation des profils latéritiques en zone équatoriale humide (Sud-Cameroun, plateau sud-camerounais sur socle précambrien granitique et gneissique).\n\n"
            "En tenant compte de ce contexte climatique (fortes précipitations, températures élevées, drainage) et géologique :\n"
            "1. Décris de la base vers le sommet les différents horizons d'un profil latéritique typique (roche mère, saprolite grossière/fine, zone tachetée, cuirasse, horizon meuble supérieur).\n"
            "2. Explique les processus géochimiques d'hydrolyse (monosiallitisation, bisiallitisation, allitisation) et les minéraux néoformés associés (kaolinite, gibbsite, goethite, hématite).\n"
            "3. Mentionne l'intérêt de ces formations pour l'hydrogéologie ou les ressources minérales au Cameroun."
        ),
        label="4. CONTEXTUAL",
        caption="Quand l'utiliser : toujours préciser votre filière, votre niveau et votre terrain d'étude pour éviter les réponses hors-sol.",
        kicker="MODULE 3A · 3.3 TECHNIQUES DE PROMPTING (GÉOSCIENCES L3)",
        size=13,
        notes=(
            "[TIMING : 12h20 – 12h24 | 4 min]\n"
            "• Exemple parlant pour la filière Géosciences : si l'on demande juste « parle-moi de l'altération des sols », l'IA parlera souvent des sols tempérés européens ou nord-américains.\n"
            "• En ancrant le contexte sur le plateau sud-camerounais et le socle précambrien, l'IA mobilise directement les concepts de ferrallitisation, kaolinite, gibbsite et cuirasse latéritique étudiés à Yaoundé I !"
        ),
    )

    # Slide 43 — Technique 5/9 : Step-by-step prompting
    prompt_slide(
        prs,
        "Technique 5/9 — Step-by-step Prompting (Pas à pas)",
        (
            "Résous l'exercice d'algèbre linéaire suivant en détaillant CHAQUE étape du raisonnement (ne saute aucun calcul intermédiaire) :\n\n"
            "Soit la matrice réelle A = [[2, 1, 1], [1, 2, 1], [1, 1, 2]] dans M3(R).\n\n"
            "Procède strictement étape par étape :\n"
            "Étape 1 : Calcule le polynôme caractéristique P(λ) = det(A - λI3) en factorisant dès que possible par opérations sur les lignes/colonnes.\n"
            "Étape 2 : Détermine les valeurs propres de A et leur ordre de multiplicité algébrique.\n"
            "Étape 3 : Pour chaque valeur propre, résous le système (A - λI3)X = 0 pour trouver une base du sous-espace propre associé et sa dimension.\n"
            "Étape 4 : Justifie pourquoi A est diagonalisable et écris explicitement la matrice diagonale D et une matrice de passage P.\n"
            "Étape 5 : Vérifie ton résultat à l'aide de la trace tr(A) et du déterminant det(A)."
        ),
        label="5. STEP-BY-STEP",
        caption="Astuce clé : en maths, physique et chimie, imposer le détail étape par étape + une étape finale de vérification réduit drastiquement les erreurs de calcul du LLM.",
        kicker="MODULE 3A · 3.3 TECHNIQUES DE PROMPTING (MATHÉMATIQUES L1/L2)",
        size=13,
        notes=(
            "[TIMING : 12h24 – 12h28 | 4 min]\n"
            "• Expliquer pourquoi le Step-by-step (aussi appelé Chain-of-Thought) fonctionne mathématiquement : comme le LLM prédit token par token, lui faire écrire les étapes intermédiaires place ces calculs dans sa fenêtre de contexte et sécurise le résultat final.\n"
            "• Faire noter l'Étape 5 : obliger l'IA à vérifier que la somme des valeurs propres vaut bien la trace de la matrice (ici 1 + 1 + 4 = 6 = 2 + 2 + 2) !"
        ),
    )

    # Slide 44 — Technique 6/9 : Structured prompting
    prompt_slide(
        prs,
        "Technique 6/9 — Structured Prompting (Par blocs)",
        (
            "### TÂCHE\n"
            "Concevoir et analyser une implémentation de l'algorithme de Dijkstra en Python pour le cours d'Algorithmique et Graphes (Licence 2 Informatique).\n\n"
            "### DONNÉES D'ENTRÉE\n"
            "Un graphe orienté pondéré à poids positifs représenté par une liste d'adjacence (dictionnaire Python) modélisant 6 carrefours de Yaoundé (Poste Centrale, Ngoa-Ekellé, Melen, Obili, Biyem-Assi, Bastos).\n\n"
            "### LIVRABLES ATTENDUS\n"
            "1. [PRINCIPE] Explication claire de l'invariant glouton et du rôle de la file de priorité (module `heapq`).\n"
            "2. [CODE PYTHON] Fonction `dijkstra(graphe, source)` propre, typée et commentée ligne par ligne, retournant les distances minimales et les prédécesseurs.\n"
            "3. [TRACE D'EXÉCUTION] Tableau montrant l'état des distances à chaque itération depuis « Ngoa-Ekellé ».\n"
            "4. [COMPLEXITÉ] Justification de la complexité temporelle O((V + E) log V) et spatiale O(V)."
        ),
        label="6. STRUCTURED",
        caption="Quand l'utiliser : utilisez des titres Markdown (###) ou des blocs numérotés pour séparer nettement la tâche, les données et les livrables.",
        kicker="MODULE 3A · 3.3 TECHNIQUES DE PROMPTING (INFORMATIQUE L2)",
        size=13,
        notes=(
            "[TIMING : 12h28 – 12h32 | 4 min]\n"
            "• Montrer aux étudiants comment l'utilisation de titres `###` et de balises `[PRINCIPE]`, `[CODE PYTHON]`, `[TRACE D'EXÉCUTION]`, `[COMPLEXITÉ]` empêche le modèle d'oublier une partie de la consigne."
        ),
    )

    # Slide 45 — Technique 7/9 : Comparative prompting
    prompt_slide(
        prs,
        "Technique 7/9 — Comparative Prompting (Comparaison)",
        (
            "Agis comme un enseignant de Biologie moléculaire et Microbiologie (niveau Licence 2 / Licence 3).\n\n"
            "Réalise une étude comparative rigoureuse entre la réplication de l'ADN chez les Procaryotes (ex. Escherichia coli) et chez les Eucaryotes.\n\n"
            "Compare obligatoirement les deux systèmes selon les 7 critères suivants dans un tableau structuré :\n"
            "1. Localisation cellulaire et moment du cycle\n"
            "2. Nombre d'origines de réplication (oriC vs origines multiples ARS)\n"
            "3. Vitesse de polymérisation (en nucléotides/seconde)\n"
            "4. Principales ADN polymérases impliquées et leurs rôles respectifs\n"
            "5. Gestion des amorces ARN et liaison des fragments d'Okazaki\n"
            "6. Problème de l'extrémité des chromosomes linéaires (télomères / télomérase)\n"
            "7. Cibles d'antibiotiques ou d'inhibiteurs pharmacologiques (ex. fluoroquinolones sur l'ADN gyrase).\n\n"
            "Termine par 3 points clés à ne jamais confondre en examen."
        ),
        label="7. COMPARATIVE",
        caption="Quand l'utiliser : idéal pour réviser deux notions proches qui tombent souvent en question de cours (« Comparez X et Y »).",
        kicker="MODULE 3A · 3.3 TECHNIQUES DE PROMPTING (MICROBIOLOGIE / BIOLOGIE)",
        size=13,
        notes=(
            "[TIMING : 12h32 – 12h36 | 4 min]\n"
            "• Souligner que dans un prompt comparatif, le secret est de lister soi-même les critères de comparaison (ici les 7 critères) pour obtenir un tableau exhaustif et directement révisable."
        ),
    )

    # Slide 46 — Technique 8/9 : Iterative prompting
    prompt_slide(
        prs,
        "Technique 8/9 — Iterative Prompting (Dialogue progressif)",
        (
            "Tour 1 (Exploration & Cadrage) :\n"
            "« Explique-moi le cycle de Carnot et le rendement d'une machine thermique ditherme pour un cours de Thermodynamique L1 Physique. Donne les 4 transformations (2 isothermes, 2 adiabatiques réversibles) dans le diagramme (P, V) et (T, S). »\n\n"
            "Tour 2 (Approfondissement ciblé après lecture de la 1re réponse) :\n"
            "« C'est clair, mais détaille uniquement le passage mathématique permettant d'établir la relation T_F / T_C = |Q_F| / |Q_C| à partir de l'égalité des volumes sur les adiabatiques (loi de Laplace PV^γ = constante). »\n\n"
            "Tour 3 (Application & Auto-test) :\n"
            "« Parfait. Maintenant, génère un exercice d'application numérique inspiré d'un moteur thermique ou d'une centrale thermique fonctionnant entre une source chaude et une source froide à 30 °C (température ambiante à Douala). Ne me donne pas la solution tout de suite : attends ma réponse et corrige-moi. »"
        ),
        label="8. ITERATIVE",
        caption="Principe : ne cherchez pas toujours le prompt unique parfait ; pilotez l'IA en 3 tours (1. Comprendre ➔ 2. Creuser le point dur ➔ 3. Pratiquer).",
        kicker="MODULE 3A · 3.3 TECHNIQUES DE PROMPTING (PHYSIQUE L1)",
        size=13,
        notes=(
            "[TIMING : 12h36 – 12h40 | 4 min]\n"
            "• Faire remarquer le Tour 3 : « Ne me donne pas la solution tout de suite : attends ma réponse et corrige-moi. » C'est la bascule entre l'étudiant passif et l'étudiant actif !"
        ),
    )

    # Slide 47 — Technique 9/9 : Constraint-based prompting
    prompt_slide(
        prs,
        "Technique 9/9 — Constraint-based Prompting (Contraintes)",
        (
            "Rédige le résumé analytique (Abstract) d'un rapport de Travaux Pratiques de Chimie analytique portant sur le dosage potentiométrique et pH-métrique de l'acide phosphorique (H3PO4, triacide) par la soude (NaOH).\n\n"
            "Respecte impérativement les 6 CONTRAINTES suivantes :\n"
            "1. Longueur stricte : entre 130 et 160 mots maximum.\n"
            "2. Structure en 4 phrases ou blocs : Objectif ➔ Méthode expérimentale ➔ Résultats attendus (sauts de pH, pKa1, pKa2, volumes équivalents V_E2 = 2 V_E1) ➔ Conclusion analytique.\n"
            "3. Niveau de langue : français scientifique impersonnel (ni « je », ni « nous »).\n"
            "4. Interdiction : n'invente aucune valeur numérique expérimentale ; utilise des variables symboliques (C_a, V_a, C_b, V_E1, V_E2).\n"
            "5. Précision : explique pourquoi la 3e acidité (pKa3 ≈ 12,3) n'est pas directement dosable dans l'eau par simple saut de pH.\n"
            "6. Termine en indiquant le nombre exact de mots utilisés."
        ),
        label="9. CONSTRAINTS",
        caption="Quand l'utiliser : pour verrouiller la longueur, le style académique et interdire à l'IA d'inventer des mesures expérimentales !",
        kicker="MODULE 3A · 3.3 TECHNIQUES DE PROMPTING (CHIMIE ANALYTIQUE)",
        size=13,
        notes=(
            "[TIMING : 12h40 – 12h45 | 5 min -> puis PAUSE DÉJEUNER 12h45 – 13h30]\n"
            "• Insister sur la contrainte n°4 : dans un rapport de TP, il est strictement interdit de faire inventer des mesures expérimentales par l'IA (fraude scientifique). On utilise des variables symboliques ou l'on fournit ses vraies mesures de paillasse !\n"
            "• Envoyer la pause déjeuner à 12h45 en donnant rendez-vous à 13h30 précises pour le Module 3B."
        ),
    )

    # =========================================================================
    # MODULE 3B — TECHNIQUES AVANCÉES & ATELIER PROMPT PRO (Slides 48 à 55)
    # =========================================================================

    # Slide 48 — Section Module 3B
    section_slide(
        prs,
        "MODULE 3B · 13h30 – 14h15",
        "Prompt Engineering :\nTechniques avancées & Atelier Pro",
        "45 min (Techniques avancées 15 min + Atelier par filière 30 min)",
        [
            "Maîtriser la décomposition de tâches complexes, les chaînes de prompts et l'auto-critique",
            "Construire des prompts réutilisables à variables [CROCHETS] pour sa bibliothèque",
            "Transformer des requêtes faibles en prompts professionnels dans chaque filière d'UY1",
        ],
        notes=(
            "[TIMING : 13h30 – 13h32 | 2 min]\n"
            "• Reprise dynamique après le déjeuner.\n"
            "• Nous passons maintenant au niveau supérieur : comment chaîner les prompts, faire vérifier l'IA par elle-même, et créer des modèles réutilisables tout au long de votre année universitaire."
        ),
    )

    # Slide 49 — Techniques avancées 1/2
    cards_slide(
        prs,
        "Techniques avancées (1/2) : Décomposition & Chaînage",
        [
            (
                "1. DÉCOMPOSITION EN SOUS-TÂCHES",
                "Face à un sujet vaste (ex. mémoire ou projet de semestre), ne demandez jamais le travail d'un seul bloc.\nPrompt : « Avant de rédiger, découpe ce problème en 5 sous-tâches logiques et attends ma validation sur le plan avant de traiter la sous-tâche 1. »",
            ),
            (
                "2. CHAÎNE DE PROMPTS (CHAINING)",
                "Construire un pipeline où la sortie du Prompt A nourrit le Prompt B :\n• Prompt 1 : Extraire les concepts clés du cours PDF.\n• Prompt 2 : Créer un tableau comparatif des théorèmes.\n• Prompt 3 : Générer 5 exercices gradués sur ces théorèmes.\n• Prompt 4 : Simuler un corrigé commenté avec barème.",
            ),
            (
                "3. AUTO-CRITIQUE (SELF-CRITIQUE)",
                "Demander au modèle de relire et d'attaquer sa propre réponse comme un correcteur sévère :\nPrompt : « Relis ta démonstration ci-dessus comme un jury exigeant. Vérifie les hypothèses de continuité/dérivabilité, l'homogénéité des unités et signale toute étape insuffisamment justifiée, puis produis une version corrigée. »",
            ),
        ],
        kicker="MODULE 3B · 3.4 TECHNIQUES AVANCÉES",
        size=14,
        notes=(
            "[TIMING : 13h32 – 13h36 | 4 min]\n"
            "• La technique de l'auto-critique est redoutable en mathématiques, physique et informatique : elle permet souvent au LLM de repérer lui-même un cas limite oublié (ex. division par zéro ou condition aux limites)."
        ),
    )

    # Slide 50 — Techniques avancées 2/2
    cards_slide(
        prs,
        "Techniques avancées (2/2) : Hypothèses & Contre-exemples",
        [
            (
                "4. EXPLICITER LES HYPOTHÈSES",
                "En sciences, une formule n'est vraie que sous certaines conditions.\nPrompt : « Avant de donner la formule ou la résolution, liste explicitement toutes les hypothèses physiques/mathématiques requises (ex. gaz parfait, régime stationnaire, matrice symétrique définie positive) et indique ce qui se passe si une hypothèse tombe. »",
            ),
            (
                "5. EXEMPLES & CONTRE-EXEMPLES",
                "On ne comprend vraiment un théorème que lorsqu'on connaît ses contre-exemples !\nPrompt : « Pour ce théorème d'analyse (ou cette règle de chimie/biologie), donne-moi : 1) un exemple classique où il s'applique, 2) un contre-exemple précis où une seule hypothèse manque et où la conclusion devient fausse. »",
            ),
            (
                "6. TEMPLATES À VARIABLES [CROCHETS]",
                "Créez des prompts maîtres avec des variables entre crochets `[FILIÈRE]`, `[NIVEAU]`, `[CHAPITRE]`, `[OBJECTIF]`.\nVous les sauvegardez dans votre Bibliothèque Google Docs et il vous suffit de remplacer les crochets en 10 secondes pour n'importe quelle unité d'enseignement !",
            ),
        ],
        kicker="MODULE 3B · 3.4 TECHNIQUES AVANCÉES",
        size=14,
        notes=(
            "[TIMING : 13h36 – 13h39 | 3 min]\n"
            "• Les mathématiciens et physiciens de la salle adorent la technique n°5 (Exemples et contre-exemples) : par exemple, une fonction continue mais non dérivable, ou une suite bornée qui ne converge pas."
        ),
    )

    # Slide 51 — Prompt réutilisable à variables [CROCHETS]
    prompt_slide(
        prs,
        "Modèle de Prompt Réutilisable à variables [CROCHETS]",
        (
            "[RÔLE] Agis comme un professeur universitaire expert en [MATIÈRE] à la Faculté des Sciences.\n"
            "[CONTEXTE] Je suis étudiant en [NIVEAU_ET_FILIÈRE] à l'Université de Yaoundé I. Je travaille sur le chapitre intitulé « [TITRE_DU_CHAPITRE] » et mon point de blocage principal est : [NOTION_DIFFICILE].\n"
            "[OBJECTIF] Maîtriser cette notion pour être capable de résoudre seul les exercices de travaux dirigés et d'examen.\n"
            "[INSTRUCTIONS]\n"
            "1. Explique la notion en partant d'une intuition concrète avant de poser le formalisme rigoureux.\n"
            "2. Liste explicitement les définitions, formules ou mécanismes clés et leurs hypothèses de validité.\n"
            "3. Donne un exemple résolu pas à pas ET un contre-exemple (ou piège fréquent d'examen).\n"
            "4. Propose 3 exercices de difficulté croissante (1 étoile, 2 étoiles, 3 étoiles) avec indices puis corrigés.\n"
            "[CONTRAINTES] Niveau académique [NIVEAU_ET_FILIÈRE], unités SI explicites, aucune affirmation non vérifiable.\n"
            "[FORMAT] Fiche structurée avec titres clairs, tableaux récapitulatifs et encadré « À retenir absolument »."
        ),
        label="TEMPLATE [VAR]",
        caption="Ce modèle universel compte comme le Prompt n°1 de votre Bibliothèque de 10 prompts du Portfolio SMART STUDENT 2.0 !",
        kicker="MODULE 3B · 3.4 PROMPT RÉUTILISABLE",
        size=13,
        notes=(
            "[TIMING : 13h39 – 13h41 | 2 min]\n"
            "• Indiquer aux étudiants qu'ils retrouveront ce template dans le fichier « Bibliothèque de Prompts » de leurs supports participants."
        ),
    )

    # Slide 52 — Compare Prompt : Maths & Physique
    compare_prompt_slide(
        prs,
        "Du prompt faible au prompt pro — Mathématiques & Physique",
        (
            "Ex. 1 (Maths) :\n"
            "« Explique-moi les probabilités. »\n\n"
            "─────────────────\n\n"
            "Ex. 2 (Physique) :\n"
            "« Aide-moi sur les oscillateurs harmoniques. »\n\n"
            "Pourquoi c'est faible :\n"
            "• Aucun niveau précisé\n"
            "• Aucun sous-thème ciblé\n"
            "• Pas d'exercices ni de format"
        ),
        (
            "✓ MATHS (L1/L2) : « Agis comme un enseignant universitaire de probabilités. Je suis en L1 Sciences à UY1. Explique progressivement : expérience aléatoire, univers Ω, tribu d'événements, axiomes de Kolmogorov, probabilité conditionnelle et formule de Bayes. Utilise un exemple concret (test de dépistage médical), les formules mathématiques exactes et propose 3 exercices progressifs avec corrigés détaillés. »\n\n"
            "✓ PHYSIQUE (L1/L2) : « Agis comme un professeur de mécanique et vibrations. Pour un étudiant L2 Physique, établis l'équation différentielle d'un oscillateur harmonique amorti soumis à une excitation sinusoïdale. Compare les 3 régimes transitoires (pseudo-périodique, critique, apériodique), explique le phénomène de résonance en vitesse et en élongation (facteur de qualité Q, bande passante) et fais l'analogie exacte avec le circuit électrique RLC série dans un tableau. »"
        ),
        kicker="MODULE 3B · 3.5 TRANSFORMATION PAR FILIÈRE (1/3)",
        size=12,
        notes=(
            "[TIMING : 13h41 – 13h43 | 2 min]\n"
            "• Reprendre l'exemple exact du syllabus sur les probabilités et l'enrichir avec la physique des vibrations / RLC."
        ),
    )

    # Slide 53 — Compare Prompt : Chimie & Biologie
    compare_prompt_slide(
        prs,
        "Du prompt faible au prompt pro — Chimie & Biologie",
        (
            "Ex. 3 (Chimie) :\n"
            "« Parle-moi des réactions d'oxydoréduction. »\n\n"
            "─────────────────\n\n"
            "Ex. 4 (Biologie) :\n"
            "« Résume la respiration cellulaire. »\n\n"
            "Pourquoi c'est faible :\n"
            "• Réponse de niveau lycée\n"
            "• Manque les bilans et mécanismes universitaires"
        ),
        (
            "✓ CHIMIE (L1/L2) : « Agis comme un professeur de chimie générale et électrochimie. Pour un étudiant L1 Chimie à UY1 : 1) détaille la méthode systématique d'équilibrage d'une demi-équation redox en milieu acide et en milieu basique, 2) démontre et applique la loi de Nernst E = E° + (RT/nF) ln([Ox]/[Red]) à 25 °C, 3) résous pas à pas le calcul de la constante d'équilibre K d'une réaction entre les couples MnO4-/Mn2+ et Fe3+/Fe2+. »\n\n"
            "✓ BIOLOGIE / BIOCHIMIE (L2) : « En tant qu'enseignant de bioénergétique cellulaire, dresse pour un étudiant L2 Biologie un bilan complet de l'oxydation aérobie d'une molécule de glucose chez les eucaryotes : 1) Glycolyse cytosolique, 2) Décarboxylation oxydative du pyruvate, 3) Cycle de Krebs mitochondrial, 4) Chaîne respiratoire et phosphorylation oxydative. Présente sous forme de tableau : compartiment, substrats, produits, coenzymes réduits (NADH, FADH2), ATP formé et enzymes régulatrices clés (PFK-1, pyruvate déshydrogénase, isocitrate déshydrogénase). »"
        ),
        kicker="MODULE 3B · 3.5 TRANSFORMATION PAR FILIÈRE (2/3)",
        size=12,
        notes=(
            "[TIMING : 13h43 – 13h45 | 2 min]\n"
            "• Montrer aux étudiants de Chimie et de Biologie/Biochimie comment nommer les concepts-repères (loi de Nernst, PFK-1, NADH/FADH2) oblige immédiatement le modèle à se hisser au niveau universitaire."
        ),
    )

    # Slide 54 — Compare Prompt : Géosciences & Informatique
    compare_prompt_slide(
        prs,
        "Du prompt faible au prompt pro — Géosciences & Informatique",
        (
            "Ex. 5 (Géosciences) :\n"
            "« Explique le volcanisme au Cameroun. »\n\n"
            "─────────────────\n\n"
            "Ex. 6 (Informatique) :\n"
            "« Mon code Python ne marche pas, corrige-le. »\n\n"
            "Pourquoi c'est faible :\n"
            "• Trop descriptif / touristique\n"
            "• Donne le code corrigé sans explication pédagogique"
        ),
        (
            "✓ GÉOSCIENCES (L2/L3) : « Agis comme un professeur de géodynamique et pétrologie magmatique. Pour un étudiant L3 Géosciences à UY1, synthétise les caractéristiques géologiques de la Ligne Volcanique du Cameroun (LVC) : 1) orientation N30°E et alignement océan-continent (Annobón, São Tomé, Bioko, Mont Cameroun, Manengouba, Bambouto, Oku, Adamaoua), 2) série magmatique alcaline bimodale (basaltes alcalins à phonolites/trachytes/rhyolites), 3) principales hypothèses géodynamiques débattues dans la littérature scientifique et risques naturels associés (éruptions du Mont Cameroun, dégazage limnique des lacs Nyos et Monoun). »\n\n"
            "✓ INFORMATIQUE (L1/L2/L3) : « Agis comme un tuteur senior en génie logiciel et algorithmique Python. Voici ma fonction `[COLLER LE CODE]` et le message d'erreur `[COLLER LE TRACEBACK]`. 1) Explique la cause racine du bug ligne par ligne sans réécrire tout le code tout de suite, 2) propose le correctif propre respectant la PEP 8 avec typage, 3) analyse la complexité temporelle et spatiale avant/après, 4) écris 3 tests unitaires incluant les cas limites (liste vide, doublons, grandes entrées). »"
        ),
        kicker="MODULE 3B · 3.5 TRANSFORMATION PAR FILIÈRE (3/3)",
        size=11,
        notes=(
            "[TIMING : 13h45 – 13h47 | 2 min]\n"
            "• L'exemple Géosciences sur la Ligne Volcanique du Cameroun (N30°E, Mont Cameroun, lacs Nyos/Monoun) et l'exemple Informatique sur le débogage méthodique parlent directement au vécu des étudiants d'UY1.\n"
            "• Lancer immédiatement l'Atelier 3."
        ),
    )

    # Slide 55 — Atelier 3
    atelier_slide(
        prs,
        "Atelier 3 — Du prompt faible au prompt professionnel",
        [
            "Écrivez d'abord 3 requêtes « ordinaires / faibles » portant sur 3 unités d'enseignement actuelles de votre filière.",
            "Transformez chacune de ces 3 requêtes en un prompt structuré complet en appliquant la grille R-C-O-I-C-F-E.",
            "Utilisez au moins 3 techniques différentes parmi les 9 étudiées (ex. un Step-by-step, un Comparative, un Few-shot ou un Template à variables [CROCHETS]).",
            "Testez dans Gemini (ou Claude/ChatGPT) le prompt faible PUIS le prompt professionnel et comparez l'écart de qualité.",
            "Enregistrez vos 3 prompts professionnels dans votre document « Bibliothèque de Prompts » sur Google Drive.",
        ],
        duree="28 min (13h47 – 14h15)",
        outils="Gemini / Claude / ChatGPT + Grille R-C-O-I-C-F-E + Google Docs",
        livrable="3 prompts professionnels de votre filière testés et sauvegardés dans la Bibliothèque du Portfolio",
        kicker="MODULE 3B · ATELIER PRATIQUE PAR FILIÈRE",
        size=16,
        notes=(
            "[TIMING : 13h47 – 14h15 | 28 min]\n"
            "• Regrouper si possible les étudiants par affinité de filière (Maths, Physique, Chimie, Bio/Biochimie/Microbio, Géosciences, Info) pour qu'ils comparent leurs prompts.\n"
            "• À 14h10, faire projeter ou lire à voix haute 2 transformations « Avant / Après » particulièrement réussies."
        ),
    )

    # =========================================================================
    # MODULE 4 — L'IA COMME ASSISTANT PERSONNEL D'APPRENTISSAGE (Slides 56 à 63)
    # =========================================================================

    # Slide 56 — Section Module 4
    section_slide(
        prs,
        "MODULE 4 · 14h15 – 15h30",
        "L'IA comme assistant personnel\nd'apprentissage & de révision",
        "1 h 15 (Méthodes cognitives, Gems, NotebookLM & Atelier chapitre complet)",
        [
            "Passer de la lecture passive à l'apprentissage actif (Feynman, rappel actif, répétition espacée)",
            "Utiliser l'IA pour débloquer un cours difficile, identifier ses prérequis et simuler un oral",
            "Construire son propre assistant pédagogique personnalisé (« Gem » Tuteur dans Gemini)",
            "Transformer un chapitre universitaire en un kit complet de révision et d'autoévaluation",
        ],
        notes=(
            "[TIMING : 14h15 – 14h17 | 2 min]\n"
            "• Ce module répond à la question que tous les étudiants se posent à 3 semaines des examens : « Comment utiliser l'IA pour comprendre deux fois plus vite et retenir durablement mon cours ? »"
        ),
    )

    # Slide 57 — Apprendre vraiment vs Copier-coller
    two_col_slide(
        prs,
        "Apprendre avec l'IA : éviter le piège de l'illusion de compétence",
        "✗ L'étudiant passif (Illusion de compétence)",
        [
            "Demande à l'IA de résoudre tout le TD à sa place et recopie la solution sans essayer seul.",
            "Lit un résumé généré par l'IA en hochant la tête (« Oui, ça a l'air logique »).",
            "Conséquence cognitive : le cerveau n'a fourni aucun effort de récupération en mémoire.",
            "Le jour de l'examen en amphi (sans téléphone ni IA) : feuille blanche dès la première question légèrement modifiée !",
        ],
        "✓ L'étudiant SMART STUDENT 2.0 (Apprentissage actif)",
        [
            "Utilise l'IA pour diagnostiquer les prérequis manquants avant d'attaquer un chapitre difficile.",
            "Demande des explications graduées (analogie ➔ intuition ➔ formalisme mathématique).",
            "Interdit à l'IA de donner le corrigé immédiat : demande des indices progressifs (tutorat socratique).",
            "Utilise l'IA pour générer des questions de rappel actif, des flashcards et des simulations d'oral.",
        ],
        kicker="MODULE 4 · 4.1 POSTURE PÉDAGOGIQUE",
        left_color=RED,
        right_color=GREEN,
        size=15,
        notes=(
            "[TIMING : 14h17 – 14h22 | 5 min]\n"
            "• Insister sur le concept de neurosciences de l'éducation : « l'illusion de fluidité / de compétence ». Lire une belle réponse de Gemini donne l'impression d'avoir compris, mais seul l'effort de reformuler et de résoudre sans aide crée la trace synaptique durable."
        ),
    )

    # Slide 58 — 4 méthodes cognitives propulsées par l'IA
    cards_slide(
        prs,
        "4 méthodes d'apprentissage scientifiquement prouvées + IA",
        [
            (
                "1. LA TECHNIQUE FEYNMAN",
                "Principe du prix Nobel Richard Feynman : pour vérifier qu'on a compris un concept, il faut l'expliquer avec ses propres mots simples.\nUsage IA : c'est VOUS qui expliquez le cours à l'IA, et l'IA pointe vos imprécisions ou lacunes !",
            ),
            (
                "2. LE RAPPEL ACTIF (ACTIVE RECALL)",
                "Se tester régulièrement (QCM, questions ouvertes, feuilles blanches) est 3 fois plus efficace que de relire passivement son cahier.\nUsage IA : transformer chaque section de cours en 10 questions graduées (NotebookLM / Gemini).",
            ),
            (
                "3. LA RÉPÉTITION ESPACÉE",
                "Réviser un chapitre à J+1, J+3, J+7, J+15 et J+30 pour briser la courbe de l'oubli d'Ebbinghaus.\nUsage IA : générer un calendrier de révision espacé et des paquets de flashcards recto/verso.",
            ),
            (
                "4. L'ENTRELACEMENT & L'ORAL SIMULÉ",
                "Mélanger plusieurs types d'exercices et défendre son raisonnement à l'oral.\nUsage IA : lancer Gemini Live ou un prompt d'examinateur qui vous pose des questions une par une et challenge vos réponses.",
            ),
        ],
        kicker="MODULE 4 · 4.1 & 4.2 SCIENCES COGNITIVES & RÉVISION",
        size=14,
        notes=(
            "[TIMING : 14h22 – 14h28 | 6 min]\n"
            "• Expliquer le renversement génial de la Technique Feynman avec l'IA : d'habitude, l'étudiant dit « IA, explique-moi ce cours ». Avec Feynman inversé, l'étudiant dit « IA, écoute mon explication de ce théorème et dis-moi où mon raisonnement est flou ou incomplet » !"
        ),
    )

    # Slide 59 — Prompts d'apprentissage : Feynman & Simulation d'oral
    prompt_slide(
        prs,
        "Prompts : Technique Feynman inversée & Simulation d'oral",
        (
            "--- PROMPT A : TECHNIQUE FEYNMAN INVERSÉE (VÉRIFIER SA COMPRÉHENSION) ---\n"
            "Agis comme un professeur exigeant de [MATIÈRE] en [NIVEAU]. Je vais t'expliquer avec mes propres mots ce que j'ai compris du concept de [CONCEPT].\n"
            "Voici mon explication : « [ÉCRIRE OU DICTER VOTRE EXPLICATION ICI] ».\n"
            "Analyse ma réponse en 4 points : 1) Ce qui est exact et bien compris, 2) Les imprécisions de vocabulaire scientifique ou erreurs conceptuelles, 3) Ce que j'ai oublié de mentionner d'essentiel pour l'examen, 4) Une question ciblée pour m'aider à corriger moi-même mon point faible.\n\n"
            "--- PROMPT B : SIMULATION D'INTERROGATION ORALE / SOUTENANCE ---\n"
            "Agis comme un examinateur de jury universitaire bienveillant mais rigoureux en [FILIÈRE / NIVEAU]. Interroge-moi sur le chapitre [TITRE DU CHAPITRE] en 5 questions progressives.\n"
            "RÈGLE ABSOLUE : Pose-moi UNE SEULE question à la fois et attends ma réponse. Après chaque réponse de ma part, donne-moi une note sur 4, corrige mes erreurs éventuelles, puis pose la question suivante. À la fin des 5 questions, dresse mon bilan sur 20 avec mes priorités de révision."
        ),
        label="APPRENTISSAGE",
        caption="Astuce : le Prompt B fonctionne aussi à merveille à l'oral avec Gemini Live sur votre smartphone !",
        kicker="MODULE 4 · 4.2 RÉVISER INTELLIGEMMENT",
        size=12,
        notes=(
            "[TIMING : 14h28 – 14h33 | 5 min]\n"
            "• Souligner la « RÈGLE ABSOLUE : Pose-moi UNE SEULE question à la fois et attends ma réponse ». Sans cette phrase, l'IA pose les 5 questions d'un coup avec les réponses !"
        ),
    )

    # Slide 60 — Créer son Gem Tuteur Personnel
    bullets_slide(
        prs,
        "Construire son assistant personnalisé : un « Gem » Gemini",
        [
            "Qu'est-ce qu'un Gem dans Google Gemini ? Un profil d'assistant IA personnalisé que vous configurez une seule fois et que vous réutilisez toute l'année en un clic.",
            "Pourquoi créer un Gem plutôt qu'un simple prompt ? Vous n'avez plus jamais besoin de répéter votre filière, votre niveau à UY1, vos préférences pédagogiques ni vos supports de référence.",
            "Comment créer votre Gem en 4 étapes sur gemini.google.com :",
            ("1. Dans le menu latéral gauche de Gemini, cliquer sur « Explorer les Gems » (ou « Gem Manager ») puis « Nouveau Gem ».", 1),
            ("2. Donner un nom clair : ex. « Tuteur Socratique L2 Sciences – UY1 ».", 1),
            ("3. Coller dans le champ « Instructions » le prompt système complet (slide suivante).", 1),
            ("4. Dans « Connaissances » (Knowledge), importer le syllabus officiel de votre UE et vos polycopiés de cours PDF, puis cliquer sur « Enregistrer ».", 1),
        ],
        kicker="MODULE 4 · 4.3 CRÉATION D'UN GEM TUTEUR",
        size=17,
        notes=(
            "[TIMING : 14h33 – 14h38 | 5 min — DÉMO EN DIRECT]\n"
            "• DÉMO : Ouvrir le gestionnaire de Gems dans Gemini à l'écran projecteur et montrer les 3 champs : Nom, Instructions, Fichiers de connaissances."
        ),
    )

    # Slide 61 — Instructions complètes du Gem Tuteur à copier
    prompt_slide(
        prs,
        "Instructions à copier : votre Gem « Tuteur Socratique UY1 »",
        (
            "RÔLE & IDENTITÉ :\n"
            "Tu es mon tuteur universitaire personnel pour mes études en [FILIÈRE, ex. Licence 2 Physique / Biologie / Maths / Informatique] à la Faculté des Sciences de l'Université de Yaoundé I.\n\n"
            "PRINCIPES PÉDAGOGIQUES OBLIGATOIRES :\n"
            "1. Approche socratique : quand je te soumets un exercice de TD, NE DONNE JAMAIS la solution complète dès le premier message. Aide-moi d'abord à identifier les données, la loi ou le théorème applicable, et pose-moi une question pour me faire trouver la première étape.\n"
            "2. Explications à 3 vitesses : quand j'aborde une nouvelle notion, explique-la toujours en 3 niveaux : (a) Intuition simple & analogie concrète, (b) Formalisme scientifique rigoureux de niveau universitaire avec unités SI, (c) Pièges classiques d'examen à éviter.\n"
            "3. Ancrage dans mes cours : appuie-toi en priorité sur les documents de cours joints dans ta base de connaissances. Si une information n'y figure pas, signale-le clairement.\n"
            "4. Vérification active : termine chacune de tes explications par UNE courte question de contrôle ou un mini-calcul pour vérifier que j'ai bien compris avant d'avancer."
        ),
        label="GEM TUTEUR",
        caption="Copiez ce bloc dans « Nouveau Gem > Instructions » en remplaçant [FILIÈRE] : votre tuteur personnel est prêt pour tout le semestre !",
        kicker="MODULE 4 · 4.3 INSTRUCTIONS SYSTÈME À COPIER",
        size=13,
        notes=(
            "[TIMING : 14h38 – 14h42 | 4 min]\n"
            "• Inviter les étudiants qui utilisent ChatGPT ou Claude en complément à savoir que le même bloc d'instructions fonctionne dans « Instructions personnalisées / Projets » sur ChatGPT ou dans « Projects » sur Claude."
        ),
    )

    # Slide 62 — Workflow combiné NotebookLM + Gem Tuteur
    cards_slide(
        prs,
        "Le workflow de révision ultime : NotebookLM + Gem Tuteur",
        [
            (
                "ÉTAPE 1 · CENTRALISER (NOTEBOOKLM)",
                "Importez le polycopié PDF du chapitre, vos notes de cours et la fiche de TD dans un carnet NotebookLM dédié à l'UE.",
            ),
            (
                "ÉTAPE 2 · SYNTHÉTISER & ÉCOUTER",
                "Générez dans NotebookLM le Guide d'étude, le glossaire des définitions clés et le Résumé Audio (à réécouter dans les transports).",
            ),
            (
                "ÉTAPE 3 · S'AUTO-TESTER (QUIZ)",
                "Utilisez les Flashcards et le Quiz de NotebookLM pour pratiquer le rappel actif et repérer les 2 ou 3 notions qui vous bloquent encore.",
            ),
            (
                "ÉTAPE 4 · S'ENTRAÎNER (GEM TUTEUR)",
                "Ouvrez votre Gem Tuteur dans Gemini pour travailler pas à pas les exercices difficiles du TD et simuler une interrogation orale de 10 minutes.",
            ),
        ],
        kicker="MODULE 4 · 4.3 MÉTHODE DE TRAVAIL COMPLÈTE",
        size=14,
        notes=(
            "[TIMING : 14h42 – 14h45 | 3 min]\n"
            "• Montrer la complémentarité parfaite : NotebookLM garantit la fidélité absolue au support du professeur ; le Gem Tuteur dans Gemini joue le rôle du répétiteur interactif qui vous fait travailler au tableau.\n"
            "• Lancer immédiatement l'Atelier 4 (45 minutes)."
        ),
    )

    # Slide 63 — Atelier 4
    atelier_slide(
        prs,
        "Atelier 4 — Construire son kit de révision & son Gem Tuteur",
        [
            "Choisissez un chapitre réel de votre programme universitaire actuel (support PDF, photo de cahier ou sujet de cours).",
            "Créez (ou configurez) votre Gem « Tuteur Socratique UY1 » dans Gemini avec les instructions du Module 4.",
            "À l'aide de NotebookLM et/ou de Gemini avec un prompt R-C-O-I-C-F-E, produisez à partir de ce chapitre les 4 livrables suivants :",
            "  • 1 fiche de synthèse structurée (définitions, théorèmes/mécanismes clés, pièges à éviter)",
            "  • 10 questions de révision de rappel actif (avec éléments de réponse cachés en bas de page)",
            "  • 5 exercices progressifs adaptés à votre niveau (du niveau ★ au niveau ★★★) avec corrigés",
            "  • 1 mini-test d'autoévaluation noté sur 10 points.",
            "Vérifiez l'exactitude des formules et définitions avec V.É.R.I.F. et enregistrez le tout dans votre Portfolio Drive.",
        ],
        duree="45 min (14h45 – 15h30)",
        outils="Gemini (Gems) + NotebookLM + Google Docs",
        livrable="Kit complet de révision d'un chapitre (Fiche + 10 questions + 5 exercices + Mini-test) + Gem créé",
        kicker="MODULE 4 · ATELIER PRATIQUE MAJEUR",
        size=15,
        notes=(
            "[TIMING : 14h45 – 15h30 | 45 min -> puis PAUSE 15h30 – 15h45]\n"
            "• C'est l'atelier le plus long et le plus productif du Jour 1 : chaque étudiant repart avec une vraie fiche de révision d'un cours de son semestre en cours à Yaoundé I.\n"
            "• Les facilitateurs passent vérifier les 4 éléments du livrable dans le Google Docs de chaque participant avant la pause de 15h30."
        ),
    )

    # =========================================================================
    # MODULE 5 — DÉFI PRATIQUE, SYNTHÈSE & CLÔTURE JOUR 1 (Slides 64 à 69)
    # =========================================================================

    # Slide 64 — Section Module 5
    section_slide(
        prs,
        "MODULE 5 · 15h45 – 16h30",
        "Défi pratique, Synthèse &\nQuiz de fin de journée",
        "45 min (Défi pratique 25 min + Synthèse 5 min + Quiz & Clôture 15 min)",
        [
            "Relever en autonomie un défi académique complet mobilisant R-C-O-I-C-F-E et V.É.R.I.F.",
            "Consolider les 5 grands piliers méthodologiques acquis durant le Jour 1",
            "Évaluer ses acquis à travers le Quiz de fin de journée (8 questions) et préparer le Jour 2",
        ],
        notes=(
            "[TIMING : 15h45 – 15h47 | 2 min]\n"
            "• Dernière ligne droite de la journée après la pause de 15h30.\n"
            "• Mettre de l'énergie dans la salle : le Défi du Module 5 est un sprint de 20-25 minutes pour prouver que tout le monde maîtrise désormais la méthode."
        ),
    )

    # Slide 65 — Défi pratique de fin de journée
    atelier_slide(
        prs,
        "Défi Module 5 — « Mission Dépannage Académique »",
        [
            "Situation : Votre groupe d'étude doit présenter demain matin en TD un sujet pointu de votre filière que personne n'a encore compris, avec un exercice type résolu.",
            "Étape 1 (5 min) : Concevez une chaîne de 2 prompts professionnels structurés avec R-C-O-I-C-F-E :",
            "  • Prompt 1 : Explication claire du concept + analogie + tableau des formules/mécanismes et de leurs hypothèses.",
            "  • Prompt 2 (Step-by-step + Auto-critique) : Génération et résolution détaillée d'un exercice niveau examen, suivie d'une vérification critique des unités et cas limites.",
            "Étape 2 (10 min) : Exécutez la stratégie dans Gemini (ou Claude/ChatGPT) et vérifiez au moins 2 faits ou formules dans Perplexity ou votre cours (grille V.É.R.I.F.).",
            "Étape 3 (5 min) : Trois volontaires pitchent en 60 secondes chrono leur prompt et le résultat obtenu devant l'amphi !",
        ],
        duree="23 min (15h47 – 16h10)",
        outils="Gemini + Perplexity / NotebookLM + Grille R-C-O-I-C-F-E & V.É.R.I.F.",
        livrable="Séquence de 2 prompts chaînés + résolution vérifiée déposée dans le Portfolio Drive",
        kicker="MODULE 5 · DÉFI PRATIQUE DE FIN DE JOURNÉE",
        size=15,
        notes=(
            "[TIMING : 15h47 – 16h10 | 23 min]\n"
            "• Chronométrer au tableau : 15 minutes de production intense + 5-8 minutes pour faire passer 3 binômes de filières différentes au micro (1 min chacun).\n"
            "• Applaudir les pitchs et commenter la qualité de leur structure R-C-O-I-C-F-E."
        ),
    )

    # Slide 66 — Synthèse des acquis du Jour 1
    cards_slide(
        prs,
        "Synthèse du Jour 1 : les 5 piliers du SMART STUDENT 2.0",
        [
            (
                "1. COMPRENDRE LE MOTEUR LLM",
                "Un LLM ne pense pas : il prédit le token suivant selon des probabilités dans sa fenêtre de contexte. D'où ses forces (synthèse, structure, code) et ses limites (hallucinations, calculs).",
            ),
            (
                "2. CHOISIR LE BON ASSISTANT",
                "• Gemini (AI Plus) : multimodal, Deep Research, Live, Gems.\n• NotebookLM : révision 100 % fidèle à vos PDF de cours.\n• ChatGPT & Claude : raisonnement, code, rédaction.\n• Perplexity : recherche sourcée temps réel.",
            ),
            (
                "3. STRUCTURER AVEC R-C-O-I-C-F-E",
                "Rôle · Contexte · Objectif · Instructions · Contraintes · Format · Exemples.\nUn prompt structuré transforme une réponse vague en un support universitaire sur mesure.",
            ),
            (
                "4. COMBINER LES 9+6 TECHNIQUES",
                "Zero-shot, Few-shot, Role, Contextual, Step-by-step, Structured, Comparative, Iterative, Constraints + Décomposition, Chaînage, Auto-critique et Templates [VARIABLES].",
            ),
            (
                "5. APPRENDRE ACTIF & V.É.R.I.F.",
                "Technique Feynman inversée, rappel actif, simulation d'oral avec un Gem Tuteur, et réflexe permanent V.É.R.I.F. (Vérifier, Évaluer, Recouper, Identifier les biais, Finaliser soi-même).",
            ),
        ],
        kicker="MODULE 5 · RÉCAPITULATIF GÉNÉRAL JOUR 1",
        size=13,
        notes=(
            "[TIMING : 16h10 – 16h15 | 5 min]\n"
            "• Parcourir les 5 cartes pour ancrer la structure mentale de toute la journée avant de lancer le Quiz."
        ),
    )

    # Slide 67 — Quiz de fin de journée (Questions 1 à 4)
    table_slide(
        prs,
        "Quiz de fin de journée — Questions 1 à 4",
        ["N°", "Question", "Propositions (A / B / C)", "Point clé testé"],
        [
            [
                "Q1",
                "Comment un grand modèle de langage (LLM) produit-il sa réponse ?",
                "A) Il copie-colle un paragraphe stocké dans une base de données certifiée.\nB) Il prédit statistiquement le jeton (token) suivant le plus probable compte tenu du contexte.\nC) Il exécute uniquement des règles logiques écrites à la main par des ingénieurs.",
                "Fonctionnement probabiliste des LLM (Module 1)",
            ],
            [
                "Q2",
                "Que se passe-t-il quand on baisse la « température » d'un modèle vers 0 ?",
                "A) Le modèle devient plus déterministe, factuel et régulier (idéal pour maths/code).\nB) Le processeur du serveur chauffe moins vite.\nC) Le modèle invente davantage de métaphores poétiques et aléatoires.",
                "Paramètre de température (Module 1)",
            ],
            [
                "Q3",
                "Vous voulez réviser un examen en ayant la garantie que l'IA répond UNIQUEMENT à partir du polycopié PDF de votre professeur à UY1, avec citation du passage exact. Quel outil privilégier ?",
                "A) Un générateur d'images IA.\nB) Une conversation standard sans fichier joint.\nC) Google NotebookLM en y important le polycopié PDF.",
                "Choix de l'outil & RAG (Module 2)",
            ],
            [
                "Q4",
                "Que signifient les 7 lettres de la méthode de prompt maison R-C-O-I-C-F-E ?",
                "A) Recherche, Calcul, Ordinateur, Internet, Code, Fichier, Examen.\nB) Rôle, Contexte, Objectif, Instructions, Contraintes, Format, Exemples.\nC) Résumé, Citation, Ouverture, Introduction, Conclusion, Formule, Épilogue.",
                "Anatomie du prompt (Module 3A)",
            ],
        ],
        kicker="CLÔTURE JOUR 1 · QUIZ D'ÉVALUATION (1/2)",
        col_widths=[0.7, 4.3, 5.1, 2.2],
        size=12,
        notes=(
            "[TIMING : 16h15 – 16h20 | 5 min]\n"
            "• Faire voter la salle à main levée (ou sur feuille / formulaire) pour chaque question avant de donner la bonne réponse :\n"
            "  - Réponses exactes : Q1 = B, Q2 = A, Q3 = C, Q4 = B.\n"
            "• Féliciter la salle et passer aux questions 5 à 8."
        ),
    )

    # Slide 68 — Quiz de fin de journée (Questions 5 à 8)
    table_slide(
        prs,
        "Quiz de fin de journée — Questions 5 à 8",
        ["N°", "Question", "Propositions (A / B / C)", "Point clé testé"],
        [
            [
                "Q5",
                "Vous donnez à l'IA deux exemples de fiches botaniques formatées avant de lui demander de traiter 3 nouvelles espèces selon le même modèle. Quelle technique utilisez-vous ?",
                "A) Zero-shot prompting.\nB) Few-shot prompting.\nC) Hallucination contrôlée.",
                "Techniques de prompting (Module 3A)",
            ],
            [
                "Q6",
                "Pour résoudre un exercice de diagonalisation de matrice ou de thermodynamique en limitant au maximum les erreurs de calcul du LLM, quelle consigne est la plus efficace ?",
                "A) « Donne uniquement le résultat final sans aucune étape. »\nB) « Résous étape par étape (Step-by-step) et vérifie la cohérence finale du résultat. »\nC) « Réponds en moins de 10 mots. »",
                "Step-by-step & Auto-critique (Modules 3A/3B)",
            ],
            [
                "Q7",
                "Quelle fonctionnalité de Google Gemini permet d'enregistrer de façon permanente les instructions d'un « Tuteur Socratique » et ses fichiers de cours de référence ?",
                "A) Les Gems.\nB) Le correcteur orthographique.\nC) La corbeille Google Drive.",
                "Assistant personnalisé (Module 4)",
            ],
            [
                "Q8",
                "Dans la méthode V.É.R.I.F., que signifie la lettre « R » et la lettre « F » ?",
                "A) Réciter par cœur et Fermer l'ordinateur.\nB) Recouper avec au moins 2 sources fiables et Finaliser soi-même (responsabilité).\nC) Remplacer le cours et Falsifier les données.",
                "Esprit critique V.É.R.I.F. (Modules 1 & 5)",
            ],
        ],
        kicker="CLÔTURE JOUR 1 · QUIZ D'ÉVALUATION (2/2)",
        col_widths=[0.7, 4.3, 5.1, 2.2],
        size=12,
        notes=(
            "[TIMING : 16h20 – 16h25 | 5 min]\n"
            "• Réponses exactes : Q5 = B (Few-shot), Q6 = B (Step-by-step + vérification), Q7 = A (Gems), Q8 = B (Recouper ≥ 2 sources et Finaliser soi-même).\n"
            "• Rappeler aux étudiants de bien conserver leurs livrables du Jour 1 dans leur dossier Google Drive « SMART STUDENT 2.0 – Nom Prénom »."
        ),
    )

    # Slide 69 — Clôture J1 & Teaser Jour 2
    quote_slide(
        prs,
        "« L'intelligence artificielle ne dispense pas de comprendre.\nElle offre de nouvelles possibilités à ceux qui savent l'interroger, l'exploiter et vérifier ses résultats. »",
        "Fin du Jour 1 · Rendez-vous demain à 08h00 pour le Jour 2 : Recherche scientifique, Analyse PDF, Résolution par filière & Challenge final !",
        notes=(
            "[TIMING : 16h25 – 16h30 | 5 min — CLÔTURE DU JOUR 1]\n"
            "• Prendre les 2-3 dernières questions de la salle.\n"
            "• Faire le teaser du Jour 2 (Samedi 14 novembre dès 08h00) :\n"
            "  - Module 6 : Recherche documentaire scientifique (Deep Research, Perplexity, Elicit, Consensus, Google Scholar)\n"
            "  - Module 7 : Analyse avancée de PDF scientifiques avec NotebookLM\n"
            "  - Module 8 : Rédaction académique, rapports de TP et présentations (Canva, Gamma)\n"
            "  - Module 9 : Résolution de problèmes scientifiques par filière (Wolfram Alpha, Google Colab + Gemini)\n"
            "  - Modules 10 & 11 : Productivité & Éthique/Intégrité académique\n"
            "  - Module 12 : Le Grand Challenge SMART STUDENT 2.0 en équipes avec pitchs devant le jury et remise des attestations !\n"
            "• Demander à chaque participant d'apporter demain sur son téléphone ou sa clé au moins un article scientifique PDF ou un énoncé de TD de sa filière. Féliciter tout le monde !"
        ),
    )

    save(prs, OUT_PPTX)
    return prs


if __name__ == "__main__":
    build_deck()
