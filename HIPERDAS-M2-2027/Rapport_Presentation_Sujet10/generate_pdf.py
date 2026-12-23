#!/usr/bin/env python3
"""Génère le PDF du mini-rapport de présentation (sujet 10)."""

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Rapport_Positionnement_Sujet10" / ".pydeps"))

from fpdf import FPDF

DIR = Path(__file__).parent
OUT = DIR / "rapport_presentation_sujet10.pdf"
LOGO_SRC = Path(__file__).resolve().parent.parent / "Rapport_Positionnement_Sujet10" / "logo_universite.png"
LOGO = DIR / "logo_universite.png"

FONT = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
FONT_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
FONT_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
FONT_BI = "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"


class Rapport(FPDF):
    def header(self):
        if self.page_no() == 1:
            return
        y = 12
        self.set_xy(self.l_margin, y)
        self.set_font("Serif", "", 8.5)
        self.set_text_color(40, 40, 40)
        self.cell(self.epw / 2, 5, "Université de Yaoundé I - HIPERDAS", align="L")
        self.cell(self.epw / 2, 5, "Sujet n°10 : CNN distribués", align="R")
        self.set_draw_color(30, 30, 30)
        self.line(self.l_margin, y + 6.2, self.w - self.r_margin, y + 6.2)
        self.set_y(y + 10)
        self.set_text_color(0, 0, 0)

    def footer(self):
        self.set_y(-16)
        self.set_draw_color(30, 30, 30)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.set_y(-13.5)
        self.set_font("Serif", "", 8.5)
        self.set_text_color(40, 40, 40)
        self.cell(self.epw / 2, 5, "MFENJOU Anas Cherif", align="L")
        self.cell(self.epw / 2, 5, str(self.page_no()), align="R")
        self.set_text_color(0, 0, 0)

    def section(self, num, title):
        if self.get_y() > 230:
            self.add_page()
        self.ln(3.2)
        self.set_font("Serif", "B", 12)
        self.multi_cell(0, 6.0, f"{num}.  {title}")
        self.ln(1.2)

    def p(self, text):
        self.set_font("Serif", "", 11)
        self.multi_cell(0, 5.5, text, align="J")
        self.ln(1.4)

    def bullet(self, text):
        x0 = self.l_margin
        self.set_x(x0)
        self.set_font("Serif", "", 11)
        self.cell(6, 5.5, "-")
        self.set_x(x0 + 6)
        self.multi_cell(self.epw - 6, 5.5, text, align="J")
        self.ln(0.7)

    def numbered(self, n, text):
        x0 = self.l_margin
        self.set_x(x0)
        self.set_font("Serif", "", 11)
        self.cell(7, 5.5, f"{n}.")
        self.set_x(x0 + 7)
        self.multi_cell(self.epw - 7, 5.5, text, align="J")
        self.ln(1.1)

    def col_lines(self, x, w, y, lines):
        cy = y
        for font, size, h, txt in lines:
            self.set_xy(x, cy)
            self.set_font("Serif", font, size)
            self.cell(w, h, txt, align="C")
            cy += h


def draw_official_header(pdf: Rapport, logo: Path):
    y0 = 14
    left_x, left_w = 22, 62
    right_w = 62
    right_x = 210 - 22 - right_w
    logo_w = 24
    logo_x = (210 - logo_w) / 2.0

    left = [
        ("B", 8.0, 3.85, "REPUBLIQUE DU CAMEROUN"),
        ("I", 7.8, 3.7, "Paix - Travail - Patrie"),
        ("", 7.0, 3.3, "-.-.-.-"),
        ("B", 8.2, 4.0, "UNIVERSITÉ DE YAOUNDÉ I"),
        ("B", 8.0, 3.8, "Faculté des Sciences"),
        ("I", 7.8, 3.7, "Département d'Informatique"),
        ("", 7.8, 3.7, "B.P. 812 Yaoundé"),
    ]
    right = [
        ("B", 8.0, 3.85, "REPUBLIC OF CAMEROON"),
        ("I", 7.8, 3.7, "Peace - Work - Fatherland"),
        ("", 7.0, 3.3, "-.-.-.-"),
        ("B", 8.2, 4.0, "UNIVERSITY OF YAOUNDÉ I"),
        ("B", 8.0, 3.8, "Faculty of Science"),
        ("I", 7.8, 3.7, "Department of Computer Science"),
        ("", 7.8, 3.7, "P.O. Box 812 Yaoundé"),
    ]

    pdf.col_lines(left_x, left_w, y0, left)
    pdf.col_lines(right_x, right_w, y0, right)
    if logo.exists():
        pdf.image(str(logo), x=logo_x, y=y0 - 0.4, w=logo_w)

    pdf.set_y(y0 + 27.8)
    pdf.set_draw_color(0, 0, 0)
    pdf.set_line_width(0.65)
    pdf.line(22, pdf.get_y(), 188, pdf.get_y())
    pdf.ln(3.2)

    pdf.set_font("Serif", "", 10)
    pdf.cell(0, 5.0, "HIPERDAS, Master 2 Informatique Fondamentale", align="C")
    pdf.ln(4.8)
    pdf.set_font("Serif", "", 10)
    pdf.cell(0, 5.0, "Spécialité : Systèmes et Réseaux", align="C")
    pdf.ln(6.2)
    pdf.set_font("Serif", "B", 13.2)
    pdf.cell(0, 6.2, "Mini-rapport de présentation", align="C")
    pdf.ln(6.4)
    pdf.set_font("Serif", "B", 11.2)
    pdf.multi_cell(
        0,
        5.6,
        "Sujet n°10 : Apprentissage distribué des CNNs\nsur un réseau de smartphones",
        align="C",
    )
    pdf.ln(2.4)
    pdf.set_font("Serif", "", 10.5)
    pdf.cell(0, 5.2, "MFENJOU ANAS CHERIF    21T2330         Date : 2 septembre 2026", align="C")
    pdf.ln(5.0)
    pdf.set_font("Serif", "I", 9.5)
    pdf.cell(0, 4.8, "Séance de travail du 1er septembre 2026 (visio)", align="C")
    pdf.ln(5.6)
    pdf.set_line_width(0.35)
    pdf.line(22, pdf.get_y(), 188, pdf.get_y())
    pdf.ln(3.6)


def main():
    if LOGO_SRC.exists():
        shutil.copyfile(LOGO_SRC, LOGO)

    pdf = Rapport(format="A4", unit="mm")
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.set_margins(22, 16, 22)
    pdf.add_font("Serif", "", FONT)
    pdf.add_font("Serif", "B", FONT_B)
    pdf.add_font("Serif", "I", FONT_I)
    pdf.add_font("Serif", "BI", FONT_BI)
    pdf.add_page()
    draw_official_header(pdf, LOGO)

    pdf.section("1", "Objet de ce compte rendu")
    pdf.p(
        "Ce texte reprend ce que j'ai présenté en séance, puis ce que l'enseignant a demandé "
        "ensuite : concevoir l'environnement de simulation, m'accorder avec Eric et Audrey sur "
        "le même environnement, et fixer les technologies sur lesquelles je vais travailler."
    )

    pdf.section("2", "Ce que j'ai présenté")
    pdf.p(
        "Mon sujet porte sur l'apprentissage distribué de CNNs sur un réseau de smartphones, "
        "pas sur un cluster. La question que je retiens : comment partitionner les données, "
        "synchroniser les mises à jour et agréger les contributions de N smartphones Android "
        "pour entraîner un CNN."
    )
    pdf.p(
        "Sur le corpus du sujet 10, j'ai surtout dit où chaque texte s'arrête. Guebou donne un "
        "CNN parallèle (speedup 2,075, accuracy 50 %) mais reste en mémoire partagée. Zhang "
        "orchestre une flotte (Gobannos, PhoneFleet, horloge UDP à 60 μs) pour de la mesure "
        "physique, pas pour un CNN. Salem est le plus proche du ML sur téléphones (score EV, "
        "allocation) mais agrège des prédictions de régression. Les dépôts Android donnent le "
        "cycle de vie d'une tâche, pas des tenseurs."
    )
    pdf.p(
        "Des sujets 8, 11 et 14, je n'ai gardé que ce qui me sert : Jiang (données locales, "
        "partage de paramètres), GREAT (liens peu fiables), Messi (façon de mesurer speedup et "
        "agrégation). Aucun texte, pris seul, n'entraîne un CNN sur une flotte."
    )
    pdf.p(
        "Le test annoncé : d'abord une baseline CNN sur PC (MNIST ou CIFAR-10 réduit, séquentiel "
        "puis multi-processus). Ensuite, maintenant, une simulation FedAvg : shards, N workers "
        "Python, moyenne des poids. L'idée à vérifier est celle que Salem ne traite pas : un CNN "
        "s'agrège par les poids, pas par les prédictions. Android, les dépôts et le profil "
        "batterie viennent après."
    )

    pdf.section("3", "Consignes après la présentation")
    pdf.p("L'enseignant a demandé trois choses.")
    pdf.numbered("1", "Concevoir l'environnement de simulation (plus seulement en parler).")
    pdf.numbered(
        "2",
        "M'accorder avec Eric et Audrey sur le même environnement, pour ne pas chacun bricoler un banc incompatible.",
    )
    pdf.numbered("3", "Fixer les technologies sur lesquelles je vais travailler.")

    pdf.section("4", "Environnement de simulation que je propose")
    pdf.p(
        "Je propose un banc unique, sur PC, qui simule une flotte sans téléphones réels. "
        "Eric, Audrey et moi branchons ensuite notre modèle dessus. Ce qui est commun, et ce "
        "que je veux caler avec eux :"
    )
    pdf.bullet("un processus coordinateur (serveur) ;")
    pdf.bullet("N workers, chacun avec un sous-jeu local (shard) ;")
    pdf.bullet("des rounds : entraînement local, envoi des paramètres, agrégation, redistribution ;")
    pdf.bullet("des nœuds qui peuvent rater un round (absents) ;")
    pdf.bullet("les mêmes leviers : N, taille des shards, fréquence de synchro, taux d'absents ;")
    pdf.bullet("le même journal : temps, volume échangé, et la métrique de qualité de chacun.")
    pdf.ln(0.6)
    pdf.p(
        "Ce qui reste le mien, une fois le banc partagé : un petit CNN, agrégation FedAvg "
        "(moyenne des poids), jeu MNIST ou CIFAR-10 réduit. Je ne décide pas à leur place de "
        "leur modèle. Je leur propose seulement que le worker sache « entraîner localement puis "
        "renvoyer un paquet de paramètres ». Chez moi ce paquet, ce sont les poids du CNN."
    )
    pdf.p(
        "Je ne prétends pas qu'on se soit déjà mis d'accord. C'est la base que je mets sur la table."
    )

    pdf.section("5", "Technologies")
    pdf.p("Pour la simulation, tout de suite :")
    pdf.bullet("Python 3 ;")
    pdf.bullet("PyTorch et torchvision (CNN, chargement MNIST / CIFAR, state_dict à moyenner) ;")
    pdf.bullet("multiprocessing : un process = un worker ;")
    pdf.bullet("fichiers ou sockets pour échanger les poids avec le coordinateur ;")
    pdf.bullet("un journal CSV (temps, accuracy, N, synchro, volume).")
    pdf.ln(0.6)
    pdf.p(
        "PyTorch, pour moi, parce que moyenner des state_dict est direct pour FedAvg. Je n'ouvre "
        "pas TensorFlow maintenant : un seul cadre suffit."
    )
    pdf.p(
        "Plus tard, pas dans le premier banc : Flask pour un vrai serveur (motif PhoneFleet), "
        "puis un client Android mince (TensorFlow Lite ou PyTorch Mobile). Ce n'est pas le "
        "premier livrable."
    )

    pdf.section("6", "Accord avec Eric et Audrey, et suite")
    pdf.p(
        "D'ici qu'on se parle, je commence le squelette coordinateur + workers + journal, sans "
        "figer leur modèle. Ce qu'il faudra verrouiller à trois : le langage (Python), le contrat "
        "d'un worker, le déroulement d'un round, le format du journal. Ce que je garde : CNN, "
        "FedAvg, images."
    )
    pdf.p(
        "Ensuite je pose la baseline Guebou sur le même code, puis je fais tourner FedAvg en "
        "faisant varier N et la synchro."
    )

    pdf.output(str(OUT))
    print(f"Pages: {pdf.pages_count}")
    print(f"Wrote: {OUT}")


if __name__ == "__main__":
    main()
