# ROADMAP MAÎTRE DU MÉMOIRE DE MASTER 2 (HIPERDAS · SUJET 10)

> **Candidat :** MFENJOU Anas Cherif (`21T2330`) — Master 2 Informatique Fondamentale (Systèmes et Réseaux, HIPERDAS), Université de Yaoundé I  
> **Sujet n°10 :** *Apprentissage distribué de réseaux de neurones convolutifs (CNN) sur un réseau de smartphones*  
> **Échéance de dépôt :** **15 juillet 2027**  
> **Dernière mise à jour :** 27 novembre 2026 (post-refonte `plateforme/` v2.0)

---

## PARTIE A. DIAGNOSTIC APPROFONDI DE L'EXISTANT

### A.1 Fiche analytique complète de l'article pivot (UT-CERC-24-02 + Springer IESS 2024)

**Références vérifiées :**
- **Publication relue par les pairs :** RAMA P., THREADGILL M., GERSTLAUER A., *Distributed Convolutional Neural Network Training on Mobile and Edge Clusters*, In : *IESS 2024*, IFIP AICT vol. 760, pp. 61–73, Springer Nature Switzerland, 2026 (`DOI: 10.1007/978-3-032-07102-6_6`).
- **Rapport technique complet (45 pages) :** RAMA P., GERSTLAUER A., *Technical Report UT-CERC-24-02*, University of Texas at Austin, mai 2024.

| Dimension | Contenu vérifié dans UT-CERC-24-02 |
| :--- | :--- |
| **Problème attaqué** | Entraîner les **couches initiales d'un CNN dominées par les cartes de caractéristiques** (*feature-map dominated layers*) sur des nœuds edge/mobiles contraints en RAM, sans offloading cloud et sans perte de précision (pas de quantification ni d'élagage). |
| **Architecture cible** | Les **16 premières couches de YOLOv2** (12 couches convolutives + 4 couches de pooling, entrée `608×608×3`). |
| **Mécanisme cœur** | **1. Tiling spatial ($M \times N$)** des *feature maps* (passe avant) et *delta gradient maps* $\partial L / \partial X_l$ (rétropropagation via convolution par filtre pivoté à $180^\circ$). **2. Fusing vertical** : les tuiles correspondantes restent locales sur le même nœud. **3. Layer Grouping** ($G_f, G_b$) : les données frontières (*halos*, jusqu'à 8 voisins) ne sont échangées qu'aux bornes des groupes, selon les équations récursives exactes (4.1a–4.4d). **4. Agrégation des filtres** : en fin de batch, un nœud passerelle (*gateway*) somme les gradients partiels $\partial L / \partial F_l$ et redistribue les poids (Algorithme 1). Support BatchNorm par échange de 2 scalaires (moyenne, variance) par canal. |
| **Modèle de coût & Optimisation** | Minimisation de $\arg\min_{\mathbf{G}} \sum_{g \in \mathbf{G}} (P_g + C_g + c_f)$ (Éq. 5.1), où $P_g = \sum_{l=s}^{e-1} c_p O_l$ compte les MAC (dont le calcul redondant aux frontières), $C_g = c_c B_g$ le volume des frontières et $c_f$ le coût fixe de synchronisation. Résolu exactement par **plus court chemin de Dijkstra** (Algorithme 2) sur un DAG des couches. |
| **Implémentation & Bancs** | Code **C sur Darknet** (mémoire partagée intra-nœud, sockets TCP inter-nœuds). **Banc 1 :** 6 Raspberry Pi 3 (ARM Cortex-A53 quad-core, 1 Go RAM, Ethernet 100 Mbps, jusqu'à 24 tuiles). **Banc 2 :** 2 Nvidia Jetson Nano (128 cœurs CUDA, Ethernet 10 Gbps) + émulateur Linux **NetEm** (50 kbps à 1 Mbps, et 2 Mbps). |
| **Résultats chiffrés** | Accélération **2× à 15×** sur 2–6 Raspberry Pi 3 vs 1 cœur (base ~7 min/image sur 1 cœur) ; réduction pic mémoire **8×** (**~400 Mo → ~50 Mo/tuile** à 24 tuiles) ; gain du groupement optimal jusqu'à **1,5×** ; jusqu'à **4×** plus rapide que le parallélisme de données/couches pour `batch_size = 1` sur 8 cœurs. |
| **Résultat critique (Section 6.6)** | Dès que **`batch_size >= nombre de cœurs`** (ex. 8–16), le **parallélisme de données rejoint la même vitesse d'exécution** sans coût de synchronisation frontière, au prix d'une empreinte mémoire plus élevée par nœud. |
| **Limites avouées (*Future Work*, p. 40)** | Ne traite pas les couches finales dominées par les poids (*weight-dominated layers*) ; le partitionnement des poids reste un travail futur. |
| **Limites implicites majeures** | (1) **Zéro tolérance au churn** : la perte d'une tuile bloque le calcul de l'image entière ; (2) **Sockets TCP synchrones inter-voisins** inadaptés au Wi-Fi/4G intermittent ; (3) **Passerelle centralisée** distribuant chaque échantillon complet (aucun cadre Non-IID ni confidentialité des données locales) ; (4) **Binaire C Linux natif** indéployable sans friction sur smartphones Android/iOS ; (5) **Aucune prise en compte batterie, température ou consentement utilisateur**. |

---

### A.2 Matrice de comparaison point par point (Rama & Gerstlauer vs Plateforme HIPERDAS v2.0)

| Critère | Rama & Gerstlauer (UT-CERC-24-02 / Springer 2026) | HIPERDAS Mobile v2.0 (vérifié dans `plateforme/`) |
| :--- | :--- | :--- |
| **Parallélisme** | Intra-échantillon (tiling spatial + fusing + Dijkstra) | Parallélisme de données fédéré (`FedAvg` / `FedProx` / `ResourceWeighted`) |
| **Réseau & Modèle** | 16 premières couches de YOLOv2 (`608×608×3`) | CNN complet 11 738 params (`Conv 5×5 → ReLU → MaxPool 2×2 → Dense 1152→10`) |
| **Matériel & Déploiement** | 6 Raspberry Pi 3 / 2 Jetson Nano, binaire C natif Linux | Smartphones Android/iOS, navigateur Web pur JS (`cnn.js`), zéro installation |
| **Tolérance aux pannes / Churn** | Absente (cluster dédié statique) | Native : machine à états (`NodePhase`/`RoundPhase`), heartbeat 10 s, réaffectation (3 tentatives), agrégation partielle idempotente |
| **Données Non-IID** | Non étudié | Implémenté : `iid`, `non_iid_shards` (2 classes), `non_iid_dirichlet` ($\alpha$) + `FedProx` ($\mu$) |
| **Compression réseau** | Aucune compression des gradients de filtres | `Top-k` + *Error Feedback* binaire `topk_u16` (**-62,5 %** mesuré à `k=0.25`, **-85,0 %** à `k=0.10`) |
| **Énergie / Consentement** | Absent | Gardes strictes : batterie $\ge 20\,\%$, mode secteur optionnel, quota journalier, RAM max, WakeLock W3C |
| **Ordonnancement** | Statique (1 tuile par cœur) | Dynamique par capacité réelle (EMA $\alpha=0{,}35$, fiabilité de Laplace, pénalité straggler RTT) |
| **Reproductibilité** | Scripts C/Darknet non ouverts | Seed déterministe bout en bout + `plateforme/runs/<run_id>/` (`config.json`, `metrics.csv`, `rounds.jsonl`, `events.jsonl`) + 12 tests `pytest` |

---

### A.3 Audit critique du dépôt (acquis, dettes scientifiques et incohérences à corriger)

1. **Acquis solides vérifiés :**
   - Plateforme v2.0 modulaire, protégée par `asyncio.Lock`, testée (**12/12 `pytest` passés**), avec équivalence numérique prouvée `cnn.js == modele_np.py == PyTorch` (`< 1e-5`), interopérabilité binaire `topk_u16` JS→Python vérifiée, et premier run réel persisté (`20261126_231719_fedprox_s42_a30ef2`, `-62,51 %` uplink réel).
   - Corpus bibliographique riche (30+ articles dans `Articles_Bibliographie/` et `Articles_Scientifiques/`) incluant les documents officiels de `SUJET/` (Guebou Bouyim 2023 sur le paludisme, Zhang et al. *Measurement* 2026 sur `PhoneFleet`, Salem sur `JS-regression`).
   - État de l'art LaTeX déjà structuré (`Etat_de_l_Art/etat_de_l_art.tex`, 556 lignes) et document projet (`projet_CHERIF.tex`).
2. **Incohérences détectées dans les anciens documents (à corriger avant soutenance/séminaire) :**
   - `Etat_de_l_Art/etat_de_l_art.tex` et `Presentation_Reunion_Vendredi/presentation_reunion.tex` citent encore des volumes `13,9 Mo → 5,2 Mo` issus d'une ancienne simulation PyTorch (`fedavg_reel/`), alors que le CNN embarqué de `plateforme/` compte **11 738 paramètres** (`46,95 Ko` en dense → `17,60 Ko` en `Top-25%`, soit `-62,51 %`). **Action obligatoire :** distinguer explicitement les deux architectures (modèle léger web 11,7k params vs modèle de référence plus large en simulation) pour éviter toute question piège.
   - `Etat_de_l_Art/etat_de_l_art.tex` mentionne le mémoire de Salem comme `2023` (vérifier l'année exacte sur `sujets_10_11_14__doc_tronc_commun_02.pdf`, qui cite des projections 2019–2021) et n'intègre pas encore `Zhang et al. (Measurement, 2026)` présent dans `SUJET/sujet_10__doc_02.pdf`.
3. **Dettes scientifiques restantes (cœur du travail déc. 2026 → mai 2027) :**
   - Aucune campagne factorielle multi-graines ($\ge 5$ seeds) comparant `Centralisé` vs `FedAvg` vs `FedProx` vs `ResourceWeighted` sous churn variable (0 %, 15 %, 30 %) et Non-IID Dirichlet ($\alpha \in \{0{,}1, 0{,}5, 10\}$).
   - Un seul dataset (MNIST) actuellement câblé ; aucun dataset plus exigeant (CIFAR-10 réduit ou cellules paludéennes de Guebou Bouyim) n'est encore évalué.
   - Aucune mesure physique in-situ sur vrais smartphones (batterie $\Delta\,\%$, mAh, température CPU, latence 4G camerounaise vs Wi-Fi).
   - Contrat d'interface commune (API générique de tâche) non encore formalisé avec les camarades des **sujets 11 (HMM)** et **14 (GNN)**.

---

### A.4 Score de maturité actuel (échelle sur 5 par critère M2 Recherche)

| Critère jury M2 | Note actuelle | Justification factuelle |
| :--- | :---: | :--- |
| État de l'art & Maîtrise bibliographique | **4,0 / 5** | 30+ références, article pivot Springer + UT-CERC-24-02 disséqué ; reste à intégrer Zhang et al. (2026) et harmoniser les chiffres. |
| Positionnement & Problématique | **3,5 / 5** | Écart très clair vs Rama & Gerstlauer ; hypothèses quantifiées à figer avec l'encadreur. |
| Modélisation formelle | **3,0 / 5** | Algorithmes formalisés dans `ARCHITECTURE_ALGORITHMES.md` ; modèle stochastique de churn et coût de round à compléter en LaTeX. |
| Plateforme & Reproductibilité | **4,5 / 5** | Refonte v2.0 propre, typée, modulaire, 12/12 `pytest`, télémétrie CSV/JSONL. |
| Validation expérimentale | **2,0 / 5** | Uniquement résultats préliminaires sur MNIST ; campagne factorielle multi-graines et tests campus à conduire. |
| Rédaction du mémoire | **2,5 / 5** | État de l'art avancé ; chapitres Modélisation, Conception, Expérimentations et Discussion à rédiger. |

---

## PARTIE B. POSITIONNEMENT SCIENTIFIQUE

### B.1 Écart de recherche (*Research Gap*)

Les travaux existants couvrent des sous-problèmes disjoints sans résoudre leur conjonction :
1. **Rama & Gerstlauer (2024/2026)** démontrent l'entraînement distribué de CNN sur matériel contraint par *tiling/fusing*, mais **supposent un cluster dédié fiable en C natif** : aucune tolérance au churn, aucune gestion Non-IID, aucun accès web grand public, et un avantage qui s'estompe face au parallélisme de données dès `batch_size >= cœurs` (Section 6.6).
2. **FedAvg (McMahan et al., 2017)** et **FedProx (Li et al., 2020)** résolvent le parallélisme de données et le biais Non-IID, mais **supposent un coût réseau illimité** et n'intègrent pas la divergence entre capacité déclarée et capacité réelle mobile.
3. **Salem (Innopolis)** et **Zhang et al. (*Measurement*, 2026)** démontrent la coordination de flottes de smartphones, mais respectivement sur une simple régression linéaire ou de la métrologie de capteurs via APK Android natif (excluant iOS et les tenseurs CNN 4D).
4. **Jiang et al. (2020)** appliquent `Top-k` sur smartphones, mais sans mémoire résiduelle (*Error Feedback*) documentée sous churn élevé ni exécution sans installation.

### B.2 Question de recherche principale et sous-questions

- **Question principale (QR) :** *Comment orchestrer efficacement l'entraînement distribué d'un CNN sur une flotte ouverte, hétérogène et volatile de smartphones grand public sans installation native, tout en préservant la convergence statistique sous données Non-IID et en réduisant drastiquement le coût réseau et énergétique ?*
- **SQ1 (Ordonnancement & Churn) :** Un ordonnanceur adaptatif fondé sur la capacité réelle (EMA + fiabilité de Laplace + pénalité straggler) et une machine à états tolérante aux pannes réduisent-ils le temps par round et l'impact des décrochages par rapport à une sélection aléatoire uniforme (`FedAvg`) ?
- **SQ2 (Communication & Convergence Non-IID) :** La combinaison de `FedProx` ($\mu > 0$) et d'une sparsification binaire `Top-k` avec *Error Feedback* (`topk_u16`) permet-elle d'économiser plus de 60 % de trafic montant sans perte significative de précision par rapport au transfert dense ?
- **SQ3 (Faisabilité physique en contexte africain) :** Un moteur CNN pur JavaScript exécuté dans le bac à sable navigateur (Android/iOS) respecte-t-il les contraintes thermiques, énergétiques (batterie $\ge 20\,\%$) et réseau (Wi-Fi / 4G camerounaise) sur des smartphones réels ?

### B.3 Hypothèses testables

| ID | Hypothèse | Métrique | Critère de validation |
| :---: | :--- | :--- | :--- |
| **H1** | L'ordonnanceur adaptatif (EMA + pénalité straggler + réaffectation) réduit le temps moyen par round sous hétérogénéité et churn (20–30 %) par rapport à `FedAvg` aléatoire. | Temps moyen/round (s), *time-to-accuracy* (s) | Gain $\ge 20\,\%$ sur le *time-to-accuracy* pour une précision cible fixée (ex. 85 % MNIST), statistiquement significatif ($p < 0{,}05$ sur 5 graines). |
| **H2** | `FedProx` + `Top-k` (`k = 0.25`) avec *Error Feedback* maintient la précision finale sous Non-IID ($\alpha = 0{,}5$ et 2 classes/nœud) tout en réduisant le trafic montant. | Précision test (%), octets montants (Mo) | Écart de précision $\le 1{,}5$ point vs dense, pour une réduction d'uplink $\ge 60\,\%$ (vérifié à `-62,5 %`). |
| **H3** | L'exécution PWA pur JS sur smartphones physiques reste soutenable en batterie et latence sur réseau local / 4G. | $\Delta\text{batterie}$ (%/round), température ($^\circ$C), taux de complétion | Décharge $< 1{,}5\,\%$ sur 10 rounds, zéro plantage OOM navigateur, taux de complétion $\ge 85\,\%$. |

### B.4 Options de contribution originale (et recommandation)

- **Option 1 (Sûre — Ingénierie + Évaluation) :** *Nous proposons une plateforme web zéro-installation (PWA pur JS) tolérante aux pannes pour l'entraînement distribué de CNN sur smartphones, validée en simulation et sur le campus de l'UY1.* (Risque : jugée trop « ingénierie » par un jury orienté recherche fondamentale.)
- **Option 2 (Recommandée — Équilibre Recherche / Systèmes) :** *Nous proposons **VolunCNN-Adapt**, un protocole d'entraînement fédéré web sans installation combinant un ordonnanceur conscient de la capacité réelle (EMA + pénalité straggler), une agrégation tolérante au churn (`FedProx` / `ResourceWeighted`) et une compression binaire `Top-k` avec Error Feedback, qui réduit le trafic montant de 62,5 % et améliore le time-to-accuracy de $\ge 20\,\%$ par rapport à `FedAvg` standard sous hétérogénéité matérielle et churn (15–30 %).*
- **Option 3 (Ambitieuse — Hybride Tiling + FedAvg) :** *Ajouter en plus un découpage par tuiles inspiré de Rama & Gerstlauer dans `cnn.js` pour les images haute résolution.* (Risque : complexité temporelle et instabilité réseau élevées d'ici juillet 2027 — **à garder en perspectives**.)

### B.5 Périmètre explicitement exclu (pour sécuriser le 15 juillet 2027)
- Pas d'implémentation de *tiling* synchrone inter-smartphones (justifié mathématiquement par la Section 6.6 de UT-CERC-24-02 et la latence sans fil).
- Pas de cryptographie homomorphe ni de *Secure Aggregation* lourde (cité en perspectives de sécurité).
- Pas d'application native Android/iOS (APK/Swift) : le choix **Web/PWA universel** est un parti pris architectural assumé et défendu.

---

## PARTIE C. MODÉLISATION FORMELLE (PRÊTE POUR LATEX)

### C.1 Modèle du système, du réseau, du churn et des données
- **Flotte :** $\mathcal{N} = \{1, \dots, N\}$ smartphones. Chaque nœud $i \in \mathcal{N}$ déclare sa politique de consentement $\mathcal{C}_i = (M_i^{\max}, Q_i^{\max}, b_i^{\min}, \text{chg}_i)$ (RAM en Mo, quota journalier en s, plancher batterie $\ge 20\,\%$, exigence secteur).
- **Capacité réelle (EMA) :** à chaque round réussi $t$, on observe $v_i^{\text{obs}} = n_i / T_{i,t}^{\text{calc}}$ et $\eta_i^{\text{obs}} = \min(1, T_{i,t}^{\text{calc}} / T_{i,t}^{\text{tot}})$. La capacité réelle estimée vaut :
  $$\hat{C}_i(t) = \hat{v}_i(t) \cdot \hat{\eta}_i(t) \cdot R_i(t), \quad \text{avec } R_i(t) = \frac{s_i(t) + 1}{s_i(t) + f_i(t) + 2}$$
  où $\hat{v}_i, \hat{\eta}_i$ suivent une EMA de paramètre $\alpha_{\text{ema}} \in (0,1)$ et $s_i, f_i$ comptent les succès et échecs.
- **Modèle de churn :** chaque nœud actif $i$ subit un décrochage indépendant par round selon une loi de Bernoulli de paramètre $p_i^{\text{drop}} \in [0, 0{,}3]$ (ou processus de Poisson d'intensité $\lambda_i$ pendant la fenêtre $[0, \tau_{\max}]$ d'échéance).
- **Partition statistique Non-IID :** distribution des classes par client tirée selon $q_i \sim \text{Dir}(\alpha \cdot \mathbf{1}_C)$ (Dirichlet, $\alpha \to 0$ très Non-IID, $\alpha \to \infty$ IID) ou *Label Skew* strict ($2$ classes par nœud).

### C.2 Modèle de coût d'un round (effet *straggler*)
Pour un ensemble sélectionné $S_t \subseteq \mathcal{N}$ de taille $K$, le temps d'exécution d'un nœud $i \in S_t$ est :
$$T_{i,t} = \underbrace{\frac{4d + 785 n_i}{B_i^{\downarrow}} + \text{RTT}_i}_{T_{i,t}^{\text{down}}} + \underbrace{\frac{E \cdot n_i}{v_i(t)}}_{T_{i,t}^{\text{calc}}} + \underbrace{\frac{V_{\text{up}}(\rho, d)}{B_i^{\uparrow}} + \text{RTT}_i}_{T_{i,t}^{\text{up}}}$$
avec $V_{\text{up}}(\rho, d) = 4d$ si $\rho = 1$ (dense) et $6 \lfloor \rho d \rfloor$ si $\rho < 1$ (`topk_u16`). En régime synchrone avec borne d'échéance $\tau_{\max}$ :
$$T_{\text{round}}(t) = \min\!\Big(\tau_{\max},\; \max_{i \in S_t^{\text{ok}}} T_{i,t}\Big) + T_{\text{agg}}(|S_t^{\text{ok}}|)$$
L'ordonnanceur vise à minimiser $\max_{i \in S_t} T_{i,t}$ en écartant les *stragglers* via $f_{\text{net}}(i)$.

### C.3 Formalisation de l'agrégation et de `Top-k` + *Error Feedback*
- **Objectif global :** $\min_{w \in \mathbb{R}^d} F(w) = \sum_{i=1}^N p_i F_i(w)$ avec $p_i = n_i / \sum_j n_j$.
- **Étape locale FedProx (Li et al., 2020) :** chaque nœud $i \in S_t$ minimise localement $h_i(w; w_t) = F_i(w) + \frac{\mu}{2}\|w - w_t\|_2^2$ par $E$ époques de SGD ($\mu = 0$ redonne FedAvg).
- **Compression avec mémoire résiduelle (Stich et al., 2018 ; Karimireddy et al., 2019) :**
  $$u_{i,t} = (w_{i,t+1} - w_t) + e_{i,t}, \qquad \widehat{\Delta w}_{i,t} = \text{Top}_k(u_{i,t}), \qquad e_{i,t+1} = u_{i,t} - \widehat{\Delta w}_{i,t}$$
- **Agrégation serveur (`FedAvg`/`FedProx` ou `ResourceWeighted`) :**
  $$w_{t+1} = w_t + \sum_{i \in S_t^{\text{ok}}} \tilde{\alpha}_i \widehat{\Delta w}_{i,t}, \qquad \tilde{\alpha}_i = \frac{\alpha_i}{\sum_{j \in S_t^{\text{ok}}} \alpha_j}$$
  où $\alpha_i = n_i$ (`FedAvg`/`FedProx`) ou $\alpha_i = n_i \cdot \max(R_i(t), 0{,}1)$ (`ResourceWeighted`).

### C.4 Éléments théoriques de convergence (littérature)
- **FedProx en Non-IID et travail partiel :** Li et al. (*MLSys* 2020, Théorème 4) prouvent la convergence vers un point stationnaire sous hypothèse de dissimilitude bornée $B$-local, à condition que $\mu$ soit choisi selon la constante de Lipschitz $L$ et le degré d'hétérogénéité $B$.
- **Error Feedback avec Top-$k$ :** Stich et al. (*NeurIPS* 2018) et Karimireddy et al. (*NeurIPS* 2019) montrent qu'avec mémoire résiduelle, la compression `Top-k` conserve le **même taux asymptotique $O(1/\sqrt{T})$ que SGD non compressé** sur fonctions non convexes lisses, contrairement à `Top-k` sans mémoire qui peut diverger sous Non-IID.

---

## PARTIE D. DÉCOUPAGE COMPLET DU TRAVAIL (WBS)

| Lot | Tâche | Statut | Priorité | Durée | Fichiers cibles & Livrable (*Definition of Done*) |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **WP1** | **Finalisation État de l'Art** | | | | |
| 1.1 | Intégrer `UT-CERC-24-02` (équations + Section 6.6) et `Zhang et al. (Measurement 2026)` dans l'état de l'art | `- [ ]` | Indispensable | 3 j | `Etat_de_l_Art/etat_de_l_art.tex`, `bibliographie.bib` — PDF compilé sans erreur, chiffres alignés avec `plateforme/`. |
| 1.2 | Corriger l'incohérence `13,9 Mo` vs `46,95 Ko` dans tous les documents LaTeX | `- [ ]` | Indispensable | 1 j | `etat_de_l_art.tex`, `projet_CHERIF.tex` — tableau clair distinguant CNN web (11,7k params) et benchmark PyTorch. |
| **WP2** | **Modélisation Formelle** | | | | |
| 2.1 | Traduire la Partie C en chapitre LaTeX complet (équations + algorithmes `algorithmic`) | `- [ ]` | Indispensable | 4 j | `Memoire/chapitre_modelisation.tex` — validé par l'encadreur. |
| 2.2 | Formaliser le contrat d'API générique avec les sujets 11 (HMM) et 14 (GNN) | `- [ ]` | Important | 2 j | `plateforme/CONTRAT_MUTUALISATION_HMM_GNN.md` — schéma JSON commun signé par les 3 étudiants. |
| **WP3** | **Consolidation Plateforme & Baselines** | | | | |
| 3.1 | Refonte modulaire v2.0 + 12 tests `pytest` | `- [x]` | Indispensable | Fait | `plateforme/` v2.0 opérationnelle et testée. |
| 3.2 | Ajouter un 2e dataset (CIFAR-10 niveaux de gris `28×28` ou dataset Paludisme redimensionné `28×28`) + baseline Centralisé | `- [ ]` | Indispensable | 5 j | `plateforme/serveur/datasets.py`, `plateforme/scripts/run_centralized.py` — testé par `pytest`. |
| 3.3 | Créer le lanceur automatisé de grille d'expériences (`run_benchmark_suite.py`) | `- [ ]` | Indispensable | 3 j | `plateforme/scripts/run_benchmark_suite.py` — génère les CSV agrégés sur 5 graines. |
| **WP4** | **Campagne en Simulation (Grille Factorielle)** | | | | |
| 4.1 | Exécuter les comparaisons `Centralisé` / `FedAvg` / `FedProx` / `ResourceWeighted` | `- [ ]` | Indispensable | 7 j | `plateforme/runs/campagne_sim/` — 5 graines par config, 0 échec. |
| 4.2 | Études d'ablation : effet isolé de l'ordonnanceur EMA, du churn (0/15/30 %), de `Top-k` (100/25/10 %) avec/sans Error Feedback | `- [ ]` | Indispensable | 7 j | `plateforme/runs/ablations/` — tableaux moyenne ± écart-type. |
| **WP5** | **Campagne Réelle sur Smartphones (Campus UY1)** | | | | |
| 5.1 | Déployer le coordinateur sur réseau local Wi-Fi + accès public (Oracle/Render ou tunnel sécurisé) | `- [ ]` | Important | 2 j | URL HTTPS accessible depuis Android & iOS (requis pour Battery/WakeLock). |
| 5.2 | Session de test avec 5 à 10 smartphones réels d'étudiants (Wi-Fi puis 4G camerounaise) | `- [ ]` | Indispensable | 5 j | `plateforme/runs/campagne_reelle/` — logs CSV + fiche mesures batterie ($\Delta\,\%$) & température. |
| **WP6** | **Analyse Statistique & Figures** | | | | |
| 6.1 | Script Python générant tous les graphiques vectoriels PDF/PGF haute définition (moyenne + IC 95 %) | `- [ ]` | Indispensable | 4 j | `Memoire/figures/*.pdf` — reproductible en 1 commande. |
| **WP7** | **Rédaction & Soutenance** | | | | |
| 7.1 | Rédaction progressive des 5 chapitres du mémoire | `- [ ]` | Indispensable | 5 sem | `Memoire/memoire_complet.pdf` (~65–80 pages). |
| 7.2 | Relecture encadreur, corrections, dépôt final (15 juillet 2027) et répétition soutenance | `- [ ]` | Indispensable | 2 sem | Mémoire déposé + diaporama de soutenance. |

---

## PARTIE E. PROTOCOLE EXPÉRIMENTAL DE NIVEAU CONFÉRENCE

### E.1 Jeux de données et architectures CNN figées
1. **MNIST (mise au point et comparabilité standard) :** 60 000 train / 10 000 test, `1×28×28`, 10 classes.
2. **Dataset d'ancrage local (recommandé) :** **Cellules sanguines Paludisme (NIH Malaria / Guebou Bouyim 2023)** converties en `1×28×28` ou `1×32×32` (2 classes : parasité / sain) — ou **Fashion-MNIST / CIFAR-10 gris `28×28`** en plan B si le dataset médical n'est pas immédiatement disponible.
3. **Architecture CNN figée (`modele_np.py` / `cnn.js`) :**
   - `Conv2D(1→8, 5×5, valid)` : 208 params, `115 200` MACs/image.
   - `ReLU + MaxPool2D(2×2)` : sortie `8×12×12 = 1 152`.
   - `Dense(1152→10)` : `11 530` params, `11 520` MACs/image.
   - **Total :** **11 738 paramètres** (`46,95 Ko` en float32), **~126,7 kMACs/image** en passe avant (~380 kMACs avant+arrière), empreinte RAM active `< 1 Mo` + ~25 Mo moteur JS.

### E.2 Plan d'expériences factoriel

| Facteur | Niveaux testés | Répétitions |
| :--- | :--- | :---: |
| Nombre de téléphones $N$ | `5, 10, 20, 50` (simulation) ; `5–10` (réel campus) | 5 graines (`42, 43, 44, 45, 46`) |
| Hétérogénéité matérielle | Homogène vs Hétérogène (4 profils RAM/CPU/RTT) | 5 graines |
| Taux de churn $p^{\text{drop}}$ | `0 %, 15 %, 30 %` | 5 graines |
| Partition statistique | `IID`, `Dirichlet (α = 0.5)`, `Non-IID Shards (2 classes)` | 5 graines |
| Compression `Top-k` | `100 % (Dense)`, `25 % (-62,5 %)`, `10 % (-85,0 %)` (avec & sans Error Feedback) | 5 graines |
| Méthode d'agrégation | `Centralisé (oracle)`, `FedAvg`, `FedProx (μ=0.01)`, `ResourceWeighted` | 5 graines |

### E.3 Métriques, statistiques et figures attendues
- **Métriques :** précision test finale (%), *time-to-accuracy* (secondes pour atteindre 80 % / 90 %), volume uplink cumulé (Ko/Mo), temps moyen par round (s), ratio calcul/total, taux de tâches réussies sous churn, énergie ($\Delta\text{batterie}\,\%$/round), température ($^\circ$C), équité (indice de Jain sur le temps de calcul par volontaire).
- **Statistiques :** chaque point reporté en **moyenne ± écart-type** (et intervalle de confiance à 95 %) sur 5 graines ; test de Wilcoxon / Mann-Whitney pour valider H1 et H2.
- **Figures clés du mémoire :**
  - *Fig. 1 :* Courbes de convergence (Accuracy vs Round) — `Centralisé` vs `FedAvg` vs `FedProx` vs `ResourceWeighted` en IID et Non-IID.
  - *Fig. 2 :* Compromis Précision vs Volume Uplink cumulé (`Dense` vs `Top-25%` vs `Top-10%`, avec et sans *Error Feedback*).
  - *Fig. 3 :* Impact du churn (`0 %, 15 %, 30 %`) sur le *time-to-accuracy* : `FedAvg` aléatoire vs Ordonnanceur EMA adaptatif.
  - *Fig. 4 :* Scalabilité ($N \in \{5, 10, 20, 50\}$) : temps par round et effet *straggler*.
  - *Fig. 5 :* Mesures réelles campus UY1 : profil de décharge batterie, température et latence Wi-Fi vs 4G camerounaise.

### E.4 Menaces à la validité et parades
- *Validité interne :* biais de graine aléatoire → **parade :** 5 graines fixes et déterminisme prouvé par `test_integration_reproducible.py`.
- *Validité externe :* petit CNN sur MNIST → **parade :** ajout d'un 2e dataset (Paludisme ou Fashion-MNIST/CIFAR-10) et validation sur smartphones réels hétérogènes.
- *Validité de construction :* l'API `Battery Status` est restreinte sur iOS/HTTP → **parade :** déploiement HTTPS pour Android Chrome + relevé manuel structuré en début/fin de session sur iOS.

---

## PARTIE F. ROADMAP TEMPORELLE (DÉCEMBRE 2026 → 15 JUILLET 2027)

```mermaid
flowchart LR
    P1["Phase 1 (Déc 2026)\nÉtat de l'art final\nModélisation & Jalons"] --> P2["Phase 2 (Jan–Mar 2027)\n2e Dataset + Baselines\nGrille Simulation + Contrat HMM/GNN"]
    P2 --> P3["Phase 3 (Avr–Mai 2027)\nCampagne Factorielle 5 seeds\nCampagne Réelle Campus UY1"]
    P3 --> P4["Phase 4 (Juin–15 Juil 2027)\nAnalyse Statistique + Figures\nRédaction + Dépôt 15 Juil"]
```

| Période | Semaines | Objectifs précis | Jalon encadreur |
| :--- | :---: | :--- | :--- |
| **Déc. 2026** | S49–S52 | Corriger les incohérences LaTeX, intégrer UT-CERC-24-02 & Zhang (2026), rédiger le chapitre Modélisation, figer H1–H3 et le 2e dataset. | **J1 (20 déc.) :** Validation problématique & modèle formel |
| **Janv. 2027** | S01–S04 | Implémenter 2e dataset (Paludisme/Fashion-MNIST), baseline Centralisé, mode `Top-k` sans Error Feedback (pour ablation), contrat API HMM/GNN. | **J2 (30 janv.) :** Validation banc expérimental |
| **Fév.–Mar. 2027** | S05–S13 | Exécuter la campagne factorielle complète en simulation (5 graines), analyser ablations, optimiser l'ordonnanceur si H1 non atteint. | **J3 (28 mars) :** Revue des résultats simulation |
| **Avr. 2027** | S14–S17 | Déploiement HTTPS, recrutement de 5–10 étudiants volontaires UY1, campagne Wi-Fi + 4G camerounaise (batterie, température, churn réel). | **J4 (30 avr.) :** Validation mesures terrain |
| **Mai 2027** | S18–S21 | Traitement statistique (moyenne, IC 95 %, tests), génération automatisée des figures PDF/PGF, début rédaction Chapitres 4 & 5. | **J5 (31 mai) :** Validation de toutes les figures/tableaux |
| **Juin 2027** | S22–S25 | Rédaction complète du mémoire (Introduction, État de l'art consolidé, Modélisation, Conception, Expérimentations, Conclusion). | **J6 (25 juin) :** Remise version complète à l'encadreur |
| **1–15 Juil. 2027** | S26–S28 | Intégration des corrections, vérification bibliographie/DOI, **Dépôt officiel le 15 juillet 2027**, préparation soutenance. | **J7 (15 juil.) :** Dépôt officiel |

**Chemin critique :** `Choix 2e dataset → Lanceur multi-graines → Campagne simulation → Campagne réelle UY1 → Figures statistiques → Rédaction`.  
**Plan B si la campagne réelle réunit < 5 téléphones :** compléter avec un banc hybride (2–3 smartphones physiques + 10 nœuds simulés sous profils latence/perte `tc/NetEm` calibrés sur les mesures 4G réelles de Yaoundé).

---

## PARTIE G. PLAN DÉTAILLÉ DU MÉMOIRE (~70 PAGES)

| Chapitre | Pages visées | Contenu & Figures | Réutilisation existant |
| :--- | :---: | :--- | :--- |
| **Introduction Générale** | 4–5 p. | Contexte africain, problématique, QR/SQ, contributions, organisation du mémoire. | `projet_CHERIF.tex` |
| **Chap. 1 : État de l'Art** | 16–18 p. | Parallélisme CNN (dont dissection UT-CERC-24-02), apprentissage fédéré (FedAvg/FedProx/SCAFFOLD), compression Top-$k$, calcul volontaire mobile (BOINC, VolunSys-UY1, Salem, PhoneFleet 2026), matrice comparative, verrous. | `Etat_de_l_Art/etat_de_l_art.tex` (80 % prêt) |
| **Chap. 2 : Modélisation Formelle** | 10–12 p. | Modèle flotte/consentement, capacité réelle EMA, churn, Non-IID Dirichlet, coût d'un round, algorithmes formels (Ordonnanceur, `Top-k` + EF, Agrégation), complexité et convergence. | `ARCHITECTURE_ALGORITHMES.md` + Partie C |
| **Chap. 3 : Conception & Plateforme** | 12–14 p. | Architecture modulaire v2.0, machines à états, `cnn.js` pur JS, sécurité bac à sable, télémétrie CSV/JSONL, mutualisation HMM/GNN, captures UI sobre. | `plateforme/` v2.0 |
| **Chap. 4 : Expérimentations & Résultats** | 16–20 p. | Protocole, résultats simulation (5 graines, ablations), résultats terrain UY1 (Wi-Fi/4G, batterie, température), discussion des menaces à la validité et comparaison chiffrée vs Rama & Gerstlauer. | `plateforme/runs/` + scripts figures |
| **Conclusion & Perspectives** | 3–4 p. | Bilan par rapport à H1–H3, limites, perspectives (WebGPU, agrégation sécurisée, hybride tiling+FedAvg). | Nouveau |

---

## PARTIE H. MATRICE DES RISQUES

| Risque | Prob. | Impact | Signal d'alerte | Prévention | Plan de repli |
| :--- | :---: | :---: | :--- | :--- | :--- |
| Faible précision sous Non-IID sévère + `Top-10%` | Moyenne | Élevé | Accuracy stagnante après 10 rounds | Régler $\mu \in \{0{,}005, 0{,}01, 0{,}05\}$ et conserver `Top-25%` + Error Feedback | Documenter le seuil limite de compression comme résultat scientifique |
| Difficulté à réunir 10 smartphones simultanément | Moyenne | Moyen | < 5 volontaires confirmés en avril | Planifier une session en salle TP M2 HIPERDAS | Banc hybride (3 vrais smartphones + émulation réseau `NetEm`) |
| Coupure Wi-Fi / 4G ou absence HTTPS sur le campus | Élevée | Moyen | API Battery/WakeLock bloquée | Déployer un reverse-proxy HTTPS local ou VM cloud | Relevé manuel batterie + mode local LAN Wi-Fi dédié |
| Décalage avec les camarades sujets 11 (HMM) et 14 (GNN) | Moyenne | Faible | Absence d'accord d'interface en février | Proposer un contrat JSON minimal dès janvier | Livrer l'interface générique prête côté Sujet 10 et la documenter |

---

## PARTIE I. CHECK-LIST « MÉMOIRE IMPECCABLE » ET VALORISATION

- [ ] Chaque chiffre cité dans le texte provient d'un fichier `metrics.csv` archivé et reproductible par commande unique.
- [ ] Tous les graphiques affichent **moyenne ± écart-type** (sur $\ge 5$ graines) avec axes lisibles et unités exactes.
- [ ] Zéro divergence entre le code `plateforme/`, les équations du Chapitre 2 et les tableaux du Chapitre 4.
- [ ] Bibliographie 100 % vérifiée (DOI Springer `10.1007/978-3-032-07102-6_6` inclus, aucun lien mort, aucun double tiret `--` dans la prose).
- **Valorisation scientifique réaliste :** soumission d'un article court (6–8 pages) à **CARI (Colloque Africain sur la Recherche en Informatique)**, **AFRICOMM (Springer LNICST)** ou un atelier **IFIP/IESS** sur l'Edge AI frugale en contexte africain.

---

## PARTIE J. PLAN D'ACTION IMMÉDIAT (14 PROCHAINS JOURS)

- [ ] **J+1 :** Exécuter le **Prompt 3 (`PROMPT_03_SEMINAIRE_10H.md`)** et présenter la plateforme v2.0 + positionnement UT-CERC-24-02 au séminaire.
- [ ] **J+2 :** Consigner les retours de l'encadreur et figer le choix du 2e dataset (Paludisme vs Fashion-MNIST).
- [ ] **J+3 :** Harmoniser les chiffres (`46,95 Ko` vs `13,9 Mo`) et ajouter `Zhang et al. (2026)` dans `Etat_de_l_Art/etat_de_l_art.tex`.
- [ ] **J+5 :** Ajouter le script `plateforme/scripts/run_centralized.py` (oracle centralisé sur les mêmes graines).
- [ ] **J+7 :** Ajouter l'option `error_feedback: bool = True` dans `simuler_flotte.py` pour permettre l'ablation avec/sans Error Feedback.
- [ ] **J+9 :** Lancer une première mini-campagne 3 graines (`FedAvg` vs `FedProx`, `Dense` vs `Top-25%`) et inspecter les CSV.
- [ ] **J+10 :** Rédiger `plateforme/CONTRAT_MUTUALISATION_HMM_GNN.md` et le partager aux étudiants des sujets 11 et 14.
- [ ] **J+12 :** Tester l'interface `volontaire.html` sur 2 vrais smartphones (1 Android + 1 iPhone) sur Wi-Fi local.
- [ ] **J+13 :** Rédiger le squelette LaTeX du Chapitre 2 (Modélisation) à partir de la Partie C.
- [ ] **J+14 :** Point de validation J1 avec l'encadreur (problématique, H1–H3, protocole expérimental).

---

## QUESTIONS OUVERTES À VALIDER AVEC L'ENCADREUR

1. **Accès au dataset Paludisme de Guebou Bouyim (2023) :** le jeu d'images est-il disponible au laboratoire HIPERDAS ? *(Hypothèse provisoire : oui, ou téléchargement du dataset public NIH Malaria / Fashion-MNIST en plan B).*
2. **Nombre de smartphones disponibles pour la campagne réelle :** peut-on organiser une session encadrée en salle TP M2 (5 à 10 terminaux) ? *(Hypothèse provisoire : 5–10 terminaux sur campus + plan B hybride).*
3. **Niveau d'intégration attendu avec les sujets 11 (HMM) et 14 (GNN) :** contrat d'API commun suffisant ou démonstration conjointe exigée ? *(Hypothèse provisoire : contrat d'API commun + coordinateur réutilisable).*

