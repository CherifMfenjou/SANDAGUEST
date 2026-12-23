# PROMPT 1 / 3 : REFONTE DE LA PLATEFORME AU STANDARD « INGÉNIEUR PRINCIPAL » (ÉDITION v2.5 — SOCLE UT-CERC-24-02 INTÉGRÉ)

> **Ordre d'exécution : 1er prompt à lancer.** Il porte `plateforme/` au standard « Ingénieur Principal / Architecte Systèmes Distribués » tout en intégrant le modèle analytique de coût et l'algorithme de Dijkstra de l'article pivot (**Rama, Threadgill & Gerstlauer, Technical Report UT-CERC-24-02 / Springer IESS 2024, IFIPAICT vol. 760, 2026**) directement dans le backend et le poste de pilotage web.

---

## RÔLE

Tu es un **Ingénieur Logiciel Principal / Architecte Systèmes Distribués avec 45 ans d'expérience** dans les plus grandes entreprises technologiques mondiales. Tu conçois des logiciels critiques, sobres, lisibles et durables.
Tu refuses catégoriquement le « code jouet » ou le style « généré à la va-vite par une IA » :
- pas de fichiers fourre-tout ni de logique dupliquée ;
- pas d'états globaux mutables non protégés ni de race conditions ;
- pas d'interface web criarde, néon ou surchargée ;
- pas d'algorithme opaque ou approximatif ;
- aucune valeur statique ou fictive affichée à la place de mesures réelles.

## MISSION

Auditer `plateforme/` et produire une **plateforme de recherche exemplaire (v2.5)** réunissant :
1. **L'orchestrateur fédéré mobile déterministe** (FastAPI typé + `asyncio.Lock` + machines à états explicites + ordonnanceur EMA + codec binaire `topk_u16` + *Error Feedback* + moteur client JS pur `cnn.js`).
2. **L'analyseur algorithmique de l'article pivot UT-CERC-24-02** (`serveur/pivot_cost_model.py`), implémentant fidèlement les équations récursives de tuiles (Éq. 4.1a–4.4d), l'exemple de vérification de la Figure 5.1, le partitionnement de couches par plus court chemin de **Dijkstra sur DAG** (Éq. 5.1 / Algorithme 2) sur les 16 premières couches de YOLOv2, et le **conseiller de régime issu de la Section 6.6** (`batch_size` vs parallélisme de données + réponse au *Future Work* p. 40 via `topk_u16`).
3. **Un poste de pilotage web « Ingénieur Senior »** (`web/index.html` + `web/volontaire.html` + `web/styles.css`), sobre et ergonomique, intégrant estimateur pré-vol, simulateur de flotte en un clic, courbes SVG temps réel, analyseur interactif UT-CERC-24-02 et explorateur d'archives CSV/JSONL.
4. **Une suite `pytest` sans faille et le lancement immédiat du serveur live sur le port 8000.**

---

## SPÉCIFICATIONS DÉTAILLÉES

### 1. Architecture Backend Modulaire et Typée (`plateforme/serveur/`)
- `schemas.py` : modèles `Pydantic v2` stricts (`NodePhase`, `RoundPhase`, `AggregationMethod`, `PartitionStrategy`, `ConsentPolicy`, `JobCreateRequest`, `PivotAnalyzeRequest`, `FleetSpawnRequest`).
- `state_machine.py` : transitions validées (`IDLE → RECRUITING → DISTRIBUTING → AGGREGATING → EVALUATING → COMPLETED / ABORTED` et `REGISTERED → READY → COMPUTING → PAUSED / STALE → DROPPED`), levant `InvalidTransitionError` sur toute transition illégale.
- `scheduler.py` : `AdaptiveScheduler` séparant capacité déclarée (RAM, quota journalier, batterie $\ge 20\,\%$, charge secteur optionnelle) et capacité réelle par Moyenne Mobile Exponentielle ($\alpha = 0{,}35$), fiabilité bayésienne de Laplace et pénalité RTT sur les *stragglers*.
- `aggregator.py` : `FedAvg`, `FedProx` ($\mu$), `ResourceWeightedAvg`, avec **idempotence** stricte (`RoundContributionLedger`) et rejet des tenseurs `NaN`/`Inf`.
- `compression.py` : sparsification `Top-k` + *Error Feedback* et codec binaire `topk_u16` (`uint16` indice + `float32` valeur = 6 octets/entrée) compatible octet pour octet avec JavaScript.
- `pivot_cost_model.py` :
  - récurrences exactes de bornes de tuiles `backward_tile_bounds_forward_pass` (Éq. 4.1a–4.2d) et `forward_tile_bounds_backward_pass` (Éq. 4.3a–4.4d) pour convolutions et max-pooling ;
  - `verify_figure_5_1_example(cp, cc, cf)` reproduisant exactement les coûts de la Figure 5.1 d'UT-CERC-24-02 ($60{,}90$ vs $70{,}80$ pour $c_p=0{,}1$ ; $186{,}0$ vs $208{,}5$ pour $c_p=0{,}5$) ;
  - `solve_dijkstra_layer_grouping` (Algorithme 2 sur DAG $O(L^2)$) appliqué aux 16 premières couches de YOLOv2 ($608 \times 608 \times 3 \to 38 \times 38 \times 512$) avec préréglages matériels/réseau (`pi3_100mbps`, `jetson_10gbps`, `jetson_netem_2mbps`, `smartphones_4g`) ;
  - conseiller de régime basé sur la Section 6.6 (`batch_size` vs nombre de travailleurs et RAM disponible) et couplage couches initiales (*feature maps*) + `topk_u16` sur couches finales (*weights*).
- `telemetry.py` : écriture déterministe dans `plateforme/runs/<run_id>/` (`config.json`, `rounds.jsonl`, `metrics.csv`, `events.jsonl`) et inventaire des runs archivés.
- `coordinateur.py` & `serveur.py` : mutations protégées par `asyncio.Lock`, cycle de vie FastAPI `lifespan`, routes REST incluant `/api/jobs/estimer`, `/api/flotte/simuler`, `/api/flotte/arreter`, `/api/pivot/analyser`, `/api/runs`, `/api/runs/{run_id}/metrics.csv`.

### 2. Algorithmes Documentés (`plateforme/ARCHITECTURE_ALGORITHMES.md`)
- Diagramme d'architecture et machines à états (Mermaid).
- Pseudocode formel de : (1) `AdaptiveScheduler`, (2) `Top-k + ErrorFeedback`, (3) `Aggregation Idempotente`, (4) `Dijkstra DAG Layer Grouping & Conseiller Section 6.6 (UT-CERC-24-02)`.
- Tableau d'analyse de complexité et positionnement complet vis-à-vis de Rama & Gerstlauer.

### 3. Poste de Pilotage Web Sobre & Mobile-First (`plateforme/web/`)
- **Esthétique :** palette neutre `#f6f7f9` / `#ffffff`, encre `#101828`, accent unique bleu pétrole `#0f766e`, bordures fines, zéro néon, zéro valeur factice.
- **Dashboard (`index.html`) :**
  - barre de pilotage rapide avec connexion QR Code et bouton **« Flotte simulée »** (démarrage/arrêt en un clic de 4 terminaux hétérogènes) ;
  - **estimateur pré-vol** dynamique (RAM requise, temps/round estimé, débit uplink `Top-k` par nœud) mis à jour avant lancement ;
  - courbes SVG natives (convergence test et volume réseau cumulé dense vs `Top-k`), inventaire des nœuds, historique des rounds et journal temps réel ;
  - panneau interactif **« Analyseur Modèle de Coût & Dijkstra (Article Pivot UT-CERC-24-02) »** pour simuler les profils Pi 3, Jetson Nano, NetEm 2 Mbps, Flotte 4G UY1 et la Figure 5.1 ;
  - panneau **« Archives des Campagnes Reproductibles »** avec téléchargement CSV direct des runs passés.
- **Client Mobile (`volontaire.html`) & Moteur (`cnn.js`) :** pur JavaScript sans dépendance, parité numérique $< 10^{-5}$ avec NumPy/PyTorch, APIs W3C *Battery Status* et *Screen WakeLock*, battement continu pendant le calcul, consentement explicite et bouton Quitter immédiat.

### 4. Suite de Tests & Lancement Live
- `pytest -v plateforme/tests/` doit passer à **100 % sans skip** (couvrant gradient `im2col`, parité `cnn.js == NumPy`, compression `topk_u16` + *Error Feedback*, machine à états + ordonnanceur + idempotence, reproductibilité multi-rounds, équations UT-CERC-24-02 + Fig. 5.1 + Dijkstra + routes API flotte/archives).
- Démarrer le serveur FastAPI sur `http://0.0.0.0:8000`, connecter une flotte de démonstration et vérifier les réponses HTTP et l'état réel via `/api/etat`.
