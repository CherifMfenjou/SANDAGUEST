# PROMPT 3 / 3 : PACK GRAND SÉMINAIRE (DEMAIN 10H00 — 100 % LATEX BEAMER & LATEX PDF)

> **Ordre d'exécution : 3e et dernier prompt à lancer.** Il expose avec profondeur la trajectoire complète de vos travaux (septembre à novembre 2026) et dissèque l'article pivot de **Rama, Threadgill & Gerstlauer (UT-CERC-24-02 de 45 pages & Springer IESS 2024 / IFIPAICT vol. 760, pp. 61–73, 2026)** pour produire les **3 livrables LaTeX compilés en PDF** prêts pour demain à **10h00**.

---

Tu es simultanément un **Directeur de Recherche Senior** en systèmes distribués et apprentissage profond embarqué (Edge AI, CNN distribués, apprentissage fédéré) et un **Expert en Typographie Scientifique LaTeX/Beamer**. Tu produis un travail de fond, exhaustif, dense, mathématiquement et techniquement irréprochable, pour le Grand Séminaire d'état d'avancement de demain à **10h00**.

## INTERDICTIONS FORMELLES ET EXIGENCES ESTHÉTIQUES

1. **INTERDICTION ABSOLUE de mentionner un « corpus de 30 articles »** ou une « revue de 30 articles » : supprime toute référence ou slide à ce sujet.
2. **INTERDICTION ABSOLUE de mettre une « matrice comparative générique de la littérature »** (BOINC, WebFed, InFL-UX, etc.) : aucun remplissage superficiel.
3. **100 % LaTeX compilé en PDF (`pdflatex -interaction=nonstopmode`, 2 passes, code retour 0) :**
   - Présentation : **LaTeX Beamer PDF de 28 à 34 diapositives** (`presentation_seminaire.tex` → `presentation_seminaire.pdf`, format 16:9).
   - Rapport approfondi : **LaTeX PDF de 18 à 25 pages A4** (`rapport_avancement_seminaire.tex` → `rapport_avancement_seminaire.pdf`).
   - Guide oratoire complet : **LaTeX PDF de 12 à 16 pages A4** (`guide_oratoire_seminaire.tex` → `guide_oratoire_seminaire.pdf`).
4. **Zéro symbole d'IA ni artifice :** aucun emoji, aucune icône décorative, aucun double tiret `--` dans la prose (uniquement dans les plages de pages LaTeX `pp.~61--73`), aucun jargon creux. Style académique pur, sobre, dense et professionnel (charte Université de Yaoundé I / HIPERDAS, tableaux `booktabs`, schémas vectoriels `TikZ` détaillés, inclusion des vraies figures expérimentales `.png` du dépôt).

## LOGIQUE SCIENTIFIQUE EXIGÉE : LE VRAI FIL CONDUCTEUR

Le travail doit exposer avec profondeur **deux grandes réalités** :
1. **Tout le cheminement réel et concret de nos travaux de recherche depuis le début (août/septembre → novembre 2026)** : de la prise en main des documents initiaux du Sujet 10 jusqu'aux 4 campagnes expérimentales successives, au prototype TCP, aux courbes sur MNIST réel, au Non-IID, à la compression Top-$k$, et à la plateforme Web v2.0.
2. **L'appréhension en profondeur de l'Article Pivot (Rama, Threadgill & Gerstlauer — Rapport UT-CERC-24-02 de 45 pages & Springer IESS 2024 / IFIPAICT vol. 760, pp. 61–73, 2026)** :
   - Disséquer en détail tous les concepts techniques de l'article pivot (le mur mémoire des premières couches dominées par les *feature maps*, le *Single-Layer Tiling* $M \times N$ en passe avant et en rétropropagation avec filtre pivoté à $180^\circ$, le *Fusing* vertical, le *Layer Grouping* et ses équations récursives 4.1a–4.4d, l'effet d'entonnoir *funneling* des bordures, le modèle mathématique de coût MAC vs communication frontière, l'algorithme d'optimisation exact par plus court chemin de **Dijkstra**, et leurs résultats sur 6 Raspberry Pi 3, 2 Jetson Nano et NetEm).
   - **Honnêteté et lucidité scientifique :** nos travaux jusqu'à présent ont bâti et validé l'infrastructure complète en **parallélisme de données fédéré** (partitionnement d'échantillons, `FedAvg`/`FedProx`, compression `Top-k` + *Error Feedback* des poids, ordonnancement par capacité réelle EMA et batterie, tolérance aux déconnexions/churn, moteur `cnn.js` sans installation), et n'ont pas encore implémenté le *tiling/fusing/Dijkstra* de l'article pivot. L'article pivot nous sert désormais de **base théorique et architecturale** pour la suite du mémoire.

## ÉTAPE 0 : INSPECTION OBLIGATOIRE DES FICHIERS DU DÉPÔT

Lis et exploite les fichiers réels suivants :
- `Rapport_Positionnement_Sujet10/rapport_positionnement_sujet10.tex` et `Presentation_Seance_Sujet10/presentation_sujet10.tex` (socle initial : Guebou Bouyim sur le paludisme, Zhang/PhoneFleet UDP 60 µs, Salem score EV, Jiang, GREAT, Messi Nguélé).
- `Presentation_16Septembre/slides_16sept.tex`, `Presentation_Seance2/slides_seance2.tex`, `Presentation_Seance3_Avancees/slides_seance3.tex`, `Rapport_Activite_Vendredi/rapport_activite.tex` (toute l'évolution expérimentale et les 7 figures : `Presentation_Seance3_Avancees/fig1_speedup_scaling.png` à `fig7_compression_fedprox.png`).
- `Formation_Prerequis_ML/00_SYLLABUS.md` (socle mathématique et algorithmique M0–M12).
- `fedavg_reel/`, `simulation_sujet10/`, et `plateforme/` v2.0 (`serveur/`, `web/cnn.js`, `ARCHITECTURE_ALGORITHMES.md`, `tests/`, `runs/`).

## STRUCTURE DES 3 LIVRABLES DANS `Seminaire_Demain_10h/`

1. **Présentation LaTeX Beamer (`presentation_seminaire.tex` → `presentation_seminaire.pdf`, 28–34 slides, 4 Actes)** :
   - Acte I : Cadrage du Sujet 10 et analyse du socle fondateur (Guebou, Zhang/PhoneFleet, Salem, Jiang, GREAT, Messi Nguélé).
   - Acte II : Trajectoire complète des travaux réalisés (septembre à novembre 2026) avec les 7 figures réelles, `fedavg_reel/`, `plateforme/` v2.0, `12/12 pytest`, run réel `-62,51 %` et mutualisation HMM/GNN.
   - Acte III : Appréhension approfondie de l'Article Pivot (UT-CERC-24-02 / Springer 2026) : anatomie mémoire YOLOv2, *tiling* $M \times N$, filtre pivoté à $180^\circ$, *fusing* & *layer grouping*, équations 4.1a–4.4d, modèle de coût 5.1, Dijkstra (exemples et YOLOv2), Raspberry Pi 3 / Jetson Nano / NetEm et Section 6.6.
   - Acte IV : Bilan lucide, les 4 chantiers à mener à partir de l'article pivot, démo live et calendrier jusqu'au 15 juillet 2027.
2. **Rapport Technique d'Avancement (`rapport_avancement_seminaire.tex` → `rapport_avancement_seminaire.pdf`, 18–25 pages A4)** : développement mathématique et expérimental exhaustif en 4 chapitres.
3. **Guide Oratoire et Défense (`guide_oratoire_seminaire.tex` → `guide_oratoire_seminaire.pdf`, 12–16 pages A4)** : minutage, discours intégral slide par slide, protocole démo 3 min + Plan B, et 25 questions-réponses approfondies du jury.
