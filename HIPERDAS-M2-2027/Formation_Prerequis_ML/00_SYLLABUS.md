# Syllabus — Formation préalable à la recherche
## « Apprentissage distribué de CNNs sur un réseau de smartphones »

**Public visé :** titulaire d'une Licence Fondamentale en Informatique (algorithmique, programmation, structures de données, bases de réseaux et de systèmes, mathématiques de Licence).
**Objectif général :** acquérir **toutes** les notions nécessaires pour lire les 30 articles de `Articles_Bibliographie/` sans y découvrir de concept nouveau, puis contribuer au mémoire (plateforme `cnn.js` + serveur coordinateur).
**Durée indicative :** 10 à 12 semaines (≈ 10–15 h/semaine).
**Langage de travail :** Python (NumPy, puis PyTorch) et JavaScript (côté smartphone).

---

## Vue d'ensemble des modules

| Module | Intitulé | Durée | Prérequis |
| :--- | :--- | :--- | :--- |
| M0 | Remise à niveau mathématique pour le ML | 1,5 sem. | Licence |
| M1 | Outils : Python scientifique et JavaScript | 0,5 sem. | Licence |
| M2 | Fondements de l'apprentissage automatique | 1 sem. | M0, M1 |
| M3 | Optimisation : descente de gradient et SGD | 1 sem. | M0, M2 |
| M4 | Réseaux de neurones et rétropropagation | 1,5 sem. | M3 |
| M5 | Réseaux de neurones convolutifs (CNN) | 1,5 sem. | M4 |
| M6 | Pratique de l'entraînement et évaluation | 0,5 sem. | M5 |
| M7 | Calcul parallèle et distribué (rappels ciblés) | 1 sem. | Licence |
| M8 | Apprentissage profond distribué | 1 sem. | M5, M7 |
| M9 | Apprentissage fédéré et données Non-IID | 1 sem. | M8 |
| M10 | Compression de communication | 0,5 sem. | M8 |
| M11 | Le smartphone comme nœud de calcul | 0,5 sem. | M5, M7 |
| M12 | Méthodologie de recherche et lecture d'articles | continu | — |

```mermaid
flowchart LR
    M0["M0 Maths"] --> M2["M2 Fondements ML"]
    M1["M1 Outils"] --> M2
    M2 --> M3["M3 Optimisation"]
    M3 --> M4["M4 Réseaux de neurones"]
    M4 --> M5["M5 CNN"]
    M5 --> M6["M6 Pratique"]
    M7["M7 Calcul distribué"] --> M8["M8 DL distribué"]
    M5 --> M8
    M8 --> M9["M9 Fédéré / Non-IID"]
    M8 --> M10["M10 Compression"]
    M5 --> M11["M11 Smartphone"]
    M7 --> M11
    M9 --> R["Lecture des 30 articles"]
    M10 --> R
    M11 --> R
    M6 --> R
```

---

## M0 — Remise à niveau mathématique pour le ML

**Objectif :** manipuler sans hésitation les objets mathématiques présents dans toutes les équations des articles.

1. **Algèbre linéaire**
   - Vecteurs, matrices, produit matriciel, transposée, norme $\|x\|_2$, produit scalaire.
   - Tenseurs (tableaux à 3 et 4 dimensions) : notation $\mathbb{R}^{C \times H \times W}$, *reshape*, *broadcasting*.
   - Interprétation géométrique d'une transformation linéaire $y = Wx + b$.
2. **Calcul différentiel**
   - Dérivée, dérivées partielles, gradient $\nabla f$, matrice jacobienne.
   - **Règle de dérivation en chaîne** (fondement de la rétropropagation).
   - Notion de fonction convexe / non convexe, minimum local et global.
   - Fonctions $L$-lisses et bornes (vocabulaire des preuves de convergence).
3. **Probabilités et statistiques**
   - Variables aléatoires, espérance, variance, loi conditionnelle $P(x \mid y)$.
   - Distributions usuelles (Bernoulli, catégorielle, gaussienne, **Dirichlet** — utilisée pour simuler le Non-IID).
   - Hypothèse **i.i.d.**, estimateur sans biais, loi des grands nombres (justification du mini-lot).
   - Entropie, entropie croisée, divergence KL.
4. **Notations asymptotiques** : $O(1/T)$, $O(1/\sqrt{T})$ (vitesses de convergence).

**Livrable :** fiche de formules + exercices de dérivation d'une fonction composée.

---

## M1 — Outils : Python scientifique et JavaScript

1. **Python scientifique** : NumPy (vectorisation, *broadcasting*), Matplotlib, Jupyter.
2. **PyTorch** : tenseurs, `autograd`, `nn.Module`, `DataLoader`, sauvegarde des poids (`state_dict`).
3. **JavaScript moderne** : ES6+, `async/await`, `Promise`, `fetch`, `Float32Array`/`TypedArray`, JSON.
4. **Environnement** : Git, environnement virtuel, notions de FastAPI (serveur coordinateur).

**Livrable :** produit matriciel naïf vs vectorisé (NumPy) et en JS avec `Float32Array`, mesure du temps.

---

## M2 — Fondements de l'apprentissage automatique

1. Définition (Mitchell) : tâche, expérience, mesure de performance.
2. Types d'apprentissage : supervisé, non supervisé, par renforcement. Focus : **classification supervisée**.
3. Formalisation : jeu de données $\mathcal{D} = \{(x_i, y_i)\}$, modèle paramétré $f_w$, **fonction de perte** $\ell$, **risque empirique** $\frac{1}{n}\sum_i \ell(w; x_i, y_i)$.
4. Modèles de base : régression linéaire, **régression logistique**, régression *softmax* multiclasse.
5. Généralisation : ensembles apprentissage / validation / test, **sur-apprentissage** et sous-apprentissage, compromis biais–variance, régularisation L2 (*weight decay*).
6. Métriques : exactitude (*accuracy*), matrice de confusion, précision, rappel, F1, perte de test.

**Livrable :** régression *softmax* sur MNIST en NumPy pur.

---

## M3 — Optimisation : descente de gradient et SGD

1. Descente de gradient : $w_{t+1} = w_t - \eta \nabla f(w_t)$ ; rôle du **pas d'apprentissage** $\eta$.
2. **Descente de gradient stochastique (SGD)** et par **mini-lots** ; taille de lot $B$, notion d'**époque**.
3. Variance du gradient stochastique et son effet sur la convergence.
4. Variantes : *momentum*, Nesterov, Adam ; planification du pas (*learning-rate decay*).
5. Lecture d'un énoncé de convergence : hypothèses (lissité, variance bornée), forme $\mathbb{E}[f(w_T)] - f^* \le \dots$
6. Terme de **régularisation proximale** $\frac{\mu}{2}\|w - w_0\|^2$ (préparation à FedProx).

**Livrable :** comparaison expérimentale GD / SGD / mini-lot / momentum sur le modèle du M2.

---

## M4 — Réseaux de neurones et rétropropagation

1. Le neurone artificiel, le perceptron multicouche (MLP).
2. Fonctions d'activation : sigmoïde, tanh, **ReLU**, **softmax**.
3. Passe avant (*forward pass*) : composition de couches.
4. **Rétropropagation** : graphe de calcul, application de la règle de chaîne, calcul de $\partial \mathcal{L}/\partial W$ et $\partial \mathcal{L}/\partial X$ couche par couche.
5. **Mémoire de la rétropropagation** : pourquoi les activations intermédiaires doivent être conservées (origine du *memory wall*).
6. Initialisation des poids (Xavier/He), disparition/explosion du gradient.
7. **Vérification de gradient** par différences finies (*gradient checking*).

**Livrable :** MLP « from scratch » en NumPy avec *gradient check* (erreur relative < $10^{-6}$).

---

## M5 — Réseaux de neurones convolutifs (CNN)

1. Motivation : invariance par translation, partage de poids, connectivité locale.
2. **Opération de convolution 2D** : noyau $K \times K$, canaux $C_{in} \to C_{out}$, *stride*, *padding*, taille de sortie $H' = \lfloor (H + 2P - K)/S \rfloor + 1$.
3. Couches de **pooling** (max, moyenne), couches denses, *flatten*.
4. **Rétropropagation de la convolution et du max-pooling** (calcul explicite des gradients).
5. Implémentation efficace : `im2col` + produit matriciel (GEMM).
6. **Profil de coût d'un CNN** : nombre de paramètres vs nombre de FLOPs vs taille des activations, couche par couche.
7. Architectures de référence : LeNet-5, AlexNet, VGG, ResNet ; architectures légères pour mobile : **MobileNet** (convolutions séparables en profondeur), SqueezeNet.
8. Normalisation par lots (*BatchNorm*) et son problème en distribué/Non-IID ; *Dropout*.
9. Jeux de données de référence : MNIST, Fashion-MNIST, CIFAR-10, FEMNIST.

**Livrable :** CNN (Conv–ReLU–Pool–Dense–Softmax) en NumPy pur **et** en JavaScript pur, validés contre PyTorch.

---

## M6 — Pratique de l'entraînement et évaluation

1. Pipeline complet : chargement, normalisation, augmentation de données, boucle d'entraînement.
2. Lecture des courbes de perte et d'exactitude ; détection du sur-apprentissage.
3. Choix des hyperparamètres ($\eta$, $B$, nombre d'époques) ; *early stopping*.
4. Reproductibilité : graines aléatoires, journalisation des expériences.
5. Mesure de performance système : temps par lot, débit (images/s), empreinte mémoire.

**Livrable :** entraînement PyTorch d'un CNN sur CIFAR-10 avec rapport d'expérience.

---

## M7 — Calcul parallèle et distribué (rappels ciblés)

1. Parallélisme vs distribution ; mémoire partagée vs mémoire distribuée.
2. **Loi d'Amdahl**, accélération (*speedup*), efficacité, passage à l'échelle fort/faible.
3. Modèles d'architecture : **maître–esclaves**, client–serveur, pair-à-pair, topologies.
4. Communication : latence, bande passante, RTT, coût $T = \alpha + \beta \cdot m$ ; liaisons **asymétriques** (montant vs descendant).
5. Primitives collectives : *broadcast*, *reduce*, *all-reduce* (*ring all-reduce*), *gather*.
6. Synchrone vs asynchrone, barrières, problème des **retardataires** (*stragglers*).
7. **Tolérance aux pannes** : détection par *heartbeat*, délais d'expiration, réaffectation de tâches, *churn*.
8. **Calcul volontaire** : principe de BOINC/SETI@home, ordonnancement, validation par redondance, VolunSys-UY1.
9. Protocoles applicatifs : HTTP/REST, WebSocket, sérialisation (JSON vs binaire).

**Livrable :** mini-système maître–esclaves (Python) avec *heartbeat* et réaffectation des tâches perdues.

---

## M8 — Apprentissage profond distribué

1. Taxonomie : **parallélisme de données**, **de modèle**, **de pipeline**, hybride.
2. Parallélisme de données : réplication du modèle, partitionnement du jeu de données, agrégation des gradients.
3. Architecture **serveur de paramètres** vs *all-reduce*.
4. **SGD synchrone** vs **SGD asynchrone** ; gradients périmés (*staleness*).
5. Grandes tailles de lot et ajustement du pas (règle linéaire, *warm-up*).
6. Rapport calcul / communication ; pourquoi la communication domine en réseau sans fil.
7. **Local SGD** : plusieurs pas locaux avant synchronisation (pont vers FedAvg).

**Livrable :** simulation de SGD synchrone à $K$ travailleurs (processus Python) sur un CNN ; courbe accélération vs $K$.

---

## M9 — Apprentissage fédéré et données Non-IID

1. Motivation : confidentialité, données décentralisées ; différences avec le DL distribué en datacenter.
2. Formalisation : $\min_w f(w) = \sum_k \frac{n_k}{n} F_k(w)$.
3. **FedAvg** : sélection de clients, époques locales $E$, agrégation pondérée.
4. **Hétérogénéité statistique (Non-IID)** : biais d'étiquettes, de caractéristiques, de quantité ; simulation par partition de **Dirichlet($\alpha$)** ; **dérive des clients** (*client drift*).
5. **Hétérogénéité système** : appareils lents, abandons, mises à jour partielles.
6. Corrections : **FedProx** (terme proximal), **SCAFFOLD** (variables de contrôle), FedNova (normalisation).
7. Confidentialité (notions seulement) : agrégation sécurisée, confidentialité différentielle.
8. Frameworks : Flower, TensorFlow Federated, LEAF (benchmarks).

**Livrable :** simulation FedAvg vs FedProx sur CIFAR-10 en IID et Non-IID ($\alpha = 0{,}1$ ; $0{,}5$ ; $\infty$).

---

## M10 — Compression de communication

1. Coût de communication d'un round : taille du modèle × nombre de clients.
2. **Quantification** : 32 → 8 bits, 1-bit SGD, signSGD.
3. **Sparsification** : **Top-$k$**, Random-$k$, seuillage ; encodage creux (indices + valeurs).
4. **Retour d'erreur** (*error feedback*) : accumulateur de résidus $e_{t+1} = e_t + \Delta_t - \text{Top}_k(e_t + \Delta_t)$.
5. Compromis taux de compression / précision finale / temps de convergence.
6. Compression montante vs descendante.

**Livrable :** Top-$k$ avec et sans *error feedback* intégré à la simulation du M9 ; courbe volume transmis vs exactitude.

---

## M11 — Le smartphone comme nœud de calcul

1. Architecture d'un SoC mobile : CPU ARM *big.LITTLE*, GPU (Mali, Adreno), NPU ; mémoire unifiée.
2. Contraintes : RAM disponible pour une application, **batterie**, **régulation thermique** (DVFS, *throttling*).
3. Cycle de vie des applications Android/iOS ; suppression des processus d'arrière-plan.
4. Natif vs Web : TensorFlow Lite, PyTorch Mobile, ONNX Runtime vs **JavaScript / WebAssembly / WebGL / WebGPU**.
5. API Web utiles : **Web Workers**, **Screen Wake Lock**, **Battery Status**, Service Workers / PWA.
6. Réseau mobile : Wi-Fi vs 4G, coût des données, intermittence.
7. Mesurer sur appareil réel : temps d'un pas d'entraînement, consommation, température.
8. Entraînement embarqué (*on-device training*) vs inférence embarquée.

**Livrable :** benchmark du CNN JavaScript du M5 sur 3 smartphones différents (temps/lot, batterie consommée).

---

## M12 — Méthodologie de recherche (transversal)

1. Lire un article : méthode des trois passes (Keshav) ; fiche de lecture type (problème, contribution, hypothèses, expériences, limites).
2. Distinguer simulation et expérimentation réelle ; reproduire un résultat.
3. Concevoir une expérience : variables, ligne de base (*baseline*), métriques, répétitions.
4. Rédiger en LaTeX/BibTeX ; citer correctement ; éviter le plagiat.
5. Positionner une contribution (matrice comparative de l'état de l'art).

---

## Correspondance modules → articles déverrouillés

| Après le module | Articles de `Articles_Bibliographie/` lisibles sans concept inconnu |
| :--- | :--- |
| M5 + M6 | Ignatov 2018 (AI Benchmark) |
| M8 | Ben-Nun & Hoefler 2019 ; Threadgill 2024 (survey) |
| M9 | McMahan 2017 (FedAvg) ; Zhao 2018 (Non-IID) ; Li 2020 (FedProx) ; Karimireddy 2020 (SCAFFOLD) ; Bonawitz 2019 ; Kairouz 2021 ; Mathur 2021 (Flower) |
| M10 | Aji & Heafield 2017 ; Lin 2018 (DGC) ; Stich 2018 ; Karimireddy 2019 (Error Feedback) |
| M7 + M8 | Anderson 2019 (BOINC) ; Lavoie 2018 ; Atre 2021 ; Diskin 2021 (DeDLOC) ; Ryabinin 2023 (SWARM) |
| M11 | Zhu 2022 ; Das 2022 ; Li 2023 (Memory Wall) ; Yang 2023 ; Lin 2022 (256KB) ; THOR 2025 ; Na 2021 ; Rama 2024 |
| M9 + M11 | Lian 2021 (WebFed) ; Maurer 2025 (InFL-UX) ; Alemari 2026 (AdFL) |

---

## Évaluation de fin de formation

- **Contrôle conceptuel :** expliquer oralement, sans support, FedAvg, la rétropropagation d'une convolution, le Non-IID et Top-$k$ avec *error feedback*.
- **Projet intégrateur :** mini-plateforme « 1 serveur Python + 3 clients navigateur » entraînant un CNN sur MNIST par FedAvg avec Top-$k$, tolérante à la déconnexion d'un client.

---

## Ressources de référence (à détailler dans les modules)

- Goodfellow, Bengio, Courville — *Deep Learning* (MIT Press, 2016), chap. 2–9.
- Deisenroth, Faisal, Ong — *Mathematics for Machine Learning* (2020).
- Stanford **CS231n** (CNN pour la vision) — notes de cours et devoirs.
- Zhang et al. — *Dive into Deep Learning* (d2l.ai), chap. sur l'optimisation et le calcul distribué.
- Bottou, Curtis, Nocedal — *Optimization Methods for Large-Scale Machine Learning* (SIAM Review, 2018).

