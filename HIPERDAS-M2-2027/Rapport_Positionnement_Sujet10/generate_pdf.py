#!/usr/bin/env python3
"""Génère le PDF du rapport de positionnement (sujet 10)."""

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / ".pydeps"))

from fpdf import FPDF

DIR = Path(__file__).parent
OUT = DIR / "rapport_positionnement_sujet10.pdf"
LOGO_SRC = Path(
    "/home/cherifmfenjou/.cursor/projects/home-cherifmfenjou-Projects-HIPERDAS-M2-2027"
    "/assets/image-removebg-preview_1_-869ab1ad-5423-4b3e-84f1-0aa308152e92.png"
)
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
        self.ln(3.8)
        self.set_font("Serif", "B", 12)
        self.multi_cell(0, 6.0, f"{num}.  {title}")
        self.ln(1.4)

    def p(self, text):
        self.set_font("Serif", "", 11)
        self.multi_cell(0, 5.55, text, align="J")
        self.ln(1.8)

    def item(self, n, title, text):
        self.set_font("Serif", "B", 11)
        self.multi_cell(0, 5.55, f"{n}.  {title}")
        self.ln(0.5)
        self.set_font("Serif", "", 11)
        self.multi_cell(0, 5.55, text, align="J")
        self.ln(2.2)

    def ref(self, n, text):
        x0 = self.l_margin
        self.set_x(x0)
        self.set_font("Serif", "", 9.5)
        w_num = 9
        self.cell(w_num, 4.9, f"[{n}]")
        self.set_x(x0 + w_num)
        self.multi_cell(self.epw - w_num, 4.9, text, align="J")
        self.ln(1.3)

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
    pdf.cell(0, 5.0, "HIPERDAS, Master 1 Informatique Fondamentale", align="C")
    pdf.ln(4.8)
    pdf.set_font("Serif", "", 10)
    pdf.cell(0, 5.0, "Spécialité : Systèmes et Réseaux", align="C")
    pdf.ln(6.6)
    pdf.set_font("Serif", "B", 13.2)
    pdf.cell(0, 6.2, "Rapport de positionnement bibliographique", align="C")
    pdf.ln(6.8)
    pdf.set_font("Serif", "B", 11.2)
    pdf.multi_cell(
        0,
        5.6,
        "Sujet n°10 : Apprentissage distribué des CNNs\nsur un réseau de smartphones",
        align="C",
    )
    pdf.ln(3.0)
    pdf.set_font("Serif", "", 10.5)
    pdf.cell(0, 5.2, "Étudiant : MFENJOU Anas Cherif          Date : août 2026", align="C")
    pdf.ln(6.2)
    pdf.set_line_width(0.35)
    pdf.line(22, pdf.get_y(), 188, pdf.get_y())
    pdf.ln(4.0)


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

    pdf.section("1", "Introduction et formulation du sujet")
    pdf.p(
        "Mon sujet porte sur l'apprentissage distribué de réseaux de neurones convolutifs (CNNs) "
        "sur un réseau de smartphones, plutôt que sur un cluster de serveurs ou de GPU. En le lisant, "
        "j'y vois trois questions qui se croisent. D'abord, un CNN coûte cher à entraîner dès que le "
        "volume d'images grandit. Ensuite, il faut répartir données et calculs entre des nœuds qui n'ont "
        "ni la même puissance ni la même disponibilité. Enfin, le téléphone impose ses propres limites : "
        "batterie, mémoire, Wi-Fi instable, permissions Android, et besoin de synchroniser les mises à jour."
    )
    pdf.p(
        "Le corpus obligatoire du sujet 10 se compose du mémoire de Guebou sur les CNN parallèles [1], "
        "de l'article de Zhang et al. sur une flotte de smartphones [2], de l'architecture de Salem [3] "
        "et des dépôts de calcul volontaire Android [4]. J'y ajoute aussi le deep learning distribué "
        "cloud et smartphones de Jiang et al. [6], ainsi que la parallélisation d'un apprentissage par "
        "renforcement [5]."
    )
    pdf.p(
        "La question que je retiens est la suivante : comment partitionner les données, synchroniser "
        "les mises à jour et agréger les contributions de N smartphones Android pour entraîner un CNN ?"
    )

    pdf.section("2", "Synthèse critique des documents du sujet 10")
    pdf.p(
        "Le mémoire de Guebou [1] applique un CNN à la détection du paludisme sur des images de "
        "frottis sanguins. Le texte est dense sur les fondements (couches, convolution, SGD synchrone "
        "ou asynchrone). J'ai dû le relire par morceaux. L'apport principal, pour moi, n'est pas le "
        "diagnostic médical en soi, mais le constat que l'entraînement séquentiel devient trop long, "
        "et la réponse proposée : un parallélisme de données centré sur la partie convolutive, exécuté "
        "sur une machine à 8 cœurs. Les résultats rapportés indiquent un speedup d'environ 2,075, pour "
        "une accuracy de 50 %. L'auteure évoque aussi le parallélisme de modèle et le pipeline, et ouvre, "
        "en perspective, vers un cadre distribué. C'est précisément cet écart que mon sujet doit combler : "
        "on reste ici en mémoire partagée, pas sur un réseau de téléphones."
    )
    pdf.p(
        "Zhang et al. [2] montrent qu'une collection de smartphones peut former un réseau de capteurs "
        "mécaniques utilisable sur le terrain. L'architecture couple une application Android (Gobannos) "
        "et un serveur de contrôle (PhoneFleet). Un protocole UDP atteint une précision d'horloge "
        "d'environ 60 μs. Les essais (chaîne de téléphones, mesures d'accélération) confirment qu'on "
        "peut orchestrer à distance, stocker localement et tenir malgré l'hétérogénéité. Mon profil "
        "système me pousse à regarder surtout ce motif : app locale, serveur orchestrateur, "
        "synchronisation, gestion des nœuds. En revanche, l'objectif reste la mesure physique. Rien "
        "n'est dit sur l'entraînement d'un CNN. On peut transposer le schéma, pas le contenu métier."
    )
    pdf.p(
        "Salem [3] est le texte le plus proche de la couche « machine learning sur téléphones ». "
        "Firebase sert à l'authentification et au stockage ; des Cloud Functions (Evaluator, Distributor) "
        "répartissent le travail ; une application Ionic exécute une régression linéaire (JS-Regression). "
        "Chaque appareil reçoit un score EV selon le matériel, le temps de participation et la part de "
        "ressources concédée ; la taille du sous-jeu alloué en dépend. La preuve de concept agrège par "
        "moyenne des prédictions. La partie sur le score EV m'a demandé une relecture : l'idée d'une "
        "politique d'allocation est claire, mais le passage d'une régression à un CNN n'est pas traité. "
        "Un CNN ne se résume pas à une moyenne de sorties. Il faut plutôt une moyenne de poids (type "
        "FedAvg), un runtime mobile adapté, et une gestion de modèles plus volumineux."
    )
    pdf.p(
        "Les dépôts [4] (awesome-volunteer-computing et distributed-computing-android) ne sont pas des "
        "articles. Ils donnent un état de l'existant pour découper des tâches, les envoyer à un worker "
        "Android, récupérer un résultat et gérer les reprises. C'est un point d'entrée pragmatique pour "
        "un prototype, sans repartir de zéro."
    )

    pdf.section("3", "Documents complémentaires des sujets 8, 11 et 14")
    pdf.p(
        "Le papier de Jiang et al. [6] m'a paru plus proche de mon sujet que je ne l'imaginais. Les "
        "données restent sur le téléphone ; on partage des paramètres (voire une fraction de gradients) ; "
        "un serveur cloud construit un modèle de consensus. Les auteurs montrent qu'on peut retrouver "
        "un comportement proche de l'entraînement centralisé, tout en réduisant le trafic. Ce n'est pas "
        "un CNN d'images, mais le schéma cloud et smartphones et le partage partiel de paramètres collent "
        "directement à ce que je dois concevoir."
    )
    pdf.p(
        "Zhang, Zhu et al. [7] (sujet 11, document sur GREAT / Alpha-GossipSGD) traitent l'apprentissage "
        "collaboratif sur mobiles IoT : réseau peu fiable, ressources limitées, convergence lente. Chaque "
        "nœud choisit ses partenaires selon la fiabilité du lien. C'est utile pour les déconnexions Android. "
        "Le sujet 11, dans son ensemble, porte toutefois sur les HMM ; les deux textes introductifs aux "
        "chaînes de Markov cachées n'alimentent pas un CNN. Je les distingue donc du document mobile, "
        "le seul pertinent ici."
    )
    pdf.p(
        "Du côté parallélisme, Messi Nguélé et al. accélèrent un apprentissage par renforcement pour le "
        "diagnostic médical [5], puis, dans un autre travail [8], un RNN/LSTM sur une machine 32 cœurs "
        "(1,5 GHz, 62 Go de RAM). Pour plus de 100k commentaires, l'agrégation implicite donne un F1 de "
        "0,922 et un speedup de 7, contre 0,874 et 5 avec une agrégation explicite. Ces deux textes me "
        "servent de référence méthodologique (mesurer le speedup, comparer des stratégies d'agrégation). "
        "Ils restent toutefois sur multi-cœur local. Le sujet 8 parallélise des RNN, le sujet 14 une "
        "plateforme plus générique (RL d'un côté, DL cloud et téléphone de l'autre). Mon sujet n'est ni "
        "l'un ni l'autre : c'est la jonction CNN et distribution sur smartphones."
    )

    pdf.section("4", "Positionnement global et problème opérationnel")
    pdf.p(
        "Les lectures se répartissent en quatre couches. La couche modèle vient surtout de Guebou [1] : "
        "structure du CNN, passe avant/arrière, parallélisme de données sur la convolution. La couche "
        "parallélisme/agrégation s'appuie sur [1], [5] et [8] : speedup, workers, agrégation explicite "
        "ou implicite. La couche système est fournie par Zhang et al. [2], Salem [3], Jiang et al. [6] "
        "et GREAT [7] : orchestration, score EV, données locales, fiabilité des liens. La couche "
        "outillage [4] accélère un premier worker Android."
    )
    pdf.p(
        "Aucun de ces textes, pris seul, n'entraîne un CNN sur une flotte de téléphones. Guebou s'arrête "
        "au multi-cœur. Zhang orchestre des capteurs. Salem exécute une régression. Jiang et GREAT "
        "distribuent du deep learning mobile, sans viser la convolution sur images. C'est cet écart que "
        "le sujet 10 doit combler."
    )
    pdf.p(
        "Le problème opérationnel que j'en tire est donc : partitionner les lots (éventuellement selon "
        "un score de capacité), laisser chaque smartphone entraîner localement, renvoyer des poids ou "
        "des gradients, les agréger (FedAvg ou variante robuste aux absents), puis redistribuer le modèle. "
        "Les métriques qui m'intéressent, au-delà de l'accuracy ou du F1, sont le temps d'entraînement "
        "global, le volume échangé, la batterie et la tenue aux déconnexions."
    )
    pdf.p(
        "Du côté réseau, trois points me semblent décisifs et peu traités ensemble dans le corpus. Un "
        "téléphone peut disparaître au milieu d'un round : l'agrégation doit tolérer des absents, ce que "
        "GREAT esquisse via la fiabilité des liens, mais pas pour un CNN. Les poids d'un CNN pèsent aussi "
        "plus qu'un vecteur de régression ; le partage partiel de Jiang devient alors une piste concrète, "
        "pas un détail. Enfin, l'horloge à 60 μs de Zhang est largement suffisante pour du FedAvg "
        "périodique, où l'on parle plutôt de secondes ou de minutes entre deux agrégations."
    )

    pdf.section("5", "Ce que je peux tester tout de suite")
    pdf.p(
        "Je n'ai pas encore de plateforme complète. Les cinq essais ci-dessous restent faisables "
        "maintenant, à partir des lectures."
    )
    pdf.item(
        "1",
        "Baseline CNN locale.",
        "Reprendre l'esprit de Guebou [1] sur un petit jeu (MNIST ou CIFAR-10 réduit) : entraînement "
        "séquentiel, puis multi-processus sur PC. Mesurer le temps, l'accuracy et le speedup. Cela fixe "
        "une référence avant tout envoi vers des téléphones.",
    )
    pdf.item(
        "2",
        "Simulation multi-nœuds.",
        "Découper le jeu en shards, lancer N workers Python, agréger périodiquement les poids "
        "(moyenne type FedAvg). Faire varier le nombre de nœuds, la fréquence de synchro et la taille "
        "des shards, en analogie avec le score EV de Salem [3]. Observer l'effet de l'hétérogénéité "
        "sans matériel mobile.",
    )
    pdf.item(
        "3",
        "Lecture outillée des dépôts [4].",
        "Identifier le cycle de vie d'une tâche (réception, exécution, renvoi, reprise). Repérer ce "
        "qui est réutilisable pour un worker CNN, et ce qui ne l'est pas (tâches génériques, pas de tenseurs).",
    )
    pdf.item(
        "4",
        "Prototype minimal smartphone.",
        "Application Android ou runtime TensorFlow Lite / PyTorch Mobile : quelques batches locaux, "
        "envoi des poids vers un serveur Flask. Valider sérialisation, latence et reconnectivité, sur "
        "le motif Gobannos/PhoneFleet [2].",
    )
    pdf.item(
        "5",
        "Profil matériel.",
        "Sur deux ou trois téléphones (ou émulateurs), noter cœurs, RAM disponible, charge CPU et "
        "chute de batterie pendant un court entraînement. Esquisser une règle d'allocation inspirée de "
        "l'Evaluator de Salem [3].",
    )
    pdf.p(
        "Ces tests ne démontrent pas encore le sujet dans son ensemble. Ils permettent de passer de "
        "la lecture à une première vérification : le CNN et le speedup d'un côté, l'orchestration et "
        "l'hétérogénéité de l'autre."
    )

    pdf.section("6", "Conclusion")
    pdf.p(
        "Les documents du sujet 10, même complétés par les textes proches des sujets 8, 11 et 14, ne "
        "traitent pas, isolément, l'apprentissage distribué de CNNs sur smartphones. Leur assemblage "
        "dessine toutefois un périmètre net. Guebou fournit le cœur CNN et le parallélisme de données. "
        "Zhang et Salem, avec Jiang et GREAT, donnent la couche flotte, allocation et apprentissage sur "
        "appareil. Les dépôts Android accélèrent un prototype. Le travail à venir consiste à relier ces "
        "pièces par un protocole d'agrégation de poids adapté aux contraintes mobiles, en commençant "
        "par les cinq essais ci-dessus."
    )

    pdf.ln(2.0)
    pdf.set_font("Serif", "B", 12)
    pdf.cell(0, 6.0, "Références")
    pdf.ln(6.2)
    refs = [
        "GUEBOU BOUYIM Ghislaine. Détection du paludisme en utilisant les réseaux de neurones convolutifs parallèles. Mémoire de Master, Université de Yaoundé I, 2022/2023. (sujet_10__doc_01.pdf)",
        "ZHANG Jishen, MOKUS Nicolas, CASOLI Jules, EDDI Antonin, PERRARD Stéphane. Distributed network of smartphone sensors: A new tool for scientific field measurements. Measurement, 267, 120462, 2026. (sujet_10__doc_02.pdf)",
        "SALEM Hamza. Distributed Computing System On a Smartphones-based Network. Innopolis University. (sujets_10_11_14__doc_tronc_commun_02.pdf)",
        "Dépôts : https://github.com/ranjithrajv/awesome-volunteer-computing et https://github.com/Ghost---Shadow/distributed-computing-android. (sujets_10_11_14__doc_tronc_commun_01.txt)",
        "MESSI NGUELE Thomas, NZEKON NZEKO'O Armel Jacques, TANEKEU Bill Jordan. Reinforcement Learning Parallelization for Automatic Disease Diagnosis. Manuscrit EAAI. (sujet_14__doc_01.pdf)",
        "JIANG Haotian, STARKMAN James, LEE Yu-Ju, CHEN Huan, QIAN Xiaoye, HUANG Ming-Chun. Distributed Deep Learning Optimized System over the Cloud and Smart Phone Devices. IEEE Transactions on Mobile Computing. (sujet_14__doc_02.pdf)",
        "ZHANG Xiongtao, ZHU Xiaomin, BAO Weidong, YANG Laurence T., WANG Ji, YAN Hui, CHEN Huangke. Distributed Learning on Mobile Devices: a New Approach to Data Mining in the Internet of Things. IEEE Internet of Things Journal, 2020. (sujet_11__doc_03.pdf)",
        "MESSI NGUELE Thomas, NZEKON NZEKO'O Armel Jacques, ONANA Damase Donald. Parallelization of Recurrent Neural Network training algorithm with implicit aggregation on multi-core architectures. ARIMA, vol. 42, 2024. (sujet_8__doc_01.pdf)",
    ]
    for i, r in enumerate(refs, 1):
        pdf.ref(i, r)

    pdf.output(str(OUT))
    print(f"Pages: {pdf.pages_count}")
    print(f"Wrote: {OUT}")


if __name__ == "__main__":
    main()
