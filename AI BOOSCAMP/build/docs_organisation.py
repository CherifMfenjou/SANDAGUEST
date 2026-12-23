#!/usr/bin/env python3
"""Génération des documents d'ORGANISATION et de PILOTAGE du séminaire
« AI BOOST CAMP – SMART STUDENT 2.0 » (AEFAS, Université de Yaoundé I, CUTI, 13–14 nov. 2026).

Livrables produits :
1. livrables/01_Programme_et_Syllabus/AIBC_Syllabus_Officiel.docx + .pdf
2. livrables/01_Programme_et_Syllabus/AIBC_Programme_Horaire.docx + .pdf
3. livrables/03_Guide_Formateur/AIBC_Guide_du_Formateur.docx + .pdf
4. livrables/06_Logistique_Organisation/AIBC_Checklist_Logistique_et_Retroplanning.docx + .pdf
5. livrables/06_Logistique_Organisation/AIBC_Fiche_Emargement.xlsx
6. livrables/06_Logistique_Organisation/AIBC_Messages_Communication.docx + .pdf
7. livrables/06_Logistique_Organisation/AIBC_Modele_Attestation.pptx + .pdf
"""
import os
import sys
import subprocess

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from org_docx import *


# ===========================================================================
# DONNÉES PARTAGÉES : PROGRAMME HORAIRE AFFINÉ (JOUR 1 & JOUR 2)
# ===========================================================================
PROG_J1 = [
    ("08h00 – 08h45", "45 min", "Accueil, émargement, Wi-Fi & Module 0 : Desk d'activation Google AI Plus",
     "Vérification des inscriptions, connexion Wi-Fi CUTI, activation accompagnée de l'offre Google AI Plus (12 mois gratuits) via SheerID, création du dossier Drive portfolio.",
     "Facilitateurs & Desk Tech"),
    ("08h45 – 09h00", "15 min", "Cérémonie d'ouverture officielle",
     "Mot de bienvenue du Président de l'AEFAS, allocution de l'autorité facultaire, présentation de la vision SMART STUDENT 2.0, du règlement et du Challenge final.",
     "Président AEFAS & Coord."),
    ("09h00 – 10h15", "1 h 15", "Module 1 : Introduction à l'intelligence artificielle générative",
     "Panorama IA / ML / Deep Learning / IA générative, fonctionnement des LLM (tokens, fenêtre de contexte, probabilité), capacités multimodales et limites structurelles.",
     "Formateur principal"),
    ("10h15 – 10h30", "15 min", "Pause-café & réseautage inter-filières",
     "Rafraîchissements, assistance individuelle au desk Google AI Plus pour les retardataires.",
     "Équipe Logistique"),
    ("10h30 – 11h45", "1 h 15", "Module 2 : Prise en main des assistants IA (Écosystème Google AI Plus & comparatif)",
     "Prise en main approfondie de Gemini Pro, Gemini Live et NotebookLM, puis comparaison pratique sur une même requête scientifique avec ChatGPT, Claude et Perplexity.",
     "Formateur & Facilitateurs"),
    ("11h45 – 12h45", "1 h 00", "Module 3A : Prompt Engineering — Fondamentaux & méthode R-C-O-I-C-F-E",
     "Anatomie d'un prompt professionnel (Rôle, Contexte, Objectif, Instructions, Contraintes, Format, Exemples) et techniques fondamentales (Zero-shot, Few-shot, Role, Step-by-step).",
     "Formateur principal"),
    ("12h45 – 13h30", "45 min", "Pause déjeuner",
     "Restauration des participants et de l'équipe d'encadrement, vérification des équipements pour l'après-midi.",
     "Équipe Logistique"),
    ("13h30 – 14h15", "45 min", "Module 3B : Prompt Engineering — Techniques avancées & Atelier « Du prompt faible au prompt pro »",
     "Décomposition de problèmes complexes, prompts itératifs, auto-critique par l'IA, transformation de 3 requêtes naïves en prompts experts adaptés à chaque filière.",
     "Formateur & Facilitateurs"),
    ("14h15 – 15h30", "1 h 15", "Module 4 : L'IA comme assistant personnel d'apprentissage (Gems & NotebookLM)",
     "Conception d'un tuteur personnalisé (Gem), génération de fiches de synthèse, QCM, flashcards, résumés audio et simulations d'oraux à partir d'un cours universitaire.",
     "Formateur & Facilitateurs"),
    ("15h30 – 15h45", "15 min", "Pause détente & énergiseur",
     "Aération de la salle, micro-animation dynamique de 5 minutes pour relancer l'attention.",
     "Facilitateurs"),
    ("15h45 – 16h15", "30 min", "Module 5 : Défi pratique de fin de journée & synthèse J1",
     "Sprint individuel chronométré : résoudre une tâche académique complète en mobilisant R-C-O-I-C-F-E et déposer ses premiers livrables dans le portfolio Google Drive.",
     "Formateur & Facilitateurs"),
    ("16h15 – 16h30", "15 min", "Quiz d'évaluation J1, questions-réponses & clôture de la première journée",
     "Passage du quiz flash Jour 1, annonces pour le Jour 2, constitution préliminaire des équipes du Challenge.",
     "Coordination pédagogique"),
]

PROG_J2 = [
    ("08h00 – 08h30", "30 min", "Accueil Jour 2, émargement & Récapitulatif dynamique (Quiz flash)",
     "Installation, correction commentée des points clés du Jour 1, validation définitive des équipes interdisciplinaires du Challenge SMART STUDENT 2.0.",
     "Accueil & Formateur"),
    ("08h30 – 09h45", "1 h 15", "Module 6 : Recherche documentaire et exploration scientifique avec l'IA",
     "Méthodologie de recherche académique assistée par Gemini Deep Research, Perplexity, Elicit, Consensus et Google Scholar ; détection des références hallucinées.",
     "Formateur principal"),
    ("09h45 – 10h45", "1 h 00", "Module 7 : Analyse intelligente de documents & exploitation de PDF (NotebookLM)",
     "Constitution d'un corpus multi-sources dans NotebookLM, interrogation croisée avec citations exactes, extraction méthodologique et matrice comparative d'articles.",
     "Formateur & Facilitateurs"),
    ("10h45 – 11h00", "15 min", "Pause-café",
     "Rafraîchissements et échanges entre membres des équipes du Challenge.",
     "Équipe Logistique"),
    ("11h00 – 12h00", "1 h 00", "Module 8 : Rédaction académique & communication scientifique (Gemini, Canva, Gamma)",
     "Structuration de rapports de TP, mémoires et exposés scientifiques, amélioration stylistique, traduction via DeepL et génération de supports visuels sur Gamma et Canva.",
     "Formateur & Facilitateurs"),
    ("12h00 – 12h45", "45 min", "Pause déjeuner",
     "Pause repas et préparation des espaces de travail par filière pour l'atelier scientifique de l'après-midi.",
     "Équipe Logistique"),
    ("12h45 – 14h00", "1 h 15", "Module 9 : IA et résolution de problèmes scientifiques (Ateliers par filière)",
     "Applications dédiées aux 8 filières (Maths, Physique, Chimie, Biologie, Biochimie, Microbiologie, Géosciences, Informatique) avec Gemini Pro, Wolfram Alpha et Google Colab.",
     "Formateur & Référents filières"),
    ("14h00 – 14h45", "45 min", "Module 10 : Productivité académique & environnement SMART STUDENT 2.0",
     "Planification de semestre, organisation Google Drive (400 Go), structuration de la bibliothèque personnelle de prompts et automatisation des tâches récurrentes.",
     "Formateur principal"),
    ("14h45 – 15h30", "45 min", "Module 11 : Éthique, intégrité scientifique et méthode V.É.R.I.F.",
     "Hallucinations, biais algorithmiques, plagiat, protection des données personnelles, protocole de vérification V.É.R.I.F. et signature de la Charte d'usage responsable.",
     "Formateur & Facilitateurs"),
    ("15h30 – 16h15", "45 min", "Module 12 : Challenge SMART STUDENT 2.0 — Production en équipes",
     "Travail intensif en équipes : choix d'un problème scientifique ou académique réel, conception des prompts, production d'un livrable vérifié et préparation du pitch.",
     "Équipes & Facilitateurs"),
    ("16h15 – 17h00", "45 min", "Challenge SMART STUDENT 2.0 — Pitchs devant le jury & délibération",
     "Passages chronométrés (3 minutes de pitch + 1 minute de question par équipe), évaluation selon la grille officielle (100 points) et délibération du jury.",
     "Jury & Coordination"),
    ("17h00 – 17h30", "30 min", "Évaluation à chaud, proclamation des résultats, remise des attestations & clôture",
     "Questionnaire de satisfaction, annonce des équipes lauréates, remise solennelle des attestations, discours de clôture et photo de famille officielle.",
     "Président AEFAS & Jury"),
]


# ===========================================================================
# 1. SYLLABUS OFFICIEL AFFINÉ (AIBC_Syllabus_Officiel.docx / .pdf)
# ===========================================================================
def build_syllabus():
    d = Doc("Syllabus officiel — Programme de formation", body_size=10.2)

    d.cover(
        kicker="AEFAS · Faculté des Sciences · Université de Yaoundé I",
        title="SYLLABUS OFFICIEL DU SÉMINAIRE DE FORMATION",
        subtitle="Prompt Engineering & Intelligence Artificielle Générative : réinventer l'apprentissage et décupler la productivité académique",
        meta=[
            ("Intitulé officiel", "**AI BOOST CAMP — L'Intelligence Artificielle pour Tous ! (Édition SMART STUDENT 2.0)**"),
            ("Organisateur", "Association des Étudiants de la Faculté des Sciences (AEFAS) & ses clubs académiques — Université de Yaoundé I"),
            ("Dates et horaires", "**Vendredi 13 et samedi 14 novembre 2026** · 08h00 – 16h30 (J1) / 08h00 – 17h30 (J2) · **16 heures** au total"),
            ("Lieu", "**CUTI** (Centre Universitaire des Technologies de l'Information), Campus de Ngoa-Ekellé, Université de Yaoundé I"),
            ("Public cible", "Étudiants de Licence (L1, L2, L3) et Master (M1, M2) de toutes les filières de la Faculté des Sciences"),
            ("Filières concernées", "Mathématiques, Physique, Chimie, Biologie Animale, Biologie Végétale, Biochimie, Microbiologie, Sciences de la Terre / Géosciences, Informatique"),
            ("Approche pédagogique", "**30 % théorie – 70 % pratique guidée** · Démonstrations en direct, ateliers par filière, Challenge en équipe"),
            ("Écosystème principal", "**Google AI Plus pour les étudiants** (Gemini Pro, Deep Research, Gemini Live, Gems, NotebookLM étendu, 400 Go Google One) + outils complémentaires"),
            ("Prérequis", "Aucun prérequis en programmation. Disposer d'un smartphone ou ordinateur et d'un compte Google personnel."),
            ("Contact officiel", "Secrétariat AEFAS : **657 09 73 69** · Coordination pédagogique : **[À COMPLÉTER : e-mail / contact]**"),
        ]
    )

    # I. PRÉSENTATION GÉNÉRALE ET CONTEXTE
    d.h1("I. Présentation générale et justification académique")
    d.para(
        "L'intelligence artificielle générative transforme en profondeur les méthodes d'apprentissage universitaire, "
        "de recherche documentaire, d'analyse scientifique et de production académique. Aujourd'hui, un étudiant de la "
        "Faculté des Sciences dispose, depuis un simple navigateur web ou un smartphone, d'assistants capables de "
        "vulgariser un théorème abstrait, d'interroger simultanément des dizaines d'articles scientifiques en PDF, "
        "de générer des quiz d'entraînement personnalisés, d'assister la résolution d'équations ou de déboguer un script d'analyse de données.",
        align="justify"
    )
    d.para(
        "Toutefois, un constat s'impose sur les campus : la majorité des étudiants utilisent ces outils de manière "
        "superficielle, en posant des questions vagues et en recopiant passivement des réponses parfois entachées "
        "d'erreurs factuelles ou de références inventées (« hallucinations »). Or, la valeur ajoutée de l'IA dépend "
        "directement de trois compétences méthodologiques : **savoir formuler une instruction structurée (Prompt Engineering)**, "
        "**savoir choisir l'outil adapté à la tâche scientifique visée**, et **savoir vérifier rigoureusement les résultats produits**.",
        align="justify"
    )
    d.para(
        "Porté par l'**Association des Étudiants de la Faculté des Sciences (AEFAS)** et ses clubs académiques, le séminaire "
        "**AI BOOST CAMP — SMART STUDENT 2.0** a été conçu pour démocratiser l'usage méthodique, critique, productif "
        "et éthique de l'IA auprès des étudiants de toutes les filières scientifiques de l'Université de Yaoundé I, "
        "sans exiger de bagage préalable en informatique.",
        align="justify"
    )

    d.box(
        "Correction des incohérences de l'esquisse initiale (Note de révision pédagogique)",
        [
            "• **Intégration d'un Module 0 (Onboarding technique, 45 min)** dès 08h00 le Jour 1 afin d'absorber la création de comptes, la connexion Wi-Fi et l'activation de l'offre Google AI Plus sans amputer le temps pédagogique du Module 1.",
            "• **Priorisation de l'écosystème Google AI Plus** comme colonne vertébrale technique (Gemini, NotebookLM, Gems, Deep Research, 400 Go Drive), complété par ChatGPT, Claude, Perplexity, Wolfram Alpha et Colab.",
            "• **Scission du Module 3 (Prompt Engineering, 1 h 45)** en deux séquences digestes : **Module 3A (1 h, fondamentaux R-C-O-I-C-F-E)** avant le déjeuner et **Module 3B (45 min, techniques avancées et atelier)** à la reprise de 13h30.",
            "• **Ajout d'une pause l'après-midi du Jour 1 (15h30–15h45)** et **extension du Challenge final du Jour 2 (1 h 30 au total : 45 min de production + 45 min de pitchs et délibération)** pour garantir la faisabilité réelle des passages devant le jury.",
            "• **Formalisation de deux cadres méthodologiques maison** servant de fil conducteur sur les deux jours : la grille de prompt **R-C-O-I-C-F-E** et le protocole d'esprit critique **V.É.R.I.F.**"
        ],
        bg=GOLD_L, border=GOLD, title_color=NAVY, size=9.5
    )

    # II. OBJECTIF GÉNÉRAL ET OBJECTIFS SPÉCIFIQUES MESURABLES
    d.h1("II. Objectif général et objectifs pédagogiques mesurables")
    d.para(
        "**Objectif général :** Rendre chaque étudiant participant capable de mobiliser de façon autonome, structurée, "
        "critique et éthique les outils d'intelligence artificielle générative — en particulier l'écosystème Google AI Plus "
        "et les moteurs d'analyse scientifique — pour accélérer sa compréhension des cours, fiabiliser ses recherches "
        "documentaires, résoudre des problèmes propres à sa filière et produire des livrables académiques de niveau professionnel.",
        align="justify"
    )
    d.h2("Objectifs spécifiques (formulés en verbes d'action mesurables — Taxonomie de Bloom)")
    d.para("À l'issue des deux journées de formation, chaque participant sera capable de :")
    d.numbered([
        "**Distinguer** précisément l'intelligence artificielle symbolique, le Machine Learning, le Deep Learning et l'IA générative, et **expliquer** le mécanisme de génération par prédiction de tokens d'un grand modèle de langage (LLM).",
        "**Activer et configurer** son environnement **Google AI Plus pour étudiants** (ou son équivalent gratuit en Plan B) ainsi que son espace portfolio structuré sur Google Drive.",
        "**Comparer et sélectionner** l'assistant IA pertinent (**Gemini, NotebookLM, ChatGPT, Claude, Perplexity, Elicit, Consensus, Wolfram Alpha, Google Colab**) en fonction de la nature exacte de la tâche académique à accomplir.",
        "**Construire** des prompts complexes et reproductibles en appliquant systématiquement les 7 composantes de la méthode **R-C-O-I-C-F-E** (Rôle, Contexte, Objectif, Instructions, Contraintes, Format, Exemples).",
        "**Appliquer** les techniques de prompting avancées (Zero-shot, Few-shot, raisonnement étape par étape / Chain-of-Thought, décomposition en sous-tâches, itération critique) sur des sujets de sa filière.",
        "**Concevoir et paramétrer** un assistant pédagogique personnalisé (**Gem** dans Gemini ou cahier **NotebookLM**) capable de générer des fiches de révision, des QCM, des flashcards et des simulations d'interrogations orales à partir d'un support de cours officiel.",
        "**Conduire** une recherche documentaire scientifique assistée par l'IA (Deep Research, Perplexity, Elicit, Consensus, Google Scholar) pour **formuler** une problématique et **constituer** une bibliographie préliminaire dont 100 % des références sont vérifiées.",
        "**Analyser et croiser** un corpus de documents scientifiques en PDF dans **NotebookLM** afin d'en **extraire** les hypothèses, méthodologies, résultats chiffrés et limites sous forme de synthèse référencée.",
        "**Structurer, rédiger et mettre en forme** un document universitaire (rapport de TP, synthèse, mémoire) et un support de soutenance visuelle (via **Gemini, Gamma ou Canva**) respectant les standards académiques.",
        "**Mobiliser** l'IA comme co-pilote de résolution de problèmes scientifiques (démonstrations mathématiques, bilans physiques, équations chimiques, processus biologiques, données géoscientifiques ou scripts Python sur **Google Colab**) tout en vérifiant les calculs et unités.",
        "**Organiser** son système de productivité personnelle **SMART STUDENT 2.0** (planification semestrielle, gestion documentaire, bibliothèque d'au moins 10 prompts réutilisables).",
        "**Débusquer** les hallucinations, les biais et les erreurs de raisonnement d'un modèle en appliquant le protocole en 5 étapes **V.É.R.I.F.**, et **respecter** les règles d'intégrité académique et de confidentialité des données.",
    ])

    # III. DISPOSITIF PHARE : GOOGLE AI PLUS POUR LES ÉTUDIANTS
    d.h1("III. Dispositif phare : Offre Google AI Plus pour les étudiants", page_break=True)
    d.para(
        "Le séminaire **AI BOOST CAMP — SMART STUDENT 2.0** place l'écosystème **Google AI Plus** au cœur des travaux "
        "pratiques. Google propose aux étudiants de l'enseignement supérieur une offre exceptionnelle donnant accès "
        "gratuitement pendant **12 mois** aux fonctionnalités avancées de son écosystème d'intelligence artificielle et de stockage cloud.",
        align="justify"
    )
    d.table(
        ["Volet du dispositif", "Détails opérationnels et consignes pour le séminaire"],
        [
            ("Liens officiels d'accès",
             "• Page dédiée : **https://one.google.com/ai-student?g1_landing_page=75**\n"
             "• Accès alternatif : **https://gemini.google.com/students**"),
            ("Avantages inclus\n(selon l'offre en vigueur)",
             "• **Gemini avancé (modèles Pro)** avec plafonds d'utilisation étendus et fenêtre de contexte large.\n"
             "• **Gemini Deep Research** : agent d'exploration documentaire approfondie générant des rapports sourcés.\n"
             "• **Gemini Live** : interaction vocale fluide et analyse par caméra en temps réel pour réviser à l'oral.\n"
             "• **Gems** : création d'assistants IA personnalisés mémorisant le programme et le niveau de l'étudiant.\n"
             "• **NotebookLM étendu** : quotas élargis de carnets et de sources, guides d'étude, quiz, flashcards, résumés audio (« Audio Overviews ») et cartes mentales.\n"
             "• **Intégration Workspace** : Gemini directement dans Google Docs, Gmail, Slides et Drive (selon disponibilité).\n"
             "• **400 Go de stockage cloud Google One** partagés entre Google Drive, Gmail et Google Photos."),
            ("Conditions d'éligibilité\n(à vérifier le jour J)",
             "• Être **étudiant régulièrement inscrit** dans un établissement d'enseignement supérieur (le Cameroun et l'Université de Yaoundé I sont éligibles).\n"
             "• Être âgé de **18 ans ou plus**.\n"
             "• Utiliser un **compte Google personnel** (`@gmail.com`) — ne pas utiliser une adresse institutionnelle bridée.\n"
             "• Valider son statut étudiant via la plateforme **SheerID** en téléversant une preuve lisible (carte d'étudiant UY1, certificat de scolarité ou reçu d'inscription de l'année en cours).\n"
             "• **Moyen de paiement** : une carte bancaire ou virtuelle (ex. carte prépayée/virtuelle) peut être demandée pour valider l'abonnement à 0 XAF/0 USD pendant 12 mois."),
            ("Précaution importante\n(Renouvellement)",
             "• Aucun débit n'est effectué durant les 12 mois gratuits. Toutefois, les formateurs rappellent systématiquement aux étudiants d'**inscrire un rappel pour désactiver le renouvellement automatique** dans Google One avant l'échéance des 12 mois s'ils ne souhaitent pas être facturés l'année suivante."),
            ("Stratégie d'activation\nen 2 temps",
             "1. **En amont (J-2 et J-1)** : diffusion sur WhatsApp du *Guide d'activation Google AI Plus* pour que le maximum de participants activent leur offre depuis chez eux.\n"
             "2. **Sur place (Jour 1, 08h00–08h45 — Module 0)** : mise en place d'un **Desk d'activation Google AI Plus** animé par les facilitateurs pour accompagner la prise en photo des justificatifs SheerID."),
            ("Plan B garanti\n(Zéro exclusion)",
             "Si l'activation Google AI Plus d'un étudiant est en attente de vérification SheerID ou bloquée faute de moyen de paiement :\n"
             "• L'étudiant utilise immédiatement les **versions gratuites standard de Gemini (`gemini.google.com`) et de NotebookLM (`notebooklm.google.com`)** avec son compte Gmail.\n"
             "• **100 % des ateliers du séminaire ont été calibrés pour rester intégralement réalisables sur la version gratuite.**"),
        ],
        widths=[4.4, 13.4], size=9.3
    )

    # IV. OUTILS ET ENVIRONNEMENTS DE TRAVAIL RÉORGANISÉS
    d.h1("IV. Cartographie des outils et environnements de travail")
    d.para(
        "Conformément à l'orientation pédagogique du camp, les outils sont structurés en **trois cercles complémentaires** : "
        "(1) l'écosystème principal **Google AI Plus** utilisé par tous comme socle commun, (2) les **grands assistants "
        "conversationnels et moteurs de recherche IA** étudiés en comparaison, et (3) les **outils spécialisés** par tâche académique ou scientifique."
    )
    d.table(
        ["Catégorie", "Outil / Plateforme", "Usage principal dans le parcours SMART STUDENT 2.0", "Accès en formation"],
        [
            ("1. Écosystème principal\nGoogle AI Plus",
             "**Google Gemini**\n(gemini.google.com)",
             "Assistant multimodal principal : explication de cours, génération structurée, analyse d'images/schémas, raisonnement scientifique et création de **Gems** (tuteurs sur mesure).",
             "Google AI Plus (12 mois offerts) ou version gratuite"),
            ("1. Écosystème principal\nGoogle AI Plus",
             "**NotebookLM**\n(notebooklm.google.com)",
             "Cerveau documentaire ancré sur les sources de l'étudiant : interrogation de PDF/cours avec citations exactes, guides d'étude, flashcards, quiz et résumés audio.",
             "Google AI Plus (quotas étendus) ou version gratuite"),
            ("1. Écosystème principal\nGoogle AI Plus",
             "**Gemini Deep Research & Gemini Live**",
             "Exploration documentaire approfondie multi-sources (Deep Research) et révision interactive à la voix ou par caméra sur smartphone (Gemini Live).",
             "Inclus dans Google AI Plus / app mobile Gemini"),
            ("1. Écosystème principal\nGoogle AI Plus",
             "**Google Drive & Docs**\n(400 Go Google One)",
             "Hébergement et structuration du **Portfolio SMART STUDENT 2.0**, rédaction collaborative et sauvegarde cloud des travaux.",
             "Compte Google (15 Go gratuit / 400 Go AI Plus)"),
            ("2. Assistants & moteurs comparatifs",
             "**ChatGPT** (OpenAI)\n(chatgpt.com)",
             "Assistant polyvalent de référence : comparaison des réponses, reformulation, structuration logique et résolution pas à pas.",
             "Version gratuite"),
            ("2. Assistants & moteurs comparatifs",
             "**Claude** (Anthropic)\n(claude.ai)",
             "Excellence rédactionnelle, finesse d'analyse de textes longs, rigueur argumentative et synthèse critique.",
             "Version gratuite"),
            ("2. Assistants & moteurs comparatifs",
             "**Perplexity AI**\n(perplexity.ai)",
             "Moteur de réponse sourcé en temps réel : exploration d'un sujet scientifique avec liens cliquables vers les sources web et académiques.",
             "Version gratuite"),
            ("3. Outils scientifiques & productivité",
             "**Elicit, Consensus & Google Scholar**",
             "Exploration de la littérature scientifique évaluée par les pairs (articles, revues, extraction de résultats empiriques, vérification de DOI/auteurs).",
             "Versions gratuites"),
            ("3. Outils scientifiques & productivité",
             "**Wolfram Alpha & Google Colab**",
             "Calcul formel et symbolique, vérification d'intégrales/équations différentielles (Wolfram) et exécution de scripts Python/analyse de données dans le navigateur (Colab).",
             "Gratuit (Colab lié au compte Google)"),
            ("3. Outils scientifiques & productivité",
             "**Gamma, Canva, DeepL & Copilot**",
             "Génération rapide de diaporamas d'exposés (Gamma), création graphique (Canva), traduction scientifique de haute précision (DeepL) et productivité (Copilot).",
             "Versions freemium / gratuites"),
        ],
        widths=[3.2, 3.6, 7.6, 3.4], size=9.0
    )

    # V. MÉTHODES FIL ROUGE : R-C-O-I-C-F-E & V.É.R.I.F.
    d.h1("V. Cadres méthodologiques propriétaires du séminaire", page_break=True)
    d.para(
        "Pour éviter que les participants ne repartent avec de simples « recettes éphémères », la formation ancre "
        "deux méthodes mnémotechniques opérationnelles qui seront mobilisées dans l'ensemble des ateliers et évaluées lors du Challenge final."
    )
    d.h2("5.1. La méthode R-C-O-I-C-F-E : anatomie d'un prompt professionnel")
    d.table(
        ["Lettre", "Composante", "Question directrice à se poser", "Exemple appliqué (Faculté des Sciences UY1)"],
        [
            ("R", "**Rôle**", "Quelle expertise et quelle posture pédagogique l'IA doit-elle adopter ?",
             "« Agis comme un professeur de biochimie métabolique à l'Université de Yaoundé I, pédagogue et rigoureux. »"),
            ("C", "**Contexte**", "Qui suis-je, dans quelle filière/niveau, et sur quel matériau porte le travail ?",
             "« Je suis étudiant en Licence 2 de Biochimie et je prépare mon examen sur la glycolyse et le cycle de Krebs. »"),
            ("O", "**Objectif**", "Quel est le résultat final précis et mesurable que je veux obtenir ?",
             "« Construis une fiche de révision complète comparant le bilan énergétique aérobie et anaérobie du glucose. »"),
            ("I", "**Instructions**", "Quelles sont les étapes exactes que l'IA doit exécuter dans l'ordre ?",
             "« 1) Rappelle les réactions clés ; 2) Détaille le bilan en ATP, NADH et FADH2 ; 3) Propose 3 exercices gradués avec corrigés. »"),
            ("C", "**Contraintes**", "Quelles limites imposer (longueur, niveau, interdictions, rigueur) ?",
             "« N'invente aucune valeur numérique, signale les conventions utilisées (2,5 ou 3 ATP/NADH) et reste sous 600 mots. »"),
            ("F", "**Format**", "Sous quelle forme visuelle ou structurelle la réponse doit-elle être livrée ?",
             "« Présente le comparatif sous forme de tableau Markdown suivi d'une liste numérotée pour les exercices. »"),
            ("E", "**Exemples**", "Quel modèle de style ou d'entrée/sortie puis-je fournir (Few-shot) ?",
             "« Inspire-toi de ce format d'exercice : [Énoncé court] -> [Indice méthodologique] -> [Résolution détaillée]. »"),
        ],
        widths=[1.3, 2.7, 5.8, 8.0], size=9.0, align_center_cols=(0,)
    )

    d.h2("5.2. Le protocole V.É.R.I.F. : esprit critique et contrôle qualité scientifique")
    d.table(
        ["Étape", "Action critique", "Application concrète par l'étudiant"],
        [
            ("V", "**Vérifier les sources et références**",
             "Ne jamais citer un article, un auteur, une loi ou un DOI généré par un LLM sans avoir vérifié son existence réelle dans Google Scholar, PubMed ou le support de cours officiel."),
            ("É", "**Évaluer la cohérence scientifique**",
             "Contrôler systématiquement l'homogénéité des unités (analyse dimensionnelle), les ordres de grandeur physiques/chimiques et la validité logique de chaque étape d'une démonstration."),
            ("R", "**Recouper avec au moins 2 sources**",
             "Confronter la réponse obtenue avec (a) le polycopié de l'enseignant ou un manuel de référence, et (b) un second outil indépendant (ex. NotebookLM ancré sur le PDF du cours ou Wolfram Alpha)."),
            ("I", "**Identifier les biais et hallucinations**",
             "Repérer les affirmations péremptoires non démontrées, les confusions entre corrélation et causalité, les généralisations abusives ou les omissions d'hypothèses restrictives."),
            ("F", "**Finaliser et assumer soi-même**",
             "Réécrire, adapter avec ses propres mots et être capable d'expliquer et de défendre oralement chaque ligne, formule ou code intégré dans son travail académique."),
        ],
        widths=[1.3, 4.7, 11.8], size=9.2, align_center_cols=(0,)
    )

    # VI. PROGRAMME DÉTAILLÉ DES MODULES (0 à 12)
    d.h1("VI. Programme détaillé des modules (Jour 1 et Jour 2)", page_break=True)
    d.banner("JOUR 1 — VENDREDI 13 NOVEMBRE 2026 : COMPRENDRE L'IA ET MAÎTRISER LE PROMPT ENGINEERING",
             bg=NAVY, fg=GOLD, size=11.5,
             sub="Fil conducteur : Configurer son environnement, comprendre les modèles génératifs et maîtriser la communication structurée avec l'IA.")

    modules_j1 = [
        ("MODULE 0 — Onboarding technique & activation Google AI Plus (08h00 – 08h45 · 45 min)",
         [
             "**0.1. Accueil, émargement et connexion réseau :** Pointage sur les listes d'émargement par filière, connexion au Wi-Fi du CUTI ou partage de connexion de secours, attribution des postes fixes.",
             "**0.2. Desk d'activation Google AI Plus :** Accompagnement pas à pas sur `one.google.com/ai-student` avec un compte Gmail personnel, prise de vue nette de la carte d'étudiant / certificat de scolarité UY1 pour la vérification **SheerID**.",
             "**0.3. Déploiement du Plan B immédiat :** Bascule sans perte de temps sur Gemini et NotebookLM gratuits pour les étudiants dont la validation SheerID est en attente.",
             "**0.4. Création du Portfolio :** Création dans Google Drive du dossier `SMART STUDENT 2.0 – [Nom Prénom – Filière]` structuré en 6 sous-dossiers.",
             "**Livrable attendu :** Environnement Gemini + NotebookLM opérationnel et dossier Drive créé avant 08h45."
         ]),
        ("CÉRÉMONIE D'OUVERTURE (08h45 – 09h00 · 15 min)",
         [
             "Allocution de bienvenue du Président de l'AEFAS et du représentant de la Faculté des Sciences / du CUTI.",
             "Présentation de l'architecture des deux journées, des règles de fonctionnement (ponctualité, 70 % de pratique, entraide) et des modalités du **Challenge SMART STUDENT 2.0**."
         ]),
        ("MODULE 1 — Introduction à l'intelligence artificielle générative (09h00 – 10h15 · 1 h 15)",
         [
             "**1.1. De l'IA symbolique à l'IA générative :** Définition et repères historiques ; distinction claire entre IA symbolique (règles explicites), Machine Learning (apprentissage statistique sur données), Deep Learning (réseaux de neurones profonds) et IA générative ; intelligence artificielle vs intelligence humaine augmentée.",
             "**1.2. Comment fonctionne un grand modèle de langage (LLM) :** Données d'entraînement, découpage en *tokens*, fenêtre de contexte, mécanisme d'attention et prédiction probabiliste du token suivant (pourquoi l'IA ne « sait » pas mais « calcule la suite la plus vraisemblable »).",
             "**1.3. Panorama multimodal et limites intrinsèques :** Texte, image, audio, vidéo, code et raisonnement ; phénomène d'hallucination, coupure de connaissances, biais et consommation énergétique.",
             "**Travaux pratiques :** Test comparatif d'une question scientifique piège pour observer en direct la différence entre une réponse fluide et une réponse scientifiquement exacte.",
             "**Livrable attendu :** Fiche synthétique « Ce que l'IA fait très bien / Ce qu'il faut toujours vérifier »."
         ]),
        ("MODULE 2 — Prise en main des principaux assistants IA (10h30 – 11h45 · 1 h 15)",
         [
             "**2.1. Maîtriser l'écosystème Google AI Plus :** Interface de **Gemini** (choix du modèle, importation d'images/PDF, export vers Google Docs), découverte de **Gemini Live** sur mobile et premier carnet dans **NotebookLM**.",
             "**2.2. Découverte comparative des grands assistants :** Prise en main de **ChatGPT** (raisonnement et polyvalence), **Claude** (analyse approfondie et qualité de plume sur longs textes) et **Perplexity** (recherche web sourcée en temps réel).",
             "**2.3. Matrice de choix d'outil :** Quel outil ouvrir selon qu'on veut comprendre un cours, chercher des sources récentes, analyser un PDF de 50 pages ou rédiger un rapport.",
             "**Travaux pratiques :** Soumettre exactement la même question issue de sa filière à **trois assistants différents** (ex. Gemini, Claude/ChatGPT, Perplexity) et remplir une grille comparative (précision, sources, clarté pédagogique).",
             "**Livrable attendu :** Grille de comparaison de 3 assistants enregistrée dans le Portfolio."
         ]),
        ("MODULE 3A — Prompt Engineering : Fondamentaux & méthode R-C-O-I-C-F-E (11h45 – 12h45 · 1 h 00)",
         [
             "**3A.1. Pourquoi la qualité de l'entrée détermine la qualité de la sortie :** Mécanisme de conditionnement du modèle ; les 5 erreurs classiques des étudiants (prompts trop courts, absence de niveau d'études, tâches multiples confondues, format non spécifié, absence de contraintes).",
             "**3A.2. Décodage complet de la grille R-C-O-I-C-F-E :** Étude détaillée des 7 briques (Rôle, Contexte, Objectif, Instructions, Contraintes, Format, Exemples) avec démonstrations en direct.",
             "**3A.3. Les techniques fondamentales de prompting :** *Zero-shot*, *Few-shot* (apprentissage par l'exemple), *Role prompting*, *Step-by-step / Chain-of-Thought* (forcer le raisonnement explicite avant le résultat).",
             "**Livrable attendu :** 3 premiers prompts structurés selon la trame R-C-O-I-C-F-E."
         ]),
        ("MODULE 3B — Prompt Engineering : Techniques avancées & Atelier pratique (13h30 – 14h15 · 45 min)",
         [
             "**3B.1. Techniques avancées :** Décomposition d'un problème complexe en chaîne de prompts (*Prompt Chaining*), *Comparative prompting*, *Constraint-based prompting*, auto-critique (*Self-Refinement* : demander à l'IA de critiquer puis d'améliorer sa propre réponse) et méta-prompting (demander à l'IA de poser des questions de clarification avant de répondre).",
             "**3B.2. Atelier intensif « Du prompt faible au prompt professionnel » :** Transformation guidée de 3 requêtes naïves de sa filière (ex. « Explique-moi les probabilités », « Aide-moi en chimie organique », « Résume la génétique ») en prompts experts complets.",
             "**Livrable attendu :** Début de la bibliothèque personnelle de prompts (au moins 5 prompts testés et validés)."
         ]),
        ("MODULE 4 — L'IA comme assistant personnel d'apprentissage (14h15 – 15h30 · 1 h 15)",
         [
             "**4.1. Comprendre un cours difficile sans tricher :** Utiliser l'IA en mode socratique (apprentissage guidé), demander des analogies graduées (niveau lycée → L1 → L3), identifier les prérequis manquants d'un chapitre.",
             "**4.2. Réviser avec les sciences cognitives (rappel actif & répétition espacée) :** Génération automatique de fiches de synthèse structurées, de banques de QCM avec justifications des distracteurs, de flashcards recto-verso et simulation d'examen oral avec Gemini Live.",
             "**4.3. Construire son tuteur personnalisé (Gem & NotebookLM) :** Paramétrer les instructions système d'un **Gem** dédié à une Unité d'Enseignement (UE) et générer un guide d'étude + résumé audio dans NotebookLM.",
             "**Atelier pratique :** À partir d'un chapitre réel de son programme UY1, chaque participant génère (1) une fiche de révision d'une page, (2) 10 questions de révision graduées, (3) 5 exercices progressifs corrigés et (4) un mini-test d'autoévaluation.",
             "**Livrable attendu :** Kit complet de révision d'un chapitre universitaire déposé dans le Portfolio."
         ]),
        ("MODULE 5 — Synthèse et défi pratique de fin de journée + Quiz J1 (15h45 – 16h30 · 45 min)",
         [
             "**5.1. Défi chronométré (30 min) :** Résoudre individuellement un cas pratique académique en mobilisant un prompt R-C-O-I-C-F-E complet et un assistant au choix, puis faire valider son dossier Drive par un facilitateur.",
             "**5.2. Quiz d'évaluation des acquis du Jour 1 & clôture (15 min) :** Passage du quiz individuel J1 (10 questions), débriefing collectif et annonces pour la deuxième journée."
         ]),
    ]
    for title, pts in modules_j1:
        d.h2(title)
        d.bullets(pts, size=9.6)

    d.page_break()
    d.banner("JOUR 2 — SAMEDI 14 NOVEMBRE 2026 : PRODUCTIVITÉ, RECHERCHE ET APPLICATIONS SCIENTIFIQUES",
             bg=PURPLE, fg=WHITE, size=11.5,
             sub="Fil conducteur : Rechercher des sources fiables, analyser des publications, résoudre des problèmes par filière et relever le Challenge final.")

    modules_j2 = [
        ("ACCUEIL JOUR 2 & RÉCAPITULATIF DYNAMIQUE (08h00 – 08h30 · 30 min)",
         [
             "Émargement Jour 2, retour flash sur les meilleures productions de la veille, rappel des règles de vérification et constitution officielle des équipes du Challenge SMART STUDENT 2.0 (4 à 5 étudiants par équipe)."
         ]),
        ("MODULE 6 — Recherche documentaire et exploration scientifique avec l'IA (08h30 – 09h45 · 1 h 15)",
         [
             "**6.1. Méthodologie de la recherche documentaire universitaire :** Passer d'un thème vague à une question de recherche précise ; formuler des équations de mots-clés en français et en anglais scientifique.",
             "**6.2. Exploiter Gemini Deep Research, Perplexity, Elicit, Consensus et Google Scholar :** Explorer l'état de l'art, repérer les articles fondateurs et les revues de synthèse, extraire les méthodologies et comparer les conclusions d'études empiriques.",
             "**6.3. Le piège majeur des bibliographies hallucinées :** Pourquoi un LLM génère de faux titres plausibles avec de vrais noms de chercheurs ; application stricte du protocole **V.É.R.I.F.** (vérification croisée systématique sur Google Scholar / Crossref / PubMed).",
             "**Atelier pratique :** Sur un sujet de recherche de sa filière, formuler une problématique, identifier 5 articles scientifiques réels et produire une note de synthèse bibliographique vérifiée.",
             "**Livrable attendu :** Mini-revue bibliographique sourcée et vérifiée (5 références authentifiées)."
         ]),
        ("MODULE 7 — Analyse intelligente de documents et exploitation des PDF (09h45 – 10h45 · 1 h 00)",
         [
             "**7.1. Maîtriser NotebookLM pour l'analyse de corpus :** Importer simultanément polycopiés de cours, articles scientifiques en anglais et rapports techniques ; interroger le corpus en exigeant des citations cliquables renvoyant aux passages exacts.",
             "**7.2. Techniques avancées de lecture critique assistée :** Extraire automatiquement Problématique / Matériel & Méthodes / Résultats principaux / Limites méthodologiques d'un article scientifique ; construire une matrice comparative entre deux ou trois publications.",
             "**Atelier pratique :** Analyser un article ou support PDF de sa discipline et produire (1) un résumé exécutif structuré, (2) un glossaire des concepts clés, (3) 5 questions critiques pour interroger l'auteur et (4) la liste des points vérifiés dans le texte original.",
             "**Livrable attendu :** Fiche d'analyse critique d'un PDF scientifique enregistrée dans le Portfolio."
         ]),
        ("MODULE 8 — Rédaction académique et communication scientifique (11h00 – 12h00 · 1 h 00)",
         [
             "**8.1. L'IA comme éditeur et structurateur (et non comme auteur fantôme) :** Bâtir le plan détaillé d'un rapport de travaux pratiques (Introduction, Protocole, Résultats, Discussion, Conclusion), d'un compte rendu ou d'un mémoire ; améliorer la clarté syntaxique, le registre académique et traduire des résumés (*Abstracts*) avec **DeepL** et **Gemini/Claude**.",
             "**8.2. Conception rapide de présentations scientifiques impactantes :** Transformer un plan validé en support visuel structuré grâce à **Gamma** et **Canva** ; règles de lisibilité d'une diapositive scientifique (1 idée par slide, schémas explicites) et préparation aux questions du jury.",
             "**Atelier pratique :** Concevoir le plan détaillé, le résumé scientifique et l'ossature d'une présentation de 5 diapositives sur un sujet académique.",
             "**Livrable attendu :** Support de présentation (ou plan structuré de 5 slides + abstract) dans le Portfolio."
         ]),
        ("MODULE 9 — IA et résolution de problèmes scientifiques par filière (12h45 – 14h00 · 1 h 15)",
         [
             "**9.1. Mathématiques :** Explication intuitive de théorèmes, résolution pas à pas avec justification des théorèmes utilisés, détection de failles dans une démonstration, vérification formelle sur **Wolfram Alpha**.",
             "**9.2. Physique :** Analyse physique d'un système, vérification de l'homogénéité dimensionnelle, résolution littérale avant application numérique, interprétation physique des cas limites et des incertitudes de mesure.",
             "**9.3. Chimie & Biochimie :** Équilibrage d'équations rédox/organiques, explication des mécanismes réactionnels, calculs stœchiométriques et de pH/concentrations, analyse de voies métaboliques et cinétique enzymatique.",
             "**9.4. Biologie (Animale, Végétale) & Microbiologie :** Analyse de cycles biologiques, génétique formelle et moléculaire, écologie quantitative, interprétation de résultats d'antibiogrammes ou de protocoles expérimentaux.",
             "**9.5. Géosciences (Sciences de la Terre) :** Analyse de processus géodynamiques, stratigraphie, géophysique, interprétation de coupes et de données environnementales/hydrogéologiques.",
             "**9.6. Informatique & Sciences des données :** Explication et débogage de code (Python, C, SQL), complexité algorithmique, génération commentée de graphiques et initiation à l'analyse de données dans **Google Colab** avec Gemini intégré.",
             "**Atelier interdisciplinaire par filière :** Chaque groupe de filière traite un exercice universitaire complet en 6 étapes : (1) compréhension de l'énoncé, (2) identification des lois/théorèmes, (3) prompt de résolution guidée, (4) vérification indépendante des calculs/unités, (5) critique des limites de la réponse IA, (6) rédaction de la solution finale.",
             "**Livrable attendu :** Fiche de résolution commentée et vérifiée d'un problème scientifique de sa filière."
         ]),
        ("MODULE 10 — Productivité académique & environnement SMART STUDENT 2.0 (14h00 – 14h45 · 45 min)",
         [
             "**10.1. Planification intelligente :** Générer un rétroplanning de révision semestriel réaliste tenant compte des coefficients d'UE, des emplois du temps et de la charge de travail personnelle.",
             "**10.2. Automatisation et organisation :** Structurer ses 400 Go Google Drive, créer des modèles de prise de notes, des tableaux de suivi de lecture et finaliser sa **Bibliothèque personnelle de 10 prompts réutilisables**.",
             "**Livrable attendu :** Planning hebdomadaire personnalisé + Bibliothèque de ≥ 10 prompts finalisée."
         ]),
        ("MODULE 11 — Éthique, limites et utilisation responsable de l'IA (14h45 – 15h30 · 45 min)",
         [
             "**11.1. Limites techniques et cognitives :** Hallucinations factuelles et bibliographiques, biais algorithmiques, sycophantie (tendance de l'IA à donner raison à l'utilisateur même quand il se trompe) et risque d'atrophie cognitive par dépendance.",
             "**11.2. Intégrité académique et confidentialité :** Distinction nette entre assistance méthodologique légitime et fraude/plagiat ; transparence envers les enseignants ; interdiction de téléverser des données personnelles ou confidentielles non anonymisées.",
             "**11.3. Atelier « Chasse aux hallucinations » :** Audit critique d'une réponse IA volontairement truffée d'erreurs subtiles (calcul faux, référence inventée, confusion conceptuelle) à l'aide de la grille **V.É.R.I.F.**",
             "**Livrable attendu :** Charte personnelle d'usage responsable complétée et engagée."
         ]),
        ("MODULE 12 — Challenge final SMART STUDENT 2.0 & Pitchs (15h30 – 17h00 · 1 h 30)",
         [
             "**12.1. Phase 1 — Production intensive en équipes (15h30 – 16h15 · 45 min) :** En équipes de 4 à 5 étudiants, sélection d'un défi académique ou scientifique concret, conception d'une chaîne de prompts R-C-O-I-C-F-E, mobilisation d'au moins 2 outils (dont l'écosystème Google AI Plus), application du contrôle V.É.R.I.F. et production d'un livrable finalisé.",
             "**12.2. Phase 2 — Pitchs devant le jury & délibération (16h15 – 17h00 · 45 min) :** Présentation orale rythmée (3 minutes de pitch + 1 minute de questions du jury par équipe) mettant en évidence le problème, les prompts utilisés, le livrable et la preuve de vérification scientifique."
         ]),
        ("CLÔTURE, ÉVALUATION À CHAUD & REMISE DES ATTESTATIONS (17h00 – 17h30 · 30 min)",
         [
             "Remplissage du questionnaire de satisfaction, proclamation du palmarès du Challenge SMART STUDENT 2.0, remise officielle des attestations de participation, allocutions de clôture et photo de famille."
         ]),
    ]
    for title, pts in modules_j2:
        d.h2(title)
        d.bullets(pts, size=9.6)

    # VII. TABLEAU RÉCAPITULATIF DU PROGRAMME HORAIRE AFFINÉ
    d.h1("VII. Programme horaire synthétique officiel", page_break=True)
    d.para("Ce calendrier horaire affiné fait foi pour l'ensemble des supports d'organisation, de communication et d'animation du séminaire.")
    d.h2("Jour 1 — Vendredi 13 novembre 2026 (08h00 – 16h30)")
    d.table(
        ["Horaire", "Durée", "Séquence / Module", "Responsable"],
        [(h, dur, act, resp) for h, dur, act, _, resp in PROG_J1],
        widths=[2.8, 1.8, 9.8, 3.4], size=8.8, align_center_cols=(0, 1)
    )
    d.h2("Jour 2 — Samedi 14 novembre 2026 (08h00 – 17h30)")
    d.table(
        ["Horaire", "Durée", "Séquence / Module", "Responsable"],
        [(h, dur, act, resp) for h, dur, act, _, resp in PROG_J2],
        widths=[2.8, 1.8, 9.8, 3.4], size=8.8, align_center_cols=(0, 1)
    )

    # VIII. ÉVALUATION, COMPÉTENCES ET LIVRABLES DU PORTFOLIO
    d.h1("VIII. Modalités d'évaluation et validation du Portfolio")
    d.para(
        "L'évaluation des participants est bienveillante, pratique et orientée vers la démonstration de compétences "
        "concrètes. Elle ne sanctionne aucunement le niveau préalable en informatique, mais valorise la rigueur "
        "méthodologique, l'application des méthodes **R-C-O-I-C-F-E** et **V.É.R.I.F.**, et l'implication dans les ateliers."
    )
    d.table(
        ["Composante d'évaluation", "Pondération", "Modalités de mesure et livrables contrôlés"],
        [
            ("**1. Exercices pratiques individuels & Quiz**", "**30 %**",
             "Contrôle progressif des livrables déposés dans le Portfolio Google Drive (prompts R-C-O-I-C-F-E, fiche de révision M4, analyse PDF M7, exercice scientifique M9) + score aux quiz flash J1 et J2."),
            ("**2. Participation active aux ateliers**", "**20 %**",
             "Assiduité sur les 4 demi-journées (émargement), pertinence des questions, entraide au sein des groupes de filière et respect de la charte d'usage responsable."),
            ("**3. Challenge final SMART STUDENT 2.0**", "**50 %**",
             "Note attribuée par le jury sur 100 points : pertinence du problème (15 pts), qualité des prompts R-C-O-I-C-F-E (20 pts), maîtrise combinée des outils (15 pts), rigueur scientifique et contrôle V.É.R.I.F. (20 pts), qualité/utilité du livrable (15 pts), clarté du pitch de 3 min (15 pts)."),
            ("**TOTAL CERTIFICATION**", "**100 %**",
             "**Seuil de validation pour la délivrance de l'attestation :** présence effective aux deux journées + note globale ≥ 50/100 + Portfolio contenant les 6 livrables fondamentaux."),
        ],
        widths=[5.0, 2.2, 10.6], size=9.2, align_center_cols=(1,)
    )

    d.h2("Contenu obligatoire du Portfolio numérique individuel (Google Drive)")
    d.para("Chaque étudiant repart à l'issue du séminaire avec un dossier Google Drive structuré intitulé `SMART STUDENT 2.0 – Nom Prénom` contenant :")
    d.numbered([
        "**Ma Bibliothèque de Prompts (≥ 10 prompts R-C-O-I-C-F-E)** testés, commentés et classés par besoin académique.",
        "**Mon Kit de Révision Intelligent (Module 4)** : fiche de synthèse, 10 questions de révision, 5 exercices gradués et lien vers son Gem ou carnet NotebookLM.",
        "**Ma Synthèse Documentaire & Analyse PDF (Modules 6 & 7)** : mini-bibliographie vérifiée de 5 articles réels et fiche d'analyse critique d'un PDF scientifique.",
        "**Mon Support de Communication Scientifique (Module 8)** : plan détaillé d'exposé ou présentation générée (Gamma/Canva) + résumé scientifique.",
        "**Mon Exercice Scientifique Résolu & Vérifié (Module 9)** : problème de sa filière traité avec Gemini/Wolfram/Colab et annoté selon la méthode V.É.R.I.F.",
        "**Mon Plan de Productivité & Ma Charte Responsable (Modules 10 & 11)** : planning d'étude personnalisé et engagement individuel d'intégrité académique.",
    ])

    # IX. ÉQUIPE PÉDAGOGIQUE ET GOUVERNANCE
    d.h1("IX. Équipe pédagogique et gouvernance du séminaire")
    d.para(
        "L'encadrement pédagogique associe des formateurs principaux spécialistes de l'IA appliquée à l'enseignement supérieur "
        "et une équipe de facilitateurs issus des différentes filières de la Faculté des Sciences (ratio cible : **1 facilitateur pour 15 à 20 participants**)."
    )
    d.table(
        ["Fonction dans le dispositif", "Nom & Prénom / Titre académique", "Filière / Rattachement", "Responsabilités principales"],
        [
            ("Supervision institutionnelle", "**[À COMPLÉTER : Doyen / Vice-Doyen / Chef CUTI]**", "Faculté des Sciences – UY1",
             "Validation académique, autorisation d'accès au CUTI et co-signature des attestations."),
            ("Coordination générale", "**[À COMPLÉTER : Nom du Président AEFAS]**", "Bureau Exécutif AEFAS",
             "Pilotage global, relations institutionnelles, discours d'ouverture/clôture et présidence d'honneur."),
            ("Formateur principal (Lead)", "**[À COMPLÉTER : Nom du Formateur Principal]**", "[Spécialité / Département]",
             "Conception pédagogique, animation des modules magistraux et démonstrations en direct."),
            ("Co-formateur(s) associé(s)", "**[À COMPLÉTER : Nom(s) Co-formateur(s)]**", "[Spécialité / Département]",
             "Co-animation des ateliers pratiques, supervision du Module 9 (résolution scientifique) et du Challenge."),
            ("Responsable Desk Google AI Plus", "**[À COMPLÉTER : Nom du Responsable Tech]**", "Club Informatique / CUTI",
             "Pilotage du Module 0, assistance vérification SheerID, gestion réseau Wi-Fi et Plan B."),
            ("Facilitateurs par filière\n(1 pour 15–20 étudiants)",
             "**[À COMPLÉTER : Liste des 6 à 10 facilitateurs]**",
             "Maths, Physique, Chimie, Bio, Biochimie, Microbio, Géosciences, Info",
             "Accompagnement de proximité en salle, déblocage individuel des prompts et contrôle des Portfolios."),
            ("Jury du Challenge final", "**[À COMPLÉTER : 3 à 5 membres du Jury]**", "Enseignants, Formateurs & AEFAS",
             "Évaluation des livrables et des pitchs du Module 12 selon la grille officielle sur 100 points."),
        ],
        widths=[4.0, 4.8, 3.5, 5.5], size=8.8
    )

    d.box(
        "Message final du programme SMART STUDENT 2.0",
        [
            "**« L'intelligence artificielle ne remplace pas l'étudiant qui réfléchit ; elle démultiplie les capacités de celui qui sait comprendre, interroger, vérifier et créer. »**",
            "En maîtrisant les méthodes R-C-O-I-C-F-E et V.É.R.I.F. au sein de l'écosystème Google AI Plus, chaque étudiant de la Faculté des Sciences de l'Université de Yaoundé I devient acteur de sa réussite académique et scientifique."
        ],
        bg=LIGHT, border=PURPLE, title_color=NAVY, size=9.8
    )

    d.save(os.path.join(LIV, "01_Programme_et_Syllabus", "AIBC_Syllabus_Officiel.docx"))


# ===========================================================================
# 2. PROGRAMME HORAIRE AFFICHABLE (AIBC_Programme_Horaire.docx / .pdf)
# ===========================================================================
def build_programme_horaire():
    # Format paysage 2 pages (1 page par journée) ultra lisible et affichable en salle / panneau CUTI
    d = Doc("Programme horaire officiel — Affichage salle & participants",
            landscape=True, margins=(1.2, 1.1, 1.3, 1.3), body_size=9.5)

    # --- PAGE 1 : JOUR 1 ---
    d.banner(
        "PROGRAMME HORAIRE OFFICIEL · AI BOOST CAMP — SMART STUDENT 2.0",
        bg=NAVY, fg=GOLD, size=14,
        sub="Vendredi 13 & Samedi 14 novembre 2026 · CUTI – Université de Yaoundé I · AEFAS & Clubs Académiques · Contact : 657 09 73 69"
    )
    d.banner(
        "JOUR 1 — VENDREDI 13 NOVEMBRE 2026 (08h00 – 16h30) : COMPRENDRE L'IA & MAÎTRISER LE PROMPT ENGINEERING",
        bg=PURPLE, fg=WHITE, size=11,
        sub="Objectif de la journée : Activer son environnement Google AI Plus, comprendre les LLM et maîtriser la méthode R-C-O-I-C-F-E pour apprendre efficacement."
    )

    j1_colors = {}
    for idx, (h, dur, act, _, _) in enumerate(PROG_J1):
        if "Pause" in act:
            j1_colors[idx] = GOLD_L
        elif "Module 0" in act or "Ouverture" in act or "Quiz" in act:
            j1_colors[idx] = BLUE_L

    d.table(
        ["Horaire", "Durée", "Module / Séquence", "Contenu clé & activités pratiques (30 % théorie / 70 % pratique)", "Animation"],
        PROG_J1,
        widths=[2.8, 1.6, 7.2, 12.3, 3.2],
        size=8.6,
        align_center_cols=(0, 1),
        row_colors=j1_colors
    )

    d.box(
        "À préparer impérativement pour le Jour 1",
        "• Apporter : **Carte d'étudiant UY1** (ou certificat de scolarité / reçu d'inscription) pour l'activation **Google AI Plus (12 mois offerts)** + smartphone/ordinateur chargé + rallonge si possible + **1 support de cours en PDF**.\n"
        "• Méthode fil rouge du Jour 1 : **R-C-O-I-C-F-E** (Rôle · Contexte · Objectif · Instructions · Contraintes · Format · Exemples).",
        bg=LIGHT, border=GOLD, title_color=NAVY, size=8.8
    )

    # --- PAGE 2 : JOUR 2 ---
    d.page_break()
    d.banner(
        "JOUR 2 — SAMEDI 14 NOVEMBRE 2026 (08h00 – 17h30) : PRODUCTIVITÉ, RECHERCHE & APPLICATIONS SCIENTIFIQUES",
        bg=NAVY, fg=GOLD, size=11,
        sub="Objectif de la journée : Explorer la littérature scientifique, analyser des PDF, résoudre des problèmes par filière, vérifier (V.É.R.I.F.) et réussir le Challenge final."
    )

    j2_colors = {}
    for idx, (h, dur, act, _, _) in enumerate(PROG_J2):
        if "Pause" in act:
            j2_colors[idx] = GOLD_L
        elif "Challenge" in act or "remise des attestations" in act:
            j2_colors[idx] = GREEN_L
        elif "Accueil" in act:
            j2_colors[idx] = BLUE_L

    d.table(
        ["Horaire", "Durée", "Module / Séquence", "Contenu clé & activités pratiques (Ateliers par filière & Challenge)", "Animation"],
        PROG_J2,
        widths=[2.8, 1.6, 7.2, 12.3, 3.2],
        size=8.6,
        align_center_cols=(0, 1),
        row_colors=j2_colors
    )

    d.box(
        "Évaluation & Certification SMART STUDENT 2.0",
        "• **Barème officiel :** Exercices individuels & Portfolio Google Drive (**30 %**) · Participation active (**20 %**) · Challenge final en équipes (**50 %** : 45 min de production + pitch de 3 min devant le jury).\n"
        "• **Protocole de contrôle qualité :** **V.É.R.I.F.** (Vérifier les sources · Évaluer la cohérence · Recouper ≥ 2 sources · Identifier les biais/hallucinations · Finaliser soi-même).",
        bg=LIGHT, border=PURPLE, title_color=PURPLE, size=8.8
    )

    d.save(os.path.join(LIV, "01_Programme_et_Syllabus", "AIBC_Programme_Horaire.docx"))


# ===========================================================================
# 3. GUIDE DU FORMATEUR — CONDUCTEUR MINUTE PAR MINUTE (25+ pages)
# ===========================================================================
def _render_module_block(d, code, titre, jour_label, horaire, duree, responsable,
                         outils, livrable, objectifs, chrono_rows, demos,
                         atelier_consignes, attendu, erreurs, questions_anim,
                         plan_b, repartition):
    """Affiche un module complet et opérationnel dans le Guide du Formateur."""
    d.page_break()
    d.banner(
        f"{code} — {titre}",
        bg=NAVY if "JOUR 1" in jour_label else PURPLE,
        fg=GOLD if "JOUR 1" in jour_label else WHITE,
        size=12.5,
        sub=f"{jour_label}  ·  Horaire : {horaire}  ·  Durée : {duree}  ·  Responsable : {responsable}"
    )

    d.kv_table([
        ("Horaire & Durée stricte", f"**{horaire}** ({duree}) — Respect impératif du chronomètre (gardien du temps désigné)"),
        ("Outils & Supports mobilisés", outils),
        ("Livrable participant (Portfolio)", livrable),
        ("Répartition Formateur / Facilitateurs", repartition),
    ], widths=(4.8, None), size=9.3)

    d.h2("1. Objectifs pédagogiques opérationnels du module")
    d.bullets(objectifs, size=9.6)

    d.h2("2. Conducteur chronométré minute par minute")
    d.table(
        ["Créneau", "Durée", "Format", "Déroulé formateur (discours clé, actions à l'écran, transitions)", "Actions participants & Facilitateurs en salle"],
        chrono_rows,
        widths=[2.2, 1.4, 2.2, 7.2, 4.8],
        size=8.7,
        align_center_cols=(0, 1, 2)
    )

    d.h2("3. Démonstrations en direct & Prompts exacts à taper")
    for idx, (demo_title, demo_context, prompt_label, prompt_text, demo_takeaway) in enumerate(demos, 1):
        d.h3(f"Démo {idx} — {demo_title}")
        d.para(demo_context, size=9.5)
        d.prompt(prompt_text, label=prompt_label, size=8.6)
        d.para(f"**Ce qu'il faut faire remarquer à l'écran :** {demo_takeaway}", size=9.4)

    d.h2("4. Consignes d'atelier pratique (à projeter et énoncer à voix haute)")
    d.box(
        f"ATELIER PRATIQUE — {code}",
        atelier_consignes,
        bg=LIGHT, border=PURPLE, title_color=PURPLE, size=9.4
    )

    d.h2("5. Réponses et productions attendues (Critères de réussite observables)")
    d.bullets(attendu, size=9.5)

    d.h2("6. Erreurs fréquentes des participants & parades immédiates")
    d.table(
        ["Erreur observée en salle", "Diagnostic pédagogique", "Intervention immédiate du formateur / facilitateur"],
        erreurs,
        widths=[4.8, 5.2, 7.8],
        size=8.8
    )

    d.h2("7. Questions de relance pour dynamiser la salle & Plan B du module")
    d.box(
        "Questions d'animation pour faire participer toutes les filières",
        questions_anim,
        bg=GOLD_L, border=GOLD, title_color=NAVY, size=9.3
    )
    d.box(
        f"PLAN B & GESTION DES IMPRÉVUS — {code}",
        plan_b,
        bg=RED_L, border=RED, title_color=RED, size=9.2
    )


def build_guide_formateur():
    d = Doc("Guide du Formateur — Conducteur minute par minute (Modules 0 à 12)", body_size=10.0)

    d.cover(
        kicker="Document opérationnel réservé à l'équipe pédagogique · AEFAS – UY1",
        title="GUIDE DU FORMATEUR & CONDUCTEUR MINUTE PAR MINUTE",
        subtitle="Scénario pédagogique détaillé (Modules 0 à 12), prompts exacts de démonstration, corrigés d'ateliers, gestion des facilitateurs et protocoles Plan B",
        meta=[
            ("Événement", "**AI BOOST CAMP — SMART STUDENT 2.0** (13 & 14 novembre 2026 · CUTI, Université de Yaoundé I)"),
            ("Destinataires", "Formateur principal, Co-formateurs, Responsable Desk Google AI Plus, Facilitateurs de filières (1 pour 15–20 étudiants)"),
            ("Volume horaire piloté", "**16 heures** réparties en 13 modules (Module 0 à Module 12) + cérémonies + évaluations"),
            ("Règle d'or d'animation", "**30 % Exposé & Démo commentée / 70 % Pratique active des étudiants** · Pas plus de 12 minutes de parole sans action à l'écran ou en salle"),
            ("Écosystème de référence", "**Google AI Plus** (`gemini.google.com`, `notebooklm.google.com`, Gems, Deep Research, Gemini Live, Google Drive 400 Go) + outils comparatifs"),
            ("Chef d'orchestre", "Formateur principal : **[À COMPLÉTER : Nom]** · Gardien du temps (Timekeeper) : **[À COMPLÉTER : Nom]**"),
        ]
    )

    # SECTION PRÉLIMINAIRE : CADRAGE OPÉRATIONNEL DE L'ÉQUIPE PÉDAGOGIQUE
    d.h1("I. Dispositif d'animation, posture et organisation de la salle au CUTI")
    d.para(
        "Ce guide est l'outil de pilotage opérationnel du séminaire **AI BOOST CAMP — SMART STUDENT 2.0**. "
        "Il a été conçu pour qu'aucune séquence ne soit improvisée : chaque créneau de 5 à 15 minutes précise ce que "
        "le formateur dit, ce qu'il projette, les prompts exacts qu'il copie-colle ou tape en direct, ce que font les "
        "participants sur leur poste fixe du CUTI ou leur smartphone, et comment les facilitateurs quadrillent la salle.",
        align="justify"
    )

    d.h2("1.1. Les 6 principes directeurs d'animation SMART STUDENT 2.0")
    d.numbered([
        "**Règle du 30/70 intangible :** Un concept expliqué pendant 10 minutes doit immédiatement être suivi d'une démonstration en direct (5 min) puis d'une manipulation par les étudiants (15 à 25 min).",
        "**Zéro jargon non traduit :** Chaque terme technique (*token*, *fenêtre de contexte*, *hallucination*, *few-shot*, *RAG / ancrage documentaire*) est d'abord illustré par une analogie universitaire concrète avant d'être défini.",
        "**Parité inter-filières obligatoire :** Le formateur ne doit jamais donner uniquement des exemples d'informatique. À chaque module, les démonstrations et prompts couvrent explicitement les **8 domaines de la Faculté des Sciences** (Mathématiques, Physique, Chimie, Biologie animale/végétale, Biochimie, Microbiologie, Géosciences, Informatique).",
        "**Google AI Plus en colonne vertébrale, Plan B sans stigmatisation :** Toute démonstration commence dans **Gemini** ou **NotebookLM**. Si un étudiant n'a pas encore validé SheerID ou n'a pas de carte bancaire, il exécute exactement le même exercice sur la version gratuite de Gemini et NotebookLM : aucun étudiant ne doit rester spectateur.",
        "**Binômes mixtes sur postes fixes :** Si deux étudiants partagent un poste fixe du CUTI ou si un étudiant n'a qu'un smartphone à petit écran, constituer un binôme « 1 poste fixe + 1 smartphone » en alternant le clavier toutes les 15 minutes.",
        "**Discipline horaire stricte (Timekeeping) :** Un facilitateur est désigné **Gardien du Temps**. Il lève un carton jaune à **T - 5 min** de la fin de chaque séquence et un carton rouge à **T - 1 min**.",
    ])

    d.h2("1.2. Répartition de la salle en îlots par filière et rôle des facilitateurs")
    d.table(
        ["Zone / Îlot dans la salle CUTI", "Filières regroupées", "Facilitateur référent", "Mission spécifique pendant les ateliers"],
        [
            ("Îlot A (Rangées avant gauche)", "Mathématiques & Informatique", "**[À COMPLÉTER : Facilitateur A]**",
             "Vérifier la rigueur des démonstrations, encadrer Wolfram Alpha et Google Colab (Module 9)."),
            ("Îlot B (Rangées avant droite)", "Physique & Sciences de l'Ingénieur", "**[À COMPLÉTER : Facilitateur B]**",
             "Contrôler systématiquement l'analyse dimensionnelle, les unités SI et les ordres de grandeur."),
            ("Îlot C (Rangées centrales gauche)", "Chimie & Biochimie", "**[À COMPLÉTER : Facilitateur C]**",
             "Accompagner l'équilibrage réactionnel, la stœchiométrie et les voies métaboliques."),
            ("Îlot D (Rangées centrales droite)", "Biologie Animale, Biologie Végétale & Microbiologie", "**[À COMPLÉTER : Facilitateur D]**",
             "Aider à l'interrogation de PDF d'articles biologiques dans NotebookLM et aux synthèses."),
            ("Îlot E (Rangées arrière)", "Sciences de la Terre / Géosciences", "**[À COMPLÉTER : Facilitateur E]**",
             "Accompagner la recherche bibliographique géologique/environnementale et l'interprétation de données."),
            ("Desk Technique (Fond de salle)", "Toutes filières — Activation & Réseau", "**[À COMPLÉTER : Resp. Desk Tech + 2 aides]**",
             "Gérer les activations Google AI Plus (SheerID), le partage de connexion 4G de secours et les clés USB."),
        ],
        widths=[3.8, 4.2, 4.0, 5.8], size=8.8
    )

    d.h2("1.3. Checklist du poste Formateur 30 minutes avant chaque demi-journée")
    d.box(
        "Préparation de l'ordinateur de projection (07h30 précises)",
        [
            "• Ouvrir un navigateur (Chrome/Edge) avec **zoom d'affichage réglé à 125 % ou 150 %** pour que le fond de la salle lise parfaitement les prompts.",
            "• Épingler les 7 onglets suivants dans l'ordre : (1) `gemini.google.com` connecté au compte Google AI Plus de démo, (2) `notebooklm.google.com` avec un carnet pré-chargé contenant 3 PDF scientifiques, (3) `chatgpt.com`, (4) `claude.ai`, (5) `perplexity.ai`, (6) `wolframalpha.com`, (7) `colab.research.google.com`.",
            "• Ouvrir sur le Bureau le fichier texte `PROMPTS_DEMO_COPIER_COLLER.txt` (ou ce Guide PDF) pour éviter de perdre du temps à taper les longs prompts R-C-O-I-C-F-E en direct.",
            "• Vérifier que le dossier local `KIT_SECOURS_OFFLINE/` contient les captures d'écran HD de toutes les démos et les 8 PDF d'exercices au cas où le Wi-Fi du CUTI connaîtrait une micro-coupure.",
            "• Désactiver toutes les notifications personnelles (WhatsApp Web, pop-ups e-mail) sur l'ordinateur projeté."
        ],
        bg=LIGHT, border=NAVY, title_color=NAVY, size=9.2
    )

    # =========================================================================
    # MODULES DU JOUR 1 (MODULES 0 à 5)
    # =========================================================================

    # --- MODULE 0 & OUVERTURE ---
    _render_module_block(
        d,
        code="MODULE 0 & OUVERTURE",
        titre="Onboarding technique, Desk Google AI Plus & Cérémonie d'ouverture",
        jour_label="JOUR 1 — VENDREDI 13 NOVEMBRE 2026",
        horaire="08h00 – 09h00 (45 min Onboarding + 15 min Ouverture)",
        duree="1 h 00",
        responsable="Responsable Desk Tech, Facilitateurs & Président AEFAS",
        outils="Portail `one.google.com/ai-student`, `gemini.google.com/students`, Google Drive, QR Code Wi-Fi CUTI, Fiches d'émargement.",
        livrable="Compte Google opérationnel sur Gemini & NotebookLM + Dossier Google Drive `SMART STUDENT 2.0 – Nom Prénom – Filière` créé.",
        objectifs=[
            "Émarger 100 % des participants présents et les installer par îlots de filière sans embouteillage à l'entrée.",
            "Finaliser l'activation de l'offre **Google AI Plus (12 mois gratuits)** pour les étudiants n'ayant pu le faire à J-2, ou activer immédiatement le **Plan B gratuit** (Gemini + NotebookLM standard).",
            "Faire créer à chaque participant l'arborescence complète de son Portfolio numérique dans Google Drive avant 08h45.",
            "Poser le cadre institutionnel, les règles de vie du séminaire et les enjeux du Challenge final lors de la cérémonie d'ouverture (08h45–09h00)."
        ],
        chrono_rows=[
            ("08h00–08h15", "15 min", "Accueil & Tri",
             "Accueil souriant à l'entrée du CUTI. Tri en 2 files : File VERTE (Google AI Plus déjà activé à J-2 → installation directe en salle) et File OR (besoin d'aide d'activation → passage au Desk Tech).",
             "Émargement, récupération du badge/numéro d'équipe provisoire, connexion au Wi-Fi CUTI via QR Code affiché."),
            ("08h15–08h35", "20 min", "Atelier Onboarding",
             "Projection au tableau de la procédure en 4 étapes : 1) Connexion Gmail ; 2) Test `one.google.com/ai-student` (upload carte d'étudiant UY1 sur SheerID) ; 3) Si attente/blocage → ouverture directe de `gemini.google.com` et `notebooklm.google.com`.",
             "Les facilitateurs passent dans chaque rangée. Ceux qui ont un smartphone prennent en photo nette la carte d'étudiant de leur voisin si nécessaire."),
            ("08h35–08h45", "10 min", "Structuration Drive",
             "Démonstration en direct de la création du dossier Portfolio sur Google Drive et des 6 sous-dossiers normalisés.",
             "Chaque étudiant crée son dossier `SMART STUDENT 2.0 – [Nom Prénom]` et ses 6 sous-dossiers numérotés."),
            ("08h45–08h52", "7 min", "Allocutions",
             "Prise de parole du Modérateur, mot de bienvenue du Président de l'AEFAS (3 min) et mot du représentant de la Faculté des Sciences / CUTI (3 min).",
             "Écoute attentive, photos officielles d'ouverture par la cellule communication."),
            ("08h52–09h00", "8 min", "Cadrage pédagogique",
             "Le Formateur principal présente le programme des 2 jours, la règle du 30/70, les méthodes R-C-O-I-C-F-E et V.É.R.I.F., et le barème (30 % / 20 % / 50 %).",
             "Questions flash d'organisation ; tous les écrans sont prêts sur `gemini.google.com` à 09h00 pile."),
        ],
        demos=[
            ("Vérification d'éligibilité Google AI Plus & création du Portfolio Drive",
             "Le formateur projette la page d'accueil de l'offre étudiante puis son Google Drive pour montrer l'arborescence exacte exigée en fin de séminaire.",
             "ARBORESCENCE GOOGLE DRIVE À CRÉER PAR CHAQUE PARTICIPANT",
             "📁 SMART STUDENT 2.0 – [NOM Prénom] – [Filière & Niveau]\n"
             " ├── 📁 01_Bibliotheque_10_Prompts_RCOICFE\n"
             " ├── 📁 02_Kit_Revision_Module4\n"
             " ├── 📁 03_Recherche_et_Analyse_PDF_Modules6_7\n"
             " ├── 📁 04_Communication_Scientifique_Module8\n"
             " ├── 📁 05_Resolution_Probleme_Filiere_Module9\n"
             " └── 📁 06_Productivite_Charte_et_Challenge",
             "Insister sur le fait que les facilitateurs vérifieront visuellement cette arborescence en fin de Jour 1 et Jour 2 pour valider les 30 % d'exercices individuels.")
        ],
        atelier_consignes=[
            "• **Étape 1 (3 min) :** Connectez-vous à votre compte Google personnel (`@gmail.com`) sur le navigateur.",
            "• **Étape 2 (10 min) :** Si vous n'avez pas encore activé Google AI Plus, rendez-vous sur `one.google.com/ai-student`. Si SheerID demande un délai de vérification ou une carte bancaire dont vous ne disposez pas sur place, **aucun souci** : ouvrez directement `gemini.google.com` et `notebooklm.google.com` (versions gratuites).",
            "• **Étape 3 (5 min) :** Ouvrez `drive.google.com`, créez le dossier principal `SMART STUDENT 2.0 – Nom Prénom – Filière` ainsi que les 6 sous-dossiers affichés à l'écran.",
            "• **Étape 4 (2 min) :** Levez la main (ou placez votre cavalier papier sur « OK ») dès que Gemini et votre dossier Drive sont ouverts."
        ],
        attendu=[
            "Au moins 95 % des participants ont un onglet Gemini fonctionnel et un onglet NotebookLM ouvert à 08h45.",
            "La colonne « Google AI Plus activé (O / N / Plan B Gratuit) » de la fiche d'émargement est renseignée pour chaque participant.",
            "Le dossier Google Drive comporte bien les 6 sous-dossiers normalisés."
        ],
        erreurs=[
            ("Mot de passe Gmail oublié ou validation en 2 étapes bloquée sur le PC du CUTI",
             "L'étudiant tente de se connecter sur un poste fixe mais n'a pas son téléphone en main ou n'a pas de réseau GSM en salle.",
             "Autoriser l'étudiant à sortir 2 minutes dans le couloir pour recevoir le SMS 2FA, ou lui faire utiliser directement son smartphone en Wi-Fi."),
            ("Photo de la carte d'étudiant refusée par SheerID (floue ou reflet)",
             "Prise de vue sous néon ou document d'une année antérieure.",
             "Poser la carte à plat sur une feuille blanche près d'une fenêtre sans flash ; sinon basculer immédiatement sur Gemini gratuit pour ne pas bloquer le début du Module 1."),
            ("Tentative d'utilisation d'un compte e-mail non-Google (Yahoo, Outlook)",
             "L'écosystème Gemini + NotebookLM + Drive nécessite un compte Google.",
             "Faire créer un compte Gmail neuf en 3 minutes auprès du Desk Tech.")
        ],
        questions_anim=[
            "• « À main levée : qui parmi vous a déjà utilisé ChatGPT ou Gemini cette semaine ? Et qui a déjà utilisé NotebookLM ? » (Permet de mesurer l'écart entre la notoriété de ChatGPT et la méconnaissance de NotebookLM).",
            "• « Dans quelle filière pensez-vous que l'IA fait le plus d'erreurs : en littérature ou en mathématiques/chimie ? Nous allons le vérifier dès le Module 1 ! »"
        ],
        plan_b=[
            "• **Saturation du Wi-Fi au moment où 100 étudiants se connectent à 08h10 :** Connecter les rangées par vagues de 25 étudiants (Îlots A et B d'abord, puis C et D, puis E) et activer les 3 routeurs/partages 4G de secours prévus par la logistique.",
            "• **Retard des autorités pour la cérémonie d'ouverture :** Ne jamais retarder le début pédagogique ! Commencer le Module 1 à 09h00 pile et insérer l'allocution protocolaire de 10 minutes au moment de la pause de 10h15."
        ],
        repartition="Resp. Desk Tech + 3 facilitateurs dédiés aux activations SheerID ; les 5 autres facilitateurs installent les îlots de filière et vérifient la création des dossiers Drive."
    )

    # --- MODULE 1 ---
    _render_module_block(
        d,
        code="MODULE 1",
        titre="Introduction à l'intelligence artificielle générative",
        jour_label="JOUR 1 — VENDREDI 13 NOVEMBRE 2026",
        horaire="09h00 – 10h15",
        duree="1 h 15 (75 min)",
        responsable="Formateur principal",
        outils="Diaporama Jour 1 (Slides M1), Gemini (`gemini.google.com`), ChatGPT (`chatgpt.com`).",
        livrable="Document `01_Comparatif_Premier_Contact_IA.docx` (ou Google Doc) déposé dans le dossier Drive.",
        objectifs=[
            "Différencier clairement l'IA symbolique, le Machine Learning, le Deep Learning et l'IA générative à partir d'exemples scientifiques.",
            "Expliquer avec ses propres mots les notions de **données d'entraînement**, **token**, **fenêtre de contexte** et **prédiction probabiliste du mot suivant**.",
            "Comprendre pourquoi un grand modèle de langage (LLM) peut produire un texte d'une fluidité parfaite tout en commettant une erreur scientifique grossière (*hallucination*)."
        ],
        chrono_rows=[
            ("09h00–09h15", "15 min", "Exposé interactif",
             "Brise-glace + Panorama de l'IA : poupées russes (IA → Machine Learning → Deep Learning → IA Générative). Analogie : un classifieur ML reconnaît une cellule cancéreuse (tri), une IA générative rédige un protocole ou génère une structure protéique (création).",
             "Prise de notes active ; les étudiants classent à l'oral 4 exemples (calculatrice, filtre anti-spam, AlphaFold, Gemini)."),
            ("09h15–09h30", "15 min", "Exposé visuel",
             "Dans le capot d'un LLM : découpage d'une phrase scientifique en *tokens*, notion de fenêtre de contexte (la « table de travail » du modèle) et prédiction probabiliste. Marteler la phrase clé : **« Un LLM est un prédicteur statistique de tokens, pas une base de données de vérités certifiées. »**",
             "Questions-réponses rapides sur la différence entre moteur de recherche (indexe des pages existantes) et LLM (génère token par token)."),
            ("09h30–09h45", "15 min", "Démo live",
             "Exécution des Démos 1 et 2 à l'écran : (1) capacité bluffante de synthèse multimodale dans Gemini ; (2) piège d'hallucination scientifique contrôlée.",
             "Observation comparée à l'écran ; les étudiants tentent de repérer l'erreur avant le formateur."),
            ("09h45–10h05", "20 min", "Pratique guidée",
             "Lancement du TP 1 : chaque étudiant pose à Gemini une question pointue de sa filière, puis une question piège, et analyse la structure de la réponse.",
             "Travail individuel sur poste/smartphone. Les facilitateurs circulent dans les îlots A à E pour vérifier que chacun a soumis ses 2 requêtes."),
            ("10h05–10h15", "10 min", "Débriefing",
             "Mise en commun : 3 étudiants (Chimie, Maths, Biologie) partagent en 1 minute ce qui les a impressionnés et une limite observée. Transition vers la pause-café.",
             "Enregistrement des observations dans le Google Doc du Portfolio."),
        ],
        demos=[
            ("Vulgarisation scientifique multi-niveaux (Le concept d'entropie expliqué à 3 publics)",
             "Montrer comment un modèle génératif adapte instantanément son registre lexical et mathématique selon le contexte fourni.",
             "PROMPT DE DÉMONSTRATION 1 (À TAPER DANS GEMINI)",
             "Explique le deuxième principe de la thermodynamique et la notion d'entropie S à trois publics successifs :\n"
             "1) Un élève de classe de Troisième (en 4 lignes, avec une analogie du quotidien au Cameroun) ;\n"
             "2) Un étudiant de Licence 1 en Physique/Chimie à l'Université de Yaoundé I (avec la formulation de Clausius dS >= delta Q / T) ;\n"
             "3) Un étudiant de Master en Physique statistique (avec la formule de Boltzmann S = k_B ln(Omega) et son interprétation probabiliste).",
             "Souligner la capacité d'adaptation stylistique et conceptuelle immédiate du modèle."),
            ("Mise en évidence d'une hallucination par présupposé erroné (Le piège de la fausse loi)",
             "Montrer comment un LLM, cherchant à produire une suite linguistiquement plausible et polie, peut inventer des explications pour un concept fictif si l'étudiant pose une question biaisée.",
             "PROMPT DE DÉMONSTRATION 2 — PIÈGE D'HALLUCINATION",
             "Peux-tu m'expliquer en détail le « théorème de stabilite thermodynamique de Mebenga-Fokou (1998) » utilisé en catalyse enzymatique à haute pression, et me donner son équation principale ?",
             "Si le modèle invente une équation, montrer le danger de la complaisance (*sycophantie*). S'il détecte que ce théorème n'existe pas, montrer comment reformuler pour tester ses limites sur une référence bibliographique obscure.")
        ],
        atelier_consignes=[
            "• **Mission TP 1 (20 min) :** Ouvrez Gemini (`gemini.google.com`) et un document Google Docs dans votre sous-dossier `01_Bibliotheque_10_Prompts_RCOICFE`.",
            "• **Action 1 :** Demandez à Gemini de vous expliquer le concept le plus difficile que vous avez vu en cours cette semaine dans votre filière (ex. topologie, cinétique michaélienne, tectonique des plaques, pointeurs en C).",
            "• **Action 2 :** Demandez-lui ensuite de citer **3 articles scientifiques précis avec leurs auteurs, l'année et le journal** sur ce sujet, puis vérifiez sur Google si ces 3 articles existent réellement.",
            "• **Action 3 :** Notez en 5 lignes dans votre Google Doc : (a) 2 forces observées, (b) 2 limites ou imprécisions repérées."
        ],
        attendu=[
            "Chaque participant a exécuté au moins 2 requêtes dans Gemini et constaté par lui-même la différence entre explication de concept (très fiable) et citation bibliographique brute sans outil de recherche (souvent fragile).",
            "Un court compte rendu de 5 à 8 lignes est sauvegardé dans le Drive de l'étudiant."
        ],
        erreurs=[
            ("L'étudiant tape un mot unique (ex. « Thermodynamique ») comme dans Google",
             "Habitude des moteurs de recherche par mots-clés.",
             "Lui montrer qu'un assistant IA converse : il faut lui donner une phrase d'instruction complète."),
            ("Croire que l'IA « réfléchit » comme un professeur humain",
             "Anthropomorphisme face à la fluidité du texte généré.",
             "Rappeler le mécanisme de prédiction probabiliste des tokens vu à 09h15.")
        ],
        questions_anim=[
            "• « Pourquoi, si vous posez deux fois exactement la même question à Gemini ou ChatGPT, la formulation de la réponse change-t-elle légèrement ? » (Réponse attendue : échantillonnage probabiliste / température).",
            "• « Qui a trouvé une référence d'article inventée ou incomplète lors de l'Action 2 ? »"
        ],
        plan_b=[
            "• **Ralentissement réseau pendant le TP 1 :** Faire travailler les étudiants en binômes sur un seul poste par table pour diviser par deux le nombre de requêtes simultanées.",
            "• **Coupure totale d'Internet :** Projeter les captures HD du dossier `KIT_SECOURS_OFFLINE/M1/` et faire rédiger aux étudiants leur diagnostic critique sur les 3 réponses pré-capturées."
        ],
        repartition="Formateur principal au micro ; 1 facilitateur par îlot de filière pour aider les étudiants à choisir un concept pertinent de leur programme UY1."
    )

    # --- MODULE 2 ---
    _render_module_block(
        d,
        code="MODULE 2",
        titre="Prise en main des principaux assistants IA (Écosystème Google AI Plus & comparatif)",
        jour_label="JOUR 1 — VENDREDI 13 NOVEMBRE 2026",
        horaire="10h30 – 11h45",
        duree="1 h 15 (75 min)",
        responsable="Formateur principal & Facilitateurs",
        outils="Gemini Pro & Gemini Live, NotebookLM, ChatGPT, Claude, Perplexity.",
        livrable="Tableau comparatif de 3 assistants sur une même question scientifique (`02_Comparatif_Assistants.docx`).",
        objectifs=[
            "Naviguer avec aisance dans l'interface de **Gemini** (sélection du modèle, ajout d'image/PDF, export direct vers Google Docs) et créer son premier carnet **NotebookLM**.",
            "Comparer empiriquement sur une même question académique le comportement de **Gemini**, **ChatGPT**, **Claude** et **Perplexity**.",
            "Choisir l'outil optimal en fonction du besoin : explication multimodale (Gemini), analyse ancrée sur ses propres PDF (NotebookLM), rédaction longue nuancée (Claude), polyvalence/raisonnement (ChatGPT) ou recherche web sourcée (Perplexity)."
        ],
        chrono_rows=[
            ("10h30–10h45", "15 min", "Démo live Google",
             "Visite guidée de l'écosystème Google AI Plus : 1) Interface Gemini (importer la photo d'un exercice manuscrit ou d'un schéma de biologie + bouton « Exporter vers Docs ») ; 2) Démo flash de 2 min de **Gemini Live** à la voix sur smartphone ; 3) Ouverture de **NotebookLM**.",
             "Les étudiants repèrent sur leur propre écran les icônes « + » (ajout de fichier), le sélecteur de modèle et le bouton d'export Google Docs."),
            ("10h45–11h00", "15 min", "Démo comparative",
             "Le formateur soumet en direct le **même prompt scientifique** dans Gemini, Claude (ou ChatGPT) et Perplexity. Il compare : la structure visuelle, la présence de liens sources cliquables (Perplexity) et la rigueur pédagogique.",
             "Observation active et remplissage collectif de la première ligne de la grille comparative."),
            ("11h00–11h30", "30 min", "Atelier pratique",
             "Benchmark individuel : chaque étudiant choisit une question de cours de sa filière, l'envoie à **au moins 3 outils différents** (obligatoirement Gemini + Perplexity + 1 autre au choix) et remplit sa grille d'évaluation.",
             "Les facilitateurs aident ceux qui n'ont pas de compte ChatGPT/Claude à utiliser Perplexity (accessible sans création de compte lourde) + Gemini + NotebookLM."),
            ("11h30–11h45", "15 min", "Synthèse & Règle",
             "Construction collective de la « Boussole de choix des outils SMART STUDENT 2.0 » : quel outil ouvrir en premier selon les 5 grands cas d'usage étudiants.",
             "Sauvegarde du tableau comparatif dans le Portfolio Google Drive."),
        ],
        demos=[
            ("Benchmark en direct sur une question de Biologie / Biochimie & Géosciences",
             "Taper simultanément cette requête dans Gemini, Claude (ou ChatGPT) et Perplexity pour illustrer leurs différences d'architecture.",
             "PROMPT DE BENCHMARK MULTI-OUTILS (GEMINI vs CLAUDE/CHATGPT vs PERPLEXITY)",
             "Je suis étudiant en Licence 3 de Sciences à l'Université de Yaoundé I.\n"
             "Explique les mécanismes physico-chimiques de l'eutrophisation des lacs urbains tropicaux (comme le lac Municipal de Yaoundé) :\n"
             "1) Les apports en nitrates et phosphates et la prolifération algale ;\n"
             "2) La chute de l'oxygène dissous (hypoxie/anoxie) et ses conséquences microbiologiques ;\n"
             "3) Trois méthodes scientifiques de bioremédiation documentées dans la littérature récente.\n"
             "Présente la réponse avec des sous-titres clairs et cite tes sources.",
             "Faire observer que **Perplexity** affiche immédiatement des numéros de sources cliquables [1][2] vers des articles réels, **Gemini** structure très clairement et permet d'exporter en 1 clic vers Google Docs, et **Claude/ChatGPT** excellent dans l'enchaînement explicatif.")
        ],
        atelier_consignes=[
            "• **Consigne (30 min) :** Choisissez une question précise de votre filière (ex. Maths : *convergence uniforme vs simple* ; Chimie : *substitution nucléophile SN1 vs SN2* ; Info : *complexité de Quicksort* ; Géosciences : *altération latéritique en climat équatorial*).",
            "• Posez exactement la même question dans **3 outils** : (1) **Gemini**, (2) **Perplexity**, (3) **ChatGPT, Claude ou NotebookLM**.",
            "• Remplissez dans un Google Doc un tableau à 4 colonnes : `Critère | Outil 1 | Outil 2 | Outil 3` en notant sur 5 : Clarté de l'explication, Exactitude des formules/termes, Qualité des sources citées, Facilité d'export."
        ],
        attendu=[
            "Un tableau comparatif complété sur 3 outils avec une conclusion personnelle de 3 lignes : *« Pour réviser mon cours je préfère X, pour chercher des références je préfère Y »*."
        ],
        erreurs=[
            ("Perdre 20 minutes à essayer de créer un compte sur 5 plateformes en même temps",
             "Dispersion administrative et SMS de validation retardés.",
             "Consigne stricte des facilitateurs : si un étudiant n'a pas déjà ChatGPT ou Claude, il fait son comparatif sur **Gemini + NotebookLM + Perplexity** (zéro friction d'inscription supplémentaire)."),
            ("Confondre NotebookLM avec un chatbot généraliste",
             "L'étudiant essaie de parler à NotebookLM sans avoir importé de document source.",
             "Montrer que NotebookLM exige d'abord au moins 1 source (PDF, texte de cours ou URL) : c'est sa force anti-hallucination !")
        ],
        questions_anim=[
            "• « Sur votre question de filière, quel outil vous a donné la réponse la plus proche de la façon dont votre enseignant de l'UY1 présente le cours ? »",
            "• « Pourquoi est-il dangereux d'utiliser uniquement un chatbot généraliste quand on cherche des articles scientifiques récents ? »"
        ],
        plan_b=[
            "• **Perplexity ou Claude inaccessible / bloqué par pare-feu :** Effectuer le comparatif entre **Gemini (mode standard)**, **NotebookLM (ancré sur un PDF de cours)** et **Google Scholar / Deep Research** pour démontrer la différence entre génération libre et génération ancrée."
        ],
        repartition="Formateur principal réalise le benchmark à l'écran ; les facilitateurs veillent à ce qu'aucun étudiant ne passe plus de 3 minutes sur un écran de connexion."
    )

    # --- MODULE 3A ---
    _render_module_block(
        d,
        code="MODULE 3A",
        titre="Prompt Engineering — Fondamentaux & méthode R-C-O-I-C-F-E",
        jour_label="JOUR 1 — VENDREDI 13 NOVEMBRE 2026",
        horaire="11h45 – 12h45",
        duree="1 h 00 (60 min)",
        responsable="Formateur principal",
        outils="Diaporama Jour 1 (Slides M3A), Gemini, Cahier du Participant (grille R-C-O-I-C-F-E).",
        livrable="3 premiers prompts structurés selon la grille R-C-O-I-C-F-E dans la Bibliothèque de prompts.",
        objectifs=[
            "Identifier les 5 défauts majeurs d'un prompt naïf qui conduisent à des réponses vagues ou inutilisables.",
            "Maîtriser chacune des 7 briques de la méthode **R-C-O-I-C-F-E** (Rôle, Contexte, Objectif, Instructions, Contraintes, Format, Exemples).",
            "Appliquer les 4 techniques fondamentales : *Zero-shot*, *Few-shot*, *Role prompting* et *Step-by-step (Chain-of-Thought)*."
        ],
        chrono_rows=[
            ("11h45–12h00", "15 min", "Exposé & Choc visuel",
             "Projection côte à côte : « Explique-moi les intégrales » (prompt faible → réponse encyclopédique indigeste) vs Prompt R-C-O-I-C-F-E complet (réponse ciblée L1, méthodologie + 3 exercices gradués). Énoncé de la loi fondamentale : **« Prompt flou = Réponse floue. »**",
             "Analyse collective de ce qui manquait dans le prompt faible."),
            ("12h00–12h20", "20 min", "Méthode R-C-O-I-C-F-E",
             "Décryptage détaillé des 7 lettres R-C-O-I-C-F-E avec un exemple concret pour chaque lettre. Présentation des techniques *Zero-shot*, *Few-shot* et *Step-by-step* (« Raisonne étape par étape avant de donner le résultat final »).",
             "Les étudiants complètent la fiche mémo R-C-O-I-C-F-E dans leur Cahier du Participant."),
            ("12h20–12h40", "20 min", "Pratique guidée",
             "Exercice d'anatomie de prompt : chaque étudiant rédige son premier prompt complet à 7 briques sur une Unité d'Enseignement (UE) de son semestre actuel et le teste dans Gemini.",
             "Les facilitateurs passent vérifier que les 7 balises `[RÔLE]`, `[CONTEXTE]`, `[OBJECTIF]`, `[INSTRUCTIONS]`, `[CONTRAINTES]`, `[FORMAT]`, `[EXEMPLE]` sont bien présentes."),
            ("12h40–12h45", "5 min", "Synthèse & Déjeuner",
             "Lecture à voix haute des 2 meilleurs prompts de la salle. Consignes pour la pause déjeuner (reprise à 13h30 précises pour l'atelier intensif 3B).",
             "Sauvegarde avant de verrouiller les postes pour la pause déjeuner."),
        ],
        demos=[
            ("Comparaison en direct : Prompt naïf vs Prompt R-C-O-I-C-F-E (Mathématiques / Probabilités L1)",
             "Taper d'abord « Explique-moi les probabilités » puis envoyer le prompt R-C-O-I-C-F-E ci-dessous pour provoquer le déclic pédagogique dans la salle.",
             "PROMPT R-C-O-I-C-F-E MODÈLE (MATHÉMATIQUES / PROBABILITÉS L1)",
             "[RÔLE] Agis comme un professeur agrégé de mathématiques à la Faculté des Sciences de l'Université de Yaoundé I, reconnu pour sa pédagogie claire.\n"
             "[CONTEXTE] Je suis étudiant en Licence 1 (tronc commun scientifique) et je prépare mon contrôle continu sur l'introduction aux probabilités.\n"
             "[OBJECTIF] Explique-moi les notions fondamentales afin que je sache modéliser un énoncé et calculer une probabilité conditionnelle sans confondre les formules.\n"
             "[INSTRUCTIONS]\n"
             "1. Définis rigoureusement mais simplement : expérience aléatoire, univers Omega, événement, probabilité P(A) et probabilité conditionnelle P(A|B).\n"
             "2. Donne la formule des probabilités totales et le théorème de Bayes en expliquant intuitivement chaque terme.\n"
             "3. Propose 3 exercices progressifs (Niveau 1 : application directe ; Niveau 2 : arbre pondéré ; Niveau 3 : formule de Bayes sur un test de dépistage médical) avec leurs corrigés détaillés étape par étape.\n"
             "[CONTRAINTES] Utilise les notations mathématiques universitaires standard, vérifie tous les calculs numériques et ne dépasse pas 700 mots.\n"
             "[FORMAT] Structure ta réponse avec des titres clairs, un tableau récapitulatif des formules et des blocs distincts Énoncé / Corrigé.\n"
             "[EXEMPLE] Pour chaque corrigé, commence toujours par : « 1) Définition des événements -> 2) Formule utilisée -> 3) Application numérique -> 4) Vérification de cohérence (0 <= P <= 1) ».",
             "Montrer à l'écran comment la balise `[EXEMPLE]` impose exactement la structure méthodologique exigée aux examens de l'UY1.")
        ],
        atelier_consignes=[
            "• **Exercice 3A (20 min) :** Choisissez une matière où vous avez un examen prochainement.",
            "• Rédigez dans votre document Google Docs un prompt comportant explicitement les 7 étiquettes entre crochets : `[RÔLE]`, `[CONTEXTE]`, `[OBJECTIF]`, `[INSTRUCTIONS]`, `[CONTRAINTES]`, `[FORMAT]`, `[EXEMPLE]`.",
            "• Exécutez-le dans Gemini et comparez le résultat avec ce que vous obteniez avant la formation."
        ],
        attendu=[
            "Au moins 1 prompt complet comportant les 7 balises R-C-O-I-C-F-E rédigé et testé par chaque étudiant avant la pause déjeuner."
        ],
        erreurs=[
            ("Confondre [OBJECTIF] et [INSTRUCTIONS]",
             "L'étudiant répète la même phrase dans les deux rubriques.",
             "Clarifier : l'**Objectif** est la destination finale (*quoi : une fiche de synthèse sur les alcènes*), les **Instructions** sont l'itinéraire numéroté (*comment : 1. nomenclature, 2. mécanisme d'addition électrophile, 3. règle de Markovnikov*)."),
            ("Oublier la brique [CONTRAINTES]",
             "La réponse générée est trop longue (2 500 mots) ou utilise des concepts hors programme de Master pour un étudiant de L1.",
             "Toujours imposer le niveau académique exact, la longueur maximale et l'interdiction d'inventer des données.")
        ],
        questions_anim=[
            "• « Parmi les 7 lettres de R-C-O-I-C-F-E, lesquelles sont absolument indispensables même quand on est très pressé ? » (Réponse : **C-O-I-F** : Contexte, Objectif, Instructions, Format)."
        ],
        plan_b=[
            "• **Fatigue de fin de matinée à 12h30 :** Garder un rythme très vif, limiter l'exposé théorique à 30 minutes maximum et mettre les étudiants au clavier dès 12h15."
        ],
        repartition="Formateur principal anime ; chaque facilitateur corrige en direct au moins 5 prompts d'étudiants dans son îlot."
    )

    # --- MODULE 3B ---
    _render_module_block(
        d,
        code="MODULE 3B",
        titre="Prompt Engineering — Techniques avancées & Atelier « Du prompt faible au prompt pro »",
        jour_label="JOUR 1 — VENDREDI 13 NOVEMBRE 2026",
        horaire="13h30 – 14h15",
        duree="45 min",
        responsable="Formateur principal & Facilitateurs",
        outils="Gemini, Claude / ChatGPT, Grille de transformation de prompts (Cahier du Participant).",
        livrable="3 requêtes naïves de sa filière transformées en prompts professionnels R-C-O-I-C-F-E + itération critique (total ≥ 5 prompts dans le Portfolio).",
        objectifs=[
            "Enchaîner plusieurs prompts pour décomposer un travail universitaire complexe (*Prompt Chaining*).",
            "Utiliser la technique d'**auto-critique (*Self-Refinement*)** et le **méta-prompting** (demander à l'IA de poser des questions avant de répondre).",
            "Transformer en autonomie 3 prompts faibles de sa propre filière en prompts professionnels réutilisables."
        ],
        chrono_rows=[
            ("13h30–13h42", "12 min", "Exposé & Démo",
             "Relance dynamique post-déjeuner. Présentation des 3 techniques pro : 1) *Décomposition en chaîne* (Plan → Contenu section par section → Vérification) ; 2) *Auto-critique* (« Critique ta réponse précédente et corrige ses faiblesses ») ; 3) *Prompt inversé* (« Pose-moi 5 questions avant de rédiger »).",
             "Observation de la démo d'auto-critique en direct à l'écran."),
            ("13h42–14h07", "25 min", "Atelier intensif",
             "Atelier « Clinique du Prompt » : chaque étudiant prend 3 requêtes faibles typiques de sa filière et les réécrit en prompts R-C-O-I-C-F-E complets, puis applique une relance d'amélioration.",
             "Travail intensif individuel ou en binôme de filière. Les facilitateurs passent valider la transformation « Avant / Après »."),
            ("14h07–14h15", "8 min", "Show & Tell",
             "Concours flash « Le meilleur avant/après de la salle » : 2 étudiants projettent ou lisent leur transformation. Applaudissements.",
             "Enregistrement des 3 prompts transformés dans `01_Bibliotheque_10_Prompts_RCOICFE`."),
        ],
        demos=[
            ("Technique d'auto-critique et d'amélioration itérative (Chimie / Physique / Informatique)",
             "Montrer qu'un étudiant avancé ne s'arrête jamais au premier jet : il utilise un second prompt pour forcer l'IA à auditer sa propre réponse.",
             "PROMPT DE RELANCE — AUTO-CRITIQUE SCIENTIFIQUE (SELF-REFINEMENT)",
             "Relis attentivement la réponse que tu viens de produire avec l'œil critique d'un examinateur universitaire exigeant :\n"
             "1) Identifie 3 approximations scientifiques, étapes de calcul sautées ou hypothèses implicites non mentionnées ;\n"
             "2) Vérifie que toutes les unités du Système International (SI) et les ordres de grandeur sont cohérents ;\n"
             "3) Produis maintenant une Version 2 corrigée, plus rigoureuse et directement utilisable pour réviser un examen de Licence.",
             "Faire constater aux étudiants à quel point la Version 2 est systématiquement supérieure au premier jet.")
        ],
        atelier_consignes=[
            "• **Atelier « Du prompt faible au prompt professionnel » (25 min) :**",
            "• Choisissez **3 prompts faibles** parmi ceux de votre filière (ex. *« Aide-moi en chimie organique »*, *« Explique les pointeurs en C »*, *« Résume la mitose »*, *« C'est quoi une faille géologique ? »*).",
            "• Pour chacun, rédigez la version **R-C-O-I-C-F-E complète**, testez-la dans Gemini, puis ajoutez **une relance d'auto-critique**.",
            "• Conservez les 3 prompts validés dans votre Bibliothèque de prompts sur Google Drive."
        ],
        attendu=[
            "Chaque participant dispose désormais d'au moins **4 à 5 prompts R-C-O-I-C-F-E complets et testés** dans son dossier Google Drive."
        ],
        erreurs=[
            ("Tout demander en un seul prompt géant (ex. « Écris tout mon rapport de TP de 15 pages »)",
             "Dépassement de la capacité d'attention optimale du modèle → réponse superficielle et générique.",
             "Appliquer le *Prompt Chaining* : Prompt 1 = construire et valider le plan ; Prompt 2 = rédiger l'introduction théorique ; Prompt 3 = analyser le tableau de mesures ; Prompt 4 = vérifier la discussion.")
        ],
        questions_anim=[
            "• « Quelle différence avez-vous observée entre la première réponse de Gemini et sa Version 2 après le prompt d'auto-critique ? »"
        ],
        plan_b=[
            "• **Baisse d'énergie post-déjeuner (13h30) :** Commencer debout pendant 2 minutes avec un quiz vrai/faux à main levée sur les lettres de R-C-O-I-C-F-E avant de s'asseoir."
        ],
        repartition="Co-formateur et facilitateurs circulent dans les rangées pour challenger la précision des briques [CONTRAINTES] et [FORMAT]."
    )

    # --- MODULE 4 ---
    _render_module_block(
        d,
        code="MODULE 4",
        titre="L'IA comme assistant personnel d'apprentissage (Gems, NotebookLM & révision active)",
        jour_label="JOUR 1 — VENDREDI 13 NOVEMBRE 2026",
        horaire="14h15 – 15h30",
        duree="1 h 15 (75 min)",
        responsable="Formateur principal & Facilitateurs",
        outils="Gemini (création de **Gems**), **NotebookLM** (Guide d'étude, Flashcards, Quiz, Résumé Audio), Gemini Live (simulation d'oral).",
        livrable="Kit complet de révision d'un chapitre (`02_Kit_Revision_Module4` : Fiche de synthèse + 10 questions + 5 exercices progressifs + mini-test QCM).",
        objectifs=[
            "Utiliser l'IA selon les principes des sciences cognitives (**rappel actif**, **questionnement socratique**, **élaboration progressive**) plutôt qu'en lecture passive.",
            "Paramétrer un **Gem** personnalisé dans Gemini (ou un prompt système réutilisable) agissant comme tuteur permanent d'une Unité d'Enseignement.",
            "Exploiter un cours PDF dans **NotebookLM** pour générer automatiquement une fiche de synthèse, un quiz d'autoévaluation, des flashcards et un résumé audio."
        ],
        chrono_rows=[
            ("14h15–14h30", "15 min", "Exposé & Sciences cognitives",
             "Pourquoi relire 10 fois son cahier est inefficace : présentation du *rappel actif* (se tester) et du *mode socratique* (demander à l'IA de nous poser des questions plutôt que de donner la réponse tout de suite).",
             "Réflexion sur leurs propres habitudes de révision à l'approche des examens semestriels."),
            ("14h30–14h50", "20 min", "Démo Gems & NotebookLM",
             "Démo en 2 volets sur l'écosystème Google AI Plus : 1) Création d'un **Gem** « Tuteur UY1 » dans Gemini avec instructions personnalisées ; 2) Import d'un chapitre de cours PDF dans **NotebookLM** → génération en 1 clic d'un Guide d'étude, de Flashcards et lancement de l'*Audio Overview*.",
             "Les étudiants suivent les clics à l'écran et préparent le PDF de cours qu'ils ont apporté (ou téléchargent un PDF d'exemple du dossier partagé)."),
            ("14h50–15h20", "30 min", "Atelier pratique",
             "Production du Kit de Révision : chaque participant transforme un chapitre réel de son programme en (1) fiche de synthèse, (2) 10 questions de révision, (3) 5 exercices progressifs corrigés et (4) un mini-test QCM.",
             "Travail individuel sur Gemini + NotebookLM. Les facilitateurs distribuent par clé USB ou lien local des chapitres PDF par filière à ceux qui n'en avaient pas apporté."),
            ("15h20–15h30", "10 min", "Simulation d'oral",
             "Démonstration collective d'une simulation d'interrogation orale (un étudiant volontaire répond à 2 questions posées par le Tuteur IA), puis départ en pause.",
             "Sauvegarde du Kit de révision complet dans le sous-dossier `02_Kit_Revision_Module4`."),
        ],
        demos=[
            ("Paramétrage d'un « Gem » Tuteur Socratique personnalisé dans Gemini",
             "Montrer comment configurer une fois pour toutes les instructions d'un Gem (ou les coller en début de conversation si on est sur le Plan B gratuit) pour transformer Gemini en répétiteur universitaire.",
             "INSTRUCTIONS SYSTÈME POUR CRÉER UN GEM « TUTEUR SOCRATIQUE UY1 »",
             "[RÔLE] Tu es mon tuteur universitaire personnel pour la Faculté des Sciences de l'Université de Yaoundé I.\n"
             "[CONTEXTE] Je prépare mes examens semestriels. Je vais te fournir le plan ou le contenu de mes chapitres de cours.\n"
             "[OBJECTIF] M'aider à maîtriser profondément le cours par le rappel actif et la pratique graduée, sans jamais faire le travail à ma place.\n"
             "[INSTRUCTIONS DE COMPORTEMENT]\n"
             "1. Quand je te soumets un chapitre, commence par identifier les 3 prérequis indispensables et vérifie en me posant 2 questions courtes si je les maîtrise.\n"
             "2. Explique ensuite les concepts difficiles en allant de l'intuition physique/biologique vers le formalisme mathématique.\n"
             "3. Lorsque je te demande un exercice, donne d'abord uniquement l'énoncé et attends ma proposition de réponse avant de donner un indice puis le corrigé.\n"
             "[CONTRAINTES] Ton ton est encourageant mais scientifiquement exigeant. Signale immédiatement toute confusion d'unité ou de théorème.",
             "Souligner que grâce aux **Gems** inclus dans Google AI Plus, l'étudiant n'a plus besoin de retaper ces consignes à chaque séance de révision."),
            ("Génération d'un Kit complet de révision d'un chapitre (Synthèse + Questions + Exercices + QCM)",
             "Ce prompt permet de produire en une seule commande structurée les 4 éléments du livrable du Module 4 à partir d'un texte ou PDF de cours.",
             "PROMPT DE GÉNÉRATION DU KIT DE RÉVISION (À UTILISER DANS GEMINI OU NOTEBOOKLM)",
             "[RÔLE] Agis comme un enseignant-chercheur spécialiste de ma filière à l'Université de Yaoundé I.\n"
             "[CONTEXTE] Voici le contenu du chapitre de cours que je dois réviser : [COLLER LE TEXTE OU JOINDRE LE PDF DU CHAPITRE].\n"
             "[OBJECTIF] Génère un kit de révision actif complet pour préparer mon contrôle continu et mon examen final.\n"
             "[INSTRUCTIONS] Produis successivement les 4 sections suivantes en te basant strictement sur le cours fourni :\n"
             "Section 1 — FICHE DE SYNTHÈSE : les définitions exactes, les formules/mécanismes essentiels, et les 3 pièges classiques d'examen.\n"
             "Section 2 — 10 QUESTIONS DE COURS : de compréhension et de réflexion (avec réponses synthétiques cachées en fin de section).\n"
             "Section 3 — 5 EXERCICES PROGRESSIFS : 2 exercices d'application directe, 2 exercices intermédiaires et 1 problème de synthèse, tous accompagnés d'un corrigé détaillé étape par étape.\n"
             "Section 4 — MINI-TEST D'AUTOÉVALUATION : 5 QCM à 4 choix (A, B, C, D) avec une seule bonne réponse et l'explication de pourquoi les 3 autres choix sont faux.\n"
             "[CONTRAINTES] N'utilise aucune notion hors programme par rapport au document joint. Vérifie chaque formule.\n"
             "[FORMAT] Utilise des titres Markdown hiérarchisés et des tableaux pour les formules clés.",
             "Montrer comment exporter directement ce résultat vers Google Docs en un clic depuis le bas de la réponse Gemini.")
        ],
        atelier_consignes=[
            "• **Atelier Module 4 (30 min) :** Importez un chapitre de cours de votre filière dans **NotebookLM** ou **Gemini**.",
            "• Exécutez le prompt du Kit de Révision pour générer : (1) votre fiche de synthèse, (2) vos 10 questions de révision, (3) vos 5 exercices progressifs corrigés, (4) votre mini-test de 5 QCM.",
            "• **Bonus Google AI Plus :** Créez votre premier **Gem** dédié à votre matière principale du semestre.",
            "• Enregistrez le document complet dans `02_Kit_Revision_Module4`."
        ],
        attendu=[
            "100 % des participants ont un document de révision complet (4 sections) généré sur un vrai cours de leur filière et sauvegardé dans leur Portfolio Drive."
        ],
        erreurs=[
            ("L'étudiant n'a pas apporté de cours en PDF sur sa clé ou son téléphone",
             "Oubli de la consigne envoyée à J-2.",
             "Utiliser immédiatement le dossier partagé `CORPUS_COURS_UY1_PAR_FILIERE/` mis à disposition par les facilitateurs (contenant 1 PDF type pour chacune des 8 filières)."),
            ("Générer un QCM sans demander l'explication des mauvaises réponses (distracteurs)",
             "Un QCM qui indique seulement « Réponse : B » n'apprend rien à l'étudiant.",
             "Exiger systématiquement dans le prompt : *« Explique pourquoi la bonne réponse est exacte et pourquoi chacun des 3 distracteurs est faux. »*")
        ],
        questions_anim=[
            "• « En combien de temps auriez-vous préparé à la main ces 10 questions, ces 5 exercices et ce QCM ? Et comment allez-vous maintenant utiliser les 2 heures économisées pour pratiquer réellement ? »"
        ],
        plan_b=[
            "• **Fonctionnalité Gems indisponible sur un compte gratuit (Plan B) :** Faire enregistrer les instructions système du tuteur en tête d'un document Google Docs intitulé `Mon_Tuteur_Prompt_Maître` qu'il suffit de copier-coller au début d'une discussion Gemini."
        ],
        repartition="Facilitateurs distribuent les PDF de secours par filière dans les 3 premières minutes de l'atelier et contrôlent la présence des 4 sections du Kit."
    )

    # --- MODULE 5 & CLÔTURE J1 ---
    _render_module_block(
        d,
        code="MODULE 5 & CLÔTURE J1",
        titre="Synthèse, Défi pratique de fin de journée & Quiz d'évaluation Jour 1",
        jour_label="JOUR 1 — VENDREDI 13 NOVEMBRE 2026",
        horaire="15h45 – 16h30 (30 min Défi M5 + 15 min Quiz & Clôture J1)",
        duree="45 min",
        responsable="Formateur principal, Facilitateurs & Coordination",
        outils="Gemini, NotebookLM, Google Drive, Formulaire / Fiche Quiz Jour 1.",
        livrable="Défi J1 résolu + au moins 5 prompts R-C-O-I-C-F-E validés dans le Portfolio + Quiz Jour 1 complété.",
        objectifs=[
            "Mobiliser en autonomie et sous contrainte de temps (20 minutes) la méthode **R-C-O-I-C-F-E** pour résoudre une tâche académique complète de bout en bout.",
            "Valider avec un facilitateur les livrables du Jour 1 dans le Portfolio Google Drive (comptant pour les 30 % d'exercices individuels).",
            "Évaluer les acquis théoriques et pratiques de la première journée via le Quiz J1 et préparer les équipes du Jour 2."
        ],
        chrono_rows=[
            ("15h45–15h50", "5 min", "Brief du Défi J1",
             "Présentation du sprint chronométré de 20 minutes : « Vous avez demain matin un TD surprise sur un sujet que vous maîtrisez mal. Construisez en 20 minutes avec R-C-O-I-C-F-E votre plan d'attaque, votre fiche méthodologique et 2 exercices types résolus. »",
             "Ouverture d'un nouveau document dans le Portfolio Drive."),
            ("15h50–16h10", "20 min", "Sprint individuel",
             "Affichage d'un compte à rebours géant de 20 minutes à l'écran. Le formateur observe sans donner la solution.",
             "Rédaction autonome du prompt R-C-O-I-C-F-E, exécution, itération critique et mise en forme du livrable. Les facilitateurs pointent sur leur grille la validation du Portfolio J1."),
            ("16h10–16h15", "5 min", "Débriefing Défi",
             "Mise en valeur de 2 productions exemplaires issues de filières différentes.",
             "Partage d'expérience rapide."),
            ("16h15–16h25", "10 min", "Quiz Jour 1",
             "Passation du Quiz de fin de Jour 1 (10 questions : LLM, tokens, écosystème Google AI Plus, R-C-O-I-C-F-E, choix des outils) sur papier ou Google Forms + correction flash des 3 questions les plus discriminantes.",
             "Réponse individuelle au Quiz J1."),
            ("16h25–16h30", "5 min", "Clôture J1",
             "Félicitations pour l'intensité de la journée. Annonce du programme du Jour 2 (Recherche scientifique, Analyse PDF, Résolution par filière, Éthique V.É.R.I.F. et Grand Challenge à 50 %). Rappel : arrivée à **08h00 précises** samedi matin.",
             "Rangement des postes du CUTI, restitution du matériel prêté."),
        ],
        demos=[
            ("Structure attendue pour le Sprint du Module 5",
             "Afficher ce canevas à l'écran pendant les 20 minutes du défi pour guider le travail autonome des étudiants.",
             "CANEVAS DE RENDU DU DÉFI PRATIQUE DE FIN DE JOURNÉE 1",
             "1. Sujet académique ciblé (Filière + UE + Niveau) : ....................................................\n"
             "2. Outil(s) sélectionné(s) et justification en 1 phrase : ...............................................\n"
             "3. Mon prompt R-C-O-I-C-F-E complet (avec les 7 balises explicites) : ...................................\n"
             "4. Ma relance d'amélioration / auto-critique envoyée à l'IA : ...........................................\n"
             "5. Résultat final obtenu et point précis que j'ai vérifié moi-même : ....................................",
             "Rappeler que c'est la démarche méthodologique (étapes 3, 4 et 5) qui est évaluée par les facilitateurs.")
        ],
        atelier_consignes=[
            "• **Sprint autonome (20 min chrono) :** Sans aide du formateur, traitez un sujet de TD de votre filière en remplissant les 5 rubriques du canevas projeté.",
            "• Appelez le facilitateur de votre îlot dès que vous avez terminé pour qu'il coche la validation « Portfolio J1 » à côté de votre nom."
        ],
        attendu=[
            "Chaque participant présent a fait viser son dossier Google Drive Jour 1 par son facilitateur d'îlot et a remis son Quiz J1."
        ],
        erreurs=[
            ("Copier le résultat de l'IA sans conserver le texte du prompt R-C-O-I-C-F-E qui a permis de l'obtenir",
             "Perte de la traçabilité méthodologique et impossibilité d'enrichir sa bibliothèque de prompts.",
             "Exiger que le prompt figure toujours dans un encadré au-dessus de la réponse dans le document sauvegardé.")
        ],
        questions_anim=[
            "• « Quel est l'apprentissage numéro 1 que vous retenez de cette première journée et que vous allez appliquer dès ce week-end ? »"
        ],
        plan_b=[
            "• **Si Google Forms ne charge pas à 16h15 :** Distribuer les exemplaires papier pré-imprimés du Quiz J1 ou projeter les 10 questions à l'écran en faisant répondre les étudiants sur une demi-feuille numérotée de 1 à 10."
        ],
        repartition="Facilitateurs contrôlent et pointent les Portfolios J1 sur la fiche de suivi ; Coordination collecte les Quiz J1."
    )
