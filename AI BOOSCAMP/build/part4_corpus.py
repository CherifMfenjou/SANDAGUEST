"""Génération de :
5. AIBC_Corpus_Exercices.docx/.pdf
   + livrables/04_Supports_Participants/donnees_exemple_module9.csv
   + livrables/04_Supports_Participants/instructions_demo_colab_module9.md
"""
import csv
import os
from docs_kit import (
    OUT_PART, NAVY, PURPLE, GOLD, GREEN, RED,
    new_doc, cover, h1, h2, h3, para, bullets, numbered,
    prompt_box, callout, table, save
)


# ---------------------------------------------------------------------------
# (a) MODULE 9 : 12 PROBLÈMES PAR FILIÈRE (2 PAR FILIÈRE)
# ---------------------------------------------------------------------------
PROBLEMS_M9 = [
    (
        "9.1. MATHÉMATIQUES (Analyse & Algèbre linéaire — Niveau L1–L3)",
        [
            {
                "code": "MATH-01",
                "title": "Diagonalisation d'une matrice symétrique à paramètre et calcul de puissance Aⁿ (Niveau L1/L2)",
                "enonce": (
                    "On considère la matrice réelle symétrique $A = \\begin{pmatrix} 3 & 1 & 1 \\\\ 1 & 3 & 1 \\\\ 1 & 1 & 3 \\end{pmatrix} \\in \\mathcal{M}_3(\\mathbb{R})$.\n"
                    "1) Sans développer brutalement le déterminant, déterminer les valeurs propres de $A$ en observant la somme des coefficients de chaque ligne et le rang de $A - 2I_3$.\n"
                    "2) Déterminer une base de vecteurs propres et exprimer $A$ à l'aide du projecteur orthogonal $P_5 = \\frac{1}{3} J_3$ (où $J_3$ est la matrice remplie de 1).\n"
                    "3) En déduire l'expression explicite des coefficients de $A^n$ pour tout entier $n \\ge 1$, et vérifier le résultat pour $n = 1$ et $n = 2$."
                ),
                "prompt": (
                    "Agis comme un professeur d'algèbre linéaire en Licence 2 de Mathématiques à l'UY1.\n"
                    "Pour la matrice A = [[3,1,1],[1,3,1],[1,1,3]] :\n"
                    "1) Détermine ses valeurs propres par des arguments structurels (somme des lignes constante, rang de A - 2I_3) puis vérifie avec la trace et le déterminant ;\n"
                    "2) Décompose A en combinaison linéaire de I_3 et J_3 (matrice de 1) en utilisant J_3^2 = 3 J_3 ;\n"
                    "3) Déduis l'expression exacte de A^n pour tout entier n >= 1 et vérifie pour n=0, n=1 et n=2."
                ),
                "solution": (
                    "• **1) Valeurs propres :** La somme de chaque ligne vaut $3 + 1 + 1 = 5$, donc $v_1 = (1, 1, 1)^T$ vérifie $A v_1 = 5 v_1$ : $\\lambda_1 = 5$ est valeur propre. De plus, $A - 2I_3 = J_3$ a trois colonnes identiques, donc $\\text{rg}(A - 2I_3) = 1$. Par le théorème du rang, $\\dim \\ker(A - 2I_3) = 3 - 1 = 2$ : $\\lambda_2 = 2$ est valeur propre double (sous-espace propre d'équation $x + y + z = 0$, de base $v_2 = (1,-1,0)^T, v_3 = (1,0,-1)^T$). Vérification : $\\text{Tr}(A) = 3+3+3 = 9 = 5+2+2$ et $\\det(A) = 5 \\times 2^2 = 20$.\n"
                    "• **2) Décomposition spectrale :** Posons $P_5 = \\frac{1}{3} J_3$. Comme $J_3^2 = 3 J_3$, on a $P_5^2 = P_5$ (projecteur). Alors $A = 2 I_3 + J_3 = 2 I_3 + 3 P_5 = 5 P_5 + 2(I_3 - P_5)$.\n"
                    "• **3) Calcul de $A^n$ :** Comme $P_5$ et $(I_3 - P_5)$ sont deux projecteurs supplémentaires orthogonaux ($P_5(I_3 - P_5) = 0$), on a immédiatement pour tout $n \\ge 1$ :\n"
                    "$A^n = 5^n P_5 + 2^n (I_3 - P_5) = 2^n I_3 + \\frac{5^n - 2^n}{3} J_3$.\n"
                    "Ainsi, les coefficients diagonaux de $A^n$ valent $\\frac{5^n + 2 \\cdot 2^n}{3}$ et les coefficients hors diagonale valent $\\frac{5^n - 2^n}{3}$. Pour $n=2$ : diagonale $= (25+8)/3 = 11$, hors diagonale $= (25-4)/3 = 7$ (exact car $3^2+1+1=11$ et $3+3+1=7$)."
                ),
                "pieges": (
                    "Lorsqu'on lui demande $A^n$ sans la décomposition par projecteurs, un LLM développe souvent le polynôme caractéristique de manière laborieuse, inverse une matrice $3 \\times 3$ non orthogonale avec des erreurs de signe dans les cofacteurs, ou oublie le facteur $1/3$ devant $J_3$. **Contrôle V.É.R.I.F. :** toujours tester la formule finale de l'IA pour $n=0$ (doit donner $I_3$) et $n=1$ (doit redonner $A$)."
                ),
            },
            {
                "code": "MATH-02",
                "title": "Équation différentielle linéaire du premier ordre et comportement asymptotique (Niveau L1/L2)",
                "enonce": (
                    "On cherche à résoudre sur $\\mathbb{R}$ le problème de Cauchy suivant :\n"
                    "$(E) : y'(x) + 2x\\,y(x) = 2x\\,e^{-x^2}, \\quad \\text{avec la condition initiale } y(0) = 1.$\n"
                    "1) Résoudre l'équation homogène associée sur $\\mathbb{R}$.\n"
                    "2) Par la méthode de variation de la constante (ou facteur intégrant), déterminer l'unique solution $y$ sur $\\mathbb{R}$.\n"
                    "3) Étudier les variations de $y$, déterminer ses extrema globaux et ses limites en $\\pm\\infty$."
                ),
                "prompt": (
                    "Agis comme un enseignant d'Analyse en Licence de Mathématiques.\n"
                    "Résous pas à pas le problème de Cauchy : y'(x) + 2*x*y(x) = 2*x*exp(-x^2) avec y(0) = 1 sur R.\n"
                    "1) Précise la régularité des coefficients et l'intervalle d'existence/unicité par Cauchy-Lipschitz ;\n"
                    "2) Détaille la variation de la constante ;\n"
                    "3) Vérifie explicitement que la solution trouvée satisfait l'EDO en la dérivant terme à terme ;\n"
                    "4) Étudie le signe de y'(x) et la limite en +/- infini."
                ),
                "solution": (
                    "• **1) Équation homogène :** $y_h'(x) + 2x y_h(x) = 0 \\iff y_h(x) = C e^{-x^2}$ avec $C \\in \\mathbb{R}$.\n"
                    "• **2) Variation de la constante :** On pose $y(x) = C(x) e^{-x^2}$. En injectant dans $(E)$ : $C'(x) e^{-x^2} = 2x e^{-x^2} \\iff C'(x) = 2x$ (car $e^{-x^2} > 0$ sur $\\mathbb{R}$). D'où $C(x) = x^2 + C_0$. La condition $y(0) = 1$ donne $C_0 = 1$. L'unique solution sur $\\mathbb{R}$ est donc $y(x) = (x^2 + 1) e^{-x^2}$.\n"
                    "• **3) Vérification et étude :** En dérivant, $y'(x) = 2x e^{-x^2} - 2x(x^2+1)e^{-x^2} = -2x^3 e^{-x^2}$. On a bien $y'(x) + 2xy(x) = 2x e^{-x^2}$. Comme $y'(x) = -2x^3 e^{-x^2}$, $y$ est strictement croissante sur $]-\\infty, 0]$ et strictement décroissante sur $[0, +\\infty[$. Elle atteint son maximum global en $x = 0$ avec $y(0) = 1$, et par croissances comparées $\\lim_{x \\to \\pm\\infty} (x^2+1)e^{-x^2} = 0$."
                ),
                "pieges": (
                    "Certains LLM oublient le signe dans la primitive de $-2x$ (écrivant $e^{+x^2}$ au lieu de $e^{-x^2}$) ou se trompent en dérivant le produit $(x^2+1)e^{-x^2}$, trouvant trois points critiques au lieu du seul $x=0$ après simplification des termes en $2x e^{-x^2}$."
                ),
            },
        ],
    ),
    (
        "9.2. PHYSIQUE (Énergétique solaire & Mécanique des fluides — Niveau L1–L3)",
        [
            {
                "code": "PHYS-01",
                "title": "Dimensionnement photovoltaïque autonome d'une salle de TP à Ngoa-Ekellé (Niveau L2/L3)",
                "enonce": (
                    "Pour pallier les coupures électriques, le département de Physique souhaite alimenter une salle de TP à Yaoundé comprenant :\n"
                    "- 10 ordinateurs consommant chacun $65\\text{ W}$ pendant $6\\text{ h/jour}$ ;\n"
                    "- 8 réglettes LED de $15\\text{ W}$ chacune pendant $5\\text{ h/jour}$ ;\n"
                    "- 1 réfrigérateur de laboratoire de puissance moyenne $75\\text{ W}$ fonctionnant $20\\text{ h/jour}$.\n"
                    "Données à Yaoundé : irradiation solaire moyenne $H = 4,8\\text{ kWh}\\cdot\\text{m}^{-2}\\cdot\\text{j}^{-1}$ (soit $N_{\\text{eq}} = 4,8\\text{ h/j}$ aux conditions STC), ratio de performance global $\\text{PR} = 0,75$, tension du bus continu $U = 24\\text{ V}$, autonomie souhaitée $J = 2\\text{ jours}$, profondeur de décharge maximale des batteries $\\text{DoD} = 80\\%$, rendement énergétique des batteries $\\eta_b = 90\\%$.\n"
                    "1) Calculer l'énergie électrique quotidienne consommée $E_c$ (en $\\text{Wh/j}$ et $\\text{kWh/j}$).\n"
                    "2) Calculer la puissance crête minimale $P_c$ du champ photovoltaïque et le nombre de panneaux de $300\\text{ Wc}$ nécessaires.\n"
                    "3) Calculer la capacité minimale $C_{\\text{Ah}}$ du parc de batteries sous $24\\text{ V}$."
                ),
                "prompt": (
                    "Agis comme un ingénieur énergéticien et enseignant de Physique appliquée à l'UY1.\n"
                    "Résous ce problème de dimensionnement solaire photovoltaïque en site isolé à Yaoundé :\n"
                    "[COLLER L'ÉNONCÉ].\n"
                    "1) Établis les formules littérales de E_c, P_c et C_Ah avant tout calcul ;\n"
                    "2) Vérifie l'homogénéité des unités (W, Wh, Wc, V, Ah) ;\n"
                    "3) Détaille les applications numériques et arrondis le nombre de panneaux à l'entier supérieur."
                ),
                "solution": (
                    "• **1) Besoin énergétique journalier $E_c$ :**\n"
                    "$E_c = (10 \\times 65 \\times 6) + (8 \\times 15 \\times 5) + (1 \\times 75 \\times 20) = 3900 + 600 + 1500 = 6000\\text{ Wh/j} = 6,0\\text{ kWh/j}$.\n"
                    "• **2) Puissance crête du champ PV :**\n"
                    "$P_c = \\frac{E_c}{N_{\\text{eq}} \\times \\text{PR}} = \\frac{6000}{4,8 \\times 0,75} = \\frac{6000}{3,6} = 1666,7\\text{ Wc} \\approx 1,67\\text{ kWc}$.\n"
                    "Avec des modules unitaires de $300\\text{ Wc}$, il faut $N_p = \\lceil 1666,7 / 300 \\rceil = \\lceil 5,56 \\rceil = 6\\text{ panneaux}$ (soit $1800\\text{ Wc}$ installés, disposés par exemple en 3 chaînes parallèles de 2 panneaux en série).\n"
                    "• **3) Capacité du parc batteries sous $U = 24\\text{ V}$ :**\n"
                    "$C_{\\text{Ah}} = \\frac{E_c \\times J}{U \\times \\text{DoD} \\times \\eta_b} = \\frac{6000 \\times 2}{24 \\times 0,80 \\times 0,90} = \\frac{12\\,000}{17,28} \\approx 694,4\\text{ Ah}$ (par exemple 4 batteries $12\\text{ V} / 350\\text{ Ah}$ montées en série-parallèle $2\\text{S}2\\text{P}$ offrant $24\\text{ V} / 700\\text{ Ah}$)."
                ),
                "pieges": (
                    "Les LLM confondent régulièrement $\\text{Wh}$ et $\\text{Ah}$ (oubliant de diviser par la tension $U = 24\\text{ V}$), ou multiplient par $\\text{DoD}$ et $\\eta_b$ au lieu de diviser, ce qui sous-dimensionne la batterie de près de $30\\%$."
                ),
            },
            {
                "code": "PHYS-02",
                "title": "Bilan hydraulique et électrique d'une micro-centrale dans l'Ouest-Cameroun (Niveau L2)",
                "enonce": (
                    "Une micro-centrale hydroélectrique sur un cours d'eau près de Bafoussam exploite un débit turbiné $Q = 1,50\\text{ m}^3\\cdot\\text{s}^{-1}$ sous une hauteur de chute géométrique brute $H_b = 40,0\\text{ m}$. Les pertes de charge totales dans la conduite forcée valent $h_f = 4,0\\text{ m}$. Le rendement de la turbine est $\\eta_t = 82\\%$ et celui de l'alternateur est $\\eta_a = 92\\%$. On donne $\\rho_{\\text{eau}} = 1000\\text{ kg}\\cdot\\text{m}^{-3}$ et $g = 9,81\\text{ m}\\cdot\\text{s}^{-2}$.\n"
                    "1) Déterminer la hauteur de chute nette $H_n$ et la puissance hydraulique nette $P_{\\text{hyd}}$ disponible à l'entrée de la turbine.\n"
                    "2) Calculer la puissance électrique active $P_{\\text{élec}}$ délivrée en sortie d'alternateur et l'énergie produite en $24\\text{ h}$."
                ),
                "prompt": (
                    "Agis comme un professeur de Mécanique des fluides et Énergétique.\n"
                    "Résous ce problème de micro-hydroélectricité :\n"
                    "[COLLER L'ÉNONCÉ].\n"
                    "Vérifie par analyse dimensionnelle que [rho * g * Q * H_n] s'exprime bien en Watts (kg.m^2.s^-3)."
                ),
                "solution": (
                    "• **1) Hauteur nette et puissance hydraulique :**\n"
                    "$H_n = H_b - h_f = 40,0 - 4,0 = 36,0\\text{ m}$.\n"
                    "Analyse dimensionnelle : $[\\rho g Q H_n] = (\\text{kg}\\cdot\\text{m}^{-3})(\\text{m}\\cdot\\text{s}^{-2})(\\text{m}^3\\cdot\\text{s}^{-1})(\\text{m}) = \\text{kg}\\cdot\\text{m}^2\\cdot\\text{s}^{-3} = \\text{J}\\cdot\\text{s}^{-1} = \\text{W}$.\n"
                    "$P_{\\text{hyd}} = 1000 \\times 9,81 \\times 1,50 \\times 36,0 = 529\\,740\\text{ W} = 529,74\\text{ kW}$.\n"
                    "• **2) Puissance électrique et énergie journalière :**\n"
                    "$P_{\\text{élec}} = P_{\\text{hyd}} \\times \\eta_t \\times \\eta_a = 529,74 \\times 0,82 \\times 0,92 = 399,64\\text{ kW} \\approx 400\\text{ kW}$.\n"
                    "En $24\\text{ h}$ à pleine charge : $E_{24\\text{h}} = 399,64 \\times 24 = 9591,3\\text{ kWh} \\approx 9,59\\text{ MWh/jour}$."
                ),
                "pieges": (
                    "Oubli de soustraire les pertes de charge $h_f$ avant de calculer la puissance hydraulique, ou addition des rendements au lieu de leur produit $\\eta_{\\text{global}} = \\eta_t \\times \\eta_a = 0,7544$."
                ),
            },
        ],
    ),
    (
        "9.3. CHIMIE (Chimie des solutions & Cinétique chimique — Niveau L1–L3)",
        [
            {
                "code": "CHIM-01",
                "title": "Préparation précise d'une solution tampon acétate en TP de Chimie analytique (Niveau L1/L2)",
                "enonce": (
                    "Un étudiant de L2 Chimie doit préparer $V = 500\\text{ mL}$ d'une solution tampon acétique/acétate ($\\text{CH}_3\\text{COOH} / \\text{CH}_3\\text{COO}^-$, $\\text{p}K_a = 4,76$ à $25^\\circ\\text{C}$) de $\\text{pH} = 5,06$ et de concentration totale en espèces acétiques $C_{\\text{tot}} = [\\text{CH}_3\\text{COOH}] + [\\text{CH}_3\\text{COO}^-] = 0,30\\text{ mol}\\cdot\\text{L}^{-1}$. On donne $\\log_{10}(2) \\approx 0,30$ et $M(\\text{CH}_3\\text{COONa anhydre}) = 82,03\\text{ g}\\cdot\\text{mol}^{-1}$.\n"
                    "1) Déterminer le rapport $[\\text{CH}_3\\text{COO}^-] / [\\text{CH}_3\\text{COOH}]$ puis les concentrations molaires exactes de chaque espèce.\n"
                    "2) Calculer la masse d'acétate de sodium solide anhydre et le volume d'acide acétique mère à $C_0 = 1,00\\text{ mol}\\cdot\\text{L}^{-1}$ à prélever avant de compléter à $500\\text{ mL}$ avec de l'eau distillée."
                ),
                "prompt": (
                    "Agis comme un professeur de Chimie analytique à l'UY1.\n"
                    "Résous ce problème de préparation de solution tampon :\n"
                    "[COLLER L'ÉNONCÉ].\n"
                    "Justifie pourquoi l'approximation d'Henderson-Hasselbalch est parfaitement valide ici."
                ),
                "solution": (
                    "• **1) Concentrations à l'équilibre :**\n"
                    "Par l'équation d'Henderson-Hasselbalch : $\\text{pH} = \\text{p}K_a + \\log_{10}\\left(\\frac{[\\text{A}^-]}{[\\text{AH}]}\\right) \\implies \\log_{10}\\left(\\frac{[\\text{A}^-]}{[\\text{AH}]}\\right) = 5,06 - 4,76 = 0,30$.\n"
                    "D'où $\\frac{[\\text{A}^-]}{[\\text{AH}]} = 10^{0,30} = 2,00$, soit $[\\text{A}^-] = 2[\\text{AH}]$.\n"
                    "Avec $[\\text{AH}] + [\\text{A}^-] = 3[\\text{AH}] = 0,30\\text{ mol}\\cdot\\text{L}^{-1}$, on obtient $[\\text{CH}_3\\text{COOH}] = 0,10\\text{ mol}\\cdot\\text{L}^{-1}$ et $[\\text{CH}_3\\text{COO}^-] = 0,20\\text{ mol}\\cdot\\text{L}^{-1}$ (les ions $\\text{H}_3\\text{O}^+ = 10^{-5,06} \\approx 8,7 \\times 10^{-6}\\text{ M}$ sont totalement négligeables devant $0,10\\text{ M}$).\n"
                    "• **2) Quantités à prélever pour $V = 0,500\\text{ L}$ :**\n"
                    "- Quantité d'acétate de sodium : $n(\\text{A}^-) = 0,20 \\times 0,500 = 0,100\\text{ mol}$, soit une masse $m = 0,100 \\times 82,03 = 8,20\\text{ g}$.\n"
                    "- Quantité d'acide acétique : $n(\\text{AH}) = 0,10 \\times 0,500 = 0,050\\text{ mol}$, soit un volume de solution mère $V_0 = \\frac{n(\\text{AH})}{C_0} = \\frac{0,050}{1,00} = 0,050\\text{ L} = 50,0\\text{ mL}$."
                ),
                "pieges": (
                    "Inversion du rapport $\\frac{[\\text{AH}]}{[\\text{A}^-]}$ dans le logarithme (donnant $[\\text{AH}] = 0,20\\text{ M}$ au lieu de $0,10\\text{ M}$), ou oubli de multiplier les concentrations par le volume $V = 0,500\\text{ L}$ lors du calcul de la masse pesée."
                ),
            },
            {
                "code": "CHIM-02",
                "title": "Cinétique de dégradation thermique de la vitamine C et loi d'Arrhenius (Niveau L2/L3)",
                "enonce": (
                    "Lors de la pasteurisation d'un jus d'ananas artisanal produit dans le Moungo, la dégradation de l'acide ascorbique (vitamine C) suit une cinétique d'ordre 1. Les constantes de vitesse mesurées sont :\n"
                    "- à $T_1 = 60^\\circ\\text{C}$ ($333\\text{ K}$) : $k_1 = 1,20 \\times 10^{-3}\\text{ min}^{-1}$ ;\n"
                    "- à $T_2 = 80^\\circ\\text{C}$ ($353\\text{ K}$) : $k_2 = 6,60 \\times 10^{-3}\\text{ min}^{-1}$.\n"
                    "On donne $R = 8,314\\text{ J}\\cdot\\text{mol}^{-1}\\cdot\\text{K}^{-1}$.\n"
                    "1) Calculer l'énergie d'activation $E_a$ de cette réaction de dégradation (en $\\text{kJ}\\cdot\\text{mol}^{-1}$).\n"
                    "2) Calculer le temps de demi-réaction $t_{1/2}$ à $80^\\circ\\text{C}$ ainsi que le pourcentage de vitamine C conservé après une pasteurisation de $t = 30\\text{ min}$ à $80^\\circ\\text{C}$."
                ),
                "prompt": (
                    "Agis comme un professeur de Cinétique chimique et Chimie alimentaire.\n"
                    "Résous cet exercice d'application de la loi d'Arrhenius et d'une cinétique du premier ordre :\n"
                    "[COLLER L'ÉNONCÉ].\n"
                    "Attention à bien convertir les températures en Kelvin et l'énergie d'activation en kJ/mol."
                ),
                "solution": (
                    "• **1) Énergie d'activation $E_a$ :**\n"
                    "D'après la loi d'Arrhenius, $\\ln\\left(\\frac{k_2}{k_1}\\right) = \\frac{E_a}{R}\\left(\\frac{1}{T_1} - \\frac{1}{T_2}\\right) = \\frac{E_a}{R} \\frac{T_2 - T_1}{T_1 T_2}$.\n"
                    "Avec $\\frac{k_2}{k_1} = \\frac{6,60}{1,20} = 5,50$, $\\ln(5,50) \\approx 1,70475$ et $\\frac{T_1 T_2}{T_2 - T_1} = \\frac{333 \\times 353}{20} = 5877,45\\text{ K}$ :\n"
                    "$E_a = 8,314 \\times 1,70475 \\times 5877,45 \\approx 83\\,303\\text{ J}\\cdot\\text{mol}^{-1} \\approx 83,3\\text{ kJ}\\cdot\\text{mol}^{-1}$.\n"
                    "• **2) Temps de demi-réaction et fraction restante à $80^\\circ\\text{C}$ :**\n"
                    "$t_{1/2}(80^\\circ\\text{C}) = \\frac{\\ln 2}{k_2} = \\frac{0,69315}{6,60 \\times 10^{-3}} \\approx 105,0\\text{ min}$.\n"
                    "Après $t = 30\\text{ min}$ à $80^\\circ\\text{C}$ : $\\frac{C(30)}{C_0} = e^{-k_2 t} = e^{-0,00660 \\times 30} = e^{-0,198} \\approx 0,8204$, soit **$82,0\\%$ de vitamine C conservée** ($18,0\\%$ dégradée)."
                ),
                "pieges": (
                    "Utilisation des températures en degrés Celsius ($60$ et $80$) au lieu des Kelvin ($333$ et $353$) dans la formule d'Arrhenius, ou oubli que $k$ est déjà en $\\text{min}^{-1}$ lors du calcul de $k \\cdot t$."
                ),
            },
        ],
    ),
    (
        "9.4. BIOLOGIE, BIOCHIMIE & MICROBIOLOGIE (Niveau L1–L3)",
        [
            {
                "code": "BIO-01",
                "title": "Génétique des populations : équilibre de Hardy-Weinberg, drépanocytose et paludisme (Niveau L2/L3)",
                "enonce": (
                    "Dans une cohorte de $N = 2500$ nouveau-nés suivis dans une région d'endémie palustre au Cameroun, un dépistage néonatal de l'hémoglobine identifie $40$ enfants homozygotes $SS$ atteints de drépanocytose (allèle muté $\\beta^S$ de fréquence $q$, allèle normal $\\beta^A$ de fréquence $p = 1 - q$). En supposant la population initiale proche des proportions de Hardy-Weinberg à la conception :\n"
                    "1) Estimer les fréquences alléliques $q = f(\\beta^S)$ et $p = f(\\beta^A)$.\n"
                    "2) Calculer la fréquence théorique $2pq$ et l'effectif attendu de porteurs sains hétérozygotes $AS$.\n"
                    "3) Expliquer le mécanisme évolutif (polymorphisme équilibré / avantage des hétérozygotes face à *Plasmodium falciparum*) qui maintient l'allèle $\\beta^S$ à une fréquence élevée malgré la sélection contre le génotype $SS$."
                ),
                "prompt": (
                    "Agis comme un professeur de Génétique des populations et Biologie évolutive à l'UY1.\n"
                    "Résous cet exercice sur l'équilibre de Hardy-Weinberg et l'avantage sélectif des hétérozygotes AS :\n"
                    "[COLLER L'ÉNONCÉ].\n"
                    "Détaille les étapes numériques à 4 décimales et explique le mécanisme cellulaire de résistance à Plasmodium falciparum."
                ),
                "solution": (
                    "• **1) Fréquences alléliques :**\n"
                    "La fréquence des homozygotes $SS$ vaut $f(SS) = q^2 = \\frac{40}{2500} = 0,0160$.\n"
                    "D'où $q = \\sqrt{0,0160} \\approx 0,1265$ ($12,65\\%$) et $p = 1 - q = 1 - 0,1265 = 0,8735$ ($87,35\\%$). (On vérifie que $p + q = 1$).\n"
                    "• **2) Porteurs hétérozygotes $AS$ :**\n"
                    "La fréquence attendue d'hétérozygotes est $f(AS) = 2pq = 2 \\times 0,8735 \\times 0,1265 \\approx 0,2210$ ($22,10\\%$), soit un effectif attendu de $N_{AS} = 2500 \\times 0,2210 \\approx 553\\text{ individus}$ (et $N_{AA} = p^2 N \\approx 1907\\text{ individus}$).\n"
                    "• **3) Interprétation évolutive :** Il s'agit d'un cas classique de **sélection balancée par avantage de l'hétérozygote** (*overdominance*) : en zone d'endémie palustre, les homozygotes $AA$ sont plus vulnérables au neuropaludisme grave à *P. falciparum*, tandis que chez les hétérozygotes $AS$, l'infection parasitaire abaisse la pression partielle en $\\text{O}_2$ et le pH intra-érythrocytaire, favorisant l'élimination précoce des hématies parasitées par la rate et réduisant la cytoadhérence."
                ),
                "pieges": (
                    "Certains étudiants et LLM posent à tort $q = 40/2500 = 0,016$ en oubliant de prendre la racine carrée ($q = \\sqrt{q^2}$), ce qui fausse d'un facteur 8 le nombre de porteurs sains $AS$ !"
                ),
            },
            {
                "code": "BIO-02",
                "title": "Enzymologie : détermination exacte de Kₘ et Vₘₐₓ d'une β-lactamase bactérienne (Niveau L2/L3)",
                "enonce": (
                    "Lors de la caractérisation biochimique d'une $\\beta$-lactamase isolée d'une souche clinique d'*Escherichia coli*, on mesure la vitesse initiale $v_0$ d'hydrolyse d'une céphalosporine chromogène (nitrocéfine) à pH $7,0$ et $37^\\circ\\text{C}$ pour la même concentration d'enzyme :\n"
                    "- Pour $[S]_1 = 0,050\\text{ mM}$, on mesure $v_{0,1} = 20,0\\text{ }\\mu\\text{mol}\\cdot\\text{min}^{-1}$ ;\n"
                    "- Pour $[S]_2 = 0,200\\text{ mM}$, on mesure $v_{0,2} = 50,0\\text{ }\\mu\\text{mol}\\cdot\\text{min}^{-1}$.\n"
                    "En supposant une cinétique michaélienne $v_0 = \\frac{V_{\\max}[S]}{K_M + [S]}$ :\n"
                    "1) Déterminer analytiquement $K_M$ (en $\\text{mM}$) et $V_{\\max}$ (en $\\mu\\text{mol}\\cdot\\text{min}^{-1}$).\n"
                    "2) En présence d'acide clavulanique (inhibiteur compétitif à la concentration $[I] = 0,10\\text{ mM}$ de constante $K_i = 0,050\\text{ mM}$), calculer le nouveau $K_M^{\\text{app}}$ et la vitesse initiale à $[S] = 0,200\\text{ mM}$."
                ),
                "prompt": (
                    "Agis comme un professeur d'Enzymologie et Biochimie structurale.\n"
                    "Résous ce problème de cinétique de Michaelis-Menten et d'inhibition compétitive :\n"
                    "[COLLER L'ÉNONCÉ].\n"
                    "Vérifie les valeurs de K_M et V_max en les réinjectant dans l'équation pour [S]_1 et [S]_2."
                ),
                "solution": (
                    "• **1) Calcul de $K_M$ et $V_{\\max}$ :**\n"
                    "Par l'équation de Lineweaver-Burk $\\frac{1}{v_0} = \\frac{K_M}{V_{\\max}}\\frac{1}{[S]} + \\frac{1}{V_{\\max}}$, ou directement $V_{\\max} = v_0 \\frac{K_M + [S]}{[S]}$ :\n"
                    "$V_{\\max} = 20,0 \\times \\frac{K_M + 0,050}{0,050} = 50,0 \\times \\frac{K_M + 0,200}{0,200}$.\n"
                    "Soit $400 K_M + 20 = 250 K_M + 50 \\implies 150 K_M = 30 \\implies K_M = 0,200\\text{ mM}$.\n"
                    "Comme $v_{0,2} = 50,0\\text{ }\\mu\\text{mol}\\cdot\\text{min}^{-1}$ est mesurée exactement à $[S]_2 = K_M = 0,200\\text{ mM}$, on a immédiatement $V_{\\max} = 2 \\times v_{0,2} = 100,0\\text{ }\\mu\\text{mol}\\cdot\\text{min}^{-1}$. (Vérification pour $[S]_1 = 0,050\\text{ mM}$ : $v_{0,1} = \\frac{100 \\times 0,05}{0,25} = 20,0\\text{ }\\mu\\text{mol}\\cdot\\text{min}^{-1}$, exact).\n"
                    "• **2) Effet de l'inhibiteur compétitif :**\n"
                    "Un inhibiteur compétitif ne modifie pas $V_{\\max}$ mais augmente la constante apparente : $K_M^{\\text{app}} = K_M \\left(1 + \\frac{[I]}{K_i}\\right) = 0,200 \\times \\left(1 + \\frac{0,10}{0,050}\\right) = 0,200 \\times 3 = 0,600\\text{ mM}$.\n"
                    "À $[S] = 0,200\\text{ mM}$, la nouvelle vitesse vaut $v_0' = \\frac{100,0 \\times 0,200}{0,600 + 0,200} = \\frac{20}{0,80} = 25,0\\text{ }\\mu\\text{mol}\\cdot\\text{min}^{-1}$ (division par 2 de la vitesse)."
                ),
                "pieges": (
                    "Confusion entre inhibition compétitive ($V_{\\max}$ inchangé, $K_M$ multiplié par $\\alpha = 1 + [I]/K_i$) et inhibition non compétitive pure ($K_M$ inchangé, $V_{\\max}$ divisé par $\\alpha$)."
                ),
            },
        ],
    ),
    (
        "9.5. GÉOSCIENCES & SCIENCES DE LA TERRE (Niveau L1–L3)",
        [
            {
                "code": "GEO-01",
                "title": "Hydrogéologie : écoulement souterrain (Loi de Darcy) dans un aquifère d'altérites à Yaoundé (Niveau L2/L3)",
                "enonce": (
                    "Dans un bassin versant périurbain de Yaoundé (bassin de la Mefou), un aquifère libre d'altérites (saprolite sur socle gneissique) présente une conductivité hydraulique moyenne $K = 2,5 \\times 10^{-5}\\text{ m}\\cdot\\text{s}^{-1}$, une porosité efficace (cinématique) $n_e = 0,15$ et une section saturée d'écoulement de largeur $L_r = 400\\text{ m}$ sur une épaisseur moyenne $b = 12\\text{ m}$. Deux piézomètres P1 (amont) et P2 (aval), distants de $d = 250\\text{ m}$ le long d'une ligne de courant, indiquent des niveaux piézométriques $h_1 = 718,5\\text{ m}$ et $h_2 = 713,5\\text{ m}$.\n"
                    "1) Calculer le gradient hydraulique $i$, la vitesse de filtration de Darcy $v_D$ et la vitesse linéaire moyenne réelle de l'eau $v_r$ (en $\\text{m}\\cdot\\text{s}^{-1}$ et en $\\text{cm}\\cdot\\text{j}^{-1}$).\n"
                    "2) Calculer le débit souterrain $Q$ traversant la section (en $\\text{L}\\cdot\\text{s}^{-1}$ et $\\text{m}^3\\cdot\\text{j}^{-1}$) ainsi que le temps de transfert d'un polluant conservatif entre P1 et P2."
                ),
                "prompt": (
                    "Agis comme un professeur d'Hydrogéologie à l'Université de Yaoundé I.\n"
                    "Résous ce problème d'application de la loi de Darcy et de transport d'un traceur :\n"
                    "[COLLER L'ÉNONCÉ].\n"
                    "Distingue clairement la vitesse de Darcy v_D (calcul du débit Q) et la vitesse effective dans les pores v_r = v_D / n_e (calcul du temps de séjour)."
                ),
                "solution": (
                    "• **1) Gradient hydraulique et vitesses :**\n"
                    "$i = \\frac{h_1 - h_2}{d} = \\frac{718,5 - 713,5}{250} = \\frac{5,0}{250} = 0,020$ (soit $2,0\\%$). \n"
                    "Vitesse de Darcy : $v_D = K \\cdot i = 2,5 \\times 10^{-5} \\times 0,020 = 5,0 \\times 10^{-7}\\text{ m}\\cdot\\text{s}^{-1} = 5,0 \\times 10^{-7} \\times 86\\,400 \\times 100 = 4,32\\text{ cm}\\cdot\\text{j}^{-1}$.\n"
                    "Vitesse effective réelle dans les pores connectés : $v_r = \\frac{v_D}{n_e} = \\frac{5,0 \\times 10^{-7}}{0,15} = 3,33 \\times 10^{-6}\\text{ m}\\cdot\\text{s}^{-1} = 28,8\\text{ cm}\\cdot\\text{j}^{-1}$.\n"
                    "• **2) Débit et temps de transfert du polluant :**\n"
                    "Section saturée : $A = 400 \\times 12 = 4800\\text{ m}^2$.\n"
                    "Débit : $Q = A \\cdot v_D = 4800 \\times 5,0 \\times 10^{-7} = 2,40 \\times 10^{-3}\\text{ m}^3\\cdot\\text{s}^{-1} = 2,40\\text{ L}\\cdot\\text{s}^{-1} = 207,36\\text{ m}^3\\cdot\\text{j}^{-1}$.\n"
                    "Temps de transfert réel entre P1 et P2 ($250\\text{ m}$) : il se calcule avec $v_r$ (et non $v_D$ !) :\n"
                    "$t = \\frac{d}{v_r} = \\frac{250\\text{ m}}{0,288\\text{ m/j}} \\approx 868\\text{ jours} \\approx 2,38\\text{ ans}$."
                ),
                "pieges": (
                    "Piège classique : utiliser la vitesse de Darcy $v_D$ au lieu de la vitesse effective $v_r = v_D / n_e$ pour calculer le temps d'arrivée d'un contaminant (ce qui surestime le temps de transit d'un facteur $1/0,15 \\approx 6,7$, erreur grave en sécurité sanitaire des captages d'eau !)."
                ),
            },
            {
                "code": "GEO-02",
                "title": "Géochronologie isotopique Rb-Sr d'un granitoïde panafricain au Cameroun (Niveau L2/L3)",
                "enonce": (
                    "L'analyse isotopique Rb-Sr sur roche totale de 5 échantillons cogénétiques d'un massif granitique syn-tectonique de la Chaîne Panafricaine Nord-Équatoriale au Cameroun fournit une droite isochrone d'équation :\n"
                    "$\\left(\\frac{^{87}\\text{Sr}}{^{86}\\text{Sr}}\\right)_{\\text{actuel}} = 0,7062 + 0,00880 \\times \\left(\\frac{^{87}\\text{Rb}}{^{86}\\text{Rb}}\\right)_{\\text{actuel}}.$\n"
                    "On donne la constante de désintégration du rubidium 87 : $\\lambda(^{87}\\text{Rb}) = 1,42 \\times 10^{-11}\\text{ an}^{-1}$.\n"
                    "1) Que représente l'ordonnée à l'origine $0,7062$ et que renseigne-t-elle sur la source magmatique (mantellique vs crustale) ?\n"
                    "2) Calculer l'âge radiométrique $t$ de mise en place de ce granite (en millions d'années $\\text{Ma}$) et le situer dans l'échelle des temps géologiques."
                ),
                "prompt": (
                    "Agis comme un professeur de Géochimie isotopique et Géochronologie à l'UY1.\n"
                    "Résous cet exercice de datation par isochrone Rb-Sr sur un granite camerounais :\n"
                    "[COLLER L'ÉNONCÉ].\n"
                    "Rappelle l'équation fondamentale de la radioactivité et la formule exacte t = (1/lambda) * ln(1 + pente)."
                ),
                "solution": (
                    "• **1) Rapport initial :** L'ordonnée à l'origine $\\left(^{87}\\text{Sr}/^{86}\\text{Sr}\\right)_0 = 0,7062$ est le rapport isotopique initial lors de la fermeture isotopique du système magmatique. Une valeur modérément élevée ($> 0,705$) indique une contribution crustale (fusion partielle ou contamination par une croûte continentale ancienne) typique des granitoïdes syn- à tardi-tectoniques panafricains.\n"
                    "• **2) Calcul de l'âge $t$ :**\n"
                    "La pente de l'isochrone vaut $m = e^{\\lambda t} - 1 = 0,00880 \\implies e^{\\lambda t} = 1,00880$.\n"
                    "$t = \\frac{\\ln(1,00880)}{1,42 \\times 10^{-11}} = \\frac{0,0087615}{1,42 \\times 10^{-11}} \\approx 6,170 \\times 10^8\\text{ ans} = 617\\text{ Ma}$.\n"
                    "Cet âge de **$617\\text{ Ma}$** (Néoprotérozoïque / Édiacarien) correspond exactement à l'orogenèse panafricaine qui a structuré le socle du Cameroun."
                ),
                "pieges": (
                    "Remplacer par erreur $\\ln(1 + m)$ par $\\ln(m)$ (ce qui donne un âge négatif !) ou se tromper d'un facteur 10 sur les puissances de $10^{-11}$ vers les millions d'années ($10^6\\text{ ans}$)."
                ),
            },
        ],
    ),
    (
        "9.6. INFORMATIQUE & SCIENCE DES DONNÉES (Niveau L1–L3)",
        [
            {
                "code": "INFO-01",
                "title": "Algorithmique & Complexité : détection de doublons d'inscriptions sur 100 000 matricules (Niveau L1/L2)",
                "enonce": (
                    "Le centre informatique traite une liste non triée `matricules` contenant $n = 100\\,000$ chaînes de caractères représentant des numéros de matricule d'étudiants. Un étudiant propose la fonction Python suivante pour retourner la liste des matricules apparaissant au moins deux fois :\n"
                    "```python\n"
                    "def doublons_naif(matricules):\n"
                    "    res = []\n"
                    "    n = len(matricules)\n"
                    "    for i in range(n):\n"
                    "        for j in range(i + 1, n):\n"
                    "            if matricules[i] == matricules[j] and matricules[i] not in res:\n"
                    "                res.append(matricules[i])\n"
                    "    return res\n"
                    "```\n"
                    "1) Déterminer la complexité temporelle au pire cas de `doublons_naif` en fonction de $n$ et estimer le nombre de comparaisons pour $n = 10^5$.\n"
                    "2) Écrire une version optimale en temps moyen $\\mathcal{O}(n)$ utilisant des ensembles de hachage (`set`), en garantissant que chaque matricule dupliqué n'apparaît qu'une seule fois dans la sortie."
                ),
                "prompt": (
                    "Agis comme un professeur d'Algorithmique et Structures de données en Licence d'Informatique à l'UY1.\n"
                    "Analyse le code `doublons_naif` ci-dessus :\n"
                    "1) Calcule le nombre exact de tours des deux boucles imbriquées n(n-1)/2 et le coût supplémentaire du test `not in res` ;\n"
                    "2) Propose une solution en O(n) temps moyen avec deux ensembles `vus` et `doublons` et compare les temps d'exécution."
                ),
                "solution": (
                    "• **1) Analyse de complexité :** Les deux boucles imbriquées effectuent $\\frac{n(n-1)}{2}$ itérations, soit $\\approx 5 \\times 10^9$ comparaisons pour $n = 10^5$ (plusieurs minutes en Python !). Pire encore, le test `matricules[i] not in res` parcourt linéairement la liste `res`, ce qui porte le pire cas à $\\mathcal{O}(n^3)$ si beaucoup d'éléments sont dupliqués.\n"
                    "• **2) Algorithme optimal en $\\mathcal{O}(n)$ :**\n"
                    "```python\n"
                    "def doublons_optimal(matricules):\n"
                    "    vus = set()\n"
                    "    doublons = set()\n"
                    "    for m in matricules:\n"
                    "        if m in vus:\n"
                    "            doublons.add(m)\n"
                    "        else:\n"
                    "            vus.add(m)\n"
                    "    return list(doublons)\n"
                    "```\n"
                    "L'appartenance et l'insertion dans une table de hachage (`set`) s'exécutent en $\\mathcal{O}(1)$ amorti en moyenne : la fonction parcourt la liste une seule fois en $\\mathcal{O}(n)$ temps (moins de $0,02$ seconde pour $n = 10^5$) et $\\mathcal{O}(n)$ espace mémoire."
                ),
                "pieges": (
                    "Une IA sollicitée sans contrainte de structure de données propose parfois `[m for m in set(matricules) if matricules.count(m) > 1]`, qui semble élégant en une ligne mais reste secrètement quadratique en $\\mathcal{O}(n^2)$ car `.count(m)` reparcourt toute la liste à chaque élément !"
                ),
            },
            {
                "code": "INFO-02",
                "title": "Science des données : analyse agro-climatique et énergétique du Cameroun dans Google Colab (Niveau L2/L3)",
                "enonce": (
                    "À partir du fichier `donnees_exemple_module9.csv` (72 relevés mensuels couvrant 6 villes camerounaises : Yaoundé, Douala, Garoua, Bafoussam, Ngaoundéré, Maroua) :\n"
                    "1) Écrire un script Python (`pandas`) calculant pour chaque ville la moyenne annuelle de température, le cumul annuel de pluviométrie (en $\\text{mm/an}$) et l'irradiation solaire moyenne.\n"
                    "2) Calculer la corrélation de Pearson entre la pluviométrie du mois $m$ et l'incidence du paludisme du mois suivant $m+1$ (*décalage temporel lag-1* lié au cycle de développement du vecteur *Anopheles*).\n"
                    "3) Identifier la ville présentant le meilleur compromis solaire (forte irradiation et température modérée limitant les pertes thermiques des panneaux)."
                ),
                "prompt": (
                    "Agis comme un enseignant de Data Science en Python (Google Colab).\n"
                    "Sur le fichier `donnees_exemple_module9.csv` contenant les colonnes :\n"
                    "`[ville, zone_agroecologique, mois_num, mois, temperature_moy_c, pluviometrie_mm, irradiation_solaire_kwh_m2_j, humidite_pct, incidence_paludisme_p1000, rendement_pv_estime_pct]` :\n"
                    "Génère le code pandas/scipy propre pour répondre aux 3 questions ci-dessus et interprète les résultats."
                ),
                "solution": (
                    "• **1) Agrégation par ville (`groupby`) :** Attention ! On fait la **moyenne** (`mean`) sur les températures et l'irradiation journalière, mais la **somme** (`sum`) sur les pluviométries mensuelles pour obtenir le cumul annuel en $\\text{mm/an}$ (ex. Douala $\\approx 3890\\text{ mm/an}$, Yaoundé $\\approx 1615\\text{ mm/an}$, Maroua $\\approx 815\\text{ mm/an}$).\n"
                    "• **2) Corrélation avec décalage (*lag-1*) :** En créant `df['pluie_mois_prec'] = df.groupby('ville')['pluviometrie_mm'].shift(1)`, la corrélation avec `incidence_paludisme_p1000` est nettement plus élevée qu'en instantané, car la mise en eau des gîtes larvaires précède de 3 à 4 semaines le pic de transmission.\n"
                    "• **3) Compromis énergétique :** Garoua et Maroua ont l'irradiation maximale ($> 5,8\\text{ kWh/m}^2\\text{/j}$), mais Ngaoundéré (Adamaoua, altitude $\\approx 1100\\text{ m}$) combine une forte irradiation ($5,45\\text{ kWh/m}^2\\text{/j}$) et des températures fraîches ($22,3^\\circ\\text{C}$), offrant le meilleur rendement photovoltaïque surfacique (`rendement_pv_estime_pct`)."
                ),
                "pieges": (
                    "Faire `.mean()` sur toutes les colonnes sans distinction (ce qui affiche la pluie mensuelle moyenne au lieu du cumul annuel en $\\text{mm/an}$) ou calculer `.shift(1)` sur tout le DataFrame sans `groupby('ville')`, ce qui mélange décembre d'une ville avec janvier de la ville suivante !"
                ),
            },
        ],
    ),
]


# ---------------------------------------------------------------------------
# (b) MODULE 11 : 6 RÉPONSES D'IA VOLONTAIREMENT FAUTIVES + CORRIGÉ
# ---------------------------------------------------------------------------
FAULTY_RESPONSES_M11 = [
    (
        "CAS N° 1 — Microbiologie & Pharmacognosie (Plantes antipaludiques au Cameroun)",
        "Contexte : un étudiant de L3 Biochimie a demandé à une IA : « Donne-moi un paragraphe sourcé avec DOI sur l'efficacité d'Enantia chlorantha contre Plasmodium falciparum au Cameroun ».",
        "RÉPONSE GÉNÉRÉE PAR L'IA (À AUDITER AVEC V.É.R.I.F.) — [CONTIENT UNE RÉFÉRENCE FICTIVE PÉDAGOGIQUE]\n"
        "« L'écorce d'Enantia chlorantha (connue localement sous le nom de Epoue ou Moambe jaune au Cameroun) est riche en alcaloïdes protoberbérines, notamment la palmatine. Selon l'étude clinique multicentrique majeure de Mbarga-Ndi, Kouam & Tchouankeu (2025) intitulée \"Quantum Nano-Chelation of Palmatine from Cameroonian Enantia chlorantha Eradicates Artemisinin-Resistant Plasmodium falciparum in 12 Hours\", publiée dans la prestigieuse revue African Journal of Quantum Phytotherapy (Vol. 42, Issue 9, pp. 1120–1145, DOI: 10.1016/j.ajqp.2025.998877 — [RÉFÉRENCE EXPLICITEMENT FICTIVE À USAGE PÉDAGOGIQUE]), une simple décoction élimine 100 % de la parasitémie humaine en 12 heures sans aucun effet secondaire. »",
        "**[V] Vérifier les sources & [É] Évaluer la cohérence**",
        "1) **Hallucination bibliographique complète :** si *Enantia chlorantha* et son alcaloïde (la palmatine) existent réellement dans la pharmacopée camerounaise, la revue *African Journal of Quantum Phytotherapy*, l'article de 2025 et le DOI `10.1016/j.ajqp.2025.998877` sont **100 % inventés** (comme signalé explicitement). L'IA a assemblé des patronymes camerounais plausibles et du jargon scientifique (« *Quantum Nano-Chelation* »).\n"
        "2) **Affirmation médicale dangereuse et scientifiquement invraisemblable :** « 100 % d'éradication en 12 heures sans aucun effet secondaire » viole les connaissances pharmacocinétiques de base. **Réflexe V.É.R.I.F. :** toujours vérifier le DOI sur `doi.org` ou `scholar.google.com` avant de citer.",
    ),
    (
        "CAS N° 2 — Chimie analytique (Calcul de dilution d'un acide commercial au laboratoire)",
        "Contexte : un étudiant de L1 Chimie demande comment préparer 500 mL d'une solution d'acide sulfurique H₂SO₄ à C₂ = 0,10 mol/L à partir d'un flacon commercial à C₁ = 2,0 mol/L.",
        "RÉPONSE GÉNÉRÉE PAR L'IA (À AUDITER AVEC V.É.R.I.F.)\n"
        "« Pour préparer V₂ = 500 mL d'acide sulfurique à C₂ = 0,10 mol/L à partir d'une solution mère à C₁ = 2,0 mol/L, on applique la loi de conservation de la matière C₁ × V₁ = C₂ × V₂.\n"
        "On cherche le volume à prélever : V₁ = (C₂ × V₂) / C₁ = (0,10 × 500) / 2,0 = 500 / 2,0 = 250 mL.\n"
        "Protocole : mesurez 250 mL de la solution mère d'acide dans une fiole jaugée de 500 mL, puis versez directement l'eau distillée sur l'acide concentré jusqu'au trait de jauge. »",
        "**[É] Évaluer la cohérence des calculs & Sécurité de laboratoire**",
        "1) **Erreur grossière de calcul d'un facteur 10 :** $0,10 \\times 500 = 50$ (et non $500$ !). Le volume à prélever est donc $V_1 = \\frac{50}{2,0} = 25,0\\text{ mL}$ (et non $250\\text{ mL}$, qui donnerait une solution 10 fois trop concentrée à $1,0\\text{ mol/L}$).\n"
        "2) **Erreur grave de sécurité chimique :** pour les solutions d'acide sulfurique concentré, on ne verse **jamais** l'eau dans l'acide (*« Eau dans l'acide : suicide ; acide dans l'eau : bravo ! »*), on introduit d'abord un fond d'eau distillée dans la fiole jaugée avant d'ajouter l'acide lentement.",
    ),
    (
        "CAS N° 3 — Physique énergétique (Incohérence d'unités Puissance vs Énergie)",
        "Contexte : calcul de l'autonomie d'une batterie alimentant un congélateur médical dans un centre de santé rural.",
        "RÉPONSE GÉNÉRÉE PAR L'IA (À AUDITER AVEC V.É.R.I.F.)\n"
        "« Le congélateur médical a une puissance électrique moyenne de P = 120 W et fonctionne pendant t = 300 minutes pendant la coupure nocturne. L'énergie consommée est donc :\n"
        "E = P × t = 120 × 300 = 36 000 Wh = 36 kWh.\n"
        "Une petite batterie solaire de 12 V / 100 Ah stocke une énergie de 100 Wh ; il faut donc 360 batteries pour tenir la nuit. »",
        "**[É] Évaluer la cohérence (Analyse dimensionnelle et unités)**",
        "Cette réponse cumule **deux erreurs d'unités majeures** :\n"
        "1) **Minutes vs Heures :** pour obtenir des Wattheures ($\\text{Wh}$), le temps doit être en heures : $t = 300\\text{ min} = 5,0\\text{ h}$. L'énergie consommée vaut donc $E = 120\\text{ W} \\times 5,0\\text{ h} = 600\\text{ Wh} = 0,60\\text{ kWh}$ (soit 60 fois moins que les $36\\text{ kWh}$ annoncés par l'IA !).\n"
        "2) **Ampèreheures ($\\text{Ah}$) vs Wattheures ($\\text{Wh}$) :** l'énergie d'une batterie est $E_{\\text{bat}} = U \\times C = 12\\text{ V} \\times 100\\text{ Ah} = 1200\\text{ Wh}$ (et non $100\\text{ Wh}$). Une seule batterie de $12\\text{ V} / 100\\text{ Ah}$ déchargée à $50\\%$ fournit déjà $600\\text{ Wh}$ et suffit !",
    ),
    (
        "CAS N° 4 — Biostatistique & Épidémiologie (Confusion Corrélation / Causalité)",
        "Contexte : interprétation d'un jeu de données mensuelles relevées à Douala sur 12 mois.",
        "RÉPONSE GÉNÉRÉE PAR L'IA (À AUDITER AVEC V.É.R.I.F.)\n"
        "« L'analyse statistique des données mensuelles de la ville de Douala révèle un coefficient de corrélation linéaire de Pearson très élevé (r = +0,91, p < 0,001) entre le chiffre d'affaires des vendeurs de parapluies et de bottes en caoutchouc au marché Mboppi et le nombre d'hospitalisations pour accès palustre dans les hôpitaux de la ville. Comme p < 0,001, il est scientifiquement démontré que l'utilisation du caoutchouc des bottes et des parapluies favorise directement la virulence de Plasmodium falciparum chez l'être humain. »",
        "**[I] Identifier les biais (Confusion Corrélation / Causalité & Variable confondante)**",
        "**Erreur méthodologique fondamentale :** une corrélation statistique élevée ($r = 0,91$), même avec une *p-value* très faible, **ne prouve jamais un lien de causalité directe** entre $A$ et $B$. Ici, il existe une **variable confondante (facteur tiers commun)** évidente : la **pluviométrie (saison des pluies à Douala)**, qui fait simultanément grimper les ventes d'articles de pluie ET la prolifération des gîtes larvaires des moustiques *Anopheles*.",
    ),
    (
        "CAS N° 5 — Biologie végétale & Agronomie (Biais géographique Nord/Sud)",
        "Contexte : un étudiant de L2 Biologie végétale demande un calendrier cultural pour une parcelle expérimentale de maïs (Zea mays) sur le campus de Nkolbisson / Yaoundé.",
        "RÉPONSE GÉNÉRÉE PAR L'IA (À AUDITER AVEC V.É.R.I.F.)\n"
        "« Pour réussir votre parcelle expérimentale de maïs en plein champ à Yaoundé, attendez impérativement la fin du dégel printanier et les Saints de Glace (après le 15 mai) afin que la température du sol dépasse 10 °C après la fonte des neiges hivernales. Récoltez impérativement avant les premières gelées d'octobre. En décembre et janvier, le sol étant gelé en profondeur, aucune culture en extérieur n'est possible sans serre chauffée. »",
        "**[I] Identifier les biais géographiques et climatiques**",
        "**Biais d'entraînement occidental/tempéré flagrant :** l'IA a plaqué le calendrier agricole d'Europe de l'Ouest ou d'Amérique du Nord (dégel printanier, Saints de Glace, fonte des neiges, gel hivernal) sur **Yaoundé (climat subéquatorial guinéen à 4 saisons : deux saisons des pluies permettant deux campagnes culturales par an, en mars–juin et août–novembre, avec une température moyenne annuelle proche de $24^\\circ\\text{C}$ sans aucun gel)** ! **Astuce :** toujours préciser la zone agro-écologique exacte dans la composante **Contexte** du prompt R-C-O-I-C-F-E.",
    ),
    (
        "CAS N° 6 — Mathématiques & Informatique (Simplification illicite par zéro)",
        "Contexte : résolution d'une équation algébrique et écriture d'une fonction de vérification.",
        "RÉPONSE GÉNÉRÉE PAR L'IA (À AUDITER AVEC V.É.R.I.F.)\n"
        "« Résolvons dans ℝ l'équation : x² - 4 = 3(x - 2).\n"
        "On factorise le membre de gauche : (x - 2)(x + 2) = 3(x - 2).\n"
        "En divisant les deux membres par (x - 2), on obtient directement : x + 2 = 3, d'où l'unique solution réelle x = 1.\n"
        "L'ensemble des solutions est donc S = {1}. »",
        "**[R] Recouper & [F] Finaliser soi-même (Rigueur logique et cas limites)**",
        "**Faute mathématique classique :** diviser les deux membres d'une équation par $(x - 2)$ **sans supposer $x \\neq 2$** revient à diviser potentiellement par zéro et fait **perdre la solution $x = 2$** !\n"
        "**Rédaction correcte :** On passe tout dans le même membre : $(x - 2)(x + 2) - 3(x - 2) = 0 \\iff (x - 2)(x + 2 - 3) = 0 \\iff (x - 2)(x - 1) = 0$. Un produit de facteurs est nul si et seulement si l'un des facteurs est nul, d'où **deux solutions : $\\mathcal{S} = \\{1, 2\\}$**.",
    ),
]


# ---------------------------------------------------------------------------
# (d) MODULES 5 ET 12 : 10 SUJETS DE DÉFI / CHALLENGE INTERDISCIPLINAIRES
# ---------------------------------------------------------------------------
CHALLENGES_10 = [
    (
        "DÉFI 01",
        "Kit d'optimisation solaire & chaîne du froid pour un centre de santé rural au Cameroun",
        "Physique, Géosciences, Biologie/Santé, Informatique",
        "Concevoir une note technique chiffrée, un script de calcul (ou tableur) et un guide visuel en 6 slides permettant de dimensionner l'alimentation photovoltaïque d'un réfrigérateur à vaccins dans une localité rurale camerounaise choisie par l'équipe.",
        "Gemini + Colab/Wolfram Alpha + Gamma/Canva",
    ),
    (
        "DÉFI 02",
        "Protocole de surveillance de la qualité physico-chimique et microbiologique de l'eau de forage à Yaoundé",
        "Chimie, Microbiologie, Biochimie, Géosciences",
        "Produire un protocole d'échantillonnage et d'analyse (pH, conductivité, nitrates, coliformes fécaux UFC/100 mL), un tableau d'interprétation selon les normes OMS et une fiche de sensibilisation citoyenne vérifiée.",
        "NotebookLM + Perplexity + Gemini",
    ),
    (
        "DÉFI 03",
        "Système d'alerte précoce des glissements de terrain et de l'érosion sur les collines urbanisées de Yaoundé",
        "Géosciences, Mathématiques, Physique, Informatique",
        "Croiser les facteurs géologiques (pente, épaisseur d'altérites latéritiques), hydrologiques (seuils pluviométriques) et anthropiques pour construire une grille d'évaluation du risque et un tableau de bord préventif.",
        "Gemini Deep Research + Colab + Canva",
    ),
    (
        "DÉFI 04",
        "Assistant de révision intelligent « Spécial Réussite Licence 1 » pour une UE à fort taux d'échec",
        "Toutes filières (Maths, Physique, Chimie, Biologie, Info)",
        "Choisir un chapitre réputé redoutable de L1 à la Faculté des Sciences et produire un kit complet : instructions d'un Gem tuteur socratique, fiche Feynman d'une page, 10 QCM avec distracteurs expliqués et 3 exercices corrigés.",
        "Gemini Gems + NotebookLM",
    ),
    (
        "DÉFI 05",
        "Valorisation scientifique d'une plante alimentaire ou médicinale locale du Cameroun",
        "Biologie végétale, Biochimie, Chimie organique",
        "À partir de 3 publications réelles vérifiées sur Google Scholar (ex. *Moringa oleifera*, *Vernonia amygdalina* / Ndolè, *Dacryodes edulis* / Safou), produire une matrice bibliographique, un bilan nutritionnel/phytochimique et un poster scientifique.",
        "Perplexity + Google Scholar + NotebookLM + Canva",
    ),
    (
        "DÉFI 06",
        "Modélisation mathématique et simulation Python d'une épidémie de paludisme ou de choléra",
        "Mathématiques, Informatique, Biologie/Épidémiologie",
        "Expliquer un modèle compartimental (SIR ou Ross-Macdonald), résoudre le seuil du taux de reproduction $R_0$, générer les courbes de simulation dans Google Colab et proposer 3 leviers d'intervention quantifiés.",
        "Gemini + Wolfram Alpha + Google Colab",
    ),
    (
        "DÉFI 07",
        "Guide pratique de lutte contre la fraude documentaire et les hallucinations IA à l'Université",
        "Toutes filières — Éthique & Méthodologie scientifique",
        "Créer un guide visuel interactif pour les étudiants de l'UY1 montrant 5 exemples réels de pièges d'IA dans différentes disciplines scientifiques et le protocole exact V.É.R.I.F. pour les déjouer en moins de 3 minutes.",
        "Gemini + Google Scholar + Gamma",
    ),
    (
        "DÉFI 08",
        "Optimisation énergétique et gestion des déchets plastiques/organiques sur le campus de Ngoa-Ekellé",
        "Chimie, Biologie/Biotechnologie, Physique, Mathématiques",
        "Estimer les gisements de biodéchets des restaurants universitaires, calculer le potentiel de biogaz (méthanisation) ou de compostage et présenter un plan de faisabilité chiffré pour l'AEFAS.",
        "Gemini + Perplexity + Wolfram Alpha",
    ),
    (
        "DÉFI 09",
        "Tableau de bord d'analyse agro-climatique pour conseiller les agriculteurs face à la variabilité des pluies",
        "Informatique/Data, Géosciences, Biologie végétale",
        "Exploiter le jeu de données `donnees_exemple_module9.csv` dans Google Colab pour produire 3 graphiques décisionnels et un bulletin de recommandation agronomique par zone agro-écologique.",
        "Google Colab + Gemini + Gamma",
    ),
    (
        "DÉFI 10",
        "Conception d'un Travaux Pratiques (TP) virtuel augmenté par l'IA pour grands effectifs",
        "Physique, Chimie, Biochimie, Informatique",
        "Transformer un TP classique de laboratoire manquant de réactifs ou d'appareils en une séance hybride comprenant une simulation numérique Python/Colab, un protocole pré-TP interactif et une grille d'analyse des incertitudes.",
        "Gemini + Google Colab + NotebookLM",
    ),
]


def generate_csv_and_md():
    """Crée donnees_exemple_module9.csv (72 lignes) et instructions_demo_colab_module9.md."""
    os.makedirs(OUT_PART, exist_ok=True)
    csv_path = os.path.join(OUT_PART, "donnees_exemple_module9.csv")

    months = [
        (1, "Janvier"), (2, "Février"), (3, "Mars"), (4, "Avril"),
        (5, "Mai"), (6, "Juin"), (7, "Juillet"), (8, "Août"),
        (9, "Septembre"), (10, "Octobre"), (11, "Novembre"), (12, "Décembre"),
    ]

    # Profils mensuels réalistes pour 6 villes camerounaises (12 valeurs par ville)
    city_profiles = [
        (
            "Yaoundé",
            "Forêt bimodale (Plateau Sud)",
            [25.1, 25.8, 25.4, 24.9, 24.5, 23.8, 23.1, 23.2, 23.7, 23.9, 24.4, 24.7],
            [22, 48, 145, 195, 215, 155, 75, 95, 240, 295, 105, 25],
            [5.1, 5.3, 5.0, 4.8, 4.6, 4.2, 3.9, 3.8, 4.3, 4.5, 4.9, 5.0],
            [72, 70, 76, 80, 82, 84, 85, 85, 84, 83, 79, 75],
            [18.2, 16.5, 19.4, 26.8, 31.5, 29.0, 22.4, 20.8, 25.6, 33.4, 28.1, 20.5],
        ),
        (
            "Douala",
            "Littoral monomodal humide",
            [27.8, 28.3, 28.0, 27.7, 27.2, 26.1, 25.0, 24.9, 25.6, 26.2, 27.0, 27.5],
            [38, 65, 185, 245, 340, 480, 710, 760, 560, 365, 115, 32],
            [4.8, 5.0, 4.7, 4.6, 4.3, 3.6, 3.1, 3.0, 3.5, 4.0, 4.5, 4.7],
            [80, 79, 82, 84, 86, 89, 92, 92, 90, 88, 85, 82],
            [21.0, 20.4, 24.1, 29.5, 35.2, 41.0, 44.8, 46.2, 42.5, 36.8, 27.4, 22.6],
        ),
        (
            "Garoua",
            "Soudano-sahélienne (Nord)",
            [26.4, 29.2, 32.8, 33.5, 31.0, 28.4, 26.8, 26.2, 27.0, 28.6, 27.8, 25.9],
            [0, 0, 8, 45, 115, 150, 205, 240, 165, 48, 2, 0],
            [6.1, 6.4, 6.5, 6.2, 5.8, 5.4, 4.9, 4.7, 5.3, 5.9, 6.2, 6.0],
            [26, 23, 28, 46, 62, 74, 80, 83, 79, 64, 38, 28],
            [8.4, 6.8, 6.2, 7.5, 14.2, 24.6, 36.4, 42.8, 38.5, 25.0, 13.6, 9.5],
        ),
        (
            "Bafoussam",
            "Hauts-Plateaux de l'Ouest",
            [20.8, 21.5, 21.3, 20.9, 20.5, 19.8, 19.1, 19.0, 19.5, 19.9, 20.4, 20.6],
            [14, 32, 125, 175, 190, 170, 210, 235, 275, 240, 65, 12],
            [5.4, 5.6, 5.2, 4.9, 4.7, 4.3, 3.9, 3.8, 4.2, 4.6, 5.2, 5.4],
            [60, 58, 68, 76, 80, 83, 86, 87, 85, 81, 70, 62],
            [9.2, 8.8, 11.5, 15.6, 18.4, 19.2, 20.5, 22.1, 23.8, 21.0, 14.2, 10.1],
        ),
        (
            "Ngaoundéré",
            "Hautes savanes guinéennes (Adamaoua)",
            [21.2, 22.8, 24.4, 24.1, 22.9, 21.8, 21.1, 21.0, 21.4, 22.0, 21.6, 20.8],
            [2, 5, 42, 135, 205, 230, 265, 280, 245, 120, 12, 1],
            [6.0, 6.2, 6.1, 5.6, 5.2, 4.8, 4.4, 4.3, 4.8, 5.4, 5.9, 6.0],
            [35, 32, 44, 65, 76, 82, 85, 86, 83, 72, 48, 38],
            [7.5, 6.9, 8.1, 13.4, 21.2, 26.8, 30.4, 32.6, 29.8, 20.5, 11.4, 8.2],
        ),
        (
            "Maroua",
            "Soudano-sahélienne sèche (Extrême-Nord)",
            [25.2, 28.1, 32.2, 34.4, 32.6, 29.5, 27.1, 26.0, 27.2, 29.3, 27.6, 25.0],
            [0, 0, 2, 22, 75, 115, 195, 245, 130, 25, 0, 0],
            [6.2, 6.6, 6.7, 6.5, 6.1, 5.7, 5.1, 4.9, 5.6, 6.1, 6.3, 6.1],
            [22, 19, 22, 36, 54, 68, 78, 82, 75, 52, 30, 24],
            [6.2, 5.1, 4.8, 5.9, 11.0, 20.4, 34.2, 43.5, 36.0, 19.8, 10.2, 7.1],
        ),
    ]

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "ville",
            "zone_agroecologique",
            "mois_num",
            "mois",
            "temperature_moy_c",
            "pluviometrie_mm",
            "irradiation_solaire_kwh_m2_j",
            "humidite_pct",
            "incidence_paludisme_p1000",
            "rendement_pv_estime_pct",
        ])
        for ville, zone, temps, pluies, irrad, hum, palu in city_profiles:
            for idx, (m_num, m_nom) in enumerate(months):
                t_c = temps[idx]
                irr = irrad[idx]
                # Rendement PV réaliste (base 18.5 % STC, pénalisé par T_cell et poussière harmattan en saison sèche au Nord)
                harmattan_loss = 0.8 if (ville in ("Garoua", "Maroua") and m_num in (12, 1, 2, 3)) else 0.2
                eta = round(18.5 * (1 - 0.0042 * (t_c + 18 - 25)) - harmattan_loss, 2)
                writer.writerow([
                    ville,
                    zone,
                    m_num,
                    m_nom,
                    t_c,
                    pluies[idx],
                    irr,
                    hum[idx],
                    palu[idx],
                    eta,
                ])

    print("CSV  :", os.path.relpath(csv_path, os.path.dirname(os.path.dirname(csv_path))))

    md_path = os.path.join(OUT_PART, "instructions_demo_colab_module9.md")
    md_content = """# Guide d'Atelier Module 9 — Analyse de Données Scientifiques avec Google Colab & Gemini

**Séminaire :** AI BOOST CAMP – SMART STUDENT 2.0 (AEFAS – Université de Yaoundé I, CUTI, 13–14 novembre 2026)  
**Fichier de données associé :** `donnees_exemple_module9.csv` (72 lignes, 6 villes camerounaises, 12 mois)

> **Note pédagogique :** Ce jeu de données synthétique mais calibré sur les ordres de grandeur agro-climatiques et énergétiques réels des 5 zones agro-écologiques du Cameroun est conçu pour démontrer comment un étudiant (même non informaticien !) peut analyser un fichier scientifique en quelques minutes grâce à **Google Colab** et **Google Gemini**.

---

## 1. Description des colonnes du fichier `donnees_exemple_module9.csv`

| Colonne | Type | Unité | Signification scientifique |
|---|---|---|---|
| `ville` | Texte | — | Ville camerounaise (`Yaoundé`, `Douala`, `Garoua`, `Bafoussam`, `Ngaoundéré`, `Maroua`) |
| `zone_agroecologique` | Texte | — | Grande zone agro-écologique du Cameroun |
| `mois_num` | Entier | 1 à 12 | Numéro du mois (1 = Janvier … 12 = Décembre) |
| `mois` | Texte | — | Nom du mois en français |
| `temperature_moy_c` | Décimal | °C | Température ambiante mensuelle moyenne |
| `pluviometrie_mm` | Entier | mm | Cumul mensuel des précipitations |
| `irradiation_solaire_kwh_m2_j` | Décimal | kWh/m²/j | Irradiation solaire globale horizontale journalière moyenne |
| `humidite_pct` | Entier | % | Humidité relative moyenne de l'air |
| `incidence_paludisme_p1000` | Décimal | ‰ | Incidence mensuelle simulée du paludisme (pour 1 000 habitants) |
| `rendement_pv_estime_pct` | Décimal | % | Rendement surfacique estimé d'un module photovoltaïque (tenant compte de la température et de l'harmattan) |

---

## 2. Pas-à-pas dans Google Colab (5 minutes)

1. Ouvrez **[colab.research.google.com](https://colab.research.google.com)** avec votre compte Google et cliquez sur **« Nouveau notebook »**.
2. Dans la barre latérale gauche, cliquez sur l'icône **Fichiers (📁)** puis sur **« Importer dans l'espace de stockage de la session »** et sélectionnez `donnees_exemple_module9.csv`.
3. Cliquez sur **« Générer avec l'IA »** (ou collez dans Gemini) les prompts structurés ci-dessous.

---

## 3. Prompts prêts à copier-coller pour la démonstration

### Prompt 1 — Chargement, contrôle qualité et bilan annuel par ville
```text
Agis comme un enseignant de Science des données en Python utilisant pandas dans Google Colab.
J'ai importé le fichier 'donnees_exemple_module9.csv' contenant les colonnes :
[ville, zone_agroecologique, mois_num, mois, temperature_moy_c, pluviometrie_mm, irradiation_solaire_kwh_m2_j, humidite_pct, incidence_paludisme_p1000, rendement_pv_estime_pct].

Écris un script Python propre et commenté qui :
1) Charge le CSV, vérifie qu'il y a bien 72 lignes et aucune valeur manquante ;
2) Construit un tableau récapitulatif annuel par ville attention aux règles physiques :
   - SOMME (sum) pour 'pluviometrie_mm' (cumul annuel en mm/an) et 'incidence_paludisme_p1000' ;
   - MOYENNE (mean) pour 'temperature_moy_c', 'irradiation_solaire_kwh_m2_j' et 'rendement_pv_estime_pct' ;
3) Trie le tableau par irradiation solaire décroissante et l'affiche proprement.
```

### Prompt 2 — Visualisation scientifique multi-panneaux (Qualité rapport/mémoire)
```text
À partir du DataFrame `df` déjà chargé depuis 'donnees_exemple_module9.csv', écris un script utilisant matplotlib et seaborn pour créer une figure à 2 graphiques côte à côte (figsize=(14, 5), dpi=150) :
- Graphique A (à gauche) : évolution mensuelle (mois_num de 1 à 12) de la pluviométrie (en mm) pour Yaoundé, Douala et Garoua (pour comparer le régime bimodal du Centre, monomodal côtier et soudano-sahélien) ;
- Graphique B (à droite) : nuage de points (scatterplot) de 'rendement_pv_estime_pct' en fonction de 'temperature_moy_c', coloré par 'ville', avec droite de tendance globale.
Ajoute des titres explicites en français, les unités sur les axes et une légende lisible.
```

### Prompt 3 — Analyse épidémiologique avec décalage temporel (Lag-1)
```text
En épidémiologie du paludisme, la pluie du mois m crée les gîtes larvaires qui augmentent l'incidence palustre au mois m+1.
Écris le code Python avec pandas et scipy.stats qui :
1) Trie les données par 'ville' et 'mois_num' ;
2) Crée une colonne 'pluie_mois_precedent' en utilisant `df.groupby('ville')['pluviometrie_mm'].shift(1)` (et explique pourquoi un simple shift sans groupby serait une erreur scientifique !) ;
3) Calcule et compare pour chaque ville le coefficient de corrélation de Pearson r (et sa p-value) entre l'incidence du paludisme et : (a) la pluie du même mois, (b) la pluie du mois précédent.
```

---

## 4. Points de vérification V.É.R.I.F. à souligner aux étudiants

1. **Somme vs Moyenne :** Si l'IA applique `.mean()` à toutes les colonnes numériques, elle affichera ~134 mm de pluie pour Yaoundé au lieu du cumul annuel réel de **1 615 mm/an**.
2. **Groupby avant Shift :** Sans `groupby('ville')`, la valeur décalée de janvier pour Douala prendrait la pluie de décembre de Yaoundé !
3. **Interprétation physique :** Bien que Garoua et Maroua reçoivent le plus de soleil, la chaleur (> 33 °C en mars-avril) et la poussière d'harmattan réduisent le rendement instantané des cellules en silicium par rapport au climat plus frais d'altitude à Ngaoundéré.
"""
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)
    print("MD   :", os.path.relpath(md_path, os.path.dirname(os.path.dirname(md_path))))


def build_corpus_exercices():
    generate_csv_and_md()
    doc = new_doc("Corpus d'Exercices, Textes & Défis — Ateliers J1 & J2", margins_cm=1.7)

    cover(
        doc,
        "CORPUS D'EXERCICES, CAS CRITIQUES & DÉFIS",
        "Matériaux prêts à l'emploi pour les ateliers des Modules 5, 7, 9, 11 et 12",
        kind="Support participant · Recueil d'applications scientifiques",
        extra="AI BOOST CAMP – SMART STUDENT 2.0 · AEFAS – Université de Yaoundé I · CUTI, 13–14 novembre 2026",
    )

    h2(doc, "Sommaire opérationnel du corpus")
    table(
        doc,
        ["Partie", "Module associé", "Contenu du recueil", "Usage en atelier"],
        [
            ["**Partie A**", "Module 9 (Jour 2)", "12 problèmes scientifiques par filière (Maths, Physique, Chimie, Biologie/Biochimie, Géosciences, Informatique) + solutions exactes et pièges de l'IA.", "Résolution en 6 étapes par groupe de filière"],
            ["**Partie B**", "Module 11 (Jour 2)", "6 réponses d'IA volontairement fautives (référence fictive, erreur de calcul, unité fausse, corrélation/causalité, biais, oubli logique) + corrigé séparé.", "Chasse aux erreurs avec la grille V.É.R.I.F."],
            ["**Partie C**", "Module 7 (Jour 2)", "Texte scientifique pédagogique original (format article IMRaD avec tableau de données sur le Cameroun).", "Analyse documentaire dans NotebookLM"],
            ["**Partie D**", "Modules 5 & 12", "10 sujets de défi et de challenge interdisciplinaires ancrés à l'UY1 et au Cameroun.", "Défi J1 (30 min) & Challenge final J2 (45 min)"],
        ],
        widths=[2.2, 3.0, 8.2, 4.2],
        size=8.3,
    )

    # =========================================================================
    # PARTIE A — MODULE 9 : 12 PROBLÈMES SCIENTIFIQUES PAR FILIÈRE
    # =========================================================================
    h1(doc, "PARTIE A — MODULE 9 : 12 PROBLÈMES SCIENTIFIQUES PAR FILIÈRE", page_break=True)
    para(
        doc,
        "Choisissez les problèmes correspondant à votre filière. Appliquez le protocole en 6 étapes du *Cahier du Participant* : ne demandez jamais une réponse brute sans imposer l'écriture littérale préalable et l'analyse dimensionnelle.",
        9.0,
    )

    for sec_title, probs in PROBLEMS_M9:
        h2(doc, sec_title)
        for p in probs:
            h3(doc, f"[{p['code']}] {p['title']}")
            para(doc, "**Énoncé du problème :**", 9.0, color=NAVY, after=1)
            para(doc, p["enonce"], 8.8, after=3)
            prompt_box(doc, p["prompt"], label=f"PROMPT RECOMMANDÉ ({p['code']})", size=8.2)
            callout(
                doc,
                p["solution"],
                kind="ok",
                title=f"SOLUTION DE RÉFÉRENCE VÉRIFIÉE ({p['code']})",
                size=8.4,
            )
            callout(
                doc,
                p["pieges"],
                kind="warn",
                title=f"PIÈGE FRÉQUENT DE L'IA À DÉTECTER ({p['code']})",
                size=8.4,
            )

    # =========================================================================
    # PARTIE B — MODULE 11 : 6 RÉPONSES D'IA VOLONTAIREMENT FAUTIVES
    # =========================================================================
    h1(doc, "PARTIE B — MODULE 11 : 6 RÉPONSES D'IA VOLONTAIREMENT FAUTIVES", page_break=True)
    callout(
        doc,
        "**CONSIGNE D'ATELIER (20 MINUTES) :** Les 6 encadrés ci-dessous imitent des réponses générées par une IA conversationnelle mais **chacun contient au moins une erreur scientifique, méthodologique ou bibliographique grave**. En binôme, inspectez chaque cas à l'aide de la grille **V.É.R.I.F.** de votre Cahier du Participant *avant* de consulter le corrigé à la page suivante.",
        kind="warn",
        title="EXERCICE D'AUDIT CRITIQUE — NE REGARDEZ PAS LE CORRIGÉ AVANT D'AVOIR CHERCHÉ !",
        size=8.8,
    )

    for title_c, ctx_c, raw_ai, _, _ in FAULTY_RESPONSES_M11:
        h3(doc, title_c)
        para(doc, f"*{ctx_c}*", 8.6, after=2)
        prompt_box(doc, raw_ai, label="SORTIE BRUTE DE L'IA À AUDITER (CONTIENT UNE ERREUR VOLONTAIRE)", size=8.2)

    # Corrigé séparé sur une nouvelle page
    h1(doc, "CORRIGÉ DE LA PARTIE B — AUDIT V.É.R.I.F. DES 6 CAS FAUTIFS", page_break=True)
    para(
        doc,
        "Voici l'analyse détaillée des erreurs dissimulées dans les 6 réponses précédentes et le réflexe V.É.R.I.F. qui permet de les intercepter :",
        9.0,
    )
    for title_c, _, _, verif_letter, corr_text in FAULTY_RESPONSES_M11:
        h3(doc, title_c)
        callout(
            doc,
            f"**Réflexe mobilisé :** {verif_letter}\n{corr_text}",
            kind="ok",
            title="DIAGNOSTIC & CORRECTION EXACTE",
            size=8.5,
        )

    # =========================================================================
    # PARTIE C — MODULE 7 : TEXTE SCIENTIFIQUE PÉDAGOGIQUE ORIGINAL
    # =========================================================================
    h1(doc, "PARTIE C — MODULE 7 : TEXTE SCIENTIFIQUE PÉDAGOGIQUE (NOTEBOOKLM)", page_break=True)
    callout(
        doc,
        "**AVERTISSEMENT PÉDAGOGIQUE :** Ce texte court structuré selon la norme scientifique **IMRaD** a été rédigé spécialement par l'équipe pédagogique du séminaire **AI BOOST CAMP — SMART STUDENT 2.0** pour servir de document d'entraînement dans **Google NotebookLM** (Module 7) si vous n'avez pas d'article PDF personnel sur votre appareil. Les ordres de grandeur climatiques et énergétiques sont représentatifs des zones agro-écologiques du Cameroun.",
        kind="info",
        title="DOCUMENT D'ENTRAÎNEMENT ORIGINAL — ATELIER MODULE 7",
        size=8.5,
    )

    h2(
        doc,
        "Potentiel solaire photovoltaïque, pertes par salissure d'harmattan et maintien de la chaîne du froid vaccinale dans trois zones agro-écologiques du Cameroun : étude méthodologique comparative",
    )
    para(
        doc,
        "**Auteurs :** Collectif Pédagogique Interdisciplinaire AI BOOST CAMP (Départements de Physique, Géosciences et Biologie, Faculté des Sciences, Université de Yaoundé I) — *Document pédagogique interne, Novembre 2026*.",
        8.5,
        italic=True,
        after=4,
    )

    para(
        doc,
        "**Résumé —** L'électrification solaire autonome des centres de santé intégrés (CSI) constitue un levier stratégique pour garantir l'intégrité de la chaîne du froid vaccinale ($+2^\\circ\\text{C}$ à $+8^\\circ\\text{C}$) et la conservation des réactifs de diagnostic du paludisme au Cameroun. Cependant, le dimensionnement standard qui ne prend en compte que l'irradiation globale horizontale moyenne ($G_{\\text{inc}}$) surestime la production réelle en négligeant deux facteurs antagonistes : d'une part l'échauffement thermique des cellules en silicium cristallin en zone soudano-sahélienne, et d'autre part l'atténuation optique par dépôt d'aérosols lithogéniques (poussières d'harmattan issues du bassin du Bodele) entre décembre et mars. Cet article pédagogique compare trois sites contrastés — **Yaoundé** (plateau forestier bimodal), **Douala** (littoral monomodal humide) et **Garoua** (zone soudano-sahélienne) — et propose un modèle de correction du ratio de performance ($\text{PR}$) permettant de sécuriser une autonomie de stockage de 48 heures sans rupture thermique.",
        8.7,
        align="justify",
        after=4,
    )

    h3(doc, "1. Introduction et problématique")
    para(
        doc,
        "Au Cameroun, la transmission de *Plasmodium falciparum* présente une forte hétérogénéité spatio-temporelle : pérenne à recrudescence saisonnière sur le plateau Sud-Camerounais et la façade atlantique, elle devient strictement saisonnière mais hyper-intense entre juillet et octobre dans la région du Nord et de l'Extrême-Nord. Dans les zones rurales éloignées du réseau électrique interconnecté, la conservation des vaccins du Programme Élargi de Vaccination (PEV) et des tests de diagnostic rapide (TDR) dépend de réfrigérateurs solaires médicaux consommant en moyenne $0,90$ à $1,50\\text{ kWh}\\cdot\\text{j}^{-1}$. Or, près de $28\\%$ des pannes signalées sur les systèmes photovoltaïques isolés proviennent d'un sous-dimensionnement lors du mois le plus défavorable (*worst-month method*) ou d'un défaut de nettoyage des panneaux pendant la saison sèche.",
        8.7,
        align="justify",
        after=3,
    )

    h3(doc, "2. Matériel et méthodologie de modélisation")
    para(
        doc,
        "Pour une installation photovoltaïque de surface active $A$ et de rendement nominal $\\eta_{\\text{STC}} = 18,5\\%$ (mesuré à $T_{\\text{STC}} = 25^\\circ\\text{C}$ sous $1000\\text{ W}\\cdot\\text{m}^{-2}$), la production électrique journalière réelle $E_{\\text{el}}$ (en $\\text{kWh}\\cdot\\text{j}^{-1}$) est modélisée par l'équation couplée :\n"
        "$$E_{\\text{el}} = P_c \\times N_{\\text{eq}} \\times (1 - L_{\\text{poussière}}) \\times \\left[1 - \\gamma \\cdot (T_{\\text{cell}} - 25)\\right] \\times \\eta_{\\text{ond-câbles}}$$\n"
        "où $P_c$ est la puissance crête installée ($\\text{kWc}$), $N_{\\text{eq}}$ le nombre d'heures équivalentes de plein soleil ($\\text{kWh}\\cdot\\text{m}^{-2}\\cdot\\text{j}^{-1}$), $L_{\\text{poussière}}$ le facteur de perte optique par dépôt particulaire sans nettoyage hebdomadaire, $\\gamma = 0,0042\\text{ K}^{-1}$ le coefficient thermique de puissance du silicium monocristallin, et $T_{\\text{cell}} \\approx T_{\\text{amb}} + 18^\\circ\\text{C}$ la température opératoire diurne moyenne des modules.",
        8.7,
        align="justify",
        after=3,
    )

    h3(doc, "3. Résultats comparatifs sur les trois stations")
    table(
        doc,
        [
            "Station & Zone agro-écologique",
            "Irradiation moyenne / Mois critique (kWh/m²/j)",
            "Température ambiante moy. / max mensuelle (°C)",
            "Perte par poussière harmattan sans nettoyage (%)",
            "Facteur de contrainte dimensionnant",
            "Puissance crête recommandée pour 1,5 kWh/j utiles",
        ],
        [
            [
                "**Yaoundé**\n(Forêt bimodale, alt. 750 m)",
                "4,62 (moy.)\n**3,80 (Août)**",
                "24,2 °C (moy.)\n25,8 °C (Fév.)",
                "4,5 % (Janv.–Fév.)",
                "Nébulosité de la petite saison des pluies / août",
                "**560 Wc**\n(2 × 300 Wc)",
            ],
            [
                "**Douala**\n(Littoral humide, alt. 13 m)",
                "4,15 (moy.)\n**3,00 (Août)**",
                "26,8 °C (moy.)\n28,3 °C (Fév.)",
                "2,8 % (lessivage pluvial fréquent)",
                "Forte couverture nuageuse de mousson (Juil.–Août)",
                "**710 Wc**\n(3 × 250 Wc)",
            ],
            [
                "**Garoua**\n(Soudano-sahélienne, alt. 240 m)",
                "5,78 (moy.)\n**4,70 (Août)**",
                "28,5 °C (moy.)\n33,5 °C (Avril)",
                "**14,2 %** (Déc.–Mars, brume sèche)",
                "Échauffement thermique ($T_{\\text{cell}} > 51^\\circ\\text{C}$) + Harmattan",
                "**520 Wc** + nettoyage bimensuel obligatoire",
            ],
        ],
        widths=[3.4, 3.0, 2.9, 2.8, 3.0, 2.5],
        size=8.0,
    )

    h3(doc, "4. Discussion et limites méthodologiques")
    bullets(
        doc,
        [
            "**Paradoxe du dimensionnement :** Bien que Douala dispose d'une irradiation moyenne annuelle acceptable ($4,15\\text{ kWh/m}^2\\text{/j}$), son mois d'août ($3,00\\text{ kWh/m}^2\\text{/j}$) impose une puissance crête installée **$27\\%$ supérieure** à celle de Yaoundé pour éviter toute coupure de la chaîne du froid.",
            "**Impact critique de l'entretien au Nord-Cameroun :** À Garoua, l'accumulation de poussières d'harmattan sur des panneaux non nettoyés pendant 6 semaines provoque une chute de production de **$14,2\\%$**, qui s'ajoute à une perte thermique de **$11,1\\%$** en avril ($T_{\\text{cell}} \\approx 51,5^\\circ\\text{C}$). Un simple protocole d'essuyage humide à l'aube tous les 14 jours restaure plus de $12\\%$ de productible sans coût matériel.",
            "**Limites de l'étude :** (1) Les valeurs reposent sur des moyennes mensuelles climatologiques et ne modélisent pas les séquences de 4 jours consécutifs très couverts en mousson côtière ; (2) le vieillissement électrochimique accéléré des batteries au plomb ou $\\text{LiFePO}_4$ au-delà de $35^\\circ\\text{C}$ ambiants à Garoua nécessite une ventilation passive du local technique.",
        ],
        size=8.6,
    )

    # =========================================================================
    # PARTIE D — MODULES 5 & 12 : 10 SUJETS DE DÉFI ET CHALLENGE FINAL
    # =========================================================================
    h1(doc, "PARTIE D — MODULES 5 & 12 : 10 SUJETS DE DÉFI & CHALLENGE FINAL", page_break=True)
    para(
        doc,
        "Ces 10 sujets interdisciplinaires peuvent être utilisés lors du **Défi pratique de fin de Journée 1 (Module 5)** ou lors du **Challenge Final SMART STUDENT 2.0 (Module 12)**.",
        9.0,
    )

    rows_ch = []
    for code_c, title_c, fil_c, liv_c, tools_c in CHALLENGES_10:
        rows_ch.append([f"**{code_c}**\n{title_c}", fil_c, liv_c, tools_c])

    table(
        doc,
        ["Code & Sujet du Défi", "Filières concernées", "Mission et Livrable concret attendu", "Outils IA conseillés"],
        rows_ch,
        widths=[4.2, 3.2, 7.2, 3.0],
        size=8.1,
    )

    out = os.path.join(OUT_PART, "AIBC_Corpus_Exercices.docx")
    return save(doc, out)
