#!/usr/bin/env python3
"""Génération de :
1. livrables/01_Programme_et_Syllabus/AIBC_Syllabus_Officiel.tex & .pdf
2. livrables/01_Programme_et_Syllabus/AIBC_Programme_Horaire.tex & .pdf
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import latex_doc

# Monkey-patch org_docx before importing docs_organisation
sys.modules["org_docx"] = latex_doc
import docs_organisation as do


def generate_syllabus():
    orig_save = latex_doc.Doc.save

    def custom_save(self, path, pdf=True):
        # Insérer avant le message final les sections Méthodologie, Ressources et Compétences (Sections VII, VIII, X, XI de l'esquisse)
        self.h1("X. Méthodologie pédagogique et ressources nécessaires")
        self.h2("10.1. Les 6 piliers de la méthodologie active (30 % théorie / 70 % pratique)")
        self.numbered([
            "**Apprentissage par démonstration en direct :** Chaque concept et chaque outil est démontré en temps réel à l'écran par le formateur.",
            "**Apprentissage par la pratique immédiate :** Les participants reproduisent et adaptent immédiatement les manipulations sur les postes du CUTI ou leurs appareils personnels.",
            "**Apprentissage par problèmes universitaires :** Tous les exercices partent de situations réelles (TD, examens, rapports de TP, articles scientifiques).",
            "**Apprentissage interdisciplinaire :** Les exemples et corpus couvrent les 8 filières de la Faculté des Sciences (Mathématiques, Physique, Chimie, Biologie, Biochimie, Microbiologie, Géosciences, Informatique).",
            "**Apprentissage collaboratif :** Travail en binômes de proximité et en équipes lors du Challenge SMART STUDENT 2.0.",
            "**Évaluation formative continue :** Quiz flash et revues de Portfolio par les facilitateurs à la fin de chaque journée.",
        ])
        self.h2("10.2. Ressources et matériels requis")
        self.table(
            ["Pour chaque participant", "Pour l'organisation (AEFAS & CUTI)"],
            [
                (
                    "• Un smartphone ou ordinateur portable (aucun PC haut de gamme requis) ou l'accès à un poste fixe du CUTI.\n"
                    "• Un navigateur web récent (Chrome, Edge, Firefox) et une adresse Gmail personnelle active.\n"
                    "• Sa carte d'étudiant UY1, son certificat de scolarité ou son reçu d'inscription (pour l'activation Google AI Plus via SheerID).\n"
                    "• Un ou deux supports de cours en PDF de sa filière.",
                    "• Salle informatique du CUTI équipée de postes fixes, vidéoprojecteur HD et sonorisation.\n"
                    "• Connexion Internet stable + routeurs 4G de secours + kit hors-ligne sur clés USB.\n"
                    "• Multiprises, rallonges électriques et alimentation de secours.\n"
                    "• Équipe de facilitateurs (1 pour 15 à 20 participants) et Desk d'activation Google AI Plus."
                )
            ],
            widths=[8.8, 8.8],
            zebra=False
        )
        self.h1("XI. Compétences visées, livrables et certification")
        self.para(
            "À l'issue des deux journées, chaque participant maîtrise un système complet d'apprentissage et de production "
            "scientifique assisté par l'IA et repart avec une attestation officielle de participation délivrée par l'AEFAS "
            "et les autorités de la Faculté des Sciences (sous réserve d'assiduité et de validation du Portfolio)."
        )
        orig_save(self, path, pdf=pdf)

    latex_doc.Doc.save = custom_save
    do.build_syllabus()
    latex_doc.Doc.save = orig_save


def generate_horaire():
    # Générer une version 2 pages (Jour 1 = page 1, Jour 2 = page 2) avec objectifs et livrables
    d = latex_doc.Doc("Programme horaire officiel", landscape=True)
    d.raw(r"\vspace{-8pt}")
    d.raw(r"\begin{center}")
    d.raw(r"{\large\bfseries\color{aefasgreen} PROGRAMME HORAIRE OFFICIEL $\cdot$ AI BOOST CAMP : SMART STUDENT 2.0}\\[1pt]")
    d.raw(r"{\scriptsize\color{aefasgrey} Vendredi 13 et Samedi 14 novembre 2026 $\cdot$ CUTI, Université de Yaoundé I $\cdot$ AEFAS \& Clubs Académiques $\cdot$ Contact : 657 09 73 69}")
    d.raw(r"\end{center}\vspace{-8pt}")

    d.banner(
        "JOUR 1 : VENDREDI 13 NOVEMBRE 2026 (08h00 à 16h30) : COMPRENDRE L'IA ET LE PROMPT ENGINEERING",
        sub="Objectif J1 : Activer Google AI Plus (12 mois gratuits), comprendre les LLM et maîtriser la méthode R-C-O-I-C-F-E."
    )
    d.raw(r"\vspace{-4pt}")
    d.table(
        ["Horaire", "Durée", "Module / Séquence", "Objectifs opérationnels & Livrables attendus (30 % théorie / 70 % pratique)", "Responsable"],
        do.PROG_J1,
        widths=[2.5, 1.4, 6.8, 12.4, 3.2],
        size=8.4
    )
    d.raw(r"\vspace{-4pt}")
    d.box(
        "À préparer pour le Jour 1 et Fil rouge méthodologique",
        [
            "• Apporter : Carte d'étudiant UY1 (ou certificat de scolarité / reçu d'inscription) pour l'activation Google AI Plus (https://one.google.com/ai-student?g1_landing_page=75) + appareil chargé + 1 cours en PDF.",
            "• Méthode fil rouge J1 : R-C-O-I-C-F-E (Rôle, Contexte, Objectif, Instructions, Contraintes, Format, Exemples)."
        ]
    )

    d.page_break()
    d.raw(r"\vspace{-8pt}")
    d.raw(r"\begin{center}")
    d.raw(r"{\large\bfseries\color{aefasgreen} PROGRAMME HORAIRE OFFICIEL $\cdot$ JOUR 2 (SAMEDI 14 NOVEMBRE 2026)}\\[1pt]")
    d.raw(r"{\scriptsize\color{aefasgrey} Productivité, recherche documentaire, analyse PDF, résolution scientifique par filière et Challenge final}")
    d.raw(r"\end{center}\vspace{-8pt}")

    d.banner(
        "JOUR 2 : SAMEDI 14 NOVEMBRE 2026 (08h00 à 17h30) : RECHERCHE, SCIENCES & CHALLENGE FINAL",
        sub="Objectif J2 : Explorer la littérature scientifique, analyser des PDF (NotebookLM), résoudre des problèmes par filière, vérifier (V.É.R.I.F.) et pitcher."
    )
    d.raw(r"\vspace{-4pt}")
    d.table(
        ["Horaire", "Durée", "Module / Séquence", "Objectifs opérationnels & Livrables attendus (Ateliers par filière & Challenge)", "Responsable"],
        do.PROG_J2,
        widths=[2.5, 1.4, 6.8, 12.4, 3.2],
        size=8.4
    )
    d.raw(r"\vspace{-4pt}")
    d.box(
        "Barème d'évaluation et Protocole V.É.R.I.F.",
        [
            "• Barème officiel : Exercices individuels & Portfolio Google Drive (30 %) + Participation active aux ateliers (20 %) + Challenge final SMART STUDENT 2.0 en équipes (50 %).",
            "• Contrôle qualité obligatoire : V.É.R.I.F. (Vérifier les sources, Évaluer la cohérence, Recouper au moins 2 sources, Identifier les biais et hallucinations, Finaliser soi-même)."
        ]
    )

    d.save(os.path.join(latex_doc.LIV, "01_Programme_et_Syllabus", "AIBC_Programme_Horaire.tex"))


if __name__ == "__main__":
    generate_syllabus()
    generate_horaire()
