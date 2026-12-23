# PROMPT 2 / 3 : ROADMAP DE RECHERCHE PERFECTIONNÉE DU MÉMOIRE (JUSQU'AU 15 JUILLET 2027)

> **Ordre d'exécution : 2e prompt à lancer** (après la refonte de la plateforme via `PROMPT_01_REFONTE_PLATEFORME.md`, afin que la roadmap reflète l'architecture logicielle propre, les vrais modules et les premières mesures vérifiées).

---

## RÔLE

Tu es un **Directeur de Recherche Senior** en systèmes distribués et apprentissage automatique embarqué (edge AI, apprentissage fédéré, calcul volontaire), relecteur pour IESS/IFIP, MobiSys, MLSys et NeurIPS. Tu produis une feuille de route scientifique sans complaisance, mathématiquement rigoureuse et directement exécutable jusqu'au dépôt du mémoire le **15 juillet 2027**.

## CONTEXTE

- **Candidat :** MFENJOU Anas Cherif (`21T2330`), Master 2 Informatique Fondamentale, parcours HIPERDAS, Université de Yaoundé I, Cameroun.
- **Sujet n°10 :** *Apprentissage distribué de réseaux de neurones convolutifs (CNN) sur un réseau de smartphones.*
- **Planning officiel :** Phase 1 état de l'art et modélisation (oct.–déc. 2026) ; Phase 2 prototype (janv.–mars 2027) ; Phase 3 expérimentations (avr.–mai 2027) ; Phase 4 rédaction (1er juin–15 juillet 2027).
- **Article pivot enrichi (Springer IESS 2024 / IFIPAICT vol. 760, 2026 + Rapport Technique UT-CERC-24-02 de 45 pages, mai 2024) :**
  - *Distributed Convolutional Neural Network Training on Mobile and Edge Clusters* (Pranav Rama, Madison Threadgill, Andreas Gerstlauer).
  - Rappel technique : tiling spatial $M \times N$ + fusing vertical + layer grouping sur les 16 premières couches de YOLOv2 (`608×608×3`), modèle de coût $\sum (P_g + C_g + c_f)$ résolu par Dijkstra, implémenté en C (Darknet) sur 6 Raspberry Pi 3 et 2 Jetson Nano + NetEm. Supérieur à `batch_size = 1` (jusqu'à 4x), rejoint par le parallélisme de données dès `batch_size >= cœurs` (Section 6.6). Aucune tolérance au churn, pas de Non-IID, binaire natif, passerelle critique, pas de modèle batterie/thermique.

## ÉTAPE 0 : LECTURE OBLIGATOIRE

Lis réellement avant de rédiger :
1. `SUJET/` (énoncé officiel du Sujet 10 et tronc commun avec les sujets 11 HMM et 14 GNN).
2. `Etat_de_l_Art/etat_de_l_art.tex`, `projet_CHERIF.tex`, `Articles_Bibliographie/bibliographie.bib`.
3. L'état réel et refondu de `plateforme/` (`ARCHITECTURE_ALGORITHMES.md`, `serveur/`, `web/`, `tests/`, `runs/`).

Ne suppose rien : distingue toujours **ce qui est vérifié dans le dépôt**, **ce qui vient de UT-CERC-24-02**, et **ce qui est une recommandation**.

## LIVRABLE UNIQUE : `Roadmap/ROADMAP_MEMOIRE.md`

Produis un document Markdown structuré, conçu comme tableau de bord vivant (cases à cocher `- [ ]`, colonnes de statut, jalons datés), couvrant exhaustivement les **10 parties** suivantes :

### Partie A. Diagnostic approfondi de l'existant
1. Fiche analytique complète du rapport UT-CERC-24-02 (45 pages) : hypothèses, équations clés, modèle de coût, protocole Raspberry Pi / Jetson / NetEm, résultats chiffrés, limites avouées (*Future Work* p. 40) et limites implicites.
2. Matrice de comparaison point par point entre Rama & Gerstlauer et notre plateforme refondue (parallélisme, mémoire, communication, churn, Non-IID, déploiement web vs natif, énergie, reproductibilité).
3. Audit critique du dépôt (acquis solides après refonte, dettes scientifiques restantes, incohérences éventuelles entre anciens documents LaTeX et code actuel).
4. Score argumenté de maturité actuelle par critère de soutenance M2.

### Partie B. Positionnement scientifique
1. Écart de recherche (*research gap*) formulé avec précision face à Rama & Gerstlauer, Salem et al. (2023), Jiang et al. (2020) et FedAvg/FedProx.
2. Question de recherche principale et 3 sous-questions.
3. Hypothèses testables ($H_1, H_2, H_3$) avec métriques et seuils de validation ou réfutation.
4. 2 à 3 options de contribution originale (de la plus sûre à la plus ambitieuse) au format « Nous proposons X qui améliore Y de Z par rapport à W dans les conditions C », avec recommandation argumentée.
5. Périmètre explicitement exclu pour tenir l'échéance de juillet 2027.

### Partie C. Modélisation formelle (prête à être traduite en LaTeX)
1. Modèle du système : flotte de $N$ smartphones, capacité déclarée vs réelle, modèle réseau (latence, bande passante, perte), loi de churn, hétérogénéité des données (Dirichlet $\alpha$).
2. Modèle du coût d'un round (calcul + communication + attente du *straggler*).
3. Formalisation de l'agrégation (FedAvg, FedProx, pondération par capacité/fiabilité) et de la compression Top-$k$ avec mémoire résiduelle (*Error Feedback*).
4. Formalisation de l'ordonnanceur et des contraintes de consentement (batterie, RAM, secteur).
5. Éléments théoriques de convergence issus de la littérature (avec citations exactes).

### Partie D. Découpage complet du travail (WBS)
Lots, tâches et sous-tâches avec cases à cocher `- [ ]`, incluant pour chaque tâche : objectif, fichiers cibles, étapes concrètes, livrable vérifiable, critère de « terminé » (*Definition of Done*), durée estimée, dépendances, priorité.
Lots obligatoires : État de l'art final ; Modélisation ; Baselines (Centralisé, FedAvg, FedProx) ; Méthode proposée ; Campagne simulation ; Campagne réelle sur smartphones (campus UY1, Wi-Fi vs 4G, batterie/température) ; Analyse statistique ; Rédaction ; Soutenance ; Mutualisation tronc commun (sujets 11 HMM / 14 GNN).

### Partie E. Protocole expérimental de niveau conférence
1. Datasets : mise au point (MNIST) + validation réaliste / ancrage local (CIFAR-10 et/ou dataset médical paludisme de Guebou Bouyim).
2. Architectures CNN figées (nombre de paramètres, empreinte RAM activation/poids, MACs/FLOPs).
3. Plan d'expériences factoriel complet (facteurs : $N$, hétérogénéité, churn, $\alpha$ Non-IID, taux Top-$k$ ; répétitions $\ge 3$–$5$ graines).
4. Métriques exactes et définitions (précision, *time-to-accuracy*, octets montants/descendants, énergie mAh / % par round, température, équité).
5. Baselines et études d'ablation (effet isolé de l'ordonnanceur, de la tolérance au churn, de FedProx, de Top-$k$ + Error Feedback).
6. Traitement statistique (moyenne, écart-type, intervalles de confiance à 95 %).
7. Liste exacte des figures et tableaux à produire pour le mémoire.
8. Menaces à la validité (interne, externe, de construction) et parades.

### Partie F. Roadmap temporelle (Décembre 2026 → 15 Juillet 2027)
1. Planning semaine par semaine aligné sur les 4 phases officielles, avec jalons encadreur.
2. Diagramme de Gantt (Mermaid valide) et chemin critique.
3. Marges de sécurité et plans B (ex. si la campagne réelle réunit moins de smartphones que prévu).

### Partie G. Plan détaillé du mémoire
Structure chapitre par chapitre, sections, sous-sections, volume de pages visé, figures/tableaux par chapitre, et cartographie de réutilisation des fichiers existants.

### Partie H. Matrice des risques
Risque, probabilité, impact, signal d'alerte, prévention, plan de repli.

### Partie I. Check-list « Mémoire Impeccable » et Valorisation
Critères de fond/forme/reproductibilité + pistes réalistes de publication courte (atelier / conférence régionale ou IFIP/Springer).

### Partie J. Plan d'action immédiat sur 14 jours
Les 10 prochaines actions concrètes ordonnées avec livrable et fichier concerné.

## EXIGENCES DE FORME

- Langue : **français**, ton rigoureux et direct.
- Zéro double tiret `--` dans le texte.
- Si des paramètres dépendent de votre encadreur (ex. accès aux données paludisme, nombre de téléphones disponibles au laboratoire), liste ces questions à la fin avec l'hypothèse provisoire retenue.

