# Architecture Logicielle & Algorithmes — Plateforme HIPERDAS Mobile (v2.5)

Ce document décrit formellement l'architecture logicielle, les machines à états, les algorithmes centraux, leur complexité et l'intégration du modèle analytique de l'article pivot de **Rama & Gerstlauer (UT-CERC-24-02, 2024 / Springer IFIPAICT vol. 760, 2026)**.

---

## 1. Architecture Modulaire

La plateforme sépare strictement la couche transport HTTP, la machine à états, l'ordonnancement, l'agrégation, la compression et la persistance scientifique :

```mermaid
flowchart LR
    subgraph Clients["Flotte de Smartphones Volontaires (Web PWA / Simulateur)"]
        UI["volontaire.html\nConsentement + APIs W3C"]
        CNN["cnn.js (Pur JS)\nForward / Backward + FedProx"]
        EF["ErrorFeedbackBuffer\nTop-k + Encodage topk_u16"]
        UI --> CNN --> EF
    end

    subgraph Serveur["Coordinateur Léger FastAPI (asyncio.Lock)"]
        API["serveur.py\nAPI REST + Lifespan"]
        SM["state_machine.py\nTransitions validées"]
        SCH["scheduler.py\nEMA + Score Straggler"]
        AGG["aggregator.py\nFedAvg / FedProx / Idempotence"]
        COMP["compression.py\nDécodage topk_u16"]
        TEL["telemetry.py\nruns/<run_id>/ CSV & JSONL"]
        API --> SM
        API --> SCH
        API --> COMP --> AGG --> TEL
    end

    subgraph Dash["Supervision"]
        IDX["index.html + styles.css\nCourbes SVG + Export CSV"]
    end

    EF -->|"POST /resultat (topk_u16)"| API
    API -->|"POST /battement (tâche unique)"| UI
    API -->|"GET /api/etat & /metrics.csv"| IDX
```

---

## 2. Machines à États Explicites (`state_machine.py`)

### 2.1 Cycle de vie d'un Round (`RoundPhase`)

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> RECRUITING : creer_job()
    RECRUITING --> DISTRIBUTING : >= 1 nœud éligible sélectionné
    DISTRIBUTING --> AGGREGATING : toutes tâches terminées ou abandonnées (et >= 1 ok)
    DISTRIBUTING --> RECRUITING : 0 contribution reçue (relance)
    AGGREGATING --> EVALUATING : snapshot immuable envoyé à l'exécuteur
    EVALUATING --> RECRUITING : round < R (round suivant)
    EVALUATING --> COMPLETED : round == R
    RECRUITING --> ABORTED : arreter()
    DISTRIBUTING --> ABORTED : arreter()
    COMPLETED --> [*]
    ABORTED --> [*]
```

### 2.2 Cycle de vie d'un Nœud Volontaire (`NodePhase`)

```mermaid
stateDiagram-v2
    [*] --> REGISTERED
    REGISTERED --> READY : 1er battement + benchmark
    READY --> COMPUTING : tâche assignée
    COMPUTING --> READY : résultat accepté ou échéance
    READY --> PAUSED : pause volontaire
    PAUSED --> READY : reprise
    READY --> STALE : silence > 10 s
    COMPUTING --> STALE : silence > 10 s (tâche perdue & réaffectée)
    STALE --> READY : retour en ligne
    READY --> DROPPED : quitter()
    COMPUTING --> DROPPED : quitter()
    PAUSED --> DROPPED : quitter()
```

---

## 3. Pseudocode Formel des Algorithmes Centraux

### Algorithme 1 : Ordonnanceur Adaptatif Conscient de la Capacité Réelle (`scheduler.py`)

Inspiré de Salem et al. (2023), il sépare la **capacité déclarée** (consentement) de la **capacité réelle** mesurée par Moyenne Mobile Exponentielle ($\alpha = 0{,}35$).

```text
Entrées : Ensemble des nœuds N, cible k, besoin mémoire B_mo
Sortie  : Sous-ensemble ordonné S_t (|S_t| <= k)

1. E ← ∅
2. Pour chaque nœud i ∈ N :
     Vérifier les gardes de consentement :
       - phase(i) == READY et tache_id(i) == None
       - vitesse_effective(i) > 0
       - s_calcul_jour(i) < 60 * minutes_jour(i)
       - si en_charge_seulement(i) alors en_charge(i) == True
       - si batterie(i) != None et non en_charge(i) alors 100 * batterie(i) >= max(20, batterie_min(i))
       - ram_mo(i) >= B_mo
     Si toutes les gardes passent : E ← E ∪ {i}
3. Si E == ∅ : retourner ∅
4. v_max ← max_{i ∈ E} vitesse_effective(i)
5. rtt_med ← médiane({rtt_ms(i) | i ∈ E})
6. Pour chaque i ∈ E :
     fiab(i)  ← (ok(i) + 1) / (ok(i) + fail(i) + 2)              // Lissage de Laplace
     f_bat(i) ← 1 si (en_charge(i) ou batterie(i) == None) sinon 0.5 + 0.5 * batterie(i)
     ratio(i) ← rtt_ms(i) / max(rtt_med, 10)
     f_net(i) ← 1 si ratio(i) <= 1.5 sinon max(0.4, 1 / ratio(i)) // Pénalité straggler
     score(i) ← (vitesse_effective(i) / v_max) * efficacite_ema(i) * fiab(i) * f_bat(i) * f_net(i)
7. Retourner les k premiers éléments de E triés par (-score(i), id(i))
```

Mise à jour EMA après succès sur le nœud $i$ (avec $\Delta t_{\text{calc}}$ temps calcul, $\Delta t_{\text{tot}}$ temps total) :
- $v_{\text{obs}} = n_i / \Delta t_{\text{calc}}$, $\text{eff}_{\text{obs}} = \min(1, \Delta t_{\text{calc}} / \Delta t_{\text{tot}})$
- $v_{\text{ema}} \leftarrow \alpha v_{\text{obs}} + (1 - \alpha) v_{\text{ema}}$
- $\text{eff}_{\text{ema}} \leftarrow \alpha \text{eff}_{\text{obs}} + (1 - \alpha) \text{eff}_{\text{ema}}$

---

### Algorithme 2 : Sparsification Top-$k$ avec Mémoire Résiduelle (`compression.py` / `cnn.js`)

```text
État local par client i : résidu e_i ∈ R^d initialisé à 0
Entrées : poids globaux w_t, poids locaux w_{t+1}^i, taux de conservation ρ ∈ (0, 1]

1. Δw ← w_{t+1}^i - w_t
2. u  ← Δw + e_i                           // Accumulation du résidu précédent
3. k  ← max(1, min(d, floor(ρ * d)))
4. I  ← indices des k plus grandes valeurs de |u| (triés par indice croissant)
5. v  ← u[I]
6. e_i ← u ; e_i[I] ← 0                    // Conservation exacte de la masse omise
7. Encoder (I en uint16, v en float32) -> 6 * k octets
8. Côté serveur : reconstruire Δw_hat[I] ← v (0 ailleurs), puis w_hat^i ← w_t + Δw_hat
```

**Invariant de conservation de masse :** pour toute suite de rounds $0, \dots, T-1$, $\sum_{t=0}^{T-1} \widehat{\Delta w}_t + e_T = \sum_{t=0}^{T-1} \Delta w_t$.

---

### Algorithme 4 : Groupement Optimal par Dijkstra & Conseiller Section 6.6 (`pivot_cost_model.py`)

Implémentation directe du rapport technique **UT-CERC-24-02** (Rama, Threadgill & Gerstlauer) sur les 16 premières couches de YOLOv2 ($608 \times 608 \times 3 \to 38 \times 38 \times 512$) et vérification exacte de la Figure 5.1 :

```text
Entrées : Couches l ∈ [1, L], grille M × N, coûts unitaires (c_p, c_c, c_f), batch_size, RAM_budget
Sortie  : Profil optimal de groupes G* et recommandation de régime (Section 6.6)

1. Construire le DAG G(V = {0..L}, E) :
   Pour tout segment (s, e) avec 0 <= s < e <= L :
     a. Propager les coordonnées rectangulaires de tuile de e vers s (Éq. 4.1a-4.2d)
     b. Calculer le coût de calcul P_{(s,e)} = Σ_{l=s}^{e-1} c_p * (w'_l * h'_l * D_l * K_l^2 * D_{l+1} / S_l^2)
     c. Calculer le coût de frontière C_{(s,e)} = c_c * D_s * (w'_s * h'_s - w_s * h_s)
     d. Pondérer l'arête (s -> e) par W(s,e) = P_{(s,e)} + C_{(s,e)} + c_f
2. G* ← DijkstraShortestPath(G, source=0, cible=L)     // Complexité O(L^2 log L)
3. Si RAM_sans_tiling > RAM_budget ou batch_size < (M * N) :
     Recommander : Tiling spatial (couches initiales) + Top-k (poids finaux, Future Work p. 40)
   Sinon :
     Recommander : Parallélisme de données fédéré + Top-k (Section 6.6 : vitesse identique sans halos)
```

---

### Algorithme 3 : Agrégation Fédérée Idempotente et Tolérante aux Pannes (`aggregator.py`)

```text
Entrées : Contributions validées C_t = {(tache_id, w_k, n_k, fiab_k)}, stratégie M
Invariant : Chaque tache_id ne peut être enregistré qu'une seule fois (ensemble accepted_task_ids) ;
            les mises à jour périmées (round != round_courant) ou non finies (NaN/Inf) sont rejetées.

1. Si M == RESOURCE_WEIGHTED :
     α_k ← n_k * max(fiab_k, 0.1)
   Sinon (FEDAVG ou FEDPROX, où FedProx ajoute +μ(w - w_t) au gradient local) :
     α_k ← n_k
2. w_{t+1} ← Σ_{k ∈ C_t} (α_k / Σ_j α_j) * w_k      (accumulé en float64, converti en float32)
```

---

## 4. Analyse de Complexité

Soit $d = 11\,738$ paramètres (`46 952` octets en `float32`), $N$ nœuds inscrits, $K = |S_t|$ participants par round, $n_i$ échantillons locaux, $E$ époques :

| Composant | Complexité Temps | Complexité Mémoire | Volume Réseau / Nœud / Round |
| :--- | :--- | :--- | :--- |
| Ordonnanceur (`scheduler.py`) | $O(N \log N)$ | $O(N)$ | — |
| Entraînement local (`cnn.js`) | $O(E \cdot n_i \cdot (C \cdot H_c^2 \cdot K_f^2 + F \cdot N_{\text{cls}}))$ | $O(d + C \cdot H_c^2) \approx 0{,}1\text{ Mo}$ (+ ~25 Mo moteur JS) | Descente : $4d + 785 n_i$ octets |
| Compression Top-$k$ (`compression.py`) | $O(d)$ moyen (`argpartition`) | $O(d)$ (buffer résidu `46,9 Ko`) | Montée : $6 \lfloor \rho d \rfloor$ octets (`17,6 Ko` à $\rho=0{,}25$, soit **-62,5 %** vs `46,9 Ko`) |
| Agrégation (`aggregator.py`) | $O(K \cdot d)$ | $O(d)$ | — |

---

## 5. Positionnement face à Rama & Gerstlauer (UT-CERC-24-02 / Springer 2026)

| Dimension | Rama & Gerstlauer (UT-CERC-24-02) | Plateforme HIPERDAS Mobile (v2.0) |
| :--- | :--- | :--- |
| **Type de parallélisme** | Parallélisme intra-échantillon : *tiling* spatial $M \times N$ + *fusing* + *layer grouping* (Dijkstra) | Parallélisme de données fédéré (`FedAvg` / `FedProx` / `ResourceWeighted`) |
| **Couches ciblées** | 16 premières couches de YOLOv2 (dominées par les *feature maps*) | Réseau CNN complet (convolutions + dense) |
| **Infrastructure** | Cluster dédié et stable (6 Raspberry Pi 3 / 2 Jetson Nano, Ethernet 100 Mbps–10 Gbps, C/Darknet) | Flotte ouverte de smartphones grand public (Chrome/Safari, Wi-Fi/4G, JS pur sans installation) |
| **Tolérance au churn** | Aucune (perte d'une tuile = blocage du calcul de l'image) | Native : heartbeat, timeout, réaffectation de part, agrégation partielle idempotente |
| **Hétérogénéité Non-IID** | Non traitée (échantillons distribués par un gateway central) | Traitée : `FedProx` ($\mu$), partitions `Non-IID Shards` et `Dirichlet(α)` |
| **Compression & Énergie** | Pas de compression de gradients ; pas de contraintes batterie | `Top-k` + *Error Feedback* (-62,5 % à -85 % uplink), consentement batterie $\ge 20\,\%$ & WakeLock |
| **Zone d'efficacité** | Optimal pour `batch_size = 1` sur nœuds à très faible RAM ; rejoint par le parallélisme de données dès `batch_size >= cœurs` (Section 6.6) | Optimal pour l'entraînement collaboratif par mini-lots sur terminaux volontaires intermittents |

