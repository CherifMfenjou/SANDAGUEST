"""Génération du dossier livrables/05_Evaluation/ :
6. AIBC_Quiz_et_Corriges.docx/.pdf + AIBC_Quiz_Google_Forms.xlsx
7. AIBC_Grilles_Evaluation.docx/.pdf
8. AIBC_Questionnaire_Satisfaction.docx/.pdf
"""
import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from docs_kit import (
    OUT_EVAL, NAVY, PURPLE, VIOLET, GOLD, LIGHT, GREY,
    new_doc, cover, h1, h2, h3, para, bullets, numbered,
    prompt_box, callout, table, blank_table, lines, checklist,
    page_break, signature_block, save
)


# ---------------------------------------------------------------------------
# DONNÉES DES QUIZ (POSITIONNEMENT, JOUR 1 - 15 QCM, JOUR 2 - 15 QCM)
# ---------------------------------------------------------------------------
QUIZ_ENTREE = [
    (
        "E01",
        "Diagnostic",
        "À quelle fréquence utilisez-vous actuellement un outil d'IA générative (Gemini, ChatGPT, Claude, etc.) pour vos études ?",
        "A) Jamais ou presque jamais",
        "B) Quelques fois par mois (curiosité ou blocage ponctuel)",
        "C) Plusieurs fois par semaine",
        "D) Tous les jours de manière structurée",
        "Diagnostic (profil d'entrée)",
        "Question de profil : permet de mesurer la progression d'usage en fin de séminaire.",
    ),
    (
        "E02",
        "Module 1",
        "Que fait fondamentalement un Grand Modèle de Langage (LLM) lorsqu'il rédige une réponse ?",
        "A) Il interroge en direct une bibliothèque certifiée par des professeurs d'université",
        "B) Il prédit de proche en proche le fragment de mot (token) statistiquement le plus probable selon le contexte",
        "C) Il comprend consciemment le sens physique et moral de ce qu'il écrit",
        "D) Il copie-colle un paragraphe exact trouvé sur Wikipédia",
        "B",
        "Un LLM fonctionne par prédiction probabiliste du token suivant à partir de son entraînement et de la fenêtre de contexte.",
    ),
    (
        "E03",
        "Module 2",
        "Quel outil Google permet d'interroger exclusivement vos propres cours et articles PDF avec des citations exactes du passage source ?",
        "A) Google Traduction",
        "B) Google NotebookLM",
        "C) Google Sheets",
        "D) Google Forms",
        "B",
        "NotebookLM travaille en circuit fermé (RAG) sur les sources que vous importez et pointe chaque affirmation vers le passage exact.",
    ),
    (
        "E04",
        "Module 3",
        "Parmi ces requêtes, laquelle illustre un prompt structuré efficace ?",
        "A) « Fais mon devoir de chimie »",
        "B) « Explique la thermodynamique »",
        "C) « Agis comme un enseignant de L2 Physique à l'UY1. Explique le 2nd principe de la thermodynamique en 3 étapes avec un exemple et 2 exercices corrigés »",
        "D) « Thermodynamique PDF gratuit »",
        "C",
        "La requête C précise le rôle, le niveau, l'objectif, les instructions et le format attendu (R-C-O-I-C-F-E).",
    ),
    (
        "E05",
        "Module 6",
        "Un assistant IA vous fournit une référence bibliographique avec auteur, titre, revue et année pour votre mémoire. Quel est le bon réflexe ?",
        "A) L'insérer directement dans la bibliographie car l'IA a un ton très affirmatif",
        "B) Vérifier systématiquement l'existence réelle de l'article et de son DOI sur Google Scholar ou PubMed",
        "C) Modifier uniquement la date pour qu'elle paraisse plus récente",
        "D) Supprimer le nom des auteurs",
        "B",
        "Les LLM peuvent inventer des références bibliographiques plausibles mais fictives (hallucinations).",
    ),
    (
        "E06",
        "Module 0",
        "Quel est le statut actuel de votre accès à l'offre étudiante Google AI Plus ?",
        "A) Déjà activé sur mon compte Google personnel",
        "B) En cours d'activation aujourd'hui au desk du Module 0",
        "C) Vérification SheerID en attente (j'utilise le Plan B gratuit aujourd'hui)",
        "D) Je découvre l'existence de cette offre ce matin",
        "Diagnostic (profil d'entrée)",
        "Permet aux facilitateurs d'orienter immédiatement les participants vers le desk d'activation Module 0.",
    ),
    (
        "E07",
        "Module 4",
        "Quelle méthode d'étude est démontrée comme la plus efficace par les sciences cognitives pour retenir un cours durablement ?",
        "A) Relire son polycopié 5 fois de suite en surlignant en jaune",
        "B) Le rappel actif (se tester sans regarder le cours) combiné à la répétition espacée",
        "C) Lire uniquement le résumé généré par l'IA la veille de l'examen",
        "D) Copier le cours mot à mot sans faire d'exercices",
        "B",
        "Le rappel actif et la répétition espacée consolident durablement les traces mnésiques.",
    ),
    (
        "E08",
        "Module 9",
        "Pour résoudre un problème de physique ou de chimie avec l'IA sans erreur de calcul, que faut-il exiger en priorité ?",
        "A) Uniquement le chiffre final sans les étapes",
        "B) La résolution littérale complète et l'analyse dimensionnelle avant toute application numérique",
        "C) Une réponse de moins de 10 mots",
        "D) Une réponse rédigée sans aucune formule",
        "B",
        "Isoler l'expression littérale et vérifier l'homogénéité des unités permet de détecter 90 % des erreurs.",
    ),
    (
        "E09",
        "Module 11",
        "Laquelle de ces pratiques constitue une faute grave contre l'intégrité académique à l'Université ?",
        "A) Demander à l'IA de générer un QCM d'entraînement sur son cours",
        "B) Faire générer un rapport entier par l'IA et le remettre sous son nom sans compréhension ni déclaration",
        "C) Utiliser l'IA pour comprendre un message d'erreur en programmation Python",
        "D) Utiliser NotebookLM pour résumer un article scientifique que l'on a lu",
        "B",
        "Présenter comme sien un travail intégralement généré par l'IA sans apport personnel ni déclaration relève du plagiat.",
    ),
    (
        "E10",
        "Attentes",
        "Quel est votre objectif prioritaire en participant au séminaire AI BOOST CAMP – SMART STUDENT 2.0 ?",
        "A) Mieux comprendre mes cours difficiles et réussir mes examens",
        "B) Gagner du temps dans mes recherches documentaires, exposés et rapports de TP",
        "C) Appliquer l'IA aux problèmes scientifiques et à l'analyse de données de ma filière",
        "D) Maîtriser l'ensemble de ces compétences de manière éthique et méthodique",
        "Diagnostic (profil d'entrée)",
        "Toutes ces dimensions sont couvertes au fil des 12 modules des Jours 1 et 2.",
    ),
]


QUIZ_J1 = [
    (
        "J1-Q01",
        "Module 1",
        "Quelle est la différence fondamentale entre l'IA discriminative (Machine Learning classique) et l'IA générative ?",
        "A) L'IA discriminative fonctionne sans ordinateur alors que l'IA générative nécessite Internet",
        "B) L'IA discriminative classe ou prédit une étiquette, tandis que l'IA générative produit de nouveaux contenus (texte, code, image)",
        "C) L'IA générative ne commet jamais d'erreur contrairement au Machine Learning",
        "D) L'IA discriminative ne s'applique qu'à la biologie",
        "B",
        "Un modèle discriminatif classe ou régresse ; un modèle génératif apprend la distribution des données pour générer de nouvelles séquences.",
    ),
    (
        "J1-Q02",
        "Module 1",
        "Dans un Grand Modèle de Langage (LLM), qu'appelle-t-on « fenêtre de contexte » ?",
        "A) La taille de l'écran de l'ordinateur utilisé",
        "B) La quantité maximale de tokens (texte/documents) que le modèle peut prendre en compte simultanément dans une conversation",
        "C) Le nombre d'utilisateurs connectés en même temps au CUTI",
        "D) La durée de validité de l'abonnement Google AI Plus",
        "B",
        "La fenêtre de contexte est la mémoire de travail active du modèle au cours d'un échange.",
    ),
    (
        "J1-Q03",
        "Module 1",
        "Pourquoi un LLM peut-il produire une « hallucination » (information fausse présentée avec assurance) ?",
        "A) Parce qu'il cherche volontairement à piéger l'étudiant",
        "B) Parce qu'un virus informatique a infecté le navigateur",
        "C) Parce qu'il génère la suite de mots statistiquement la plus plausible sans vérifier par défaut la vérité factuelle",
        "D) Parce que la question a été posée en français au lieu de l'anglais",
        "C",
        "Le modèle optimise la vraisemblance linguistique et statistique, non la preuve scientifique formelle.",
    ),
    (
        "J1-Q04",
        "Module 0",
        "Quelle précaution indispensable faut-il prendre lors de l'activation de l'offre étudiante Google AI Plus (12 mois gratuits selon l'offre en vigueur) ?",
        "A) Utiliser le compte e-mail d'une entreprise privée",
        "B) Vérifier son statut étudiant avec un justificatif UY1 lisible et penser à gérer/désactiver le renouvellement automatique avant la fin des 12 mois",
        "C) Partager son mot de passe Gmail avec toute sa promotion",
        "D) Supprimer Google Drive de son téléphone",
        "B",
        "Le compte doit être personnel (@gmail.com), vérifié via SheerID, et l'annulation du renouvellement automatique évite toute facturation après 12 mois.",
    ),
    (
        "J1-Q05",
        "Module 2",
        "Vous voulez réviser uniquement à partir du polycopié PDF de votre professeur de Biochimie de l'UY1 sans que l'IA n'utilise d'informations extérieures non vérifiées. Quel outil choisissez-vous ?",
        "A) Google NotebookLM",
        "B) Un générateur d'images",
        "C) Google Traduction",
        "D) Une recherche web classique sans filtre",
        "A",
        "NotebookLM ancre ses réponses exclusivement dans les documents importés dans le carnet et affiche les citations exactes.",
    ),
    (
        "J1-Q06",
        "Module 2",
        "Quel est l'atout distinctif de Perplexity par rapport à un chatbot utilisé hors connexion web ?",
        "A) Il fonctionne sans électricité",
        "B) Il effectue une recherche web en temps réel et associe chaque affirmation à des sources numérotées cliquables",
        "C) Il remplace les travaux pratiques de chimie au laboratoire",
        "D) Il ne répond qu'en langage binaire",
        "B",
        "Perplexity combine recherche d'information en ligne et synthèse référencée avec liens cliquables.",
    ),
    (
        "J1-Q07",
        "Module 3A",
        "Dans la méthode de Prompt Engineering **R-C-O-I-C-F-E**, que signifient les deux lettres **C** ?",
        "A) Calcul et Conclusion",
        "B) Contexte (situation/niveau) et Contraintes (limites/exigences de rigueur)",
        "C) Copier et Coller",
        "D) Chimie et Cameroun",
        "B",
        "R-C-O-I-C-F-E = Rôle, Contexte, Objectif, Instructions, Contraintes, Format, Exemples.",
    ),
    (
        "J1-Q08",
        "Module 3A",
        "Comment appelle-t-on la technique consistant à fournir dans son prompt 2 ou 3 exemples du couple [Entrée → Sortie attendue] pour guider le modèle ?",
        "A) Zero-shot prompting",
        "B) Few-shot prompting",
        "C) Hallucination prompting",
        "D) Random prompting",
        "B",
        "Le Few-shot prompting donne quelques exemples modèles pour verrouiller la structure et le style de la sortie.",
    ),
    (
        "J1-Q09",
        "Module 3B",
        "Quelle instruction permet d'améliorer considérablement la fiabilité d'un LLM sur un problème de mathématiques ou de logique ?",
        "A) « Réponds le plus vite possible en un seul mot »",
        "B) « Raisonne étape par étape (Step-by-step) en justifiant chaque passage avant de donner le résultat final »",
        "C) « Utilise uniquement des majuscules »",
        "D) « N'explique surtout pas ta démarche »",
        "B",
        "Exiger un raisonnement étape par étape (Chain-of-Thought) décompose le calcul et réduit drastiquement les erreurs logiques.",
    ),
    (
        "J1-Q10",
        "Module 3B",
        "Face à une tâche académique très complexe (ex. préparer tout un dossier scientifique), quelle est la meilleure stratégie de prompting ?",
        "A) Envoyer un prompt géant confus demandant 15 choses à la fois",
        "B) Décomposer la tâche en une séquence de sous-tâches (cadrage → plan → développement → auto-critique)",
        "C) Poser un seul mot-clé et espérer que l'IA devine notre pensée",
        "D) Changer de compte Google toutes les 5 minutes",
        "B",
        "Le chaînage de prompts (Prompt Chaining) et l'itération permettent de contrôler et valider chaque étape intermédiaire.",
    ),
    (
        "J1-Q11",
        "Module 4",
        "Qu'est-ce qu'un **Gem** dans l'environnement Google Gemini ?",
        "A) Une monnaie virtuelle payante pour acheter des réponses",
        "B) Un assistant IA personnalisé doté d'instructions système permanentes (rôle, filière, niveau, règles pédagogiques)",
        "C) Un minéral étudié uniquement au département de Géosciences",
        "D) Un antivirus pour smartphone",
        "B",
        "Les Gems permettent de sauvegarder un profil d'assistant sur mesure (ex. Tuteur Socratique L2 Chimie UY1).",
    ),
    (
        "J1-Q12",
        "Module 4",
        "En quoi consiste la **méthode Feynman** assistée par l'IA lors de vos révisions ?",
        "A) Demander à l'IA de lire le cours à voix haute pendant que l'on dort",
        "B) Expliquer soi-même le concept simplement à l'IA et lui demander d'identifier nos erreurs, oublis ou imprécisions",
        "C) Apprendre par cœur uniquement les numéros de pages du polycopié",
        "D) Traduire le cours en dix langues étrangères",
        "B",
        "Expliquer avec ses propres mots révèle immédiatement les zones d'incompréhension que l'IA aide ensuite à combler.",
    ),
    (
        "J1-Q13",
        "Module 4",
        "Pour qu'un QCM généré par l'IA soit réellement utile à votre préparation d'examen, quelle contrainte devez-vous inclure dans le prompt ?",
        "A) Que les 3 mauvaises réponses soient totalement absurdes et humoristiques",
        "B) Que les distracteurs (choix faux) soient plausibles et basés sur les erreurs classiques des étudiants, avec un corrigé justifié à la fin",
        "C) Que la bonne réponse soit toujours la lettre A",
        "D) Qu'il n'y ait aucune question sur les formules du cours",
        "B",
        "De bons distracteurs entraînent l'esprit critique et évitent de tomber dans les pièges le jour du contrôle continu.",
    ),
    (
        "J1-Q14",
        "Module 4",
        "Quelle fonctionnalité de NotebookLM permet de réviser ses cours pendant ses trajets en écoutant une discussion synthétique ?",
        "A) Le Résumé Audio (Audio Overview) généré à partir des sources du carnet",
        "B) La suppression automatique des fichiers PDF",
        "C) L'envoi de SMS aux enseignants",
        "D) Le mode jeu vidéo",
        "A",
        "NotebookLM peut générer un résumé audio interactif synthétisant les points clés des documents importés.",
    ),
    (
        "J1-Q15",
        "Module 5",
        "Lors du défi pratique de fin de Journée 1, quelle est la dernière étape obligatoire avant de valider une production assistée par l'IA ?",
        "A) Changer la couleur de la police en rose",
        "B) Faire relire et critiquer la réponse (auto-critique + vérification humaine de la cohérence avec le cours)",
        "C) Fermer l'ordinateur sans sauvegarder",
        "D) Supprimer le prompt utilisé",
        "B",
        "Toute séquence de prompting professionnelle se termine par une étape d'audit critique et de validation personnelle.",
    ),
]


QUIZ_J2 = [
    (
        "J2-Q01",
        "Module 6",
        "Pourquoi est-il indispensable d'inclure des mots-clés en **anglais scientifique** lors d'une recherche documentaire universitaire ?",
        "A) Parce que le clavier des ordinateurs est en QWERTY",
        "B) Parce que plus de 90 % des publications scientifiques internationales revues par les pairs sont indexées en anglais",
        "C) Parce que Google Scholar est interdit en français",
        "D) Parce que les formules mathématiques changent de valeur en anglais",
        "B",
        "Interroger les bases en français ET en anglais ouvre l'accès à la littérature primaire mondiale tout en gardant les études locales francophones.",
    ),
    (
        "J2-Q02",
        "Module 6",
        "Quels outils spécialisés sont spécifiquement conçus pour explorer des publications scientifiques réelles et extraire des tableaux d'études ?",
        "A) Elicit, Consensus et Google Scholar (en complément de Gemini Deep Research / Perplexity)",
        "B) Paint et le Bloc-notes Windows",
        "C) Uniquement les réseaux sociaux",
        "D) Une calculatrice de poche standard",
        "A",
        "Elicit et Consensus interrogent des bases d'articles académiques (Semantic Scholar) et Google Scholar permet de vérifier les DOI.",
    ),
    (
        "J2-Q03",
        "Module 6",
        "Comment vérifier avec certitude qu'une référence bibliographique suggérée par une IA n'est pas une hallucination ?",
        "A) En regardant si le titre contient des mots savants",
        "B) En demandant à la même IA « Es-tu sûre ? » sans connexion web",
        "C) En recherchant le titre exact ou le DOI sur Google Scholar, PubMed ou Crossref et en ouvrant la publication originale",
        "D) En comptant le nombre de pages",
        "C",
        "Seule la vérification externe dans une base bibliographique officielle (Scholar, PubMed, doi.org) garantit que l'article existe.",
    ),
    (
        "J2-Q04",
        "Module 7",
        "Que signifie l'acronyme **IMRaD** utilisé pour structurer et analyser un article scientifique ?",
        "A) Intelligence, Machine, Réseau, Algorithme et Données",
        "B) Introduction, Méthodes, Résultats et Discussion",
        "C) Informatique, Mathématiques, Recherche et Développement",
        "D) Résumé, Bibliographie, Annexe et Remerciements",
        "B",
        "La structure IMRaD (Introduction, Methods, Results, and Discussion) est le standard international des articles de recherche.",
    ),
    (
        "J2-Q05",
        "Module 7",
        "Dans NotebookLM, à quoi servent les petits numéros cliquables affichés à la fin des phrases générées ?",
        "A) À compter le nombre de fautes d'orthographe",
        "B) À ouvrir et surligner directement le passage exact du document PDF source d'où provient l'information",
        "C) À noter l'étudiant sur 10",
        "D) À indiquer l'heure qu'il est à Yaoundé",
        "B",
        "Ces puces de citation permettent un contrôle immédiat de fidélité au texte original.",
    ),
    (
        "J2-Q06",
        "Module 8",
        "Quel est le flux de travail éthique et performant pour rédiger un rapport de TP ou un mémoire avec l'aide de l'IA ?",
        "A) Demander à l'IA d'inventer les mesures du TP et de rédiger tout le document sans le lire",
        "B) Co-construire le plan → rédiger soi-même le fond avec ses vraies données → utiliser l'IA pour améliorer la clarté linguistique → vérifier et déclarer l'usage",
        "C) Copier-coller le rapport d'un étudiant de l'année précédente",
        "D) Rédiger uniquement le titre et laisser l'IA inventer la bibliographie",
        "B",
        "L'étudiant garde la maîtrise scientifique et expérimentale et utilise l'IA comme co-pilote de structuration et de style.",
    ),
    (
        "J2-Q07",
        "Module 8",
        "Pour concevoir des diapositives d'exposé scientifique lisibles (avec Gamma, Canva ou Slides), quelle règle faut-il respecter ?",
        "A) Coller 40 lignes de texte en police 8 sur chaque diapositive pour tout lire mot à mot",
        "B) Une idée directrice par diapositive, un titre affirmatif, 4 à 5 puces courtes maximum et un visuel/graphique explicite",
        "C) Utiliser une police jaune fluo sur fond blanc",
        "D) Ne jamais mettre d'unités sur les graphiques",
        "B",
        "La sobriété visuelle et des titres porteurs de message maximisent la compréhension du jury.",
    ),
    (
        "J2-Q08",
        "Module 9",
        "Lors de la résolution d'un problème de Physique ou de Chimie avec Gemini, quelle précaution évite les erreurs d'application numérique ?",
        "A) Demander d'abord l'expression littérale pure et l'analyse dimensionnelle en unités SI, puis vérifier le calcul avec Wolfram Alpha ou Python",
        "B) Supprimer toutes les unités de l'énoncé",
        "C) Arrondir tous les nombres à zéro dès la première ligne",
        "D) Choisir au hasard entre deux formules",
        "A",
        "Séparer la résolution littérale du calcul numérique et croiser avec Wolfram Alpha/Colab sécurise le résultat.",
    ),
    (
        "J2-Q09",
        "Module 9",
        "Dans l'exercice d'hydrogéologie (Loi de Darcy), quelle erreur commet souvent une IA mal guidée pour calculer le temps de transfert d'un polluant ?",
        "A) Elle utilise la vitesse de filtration de Darcy $v_D$ au lieu de la vitesse réelle dans les pores $v_r = v_D / n_e$",
        "B) Elle oublie que l'eau est liquide",
        "C) Elle mesure les distances en années-lumière",
        "D) Elle divise par zéro",
        "A",
        "L'eau ne circulant que dans la fraction vide connectée (porosité efficace $n_e$), sa vitesse réelle est plus rapide d'un facteur $1/n_e$.",
    ),
    (
        "J2-Q10",
        "Module 9",
        "Quel environnement gratuit de Google permet d'exécuter du code Python et d'analyser un fichier CSV scientifique directement dans son navigateur avec l'aide de Gemini ?",
        "A) Google Colab (Colaboratory)",
        "B) Google Photos",
        "C) Google Contacts",
        "D) Google Maps",
        "A",
        "Google Colab exécute des notebooks Python dans le cloud sans installation locale et intègre Gemini pour générer/expliquer le code.",
    ),
    (
        "J2-Q11",
        "Module 10",
        "Dans la matrice de gestion des priorités (Eisenhower), sur quel cadran un étudiant SMART STUDENT 2.0 doit-il concentrer sa routine hebdomadaire ?",
        "A) Urgent et non important",
        "B) Important mais non encore urgent (révision active régulière J+3/J+7, fiches progressives)",
        "C) Ni urgent ni important",
        "D) Réviser uniquement à 2 h du matin la veille de l'examen",
        "B",
        "Anticiper sur les tâches importantes avant qu'elles ne deviennent urgentes élimine le stress et garantit l'assimilation.",
    ),
    (
        "J2-Q12",
        "Module 11",
        "Que signifient les 5 lettres de la méthode **V.É.R.I.F.** enseignée pendant le séminaire ?",
        "A) Voir, Écouter, Répéter, Imprimer, Fermer",
        "B) Vérifier les sources, Évaluer la cohérence, Recouper (≥ 2 sources), Identifier les biais, Finaliser soi-même",
        "C) Vitesse, Énergie, Résultat, Informatique, Facilité",
        "D) Valider, Écrire, Résumer, Inventer, Fournir",
        "B",
        "V.É.R.I.F. est la grille de contrôle qualité systématique avant toute validation d'un contenu généré par l'IA.",
    ),
    (
        "J2-Q13",
        "Module 11",
        "Une IA affirme que « les ventes de parapluies à Douala causent le paludisme car la corrélation est r = 0,91 ». Quelle faille V.É.R.I.F. détectez-vous ?",
        "A) Une erreur d'orthographe sur le mot Douala",
        "B) Une confusion entre corrélation et causalité (oubli de la variable confondante : la saison des pluies)",
        "C) Une erreur de conversion entre mètres et kilomètres",
        "D) Aucune faille, le raisonnement est parfait",
        "B",
        "Deux variables peuvent être fortement corrélées parce qu'elles dépendent toutes deux d'une troisième variable causale (la pluviométrie).",
    ),
    (
        "J2-Q14",
        "Module 11",
        "Quelle information ne devez-vous **jamais** téléverser dans un assistant IA public ?",
        "A) La définition publique du théorème de Pythagore",
        "B) Des données personnelles nominatives ou des résultats de recherche confidentiels non publiés d'un laboratoire sans autorisation",
        "C) Une équation du second degré classique",
        "D) Le plan d'un cours de L1 déjà public",
        "B",
        "La protection des données personnelles et de la propriété intellectuelle des laboratoires est une règle absolue de confidentialité.",
    ),
    (
        "J2-Q15",
        "Module 12",
        "Quelle est la posture fondamentale du **SMART STUDENT 2.0** à l'issue de ces deux journées ?",
        "A) Déléguer 100 % de sa réflexion à l'IA pour ne plus jamais étudier ses cours",
        "B) Rejeter totalement le numérique et refuser d'utiliser un ordinateur",
        "C) Utiliser l'IA avec méthode (R-C-O-I-C-F-E), esprit critique (V.É.R.I.F.) et éthique pour amplifier sa compréhension et sa productivité scientifique",
        "D) Croire aveuglément que la première réponse d'un chatbot est toujours vraie",
        "C",
        "L'IA ne dispense pas de comprendre : elle décuple les capacités de celui qui sait l'interroger et vérifier ses résultats.",
    ),
]


def build_quiz_excel():
    os.makedirs(OUT_EVAL, exist_ok=True)
    xlsx_path = os.path.join(OUT_EVAL, "AIBC_Quiz_Google_Forms.xlsx")
    wb = openpyxl.Workbook()
    # remove default sheet
    wb.remove(wb.active)

    hdr_font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
    hdr_fill = PatternFill("solid", fgColor=NAVY)
    sub_fill = PatternFill("solid", fgColor=PURPLE)
    zebra_fill = PatternFill("solid", fgColor=LIGHT)
    body_font = Font(name="Arial", size=9.5, color="1E1E2E")
    bold_font = Font(name="Arial", size=9.5, bold=True, color=NAVY)
    thin = Side(border_style="thin", color="BFBFD9")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    sheets_spec = [
        ("Quiz_Positionnement", QUIZ_ENTREE),
        ("Quiz_Jour1_15QCM", QUIZ_J1),
        ("Quiz_Jour2_15QCM", QUIZ_J2),
        ("Kahoot_Global_30QCM", QUIZ_J1 + QUIZ_J2),
    ]

    headers = [
        "ID",
        "Module",
        "Question",
        "Choix A",
        "Choix B",
        "Choix C",
        "Choix D",
        "Bonne réponse",
        "Explication / Feedback pédagogique",
        "Temps (s)",
    ]
    col_widths = [9, 13, 48, 28, 28, 28, 28, 15, 44, 11]

    for sheet_name, q_list in sheets_spec:
        ws = wb.create_sheet(title=sheet_name)
        ws.views.sheetView[0].showGridLines = True

        # Bandeau titre
        ws.merge_cells("A1:J1")
        ws["A1"] = f"AI BOOST CAMP – SMART STUDENT 2.0 (AEFAS – UY1) — {sheet_name.replace('_', ' ')}"
        ws["A1"].font = Font(name="Arial", size=12, bold=True, color="FFFFFF")
        ws["A1"].fill = sub_fill
        ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[1].height = 26

        ws.append(headers)
        ws.row_dimensions[2].height = 22
        for col_idx, w in enumerate(col_widths, start=1):
            cell = ws.cell(row=2, column=col_idx)
            cell.font = hdr_font
            cell.fill = hdr_fill
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = border
            ws.column_dimensions[get_column_letter(col_idx)].width = w

        for r_idx, (qid, mod, qtext, ca, cb, cc, cd, ans, expl) in enumerate(q_list, start=3):
            row_vals = [qid, mod, qtext, ca, cb, cc, cd, ans, expl, 30]
            ws.append(row_vals)
            ws.row_dimensions[r_idx].height = 42
            for c_idx in range(1, 11):
                c = ws.cell(row=r_idx, column=c_idx)
                c.font = bold_font if c_idx in (1, 8) else body_font
                if r_idx % 2 == 0:
                    c.fill = zebra_fill
                c.alignment = Alignment(
                    horizontal="center" if c_idx in (1, 2, 8, 10) else "left",
                    vertical="center",
                    wrap_text=True,
                )
                c.border = border

        ws.freeze_panes = "A3"

    wb.save(xlsx_path)
    print("XLSX :", os.path.relpath(xlsx_path, os.path.dirname(os.path.dirname(xlsx_path))))
    return xlsx_path


def _render_qcm_block(doc, q_list):
    for qid, mod, qtext, ca, cb, cc, cd, _, _ in q_list:
        para(doc, f"**{qid} ({mod}) — {qtext}**", 9.2, color=NAVY, after=1.5, before=3)
        for ch in (ca, cb, cc, cd):
            para(doc, f"    ☐  {ch}", 8.7, after=1)


def build_quiz_docx():
    build_quiz_excel()
    doc = new_doc("Quiz de Positionnement, Quiz J1 & J2 + Corrigés", margins_cm=1.7)

    cover(
        doc,
        "QUIZ D'ÉVALUATION & CORRIGÉS DÉTAILLÉS",
        "Quiz de positionnement initial (10 Q) · Quiz fin Jour 1 (15 QCM) · Quiz fin Jour 2 (15 QCM)",
        kind="Évaluation des acquis · Formateur & Participants",
        extra="AI BOOST CAMP – SMART STUDENT 2.0 · AEFAS – Université de Yaoundé I · CUTI, 13–14 novembre 2026",
    )

    callout(
        doc,
        "Ce document regroupe les trois questionnaires d'évaluation des connaissances du séminaire ainsi que leurs **corrigés commentés sur des pages séparées**. Les questions sont également disponibles dans le fichier tableur **`AIBC_Quiz_Google_Forms.xlsx`** pour un import immédiat dans Google Forms, Kahoot ou Mentimeter.",
        kind="info",
        title="DISPOSITIF D'ÉVALUATION DES CONNAISSANCES",
        size=8.7,
    )

    # 1. Quiz de positionnement
    h1(doc, "1. QUIZ DE POSITIONNEMENT INITIAL (ENTRÉE — JOUR 1, 08H45)")
    para(doc, "**Durée :** 5 à 7 minutes · **Objectif :** Diagnostiquer vos pratiques initiales avant le démarrage du Module 1.", 8.8)
    _render_qcm_block(doc, QUIZ_ENTREE)

    # 2. Quiz Fin Jour 1
    h1(doc, "2. QUIZ DE FIN DE JOURNÉE 1 — 15 QCM (MODULES 0 À 5)", page_break=True)
    para(doc, "**Durée :** 10 à 12 minutes (16h15 – 16h30, Vendredi 13 nov. 2026) · **Barème :** 1 point par bonne réponse (sur 15).", 8.8)
    _render_qcm_block(doc, QUIZ_J1)

    # 3. Quiz Fin Jour 2
    h1(doc, "3. QUIZ DE FIN DE JOURNÉE 2 — 15 QCM (MODULES 6 À 12)", page_break=True)
    para(doc, "**Durée :** 10 à 12 minutes (Samedi 14 nov. 2026) · **Barème :** 1 point par bonne réponse (sur 15).", 8.8)
    _render_qcm_block(doc, QUIZ_J2)

    # 4. Corrigés détaillés séparés
    h1(doc, "4. CORRIGÉS DÉTAILLÉS & EXPLICATIONS PÉDAGOGIQUES", page_break=True)
    para(doc, "*Section réservée aux formateurs et à l'auto-correction après passation des quiz.*", 8.8, italic=True)

    h2(doc, "4.1. Corrigé du Quiz de positionnement initial")
    table(
        doc,
        ["N°", "Module", "Réponse attendue", "Justification pédagogique"],
        [[qid, mod, ans, expl] for qid, mod, _, _, _, _, _, ans, expl in QUIZ_ENTREE],
        widths=[1.5, 2.5, 3.2, 10.4],
        size=8.1,
        bold_first_col=True,
        align_center_cols=(0, 2),
    )

    h2(doc, "4.2. Corrigé du Quiz de fin de Journée 1 (15 QCM)")
    table(
        doc,
        ["N°", "Module", "Bonne réponse", "Explication détaillée"],
        [[qid, mod, ans, expl] for qid, mod, _, _, _, _, _, ans, expl in QUIZ_J1],
        widths=[1.6, 2.3, 2.2, 11.5],
        size=8.1,
        bold_first_col=True,
        align_center_cols=(0, 2),
    )

    page_break(doc)
    h2(doc, "4.3. Corrigé du Quiz de fin de Journée 2 (15 QCM)")
    table(
        doc,
        ["N°", "Module", "Bonne réponse", "Explication détaillée"],
        [[qid, mod, ans, expl] for qid, mod, _, _, _, _, _, ans, expl in QUIZ_J2],
        widths=[1.6, 2.3, 2.2, 11.5],
        size=8.1,
        bold_first_col=True,
        align_center_cols=(0, 2),
    )

    out = os.path.join(OUT_EVAL, "AIBC_Quiz_et_Corriges.docx")
    return save(doc, out)


# ---------------------------------------------------------------------------
# 7. GRILLES D'ÉVALUATION (30 % + 20 % + 50 %) & FICHE JURY CHALLENGE
# ---------------------------------------------------------------------------
def build_grilles_evaluation():
    doc = new_doc("Grilles d'Évaluation & Fiche Jury Challenge", margins_cm=1.6)

    cover(
        doc,
        "GRILLES D'ÉVALUATION & FICHE JURY",
        "Exercices individuels (30 %) · Participation (20 %) · Challenge final SMART STUDENT 2.0 (50 %)",
        kind="Évaluation officielle · Référentiel & Barèmes",
        extra="AI BOOST CAMP – SMART STUDENT 2.0 · AEFAS – Université de Yaoundé I · CUTI, 13–14 novembre 2026",
        compact=True,
    )

    h2(doc, "1. Architecture globale de l'évaluation (100 points)")
    para(
        doc,
        "Conformément au syllabus officiel, les participants sont évalués sur leur capacité à **mobiliser méthodiquement, de manière critique et responsable les outils d'IA étudiés**, et non sur leurs connaissances préalables en informatique.",
        8.9,
    )
    table(
        doc,
        ["Composante d'évaluation", "Pondération", "Barème", "Supports évalués", "Évaluateur"],
        [
            ["**1. Exercices pratiques individuels & Portfolio**", "**30 %**", "30 points", "Cahier du participant + Dossier Google Drive (6 sous-dossiers) + Quiz J1/J2", "Facilitateurs de groupe"],
            ["**2. Participation active aux ateliers**", "**20 %**", "20 points", "Implication lors des manipulations, entraide, posture éthique et questions", "Facilitateurs & Formateur"],
            ["**3. Challenge Final SMART STUDENT 2.0**", "**50 %**", "50 points", "Livrable d'équipe produit en 45 min + Pitch oral de 3 min devant le jury", "Jury officiel du séminaire"],
            ["**TOTAL GÉNÉRAL**", "**100 %**", "**100 points**", "Validation de la formation et délivrance de l'attestation dès **60 / 100**", "Comité pédagogique AEFAS"],
        ],
        widths=[4.6, 1.8, 2.0, 5.8, 3.6],
        size=8.2,
        align_center_cols=(1, 2),
    )

    h2(doc, "2. Grille n° 1 — Exercices pratiques individuels & Portfolio (30 points / 30 %)")
    table(
        doc,
        [
            "Critère évalué (barème)",
            "Niveau 1 — Débutant\n(25 % des pts)",
            "Niveau 2 — En acquisition\n(50 % des pts)",
            "Niveau 3 — Maîtrisé\n(75 % des pts)",
            "Niveau 4 — Expert\n(100 % des pts)",
        ],
        [
            [
                "**C1. Bibliothèque de prompts R-C-O-I-C-F-E**\n*(8 points)*",
                "< 4 prompts ou requêtes d'une seule phrase sans structure.",
                "5 à 7 prompts partiellement structurés (rôle/contexte présents).",
                "8 à 9 prompts complets adaptés à sa filière universitaire.",
                "≥ 10 prompts R-C-O-I-C-F-E complets, testés et itérés avec variables (8 pts).",
            ],
            [
                "**C2. Kit de révision & Gem personnel (M4)**\n*(6 points)*",
                "Résumé brut copié sans question ni configuration de Gem.",
                "Fiche de synthèse présente mais sans exercices progressifs.",
                "Gem configuré + fiche de synthèse + QCM de révision.",
                "Gem socratique opérationnel + fiche Feynman + 10 Q + 5 exercices gradués (6 pts).",
            ],
            [
                "**C3. Recherche & Analyse PDF (M6–M7)**\n*(6 points)*",
                "Sources non vérifiées ou résumé superficiel hors contexte.",
                "2–3 sources trouvées ; résumé partiel dans NotebookLM.",
                "5 sources vérifiées sur Scholar + résumé structuré IMRaD.",
                "5 sources avec DOI vérifiés + analyse critique IMRaD sourcée dans NotebookLM (6 pts).",
            ],
            [
                "**C4. Problème scientifique en 6 étapes (M9)**\n*(6 points)*",
                "Réponse brute de l'IA recopiée sans vérification des calculs.",
                "Problème résolu mais sans étape littérale préalable.",
                "Démarche en 6 étapes respectée et calculs justes.",
                "Résolution littérale + analyse dimensionnelle + vérification Wolfram/Colab + limites IA (6 pts).",
            ],
            [
                "**C5. Quiz J1/J2, Plan exposé & Charte (M8–M11)**\n*(4 points)*",
                "Quiz non complétés et charte absente.",
                "Score quiz < 50 % ; plan d'exposé embryonnaire.",
                "Score quiz ≥ 60 % + storyboard d'exposé + charte signée.",
                "Score quiz ≥ 80 % + storyboard 8 slides complet + planning + charte signée (4 pts).",
            ],
        ],
        widths=[3.8, 3.4, 3.5, 3.5, 3.6],
        size=7.9,
    )

    h2(doc, "3. Grille n° 2 — Participation active & Posture aux ateliers (20 points / 20 %)")
    table(
        doc,
        [
            "Critère évalué (barème)",
            "Niveau 1 (1 pt)",
            "Niveau 2 (2,5 pts)",
            "Niveau 3 (4 pts)",
            "Niveau 4 (5 pts)",
        ],
        [
            [
                "**P1. Assiduité & ponctualité (J1 & J2)** *(5 pts)*",
                "Retards importants ou absences.",
                "Présent mais passif sur certaines séquences.",
                "Ponctuel et attentif sur l'ensemble des 12 modules.",
                "Exemplaire sur les 2 jours, prêt dès l'accueil Module 0.",
            ],
            [
                "**P2. Manipulation effective des outils** *(5 pts)*",
                "Observe sans tester sur son poste/appareil.",
                "Teste uniquement Gemini de manière basique.",
                "Manipule activement Gemini, NotebookLM et Perplexity.",
                "Exploite tous les outils présentés et aide ses voisins.",
            ],
            [
                "**P3. Réflexe critique V.É.R.I.F. en direct** *(5 pts)*",
                "Accepte la première sortie IA sans la relire.",
                "Relit mais ne vérifie pas les sources ou unités.",
                "Applique V.É.R.I.F. lors des exercices des Modules 6, 9 et 11.",
                "Détecte spontanément les biais/erreurs et les signale au groupe.",
            ],
            [
                "**P4. Collaboration & esprit d'équipe** *(5 pts)*",
                "Travaille de façon isolée pendant le groupe.",
                "Participe ponctuellement aux échanges.",
                "Contribue activement aux ateliers par filière et au Challenge.",
                "Leadership positif, fédère les filières et partage ses astuces.",
            ],
        ],
        widths=[4.2, 3.2, 3.4, 3.4, 3.6],
        size=8.0,
    )

    # Page 2 : Grille du Challenge Final (50 %) + Fiche Jury
    page_break(doc)
    h2(doc, "4. Grille n° 3 — Challenge Final SMART STUDENT 2.0 (50 points / 50 %)")
    para(
        doc,
        "Grille officielle reprenant les **7 critères du syllabus** avec descripteurs analytiques des niveaux 1 à 4 :",
        8.8,
    )
    table(
        doc,
        [
            "Critère du Syllabus (Barème / 50)",
            "Niveau 1 — Insuffisant",
            "Niveau 2 — Fragile",
            "Niveau 3 — Solide",
            "Niveau 4 — Remarquable",
        ],
        [
            [
                "**1. Pertinence du problème choisi**\n*(5 points)*",
                "Sujet vague ou hors cadre universitaire (1 pt).",
                "Sujet classique mais peu contextualisé (2,5 pts).",
                "Problème scientifique/académique clair et utile (4 pts).",
                "Problème à fort impact concret pour les étudiants UY1 ou le Cameroun (5 pts).",
            ],
            [
                "**2. Qualité du prompt R-C-O-I-C-F-E**\n*(10 points)*",
                "Prompt naïf en une phrase non documenté (2 pts).",
                "Prompt partiel sans contraintes ni format précis (5 pts).",
                "Prompt R-C-O-I-C-F-E complet et pertinent (8 pts).",
                "Chaîne de prompts R-C-O-I-C-F-E + itérations/relances démontrées (10 pts).",
            ],
            [
                "**3. Maîtrise et combinaison des outils**\n*(8 points)*",
                "Un seul outil utilisé superficiellement (2 pts).",
                "Deux outils utilisés sans réelle complémentarité (4 pts).",
                "Combinaison cohérente de 2–3 outils adaptés (6,5 pts).",
                "Synergie experte (ex. Perplexity/Scholar → NotebookLM → Gemini/Colab → Gamma) (8 pts).",
            ],
            [
                "**4. Qualité & fiabilité scientifique du résultat**\n*(10 points)*",
                "Contenu superficiel ou contenant des erreurs scientifiques (2 pts).",
                "Contenu acceptable mais calculs/concepts imprécis (5 pts).",
                "Livrable scientifiquement juste, structuré et rigoureux (8 pts).",
                "Rigueur exemplaire : formules, unités SI, données et concepts irréprochables (10 pts).",
            ],
            [
                "**5. Vérification critique V.É.R.I.F.**\n*(7 points)*",
                "Aucune vérification effectuée (1 pt).",
                "Vérification déclarée mais sans preuve concrète (3,5 pts).",
                "Sources et calculs vérifiés avec méthode (5,5 pts).",
                "Démonstration d'une erreur/hallucination IA interceptée et corrigée par l'équipe (7 pts).",
            ],
            [
                "**6. Clarté de la présentation (Pitch 3 min)**\n*(5 points)*",
                "Dépassement de temps ou propos confus (1 pt).",
                "Structure lisible mais peu dynamique (2,5 pts).",
                "Pitch clair, structuré, respectant les 3 minutes (4 pts).",
                "Pitch percutant en 3 min chrono, équipe coordonnée, réponses parfaites au jury (5 pts).",
            ],
            [
                "**7. Originalité et utilité du livrable**\n*(5 points)*",
                "Simple texte brut non directement exploitable (1 pt).",
                "Livrable standard peu personnalisé (2,5 pts).",
                "Outil ou support concret réutilisable dès lundi (4 pts).",
                "Livrable créatif, opérationnel et duplicable pour toute la Faculté des Sciences (5 pts).",
            ],
        ],
        widths=[3.8, 3.2, 3.4, 3.6, 3.8],
        size=7.8,
    )

    # Page 3 : Fiche individuelle imprimable pour chaque membre du Jury
    page_break(doc)
    h1(doc, "FICHE DE NOTATION DU JURY — CHALLENGE SMART STUDENT 2.0")
    para(
        doc,
        "**Instructions au membre du jury :** Chaque équipe dispose de **3 minutes de pitch** suivies de **1 à 2 minutes de questions**. Notez chaque critère dans le tableau ci-dessous pour établir le classement final.",
        8.7,
    )
    blank_table(
        doc,
        [
            "N° & Nom de l'Équipe\n(Filières représentées)",
            "1. Problème\n(/5)",
            "2. Prompt\nRCOICFE (/10)",
            "3. Outils IA\n(/8)",
            "4. Rigueur\nscient. (/10)",
            "5. Audit\nV.É.R.I.F. (/7)",
            "6. Pitch\n3 min (/5)",
            "7. Utilité &\nOrig. (/5)",
            "TOTAL\n(/50)",
        ],
        n_rows=10,
        widths=[4.6, 1.5, 1.8, 1.5, 1.7, 1.7, 1.5, 1.6, 1.9],
        height_cm=0.95,
        first_col=[f"Équipe {i}" for i in range(1, 11)],
        size=8.0,
    )

    h2(doc, "Barème de synthèse finale & Mentions sur les attestations")
    table(
        doc,
        ["Score global (/100)", "Mention attribuée", "Décision du Comité Pédagogique AEFAS"],
        [
            ["**85 à 100 / 100**", "**Mention EXCELLENT — Ambassadeur SMART STUDENT 2.0**", "Attestation avec félicitations du Jury + Mise en avant du projet par l'AEFAS"],
            ["**70 à 84 / 100**", "**Mention TRÈS BIEN — Compétences avancées maîtrisées**", "Attestation officielle de réussite validée"],
            ["**60 à 69 / 100**", "**Mention BIEN — Compétences fondamentales acquises**", "Attestation officielle de participation et de réussite"],
            ["**< 60 / 100**", "**Participation enregistrée (Portfolio à compléter)**", "Possibilité de compléter le portfolio sous 7 jours pour validation"],
        ],
        widths=[3.4, 6.2, 8.2],
        size=8.2,
    )

    signature_block(doc, labels=("Nom et qualité du Membre du Jury", "Département / Institution", "Équipe « Coup de cœur »", "Signature"))

    out = os.path.join(OUT_EVAL, "AIBC_Grilles_Evaluation.docx")
    return save(doc, out)


# ---------------------------------------------------------------------------
# 8. QUESTIONNAIRE DE SATISFACTION À CHAUD (DOCX/PDF + TEXTE GOOGLE FORMS)
# ---------------------------------------------------------------------------
def build_questionnaire_satisfaction():
    doc = new_doc("Questionnaire d'Évaluation et de Satisfaction à Chaud", margins_cm=1.6)

    cover(
        doc,
        "QUESTIONNAIRE DE SATISFACTION À CHAUD",
        "Évaluation des modules, de la pédagogie, de l'activation Google AI Plus et de l'organisation",
        kind="Évaluation à chaud · Clôture du Jour 2 (17h00)",
        extra="AI BOOST CAMP – SMART STUDENT 2.0 · AEFAS – Université de Yaoundé I · CUTI, 13–14 novembre 2026",
        compact=True,
    )

    para(
        doc,
        "Merci pour votre participation active à ces deux journées ! Vos réponses anonymes nous permettent d'améliorer les prochaines éditions organisées par l'AEFAS à la Faculté des Sciences. *(Temps de remplissage : 4 minutes)*.",
        8.8,
    )

    h2(doc, "1. Votre profil et votre environnement de travail")
    table(
        doc,
        ["Question", "Votre réponse (cochez la case correspondante)"],
        [
            ["**1.1. Votre département / filière à l'UY1 :**", "☐ Maths   ☐ Physique   ☐ Chimie   ☐ Biologie   ☐ Biochimie/Microbio   ☐ Géosciences   ☐ Informatique"],
            ["**1.2. Votre niveau d'études :**", "☐ Licence 1     ☐ Licence 2     ☐ Licence 3     ☐ Master 1     ☐ Master 2 / Doctorat"],
            ["**1.3. Appareil principal utilisé pendant l'atelier :**", "☐ Poste fixe du CUTI     ☐ Ordinateur portable personnel     ☐ Smartphone / Tablette"],
            ["**1.4. Statut de votre offre étudiante Google AI Plus :**", "☐ Activée avec succès avant ou pendant le séminaire     ☐ En attente de validation SheerID\n☐ Non activée (j'ai utilisé le Plan B gratuit Gemini + NotebookLM sans difficulté)"],
        ],
        widths=[6.0, 11.8],
        size=8.3,
    )

    h2(doc, "2. Évaluation détaillée des modules (Échelle de 1 = Insuffisant à 5 = Excellent)")
    table(
        doc,
        ["Module du programme", "Clarté des explications", "Utilité pratique pour mes études", "Qualité des exercices"],
        [
            ["**Module 0 :** Onboarding & Activation Google AI Plus", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐"],
            ["**Module 1 :** Introduction à l'IA générative & LLM", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐"],
            ["**Module 2 :** Prise en main (Gemini, NotebookLM, Perplexity…)", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐"],
            ["**Module 3 (3A/3B) :** Prompt Engineering (R-C-O-I-C-F-E)", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐"],
            ["**Module 4 :** IA & Apprentissage (Gems, Feynman, Quiz)", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐"],
            ["**Module 5 :** Synthèse & Défi pratique Jour 1", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐"],
            ["**Module 6 :** Recherche documentaire (Perplexity, Elicit, Scholar)", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐"],
            ["**Module 7 :** Analyse intelligente de PDF (NotebookLM)", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐"],
            ["**Module 8 :** Rédaction académique & Présentations (Gamma/Canva)", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐"],
            ["**Module 9 :** Résolution de problèmes scientifiques par filière", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐"],
            ["**Module 10 :** Productivité académique & Organisation", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐"],
            ["**Module 11 :** Éthique, limites & Méthode V.É.R.I.F.", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐"],
            ["**Module 12 :** Challenge Final SMART STUDENT 2.0 & Pitchs", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐", "1 ☐  2 ☐  3 ☐  4 ☐  5 ☐"],
        ],
        widths=[7.4, 3.4, 3.5, 3.5],
        size=7.8,
        align_center_cols=(1, 2, 3),
    )

    h2(doc, "3. Pédagogie, supports et logistique au CUTI (1 = Très insatisfait à 5 = Très satisfait)")
    table(
        doc,
        ["Dimension évaluée", "Note sur 5", "Dimension évaluée", "Note sur 5"],
        [
            ["Maîtrise et pédagogie des formateurs", "1 ☐ 2 ☐ 3 ☐ 4 ☐ 5 ☐", "Qualité du Cahier & de la Bibliothèque de prompts", "1 ☐ 2 ☐ 3 ☐ 4 ☐ 5 ☐"],
            ["Accompagnement des facilitateurs en salle", "1 ☐ 2 ☐ 3 ☐ 4 ☐ 5 ☐", "Confort de la salle du CUTI & vidéoprojection", "1 ☐ 2 ☐ 3 ☐ 4 ☐ 5 ☐"],
            ["Équilibre 30 % théorie / 70 % pratique", "1 ☐ 2 ☐ 3 ☐ 4 ☐ 5 ☐", "Qualité de la connexion Internet / Wi-Fi", "1 ☐ 2 ☐ 3 ☐ 4 ☐ 5 ☐"],
            ["Mon niveau AVANT le séminaire (/5)", "1 ☐ 2 ☐ 3 ☐ 4 ☐ 5 ☐", "Mon niveau APRÈS le séminaire (/5)", "1 ☐ 2 ☐ 3 ☐ 4 ☐ 5 ☐"],
        ],
        widths=[5.4, 3.5, 5.4, 3.5],
        size=8.0,
        align_center_cols=(1, 3),
    )

    page_break(doc)
    h2(doc, "4. Questions ouvertes & Retours qualitatifs")
    lines(doc, 2, "4.1. Quel module, outil ou astuce (ex. R-C-O-I-C-F-E, V.É.R.I.F., NotebookLM, Gems…) vous a le plus marqué(e) ?")
    lines(doc, 2, "4.2. Quelle est la toute première action concrète que vous allez appliquer dès lundi dans vos cours ou TD à l'UY1 ?")
    lines(doc, 2, "4.3. Que devons-nous améliorer en priorité pour la prochaine édition du AI BOOST CAMP (durée, logistique, sujets) ?")
    lines(doc, 2, "4.4. Votre témoignage en une phrase sur le séminaire (cochez ☐ si vous autorisez l'AEFAS à le citer) :")

    h2(doc, "5. Version texte prête à copier-coller dans Google Forms")
    para(
        doc,
        "Pour créer le formulaire en ligne en 2 minutes sur `forms.google.com`, copiez directement la structure ci-dessous :",
        8.6,
        after=2,
    )
    prompt_box(
        doc,
        "TITRE DU FORMULAIRE : Évaluation à chaud — AI BOOST CAMP · SMART STUDENT 2.0 (AEFAS – UY1)\n"
        "DESCRIPTION : Merci d'avoir participé aux 2 journées au CUTI (13–14 nov. 2026). Vos réponses (3 min) nous aident à améliorer les prochaines éditions.\n\n"
        "[SECTION 1 — PROFIL & GOOGLE AI PLUS]\n"
        "Q1 (Liste déroulante - Obligatoire) : Quelle est votre filière à la Faculté des Sciences ?\n"
        "Options : Mathématiques | Physique | Chimie | Biologie animale/végétale | Biochimie/Microbiologie | Géosciences | Informatique\n"
        "Q2 (Choix multiple - Obligatoire) : Quel est votre niveau d'études ?\n"
        "Options : L1 | L2 | L3 | M1 | M2 / Doctorat\n"
        "Q3 (Choix multiple - Obligatoire) : Avez-vous pu activer l'offre étudiante Google AI Plus (12 mois) ?\n"
        "Options : Oui, activée avant le camp | Oui, activée au desk Module 0 | En attente de vérification SheerID | Non, j'ai suivi avec le Plan B gratuit (Gemini + NotebookLM)\n\n"
        "[SECTION 2 — ÉVALUATION DES MODULES (Grille à choix multiples : 1 = Insuffisant à 5 = Excellent)]\n"
        "Lignes de la grille :\n"
        "- Module 0 : Onboarding Google AI Plus\n"
        "- Module 1 : Introduction à l'IA générative\n"
        "- Module 2 : Prise en main des assistants IA (Gemini, NotebookLM, Perplexity, ChatGPT, Claude)\n"
        "- Module 3 (3A & 3B) : Prompt Engineering & méthode R-C-O-I-C-F-E\n"
        "- Module 4 : Apprentissage personnel (Gems, Feynman, Quiz)\n"
        "- Module 5 : Défi pratique de fin de Jour 1\n"
        "- Module 6 : Recherche documentaire scientifique (Perplexity, Elicit, Consensus, Scholar)\n"
        "- Module 7 : Analyse de PDF avec NotebookLM\n"
        "- Module 8 : Rédaction académique & Présentations (Gamma, Canva)\n"
        "- Module 9 : Résolution de problèmes scientifiques par filière (Wolfram Alpha, Colab)\n"
        "- Module 10 : Productivité & organisation personnelle\n"
        "- Module 11 : Éthique, limites & méthode V.É.R.I.F.\n"
        "- Module 12 : Challenge Final SMART STUDENT 2.0\n"
        "Colonnes de la grille : [1 - Insuffisant] | [2 - Passable] | [3 - Bien] | [4 - Très bien] | [5 - Excellent]\n\n"
        "[SECTION 3 — PÉDAGOGIE, SUPPORTS & PROGRESSION (Échelle linéaire 1 à 5)]\n"
        "Q4 : Qualité pédagogique et clarté des formateurs (1 à 5)\n"
        "Q5 : Disponibilité et aide des facilitateurs pendant les ateliers (1 à 5)\n"
        "Q6 : Qualité des supports remis (Cahier du participant, Bibliothèque de prompts, Corpus) (1 à 5)\n"
        "Q7 : Logistique générale au CUTI (salle, horaires, Wi-Fi) (1 à 5)\n"
        "Q8 : Votre niveau de maîtrise de l'IA AVANT la formation (1 = Débutant complet à 5 = Avancé)\n"
        "Q9 : Votre niveau de maîtrise de l'IA APRÈS la formation (1 = Débutant complet à 5 = Avancé)\n"
        "Q10 : Recommanderiez-vous le AI BOOST CAMP à un camarade de la Faculté des Sciences ? (Échelle 1 à 10)\n\n"
        "[SECTION 4 — QUESTIONS OUVERTES (Paragraphe)]\n"
        "Q11 : Quel outil ou méthode vous sera le plus utile dès lundi prochain ?\n"
        "Q12 : Que suggérez-vous d'améliorer pour la prochaine édition ?\n"
        "Q13 : Votre témoignage en une phrase (précisez si vous autorisez l'AEFAS à le publier).",
        label="TRAME PRÊTE À COPIER DANS GOOGLE FORMS",
        meta="forms.google.com",
        size=7.9,
    )

    out = os.path.join(OUT_EVAL, "AIBC_Questionnaire_Satisfaction.docx")
    return save(doc, out)
