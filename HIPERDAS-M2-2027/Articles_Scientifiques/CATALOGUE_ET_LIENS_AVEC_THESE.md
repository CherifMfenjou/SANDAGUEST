# Catalogue des 25 Articles Scientifiques Téléchargés

Ce dossier regroupe **25 articles scientifiques de référence et récents (jusqu'à 2025–2026)** téléchargés en texte intégral (PDF) et classés selon les **4 axes de votre thème de recherche Master 2 HIPERDAS** (*Apprentissage distribué de CNNs sur un réseau de smartphones volontaires*).

---

## Axe 1 : Apprentissage Distribué et Fédéré de CNNs sur Réseau de Téléphones & Edge (`01_CNN_Distribue_Smartphones/`)

1. **[2024_Distributed_CNN_Training_Mobile_Edge_Clusters.pdf](./01_CNN_Distribue_Smartphones/2024_Distributed_CNN_Training_Mobile_Edge_Clusters.pdf)**
   - **Titre :** *Distributed Convolutional Neural Network Training on Mobile and Edge Clusters* — Pranav Rama, Madison Threadgill, Andreas Gerstlauer (Springer, *IFIP AICT* vol. 760, IESS 2024, pp. 61–73, 2026, [DOI: 10.1007/978-3-032-07102-6_6](https://link.springer.com/chapter/10.1007/978-3-032-07102-6_6) ; prépublication `arXiv:2409.09083`, 2024)
   - **Apport pour votre mémoire :** Étudie directement l'entraînement distribué coopératif des couches convolutives (propagation avant et rétropropagation) sur des clusters d'appareils mobiles contraints en mémoire RAM, sans dépendre de serveurs GPU cloud coûteux.

2. **[2025_FedConv_Learning_on_Model_Heterogeneous_Federated_Clients_CNN.pdf](./01_CNN_Distribue_Smartphones/2025_FedConv_Learning_on_Model_Heterogeneous_Federated_Clients_CNN.pdf)**
   - **Titre :** *FedConv: A Learning-on-Model Paradigm for Heterogeneous Federated Clients* (MobiSys / arXiv:2502.20639, 2025)
   - **Apport pour votre mémoire :** Propose un paradigme basé sur des sous-modèles convolutifs adaptés aux ressources très hétérogènes des smartphones (CPU/RAM variables) tout en préservant l'agrégation globale du CNN sur le coordinateur.

3. **[2024_Distributed_Federated_Learning_CNN_MRI_Detection.pdf](./01_CNN_Distribue_Smartphones/2024_Distributed_Federated_Learning_CNN_MRI_Detection.pdf)**
   - **Titre :** *Distributed Federated Learning-Based Deep Learning Model for Privacy MRI Brain Tumor Detection* (arXiv:2404.10026, 2024)
   - **Apport pour votre mémoire :** Évalue concrètement l'entraînement distribué de CNNs (ResNet, EfficientNet) avec `FedAvg` sous contraintes de confidentialité et de distribution décentralisée des données médicales (similaire à votre cas d'usage paludisme / imagerie médicale au Cameroun).

4. **[2021_Scalable_Smartphone_Cluster_for_Deep_Learning_ResNet_MobileNet.pdf](./01_CNN_Distribue_Smartphones/2021_Scalable_Smartphone_Cluster_for_Deep_Learning_ResNet_MobileNet.pdf)**
   - **Titre :** *Scalable Smartphone Cluster for Deep Learning* (Na et al., arXiv:2110.12172, 2021)
   - **Apport pour votre mémoire :** Démontre expérimentalement qu'un cluster de smartphones interconnectés peut remplacer des GPU de datacenters (NVIDIA P100/V100) pour entraîner collaborativement des CNNs comme ResNet-50 et MobileNet, avec analyse énergétique et thermique.

5. **[2022_PICO_Pipeline_Inference_Versatile_CNNs_Diverse_Mobile_Devices.pdf](./01_CNN_Distribue_Smartphones/2022_PICO_Pipeline_Inference_Versatile_CNNs_Diverse_Mobile_Devices.pdf)**
   - **Titre :** *PICO: Pipeline Inference Framework for Versatile CNNs on Diverse Mobile Devices* (Yang et al., arXiv:2206.08662, 2022)
   - **Apport pour votre mémoire :** Analyse le découpage en pipeline de réseaux convolutifs sur une flotte de terminaux mobiles hétérogènes reliés en réseau local sans fil.

---

## Axe 2 : Machine Learning sur un Réseau de Téléphones & dans le Navigateur Web (`02_ML_Reseau_Telephones_et_Web/`)

6. **[2026_Freshness_Weighted_Gossip_Decentralised_Learning_Client_Outages.pdf](./02_ML_Reseau_Telephones_et_Web/2026_Freshness_Weighted_Gossip_Decentralised_Learning_Client_Outages.pdf)**
   - **Titre :** *Discount Yourself: Self-inclusive Freshness-weighted Gossip for Decentralised Learning under Client Outages* (Wang et al., arXiv:2610.28545, 2026)
   - **Apport pour votre mémoire :** Article très récent traitant de la tolérance aux pannes et aux déconnexions fréquentes (*client outages / churn rate*) lors de l'apprentissage distribué sur appareils mobiles instables.

7. **[2026_Lightweight_Federated_Learning_Resilient_to_Dropouts.pdf](./02_ML_Reseau_Telephones_et_Web/2026_Lightweight_Federated_Learning_Resilient_to_Dropouts.pdf)**
   - **Titre :** *Information-Theoretically Secure Aggregation for Lightweight Federated Learning: Resilient to Dropouts and Adversaries* (Joo et al., arXiv:2607.20890, 2026)
   - **Apport pour votre mémoire :** Propose un protocole d'agrégation léger et résilient aux abandons (*dropouts*) de téléphones en cours de round.

8. **[2025_Ringleader_ASGD_Asynchronous_SGD_Data_Heterogeneity.pdf](./02_ML_Reseau_Telephones_et_Web/2025_Ringleader_ASGD_Asynchronous_SGD_Data_Heterogeneity.pdf)**
   - **Titre :** *Ringleader ASGD: The First Asynchronous SGD with Optimal Time Complexity under Data Heterogeneity* (Maranjyan & Richtárik, arXiv:2509.22860, 2025)
   - **Apport pour votre mémoire :** Résout théoriquement le problème des *stragglers* (smartphones lents qui retardent le round synchrone) sous données Non-IID.

9. **[2025_FedSAUC_Communication_Efficient_Federated_Learning_Edge.pdf](./02_ML_Reseau_Telephones_et_Web/2025_FedSAUC_Communication_Efficient_Federated_Learning_Edge.pdf)**
   - **Titre :** *FedSAUC: A Similarity-Aware Update Control for Communication-Efficient Federated Learning in Edge Computing* (Lee et al., arXiv:2504.04867, 2025)
   - **Apport pour votre mémoire :** Réduit drastiquement le volume de communication montante entre terminaux mobiles et serveur en filtrant les mises à jour redondantes.

10. **[2024_On_Device_Federated_Learning_in_Smartphones.pdf](./02_ML_Reseau_Telephones_et_Web/2024_On_Device_Federated_Learning_in_Smartphones.pdf)**
    - **Titre :** *On-device Federated Learning in Smartphones for Detecting Depression from Reddit Posts* (arXiv:2410.13709, 2024)
    - **Apport pour votre mémoire :** Mesure l'impact réel de l'entraînement embarqué sur smartphones (consommation CPU, mémoire, batterie et temps par époque).

11. **[2021_WebFed_Cross_Platform_Federated_Learning_Web_Browser.pdf](./02_ML_Reseau_Telephones_et_Web/2021_WebFed_Cross_Platform_Federated_Learning_Web_Browser.pdf)**
    - **Titre :** *WebFed: Cross-platform Federated Learning Framework Based on Web Browser with Local Differential Privacy* (arXiv:2110.11646, 2021)
    - **Apport pour votre mémoire :** **Incontournable pour votre architecture !** Justifie exactement votre choix d'exécuter l'apprentissage fédéré directement dans le navigateur web (zéro installation, compatibilité multi-OS Android/iOS, bac à sable sécurisé).

12. **[2019_Bonawitz_Towards_Federated_Learning_at_Scale_System_Design_Smartphones.pdf](./02_ML_Reseau_Telephones_et_Web/2019_Bonawitz_Towards_Federated_Learning_at_Scale_System_Design_Smartphones.pdf)**
    - **Titre :** *Towards Federated Learning at Scale: System Design* (Bonawitz et al., SysML 2019, arXiv:1902.01046)
    - **Apport pour votre mémoire :** L'article fondateur de Google décrivant l'architecture système d'apprentissage fédéré sur des millions de smartphones (gestion de la charge sur secteur, Wi-Fi non facturé, sélection des participants et tolérance aux déconnexions).

---

## Axe 3 : Calcul Distribué & Calcul Volontaire sur Téléphones / Navigateurs (`03_Calcul_Distribue_Volontaire_Mobile/`)

13. **[2022_Web_Based_Volunteer_Distributed_Computing_Urgent_Workloads.pdf](./03_Calcul_Distribue_Volontaire_Mobile/2022_Web_Based_Volunteer_Distributed_Computing_Urgent_Workloads.pdf)**
    - **Titre :** *Web-based volunteer distributed computing for handling time-critical urgent workloads* (Brown & Newby, arXiv:2212.13981, 2022)
    - **Apport pour votre mémoire :** Démontre comment mobiliser instantanément des volontaires via une simple URL web (WebAssembly / JS) pour du calcul scientifique distribué sur téléphones et PC sans installer BOINC.

14. **[2021_DeDLOC_Distributed_Deep_Learning_in_Open_Collaborations_Volunteer.pdf](./03_Calcul_Distribue_Volontaire_Mobile/2021_DeDLOC_Distributed_Deep_Learning_in_Open_Collaborations_Volunteer.pdf)**
    - **Titre :** *Distributed Deep Learning in Open Collaborations (DeDLOC)* (Diskin et al., NeurIPS 2021, arXiv:2106.10207)
    - **Apport pour votre mémoire :** Combine calcul volontaire (*Volunteer Computing*) et entraînement collaboratif de réseaux de neurones profonds avec tolérance dynamique au départ/arrivée des volontaires.

15. **[2021_VC_ASGD_Distributed_Deep_Learning_Volunteer_Computing_Paradigm.pdf](./03_Calcul_Distribue_Volontaire_Mobile/2021_VC_ASGD_Distributed_Deep_Learning_Volunteer_Computing_Paradigm.pdf)**
    - **Titre :** *Distributed Deep Learning Using Volunteer Computing-Like Paradigm* (Atre et al., arXiv:2103.08894, 2021)
    - **Apport pour votre mémoire :** Propose l'algorithme `VC-ASGD` pour entraîner des CNNs sur des nœuds volontaires instables à faible bande passante.

16. **[2019_Genet_Scalable_Overlay_Personal_Volunteer_Computing_WebRTC.pdf](./03_Calcul_Distribue_Volontaire_Mobile/2019_Genet_Scalable_Overlay_Personal_Volunteer_Computing_WebRTC.pdf)**
    - **Titre :** *Genet: A Quickly Scalable Fat-Tree Overlay for Personal Volunteer Computing using WebRTC* (Lavoie, Hendren, Desprez, arXiv:1904.11402, 2019)
    - **Apport pour votre mémoire :** Étudie le passage à l'échelle des réseaux de calcul volontaire sur navigateurs mobiles et WebRTC.

17. **[2018_Personal_Volunteer_Computing_Smartphones_Browsers.pdf](./03_Calcul_Distribue_Volontaire_Mobile/2018_Personal_Volunteer_Computing_Smartphones_Browsers.pdf)**
    - **Titre :** *Personal Volunteer Computing* (Lavoie & Hendren, arXiv:1804.01482, 2018)
    - **Apport pour votre mémoire :** Formalise le concept de « Calcul Volontaire Personnel / Communautaire » utilisant les smartphones et ordinateurs déjà possédés localement (idéal pour justifier l'approche dans les universités africaines comme l'UY1).

18. **[2018_Pando_Personal_Volunteer_Computing_in_Browsers.pdf](./03_Calcul_Distribue_Volontaire_Mobile/2018_Pando_Personal_Volunteer_Computing_in_Browsers.pdf)**
    - **Titre :** *Pando: Personal Volunteer Computing in Browsers* (Lavoie, Hendren, Desprez, arXiv:1803.08426, 2018)
    - **Apport pour votre mémoire :** Présente un système complet de distribution de tâches de calcul sur une flotte de smartphones et d'ordinateurs via navigateur web.

---

## Axe 4 : Apprentissage des CNNs Embarqués, Compression Top-$k$ et Fondements Théoriques (`04_Fondements_CNN_Embarque_et_Optimisation/`)

19. **[2022_Lin_On_Device_Training_Under_256KB_Memory_Tiny_Training_Engine.pdf](./04_Fondements_CNN_Embarque_et_Optimisation/2022_Lin_On_Device_Training_Under_256KB_Memory_Tiny_Training_Engine.pdf)**
    - **Titre :** *On-Device Training Under 256KB Memory* (Lin et al., NeurIPS 2022, MIT Han Lab, arXiv:2206.15472)
    - **Apport pour votre mémoire :** Explique comment réduire l'empreinte mémoire de la rétropropagation d'un CNN (mises à jour parcimonieuses des couches et des tenseurs) sur des processeurs embarqués très limités.

20. **[2020_Cai_TinyTL_Efficient_On_Device_Learning_CNN.pdf](./04_Fondements_CNN_Embarque_et_Optimisation/2020_Cai_TinyTL_Efficient_On_Device_Learning_CNN.pdf)**
    - **Titre :** *TinyTL: Reduce Activations, Not Trainable Parameters for Efficient On-Device Learning* (Cai et al., NeurIPS 2020, arXiv:2007.11622)
    - **Apport pour votre mémoire :** Démontre mathématiquement que le goulot mémoire de l'entraînement d'un CNN sur téléphone vient des cartes d'activation intermédiaires ($a^{(l)}$) et non des poids ($W^{(l)}$).

21. **[2019_Deng_Deep_Learning_on_Mobile_Devices_A_Review.pdf](./04_Fondements_CNN_Embarque_et_Optimisation/2019_Deng_Deep_Learning_on_Mobile_Devices_A_Review.pdf)**
    - **Titre :** *Deep Learning on Mobile Devices: A Review* (Deng, arXiv:1904.09274, 2019)
    - **Apport pour votre mémoire :** Revue complète des architectures CNN mobiles (MobileNet, ShuffleNet, SqueezeNet), de la quantification et du calcul sur SoC ARM.

22. **[2017_McMahan_FedAvg_Communication_Efficient_Learning_Decentralized_Data.pdf](./04_Fondements_CNN_Embarque_et_Optimisation/2017_McMahan_FedAvg_Communication_Efficient_Learning_Decentralized_Data.pdf)**
    - **Titre :** *Communication-Efficient Learning of Deep Networks from Decentralized Data (FedAvg)* (McMahan et al., AISTATS 2017, arXiv:1602.05629)
    - **Apport pour votre mémoire :** L'article fondateur de l'algorithme `FedAvg` utilisé au cœur de votre serveur d'agrégation.

23. **[2020_Li_FedProx_Federated_Optimization_in_Heterogeneous_Networks.pdf](./04_Fondements_CNN_Embarque_et_Optimisation/2020_Li_FedProx_Federated_Optimization_in_Heterogeneous_Networks.pdf)**
    - **Titre :** *Federated Optimization in Heterogeneous Networks (FedProx)* (Li et al., MLSys 2020, arXiv:1812.06127)
    - **Apport pour votre mémoire :** L'article fondateur du terme proximal $\frac{\mu}{2}\|w - w^t\|^2$ qui stabilise l'entraînement des CNNs lorsque les téléphones ont des données Non-IID et des vitesses de calcul différentes.

24. **[2020_Karimireddy_SCAFFOLD_Stochastic_Controlled_Averaging_FL.pdf](./04_Fondements_CNN_Embarque_et_Optimisation/2020_Karimireddy_SCAFFOLD_Stochastic_Controlled_Averaging_FL.pdf)**
    - **Titre :** *SCAFFOLD: Stochastic Controlled Averaging for Federated Learning* (Karimireddy et al., ICML 2020, arXiv:1910.06378)
    - **Apport pour votre mémoire :** Corrige la dérive des clients (*client drift*) lors de l'entraînement distribué sur distributions très hétérogènes.

25. **[2018_Stich_Sparsified_SGD_with_Memory_TopK.pdf](./04_Fondements_CNN_Embarque_et_Optimisation/2018_Stich_Sparsified_SGD_with_Memory_TopK.pdf)**
    - **Titre :** *Sparsified SGD with Memory* (Stich, Cordonnier, Jaggi, NeurIPS 2018, arXiv:1809.07599)
    - **Apport pour votre mémoire :** L'article de référence prouvant la convergence de la compression **Top-$k$ avec mémoire d'erreur résiduelle** (*Error Feedback*), exactement celle implémentée dans votre plateforme !
