# Ordre de Lecture Recommandé des 30 Articles (`Articles_Bibliographie`)

Ce parcours progressif en **6 étapes** est conçu pour vous permettre de maîtriser votre sujet du général au particulier, sans vous noyer dans les preuves mathématiques dès le départ.

---

## Étape 1 : Poser les Fondations et la Vue d'Ensemble (Articles 1 à 4)
*Objectif : Comprendre le paysage global de l'apprentissage distribué, du mobile et des CNNs.*

1. **[A Survey of Distributed Learning in Cloud, Mobile, and Edge Settings (Threadgill et al., 2024)](02_ML_et_Apprentissage_Federe_Smartphones_Web/2024_Survey_Distributed_Learning_Cloud_Mobile_Edge.pdf)**
   - *À retenir :* Vue d'ensemble très claire et récente (2024) qui situe l'apprentissage sur smartphones par rapport au Cloud et à l'Edge.
2. **[Demystifying Parallel and Distributed Deep Learning (Ben-Nun & Hoefler, 2019)](04_Apprentissage_CNN_Parallelisme_et_Compression/2019_BenNun_Hoefler_Demystifying_Parallel_Distributed_Deep_Learning_CSUR.pdf)**
   - *À retenir :* Lire les sections sur la différence entre *Parallélisme de Données*, *Parallélisme de Modèle* et *Pipeline* pour justifier le choix du parallélisme de données sur smartphones.
3. **[Communication-Efficient Learning of Deep Networks from Decentralized Data — FedAvg (McMahan et al., 2017)](02_ML_et_Apprentissage_Federe_Smartphones_Web/2017_McMahan_FedAvg_Communication_Efficient_Learning_Decentralized_Data.pdf)**
   - *À retenir :* L'article fondateur de l'apprentissage fédéré. Maîtriser l'Algorithme 1 (`FedAvg`) et les expériences sur les CNNs (MNIST/CIFAR-10).
4. **[Towards Federated Learning at Scale: System Design (Bonawitz et al., 2019)](02_ML_et_Apprentissage_Federe_Smartphones_Web/2019_Bonawitz_Towards_Federated_Learning_at_Scale_System_Design.pdf)**
   - *À retenir :* Comment une vraie flotte de smartphones s'organise autour d'un serveur coordinateur (sélection des appareils en charge, gestion des déconnexions/abandons).

---

## Étape 2 : Le Cœur de Votre Sujet — Entraîner des CNNs sur Smartphones (Articles 5 à 11)
*Objectif : Maîtriser les défis matériels (RAM, CPU/GPU, énergie, thermique) de la rétropropagation d'un CNN sur téléphone.*

5. **[Distributed Convolutional Neural Network Training on Mobile and Edge Clusters (Rama et al., 2024)](01_Apprentissage_Distribue_CNN_Smartphones/2024_Distributed_CNN_Training_on_Mobile_and_Edge_Clusters.pdf)**
   - *À retenir :* **Article central de votre sujet.** Montre comment entraîner un CNN de manière distribuée sur un groupe de terminaux mobiles contraints.
6. **[Scalable Smartphone Cluster for Deep Learning (Na et al., 2021)](01_Apprentissage_Distribue_CNN_Smartphones/2021_Scalable_Smartphone_Cluster_for_Deep_Learning.pdf)**
   - *À retenir :* Expériences concrètes sur un cluster de smartphones physiques entraînant ResNet et MobileNet.
7. **[On-device Training: A First Overview on Existing Systems (Zhu et al., 2022)](01_Apprentissage_Distribue_CNN_Smartphones/2022_On_Device_Training_Overview_Existing_Systems.pdf)**
   - *À retenir :* Panorama court et synthétique des systèmes existants pour entraîner un modèle directement sur smartphone.
8. **[Breaking On-device Training Memory Wall: A Systematic Survey (Li et al., 2023)](01_Apprentissage_Distribue_CNN_Smartphones/2023_Breaking_On_Device_Training_Memory_Wall_Survey.pdf)**
   - *À retenir :* Explique pourquoi la rétropropagation d'un CNN sature la mémoire RAM d'un smartphone (stockage des cartes d'activation intermédiaires).
9. **[Enabling On-Device Smartphone GPU based Training: Lessons Learned (Das et al., 2022)](01_Apprentissage_Distribue_CNN_Smartphones/2022_Enabling_On_Device_Smartphone_GPU_Training.pdf)**
   - *À retenir :* Montre les limites thermiques (*thermal throttling*) et le coût de transfert mémoire sur les puces mobiles.
10. **[THOR: A Generic Energy Estimation Approach for On-Device Training (Zhang et al., 2025)](01_Apprentissage_Distribue_CNN_Smartphones/2025_THOR_Energy_Estimation_On_Device_Training.pdf)**
    - *À retenir :* Analyse récente (2025) de la consommation de batterie lors de l'entraînement sur smartphone.
11. **[AI Benchmark: Running Deep Neural Networks on Android Smartphones (Ignatov et al., 2018)](01_Apprentissage_Distribue_CNN_Smartphones/2018_Ignatov_AI_Benchmark_Deep_Neural_Networks_Android_Smartphones.pdf)**
    - *À retenir :* Donne les ordres de grandeur de puissance des processeurs ARM de smartphones (entrée, milieu et haut de gamme).

---

## Étape 3 : Du Calcul Volontaire (PC/BOINC) au Calcul Volontaire Mobile (Articles 12 à 16)
*Objectif : Faire le pont avec la tradition du laboratoire HIPERDAS (VolunSys-UY1 / BOINC) et l'exécution sur appareils personnels.*

12. **[BOINC: A Platform for Volunteer Computing (Anderson, 2019)](03_Calcul_Distribue_et_Volontaire_Smartphones_PC/2019_Anderson_BOINC_Platform_for_Volunteer_Computing.pdf)**
    - *À retenir :* Les bases du calcul volontaire classique (ordonnancement, validation, tolérance au *churn*).
13. **[Personal Volunteer Computing (Lavoie et al., 2018)](03_Calcul_Distribue_et_Volontaire_Smartphones_PC/2018_Personal_Volunteer_Computing.pdf)**
    - *À retenir :* Comment passer du calcul volontaire lourd sur PC au calcul volontaire léger sur smartphones et navigateurs personnels.
14. **[Distributed Deep Learning Using Volunteer Computing-Like Paradigm (Atre et al., 2021)](03_Calcul_Distribue_et_Volontaire_Smartphones_PC/2021_Distributed_Deep_Learning_Volunteer_Computing_Paradigm.pdf)**
    - *À retenir :* Adapte la descente de gradient stochastique (SGD) aux nœuds bénévoles instables et asynchrones.
15. **[Distributed Deep Learning in Open Collaborations — DeDLOC (Diskin et al., 2021)](03_Calcul_Distribue_et_Volontaire_Smartphones_PC/2021_Diskin_DeDLOC_Distributed_Deep_Learning_Open_Collaborations_NeurIPS.pdf)**
    - *À retenir :* Comment entraîner collaborativement un réseau de neurones avec des volontaires qui se connectent et se déconnectent librement.
16. **[SWARM Parallelism: Training Large Models Can Be Surprisingly Communication-Efficient (Ryabinin et al., 2023)](03_Calcul_Distribue_et_Volontaire_Smartphones_PC/2023_Ryabinin_SWARM_Parallelism_Training_Poorly_Connected_Devices_ICML.pdf)**
    - *À retenir :* Routage dynamique et tolérance aux pannes sur des nœuds hétérogènes à faible bande passante.

---

## Étape 4 : Exécution Zéro-Installation dans le Navigateur Web (Articles 17 à 20)
*Objectif : Justifier votre implémentation `cnn.js` / PWA dans le bac à sable du navigateur mobile.*

17. **[WebFed: Cross-platform Federated Learning Framework Based on Web Browser (Lian et al., 2021)](02_ML_et_Apprentissage_Federe_Smartphones_Web/2021_WebFed_Cross_Platform_Federated_Learning_Web_Browser.pdf)**
    - *À retenir :* Premier framework montrant l'intérêt du navigateur web (JavaScript) pour éviter l'installation d'APK sur Android/iOS.
18. **[InFL-UX: A Toolkit for Web-Based Interactive Federated Learning (Maurer et al., 2025)](02_ML_et_Apprentissage_Federe_Smartphones_Web/2025_InFL_UX_Web_Based_Interactive_Federated_Learning.pdf)**
    - *À retenir :* Architecture moderne (2025) d'entraînement fédéré directement dans le navigateur web côté client.
19. **[AdFL: In-Browser Federated Learning (Alemari et al., 2026)](02_ML_et_Apprentissage_Federe_Smartphones_Web/2026_AdFL_In_Browser_Federated_Learning.pdf)**
    - *À retenir :* Validation très récente (2026) de la faisabilité et de la sécurité du bac à sable navigateur pour l'apprentissage fédéré.
20. **[On-device Federated Learning with Flower (Mathur et al., 2021)](02_ML_et_Apprentissage_Federe_Smartphones_Web/2021_Mathur_On_Device_Federated_Learning_with_Flower.pdf)**
    - *À retenir :* Permet de comparer votre approche Web sans installation avec les approches natives basées sur des clients lourds.

---

## Étape 5 : Hétérogénéité Statistique (Non-IID) et Régularisation Mathématique (Articles 21 à 25)
*Objectif : Maîtriser les équations de convergence lorsque les smartphones ont des données déséquilibrées et des vitesses différentes.*

21. **[Federated Learning with Non-IID Data (Zhao et al., 2018)](02_ML_et_Apprentissage_Federe_Smartphones_Web/2018_Zhao_Federated_Learning_with_Non_IID_Data.pdf)**
    - *À retenir :* Explique mathématiquement la *dérive des poids* (*weight divergence*) d'un CNN quand chaque téléphone ne possède que certaines classes d'images.
22. **[Federated Optimization in Heterogeneous Networks — FedProx (Li et al., 2020)](02_ML_et_Apprentissage_Federe_Smartphones_Web/2020_Li_FedProx_Federated_Optimization_Heterogeneous_Networks.pdf)**
    - *À retenir :* Le terme proximal $\frac{\mu}{2}\|w - w_t\|^2$ qui stabilise les données Non-IID et accepte les mises à jour partielles des téléphones lents.
23. **[SCAFFOLD: Stochastic Controlled Averaging for Federated Learning (Karimireddy et al., 2020)](02_ML_et_Apprentissage_Federe_Smartphones_Web/2020_Karimireddy_SCAFFOLD_Stochastic_Controlled_Averaging_FL.pdf)**
    - *À retenir :* Correction du *Client Drift* par variables de contrôle (et pourquoi son coût réseau double par rapport à FedAvg/FedProx).
24. **[Advances and Open Problems in Federated Learning (Kairouz et al., 2021)](02_ML_et_Apprentissage_Federe_Smartphones_Web/2021_Kairouz_Advances_and_Open_Problems_in_Federated_Learning.pdf)**
    - *À retenir :* À utiliser comme encyclopédie de référence (ne pas lire en entier : consulter les sections 3 sur le Non-IID et 4 sur la compression).
25. **[Efficient On-device Training via Gradient Filtering (Yang et al., 2023)](01_Apprentissage_Distribue_CNN_Smartphones/2023_Efficient_On_Device_Training_Gradient_Filtering.pdf)**
    - *À retenir :* Optimisation du calcul des gradients des couches convolutives.

---

## Étape 6 : Compression Réseau (Top-$k$) et Optimisation Mémoire Extrême (Articles 26 à 30)
*Objectif : Justifier la réduction de bande passante (-63 % via Top-$k$ + Error Feedback) sur les réseaux mobiles.*

26. **[Sparse Communication for Distributed Gradient Descent (Aji & Heafield, 2017)](04_Apprentissage_CNN_Parallelisme_et_Compression/2017_Aji_Heafield_Sparse_Communication_Distributed_Gradient_Descent_TopK.pdf)**
    - *À retenir :* Article très court (6 pages) et très accessible qui explique comment ne transmettre que les $k$ plus grands gradients (Top-$k$).
27. **[Deep Gradient Compression (Lin et al., 2018)](04_Apprentissage_CNN_Parallelisme_et_Compression/2018_Lin_Deep_Gradient_Compression_ICLR.pdf)**
    - *À retenir :* Application de la sparsification de gradients spécifiquement aux CNNs avec accumulation locale du résidu.
28. **[Sparsified SGD with Memory (Stich et al., 2018)](04_Apprentissage_CNN_Parallelisme_et_Compression/2018_Stich_Sparsified_SGD_with_Memory_TopK_NeurIPS.pdf)**
    - *À retenir :* La preuve mathématique que l'opérateur Top-$k$ avec mémoire locale converge au même rythme que le SGD complet.
29. **[Error Feedback Fixes SignSGD and other Gradient Compression Schemes (Karimireddy et al., 2019)](04_Apprentissage_CNN_Parallelisme_et_Compression/2019_Karimireddy_Error_Feedback_Fixes_Gradient_Compression_NeurIPS.pdf)**
    - *À retenir :* Démontre pourquoi l'accumulateur d'erreur $e_{t+1} = e_t + \Delta w_t - \text{Top}_k(e_t + \Delta w_t)$ est indispensable pour ne pas perdre en précision.
30. **[On-Device Training Under 256KB Memory (Lin et al., 2022)](01_Apprentissage_Distribue_CNN_Smartphones/2022_Lin_On_Device_Training_Under_256KB_Memory_NeurIPS.pdf)**
    - *À retenir :* Pour ouvrir vos perspectives de conclusion : comment pousser l'entraînement de CNNs sur des appareils encore plus contraints grâce à la mise à jour parcimonieuse des couches.

