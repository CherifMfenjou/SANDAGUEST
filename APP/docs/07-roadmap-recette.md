# Chapitre 7 — Feuille de route, planning prévisionnel et critères de recette

## 7.1 Principes de conduite du projet

| Réf | Principe | Conséquence pratique |
|---|---|---|
| CP-01 | **Livraison par lots utilisables**, pas par couches techniques | Chaque lot est mis en production réelle et apporte une valeur immédiate. Aucun « grand soir » de bascule totale. |
| CP-02 | **Alignement impératif sur le calendrier scolaire** | La caisse doit être opérationnelle **avant** les pré-inscriptions de juin ; les bulletins **avant** la fin de la première séquence. Un retard sur ces jalons décale le projet d'une année entière. |
| CP-03 | **Le module de caisse est le lot le plus critique** | Il manipule de l'argent réel, sans droit à l'erreur ni à la reprise. Il reçoit la charge de test la plus élevée. |
| CP-04 | **Double saisie transitoire assumée** | Pendant le premier mois d'exploitation de la caisse, le carnet à souche papier est maintenu en parallèle et rapproché quotidiennement. Coût accepté contre la sécurité. |
| CP-05 | **Un référent applicatif interne formé dès le lot 1** | Il participe à la recette de chaque lot : il apprend en testant, ce qui supprime la formation finale « en bloc » et fait remonter les écarts tôt. |
| CP-06 | **Aucun lot n'est réputé livré sans sa recette signée** | Le procès-verbal de recette conditionne le paiement du jalon correspondant. |
| CP-07 | **Les fonctions innovantes ne sont développées qu'après stabilisation du socle** | Une fonction intelligente sur des données incomplètes produit des conclusions fausses (chapitre 4 §4.0). |

---

## 7.2 Découpage en lots

### 7.2.1 Vue synthétique

| Lot | Intitulé | Contenu principal | Effort | Durée | Dépendances |
|---|---|---|---|---|---|
| **L0** | Cadrage et socle technique | Architecture, socle de projets, base et migrations, RBAC, audit, chaînage, sauvegardes, coquille Desktop, impression | 45 j·h | 4 sem | — |
| **L1** | Paramétrage et référentiel élève | Module 0 complet, Module 1 (élèves, tuteurs, inscriptions, dossiers, mutations, dotation uniformes) | 55 j·h | 5 sem | L0 |
| **L2** | Caisse et facturation | Module 2 complet : grille des frais, échéanciers, encaissement, reçus thermiques, contre-passation, arrêté, impayés | 70 j·h | 6 sem | L1 |
| **L3** | Évaluation et bulletins | Module 3 : séquences, notes, moteur de calcul, rangs, mentions, verrouillage, bulletins PDF + QR, conseils de classe | 80 j·h | 7 sem | L1 |
| **L4** | Collecte tri-mode | Mode A (classeurs scellés), Mode B (hotspot + PWA de saisie), Mode C (kiosque), émargement | 60 j·h | 5 sem | L3 |
| **L5** | Quotas horaires et paie | Module 4 : affectations, emploi du temps (éditeur + conflits), séances, émargement, cycle de paie, fiches, livre de paie | 75 j·h | 6 sem | L1, L4 |
| **L6** | Discipline et assiduité | Module 5 complet + report automatique sur bulletin | 30 j·h | 3 sem | L1, L3 |
| **L7** | Cloud, PWA et notifications | API de synchronisation, agent, miroir, PWA Promoteur, PWA Parents, SMS/WhatsApp, vérification QR en ligne | 85 j·h | 7 sem | L2, L3 |
| **L8** | Fonctions à valeur ajoutée P1 | IN-01, IN-02, IN-03, IN-04, IN-05, IN-10 | 50 j·h | 4 sem | L2, L3, L6 |
| **L9** | Durcissement, recette et déploiement | Tests de charge et d'injection de panne, audit de sécurité, documentation, formation, reprise de données, mise en production | 55 j·h | 5 sem | tous |
| | **Total** | | **605 j·h** | **≈ 10 mois** | |

> **Effort hors lots** : gestion de projet, animation des ateliers et recette côté prestataire, estimés à **15 % de l'effort de développement**, soit environ 90 j·h supplémentaires. Total projet ≈ **695 j·h**.

### 7.2.2 Équipe recommandée

| Profil | Charge | Rôle |
|---|---|---|
| Architecte / développeur senior | 60 % sur toute la durée | Noyau métier, caisse, calculs de bulletins et de paie, cryptographie, synchronisation. Garant des principes P1 à P5. |
| Développeur back-end | 100 % | Modules fonctionnels, API locale, imports/exports, états et impressions |
| Développeur front-end | 80 % à partir de L1 | Écrans Desktop partagés, PWA de saisie, PWA Promoteur et Parents |
| Testeur / recetteur fonctionnel | 40 % à partir de L2 | Cahier de recette, jeux de données, tests de non-régression |
| Consultant métier ERP scolaire | 20 % | Ateliers avec la direction, conformité MINESEC, conduite du changement |
| **Référent applicatif interne (client)** | 20 % à partir de L1 | Recette utilisateur, relais de formation, collecte des remontées terrain |

> **Configuration minimale viable** si le budget l'impose : 1 développeur senior polyvalent à temps plein + 1 développeur, avec un allongement à **14–16 mois**. Il est déconseillé de descendre en dessous : le module de caisse ne doit jamais être développé et relu par la même et unique personne (EN-QUAL-07).

---

## 7.3 Planning prévisionnel

### 7.3.1 Séquencement et alignement scolaire

Le planning est exprimé en mois relatifs (`M1` = démarrage). La colonne d'alignement indique l'échéance scolaire que chaque lot doit impérativement précéder.

```
        M1    M2    M3    M4    M5    M6    M7    M8    M9   M10   M11   M12
L0  ████████
L1        ████████████
L2              ████████████████
L3                    ████████████████████
L4                                ████████████
L5                                      ████████████████
L6                                ████████
L7                          ████████████████████
L8                                            ████████████
L9                                                    ████████████████
        │           │              │              │           │
      Atelier    Jalon J1       Jalon J2       Jalon J3    Jalon J4
      cadrage   Inscriptions     Bulletins       Paie      Réception
                 + Caisse       + Collecte                 définitive
```

| Jalon | Fin de | Contenu mis en production | Alignement scolaire impératif |
|---|---|---|---|
| **J1** | M5 | Paramétrage, référentiel élève, inscriptions, dotation uniformes, caisse complète | **Avant la campagne de pré-inscription** (juin) — c'est le jalon le plus contraint du projet |
| **J2** | M8 | Évaluation, bulletins, collecte tri-mode, discipline et assiduité | **Avant la clôture de la séquence 1** (fin octobre) |
| **J3** | M10 | Quotas horaires, paie, PWA Promoteur et Parents, notifications | **Avant la première paie de l'année scolaire** (fin septembre / octobre) |
| **J4** | M12 | Fonctions à valeur ajoutée P1, durcissement, réception définitive | Avant la clôture du premier trimestre |

> **Recommandation de calage** : démarrer le projet en **janvier**, ce qui place J1 en mai-juin (pré-inscriptions), J2 en septembre-octobre (première séquence) et J3 avant la première paie. Un démarrage en juin ou juillet est le pire calage possible : il fait tomber la mise en service du module de caisse en pleine rentrée, période où l'établissement n'a aucune marge d'absorption d'un incident.

### 7.3.2 Détail du contenu par lot

#### L0 — Cadrage et socle technique (45 j·h)

| Activité | Livrable |
|---|---|
| Ateliers de cadrage avec le promoteur, le principal, le censeur et l'économe | Compte rendu d'atelier, validation du CdCFT, paramétrage réel collecté (PR-09) |
| Mise en place des projets, de l'intégration continue, du test d'architecture | Dépôt de code opérationnel, pipeline de build |
| Base de données : schéma, migrations, chiffrement, configuration WAL | `schema.sql` appliqué, migrations versionnées |
| RBAC : permissions, rôles, portées, séparation des tâches | Matrice RBAC implémentée et testée |
| Piste d'audit chaînée et contrôleur d'intégrité | Journal opérationnel, contrôles automatiques au démarrage |
| Compteurs de séries transactionnels | Allocation sans collision, test de concurrence |
| Coquille Desktop, navigation, raccourcis, palette de commandes | Application démarrant, authentification fonctionnelle |
| Service d'impression : ESC/POS et PDF vectoriel | Impression d'un motif de test thermique et d'un PDF A4 |
| Sauvegardes locales et vérification de restaurabilité | Sauvegarde automatique opérationnelle |

#### L1 — Paramétrage et référentiel élève (55 j·h)

Module 0 (RG-000 à RG-009) et Module 1 (RG-100 à RG-138) intégralement, y compris détection de doublons, réinscription en masse, mutations, campagne de dotation avec rang atomique, stock d'uniformes, impression des fiches d'inscription, cartes scolaires et bons de dotation.

#### L2 — Caisse et facturation (70 j·h)

Module 2 (RG-200 à RG-244) intégralement. **Charge de test renforcée** : concurrence sur les compteurs, immuabilité, chaînage, imputation automatique, contre-passation avec séparation des tâches, arrêté avec écart, contrôles de continuité, et tests d'injection de panne sur la transaction d'encaissement.

#### L3 — Évaluation et bulletins (80 j·h)

Module 3 (RG-300 à RG-348). Le **moteur de calcul** (moyennes, domaines, rangs avec ex æquo, mentions, statistiques, recalcul en cascade) est développé en premier et entièrement couvert par des tests unitaires avec des jeux de données de référence validés à la main par le censeur. La maquette du bulletin est validée sur impression papier réelle avant d'être figée.

#### L4 — Collecte tri-mode (60 j·h)

Mode A (génération scellée, contrôles RG-IMP-01 à 09, rapport pré-import, bordereaux), Mode B (pilotage du point d'accès Windows, serveur local, PWA de saisie avec cache offline, concurrence, journal de session), Mode C (kiosque, récépissé de saisie), et l'émargement dans les trois modes.

#### L5 — Quotas horaires et paie (75 j·h)

Module 4 (RG-400 à RG-432). L'**éditeur manuel d'emploi du temps avec détection de conflits** est inclus (il est prérequis aux séances et à l'émargement) ; le solveur automatique IN-06 est **hors périmètre V1**. Le moteur de paie est paramétrable (aucun taux codé en dur) et sa validation par le comptable est un prérequis de recette.

#### L6 — Discipline et assiduité (30 j·h)

Module 5 (RG-500 à RG-518), saisie rapide de l'appel, justifications, dossier disciplinaire, report automatique du bilan sur le bulletin.

#### L7 — Cloud, PWA et notifications (85 j·h)

API de synchronisation idempotente avec reprise au point d'arrêt, agent local, miroir PostgreSQL, matrice d'autorité et de résolution de conflits, PWA Promoteur (indicateurs et validations à distance), PWA Parents, passerelles SMS et WhatsApp avec file et plafond de coût, service de vérification QR en ligne.

#### L8 — Fonctions à valeur ajoutée P1 (50 j·h)

IN-01 (score d'impayé), IN-02 (projection de trésorerie et simulateur), IN-03 (détection d'anomalies de notes), IN-04 (alerte de décrochage), IN-05 (contrôleur d'intégrité et sceau quotidien — partiellement livré en L0, complété ici), IN-10 (réplique et poste de secours).

#### L9 — Durcissement, recette et déploiement (55 j·h)

| Activité | Livrable |
|---|---|
| Tests de charge et de volumétrie (3 000 élèves, 10 années simulées) | Rapport de performance vs cibles `EN-PERF-xx` |
| Tests d'injection de panne (RT-13) : 200 coupures simulées | Rapport de résilience, 0 corruption |
| Audit de sécurité interne selon la grille RS-01 à RS-14 | Rapport d'audit et plan de correction |
| **Reprise des données existantes** : élèves, historiques de paiement, personnel | Rapport de reprise avec rapprochement contradictoire |
| Documentation : manuels par rôle, procédures d'exploitation affichables | Jeu de manuels imprimés + aide en ligne `F1` |
| Formation : 2 jours direction, 2 jours caisse et secrétariat, 1 jour censeur, 1 demi-journée par groupe d'enseignants | Feuilles de présence, évaluation des acquis |
| Mise en production, accompagnement sur site | Procès-verbal de mise en service |
| Exercices de restauration et de promotion du poste de secours | Procès-verbaux d'exercice |

---

## 7.4 Reprise des données existantes

La reprise est systématiquement sous-estimée et constitue une cause majeure d'échec de mise en service. Elle fait l'objet d'un traitement spécifique.

| Réf | Donnée à reprendre | Source probable | Méthode | Criticité |
|---|---|---|---|---|
| RP-01 | Élèves inscrits et leurs tuteurs | Registres papier, fichiers Excel du secrétariat | Import via `templates/import_preinscription_modele.csv` + saisie de complément | **Bloquant** |
| RP-02 | Soldes de scolarité à la date de bascule | Carnets à souche, cahier de caisse | **Report manuel du solde d'ouverture par élève**, contresigné par l'économe et le principal | **Bloquant et sensible** |
| RP-03 | Personnel, contrats et taux | Dossiers papier | Saisie assistée | **Bloquant** |
| RP-04 | Notes de l'année en cours (si bascule en cours d'année) | Fiches des enseignants | Import Mode A | Fort |
| RP-05 | Historique des années antérieures | Archives papier | **Non repris** : conservé en archive papier, avec saisie à la demande d'une attestation | Faible |

| Réf | Règle de reprise |
|---|---|
| RG-RP-01 | Les soldes d'ouverture sont saisis comme une **facturation initiale** avec la mention `SOLDE_REPRIS`, jamais comme des encaissements fictifs. La distinction est essentielle pour ne pas polluer les statistiques de recette. |
| RG-RP-02 | La reprise des soldes fait l'objet d'un **rapprochement contradictoire** : un état est imprimé depuis le système, comparé aux carnets à souche, signé par l'économe et le principal, et archivé. Aucun écart n'est laissé non expliqué. |
| RG-RP-03 | La bascule est précédée d'une **répétition à blanc** sur un jeu de 30 élèves, afin de mesurer le temps réel de saisie et de détecter les cas non prévus. |
| RG-RP-04 | Le point de bascule est daté et figé. Toutes les opérations postérieures passent exclusivement par le système ; le carnet papier est maintenu un mois en parallèle (CP-04) puis clôturé formellement. |

---

## 7.5 Stratégie de test

### 7.5.1 Niveaux de test

| Niveau | Périmètre | Responsable | Critère de sortie |
|---|---|---|---|
| **Unitaire** | Règles `RG-xxx`, calculs de moyennes, rangs, paie, imputation | Développeur | ≥ 90 % de couverture du noyau, au moins un test par règle |
| **Intégration** | Transactions, triggers, outbox, imports Mode A, compteurs sous concurrence | Développeur | 100 % des contraintes `CI-xx` couvertes |
| **Injection de panne** | Coupure de courant, imprimante absente, clé retirée, disque saturé, réseau coupé en pleine synchronisation | Développeur senior | 0 corruption, 0 transaction partielle sur 200 essais |
| **Performance** | Cibles `EN-PERF-xx` sur jeu volumétrique | Testeur | Toutes les cibles atteintes sur la machine de référence |
| **Sécurité** | Grille `RS-01` à `RS-14`, tests d'autorisation par cas d'usage, isolation du Mode B | Développeur senior | Aucune faille critique ou majeure ouverte |
| **Bout en bout** | Parcours complets Mode B et PWA (Playwright) | Testeur | Tous les parcours critiques verts |
| **Recette utilisateur (UAT)** | Cahier de recette `CT-xxx` joué par les utilisateurs réels | Référent applicatif + utilisateurs clés | Tous les cas bloquants et majeurs conformes |
| **Recette en conditions réelles** | Une journée de rentrée simulée, une journée de saisie de notes simulée | Direction | Objectifs de productivité atteints |

### 7.5.2 Jeux de données de test

| Jeu | Contenu | Usage |
|---|---|---|
| **JD-1 — Nominal** | 5 classes, 250 élèves, 12 matières, 20 agents, 1 séquence complète | Recette fonctionnelle courante |
| **JD-2 — Volumétrique** | 40 classes, 3 000 élèves, 10 années historisées, 700 000 notes | Tests de performance et de volumétrie |
| **JD-3 — Cas tordus** | Homonymes parfaits, jumeaux (même nom, même date de naissance), élève muté trois fois, élève sans aucune note, classe à 95 élèves, fratrie de 5, tuteur de 2 élèves dans la même classe, élève arrivé la veille du verrouillage, matière non évaluée, ex æquo multiples au 1ᵉʳ rang, remise à 100 %, versement excédentaire, contre-passation d'une contre-passation | **Le jeu le plus important** : c'est celui qui révèle les défauts de conception |
| **JD-4 — Formation** | Données fictives réalistes et complètes | Mode formation (RG-606) |

> Le jeu JD-3 est construit **avant** le développement des modules concernés et enrichi à chaque anomalie découverte en production. Toute anomalie corrigée donne lieu à l'ajout d'un cas dans JD-3, ce qui interdit sa réapparition.

### 7.5.3 Extrait du cahier de recette

Le cahier complet compte environ 320 cas. Voici les cas bloquants les plus structurants, un par exigence critique.

| Réf | Cas de test | Résultat attendu | Sévérité |
|---|---|---|---|
| CT-001 | Démarrer l'application, se connecter et réaliser un encaissement complet **avec la carte réseau désactivée** | Opération intégralement réalisée, reçu imprimé, aucun message d'erreur réseau | **Bloquant** |
| CT-002 | Encaisser 25 000 FCFA puis couper l'alimentation du PC pendant l'enregistrement (10 essais) | À chaque redémarrage : soit l'écriture et le reçu existent, soit rien n'existe. Jamais d'état intermédiaire. Base non corrompue. | **Bloquant** |
| CT-003 | Tenter de modifier le montant d'un reçu enregistré par l'interface, puis par un outil SQL externe | Interface : aucune fonction disponible. Outil externe : base chiffrée inaccessible ; si accès forcé, rupture de chaîne détectée au démarrage suivant | **Bloquant** |
| CT-004 | Émettre 500 reçus consécutifs, dont 30 en concurrence depuis deux fenêtres | Numérotation strictement séquentielle, aucun doublon, aucun trou | **Bloquant** |
| CT-005 | Contre-passer un reçu en étant à la fois son auteur et le seul validateur connecté | Refus explicite avec mention de la règle RG-SOD-01 | **Bloquant** |
| CT-RBAC-01 | Rejouer, sur le jeu d'habilitations livré puis après chaque extension de la matrice, la requête de croisement `role_permission` × `regle_sod` | Zéro ligne retournée : aucun rôle ne cumule les deux permissions d'un couple incompatible. Test automatisé, exécuté à chaque build | **Bloquant** |
| CT-006 | Éteindre l'imprimante thermique puis encaisser | Encaissement enregistré, reçu mis en file, impression automatique au rallumage, aucune double écriture | **Bloquant** |
| CT-007 | Calculer les bulletins d'une classe de 80 élèves comportant 3 ex æquo au 2ᵉ rang, 1 élève sans aucune note et 1 matière non évaluée | Rangs `2ᵉ ex` ×3 puis `5ᵉ`, élève sans note marqué `NON CLASSE`, matière exclue de la moyenne avec mention au bulletin | **Bloquant** |
| CT-008 | Comparer les moyennes et rangs calculés par le système à un calcul manuel du censeur sur 20 élèves de 12 matières | Concordance **exacte** sur les 20 élèves, moyennes et rangs | **Bloquant** |
| CT-009 | Saisir `24` sur un barème de 20 en Mode A, Mode B et Mode C | Refus dans les trois canaux, avec message identique et sans perte de la saisie en cours | **Bloquant** |
| CT-010 | Importer deux fois le même classeur Mode A | Second import refusé avec date, heure et auteur du premier import | **Bloquant** |
| CT-011 | Modifier les matricules d'un classeur Mode A puis l'importer | Rejet total pour sceau invalide | **Bloquant** |
| CT-012 | Corriger une note après verrouillage, puis réimprimer les bulletins de la classe | Déverrouillage motivé par un tiers, recalcul en cascade de toute la classe, nouvelle édition marquée `ÉDITION N°2 — RECTIFICATIF`, ancienne version toujours archivée | **Bloquant** |
| CT-013 | Ouvrir le hotspot, connecter 15 appareils et saisir simultanément dans 15 fiches différentes | Aucune perte, aucune inversion de note, temps de réponse ≤ 400 ms au 95ᵉ centile | **Bloquant** |
| CT-014 | Depuis un appareil connecté au hotspot, tenter d'atteindre une route de caisse ou d'administration | Refus au niveau du pipeline d'autorisation, tentative journalisée | **Bloquant** |
| CT-015 | Calculer une paie de 30 agents dont 18 vacataires, comparer au calcul du comptable | Concordance exacte du brut, des retenues, du net et des charges patronales | **Bloquant** |
| CT-016 | Déclarer 46 heures, en faire viser 44 par le censeur, puis calculer la paie | 44 heures payées, récapitulatif signé détaillant les 2 séances écartées et leur motif | **Bloquant** |
| CT-017 | Tenter de valider une paie que l'on a soi-même calculée | Refus explicite (RG-SOD-02) | **Bloquant** |
| CT-018 | Atteindre le rang 51 d'une campagne de dotation de quota 50, puis annuler l'inscription du bénéficiaire de rang 12 | 51ᵉ en liste d'attente position 1, puis promu automatiquement bénéficiaire, événement journalisé et notification en file | **Bloquant** |
| CT-019 | Deux inscriptions atteignant l'éligibilité à la dotation dans la même seconde | Deux rangs distincts et ordonnés, aucun ex æquo | **Bloquant** |
| CT-020 | Scanner le QR Code d'un bulletin authentique, puis d'un bulletin dont la moyenne a été retouchée | « Document authentique » avec les données ; puis « les données ne correspondent pas » | **Bloquant** |
| CT-021 | Vérifier un QR Code de reçu **sans aucune connexion Internet** | Vérification locale par signature, verdict identique à la vérification en ligne | **Bloquant** |
| CT-022 | Produire 2 000 événements hors ligne, puis brancher une connexion limitée à 200 kbit/s et la couper à 70 % de la synchronisation | Reprise au dernier événement acquitté, aucun doublon côté Cloud, achèvement en moins de 3 min cumulées | **Bloquant** |
| CT-023 | Enregistrer une absence pour deux enfants d'un même tuteur le même jour | **Un seul** message consolidé mis en file pour ce tuteur | Majeur |
| CT-024 | Justifier une absence après édition du bulletin | Compteurs recalculés, bulletin marqué à rééditer | Majeur |
| CT-025 | Depuis la PWA Parents, tenter d'accéder aux données d'un élève tiers en modifiant l'identifiant dans l'adresse | Refus, tentative journalisée, aucune donnée exposée | **Bloquant** |
| CT-026 | Restaurer une sauvegarde de la veille sur un poste de test, puis vérifier l'intégrité et le chaînage | Restauration réussie, chaîne intègre, rapport listant les écritures postérieures au point de restauration | **Bloquant** |
| CT-027 | Promouvoir le poste de secours en Nœud Maître et émettre 10 reçus | Reçus émis avec le préfixe de site `B`, aucune collision avec la série `A` | **Bloquant** |
| CT-028 | Muter un élève de la 5ᵉ A vers la 5ᵉ B au milieu de la séquence 3, puis éditer son bulletin | Toutes les notes conservées, classe d'arrivée mentionnée, rang calculé dans la classe d'arrivée, note de bas de bulletin signalant la mutation | Majeur |
| CT-029 | Placer un 73ᵉ élève dans une classe de capacité indicative 60 | Affectation acceptée sans blocage, indicateur de surcharge affiché | **Bloquant** (principe P4) |
| CT-030 | Modifier le coefficient d'une matière avec effet en séquence 3, puis réimprimer un bulletin de séquence 1 | PDF identique à l'original archivé, ancien coefficient appliqué | Majeur |
| CT-031 | Soumettre une fiche où toute la classe a la même note | Avertissement fort produit par le détecteur d'anomalies, visa du censeur requis avant verrouillage | Majeur |
| CT-032 | Encaisser 20 fois de suite au clavier seul, sans souris, et chronométrer | ≤ 20 s par opération en moyenne, reçu imprimé inclus | Majeur |
| CT-033 | Pointer une classe de 60 élèves (4 absents, 2 retards) et chronométrer | ≤ 60 s, 6 enregistrements créés, notifications regroupées en file | Majeur |
| CT-034 | Lancer « Recalculer tout » sur une année complète de JD-2 | Achèvement en moins de 5 min, résultats identiques aux valeurs précédentes | Majeur |
| CT-035 | Provoquer une erreur technique (disque saturé) pendant une opération | Message en langage métier avec action corrective proposée, aucune trace technique affichée | Majeur |

### 7.5.4 Grille de sévérité des anomalies

| Sévérité | Définition | Délai de correction | Effet sur la recette |
|---|---|---|---|
| **Bloquante** | Perte ou altération de données, erreur de calcul financier ou de moyenne, faille de sécurité, impossibilité d'exécuter un acte de gestion | 48 h | **Recette refusée** |
| **Majeure** | Fonction dégradée avec contournement possible, non-respect d'une cible de performance, ergonomie très pénalisante | 5 jours ouvrés | Recette prononcée **sous réserve**, avec plan de correction daté |
| **Mineure** | Défaut d'affichage, libellé, confort | Prochaine livraison | Sans effet, consignée dans le registre |

---

## 7.6 Critères de recette

### 7.6.1 Critères par lot

| Lot | Critères de recette (tous obligatoires) |
|---|---|
| **L0** | Application démarre et s'authentifie hors ligne · RBAC opérationnel avec les 11 rôles et les règles de séparation des tâches · piste d'audit chaînée et vérifiée · compteurs sans collision sous concurrence · sauvegarde automatique et restauration testée · impression thermique et PDF fonctionnelles sur le matériel du client · `CT-003`, `CT-026` conformes |
| **L1** | Inscription complète en ≤ 5 min chronométrées par un utilisateur réel · matricule unique et immuable · détection de doublons opérationnelle sur JD-3 · réinscription en masse d'une classe · dotation avec rang atomique · `CT-018`, `CT-019`, `CT-029` conformes |
| **L2** | **Aucune suppression ni modification d'écriture possible par aucun chemin** · numérotation sans trou sur 500 reçus dont 30 concurrents · contre-passation avec séparation des tâches · arrêté de caisse avec écart justifié · chaînage vérifié · `CT-001` à `CT-006`, `CT-032` conformes · rapprochement d'un mois de double saisie sans écart inexpliqué |
| **L3** | **Concordance exacte avec le calcul manuel du censeur sur 20 élèves × 12 matières** · gestion correcte des ex æquo, des non-classés et des matières non évaluées · bulletin conforme à la maquette validée, imprimé et accepté par la direction · QR vérifiable en ligne et hors ligne · recalcul en cascade après déverrouillage · `CT-007` à `CT-012`, `CT-020`, `CT-021`, `CT-030` conformes |
| **L4** | Les trois modes appliquent des règles de validation **identiques** · anti-double import · rejet de sceau altéré · 15 appareils simultanés sans perte · isolation du Mode B vérifiée · `CT-009`, `CT-010`, `CT-011`, `CT-013`, `CT-014` conformes |
| **L5** | **Concordance exacte avec le calcul du comptable sur un cycle de 30 agents** · paramètres de paie contresignés par le comptable (PR-10) · heures payées = heures visées · cycle validé non modifiable · séparation des tâches respectée · `CT-015`, `CT-016`, `CT-017` conformes |
| **L6** | Appel d'une classe de 60 en ≤ 60 s · bilan d'assiduité et de discipline reporté automatiquement et exactement sur le bulletin · justification a posteriori recalculant les compteurs · `CT-023`, `CT-024`, `CT-033` conformes |
| **L7** | Synchronisation idempotente avec reprise au point d'arrêt · aucun doublon après coupure · PWA Promoteur affichant des indicateurs concordants avec le Desktop · PWA Parents cloisonnée · notifications non perdues hors ligne et plafond de coût respecté · `CT-022`, `CT-025` conformes |
| **L8** | Score d'impayé explicable avec affichage des contributions · détecteurs d'anomalies de notes opérationnels sur JD-3 · alerte de décrochage produisant entre 10 et 15 % d'élèves en alerte (calibration) · sceau quotidien produit et transmis · poste de secours promu avec succès · `CT-027`, `CT-031` conformes |
| **L9** | Toutes les cibles `EN-PERF-xx` atteintes · **0 corruption sur 200 coupures simulées** · aucune faille critique ou majeure ouverte · reprise des données rapprochée et signée · personnel formé avec évaluation des acquis · procès-verbaux d'exercice de restauration et de promotion du poste de secours · `CT-034`, `CT-035` conformes |

### 7.6.2 Critères de réception définitive

La réception définitive est prononcée si et seulement si **l'ensemble** des conditions suivantes est satisfait :

1. Les 10 lots sont réceptionnés, chacun par un procès-verbal signé.
2. **Zéro anomalie bloquante ouverte** ; les anomalies majeures ouvertes sont inférieures à 5 et assorties d'un plan de correction daté et accepté.
3. Le système a fonctionné en production réelle pendant **un cycle complet d'une séquence** (saisie des notes → verrouillage → bulletins remis aux familles) et **un cycle complet de paie** (émargement → visa → calcul → validation → paiement).
4. Les indicateurs de succès du chapitre 1 sont mesurés, avec au minimum :
   - OS-01 : **100 %** des encaissements adossés à un reçu numéroté et chaîné ;
   - OS-03 : délai de remise des bulletins **≤ 72 h** après clôture de séquence ;
   - OS-04 : **≥ 98 %** des heures payées justifiées par un émargement visé ;
   - OS-07 : RPO et RTO démontrés par un exercice réel.
5. La documentation est livrée et effectivement utilisée : manuels par rôle, aide en ligne `F1` complète, procédures d'exploitation affichées près du poste, registre des décisions d'architecture.
6. Le transfert de compétences est effectif : le **référent applicatif interne** réalise seul, devant témoin, une inscription, un encaissement, une contre-passation, un import Mode A, un verrouillage de séquence, une impression de bulletins, une sauvegarde et une restauration.
7. La **réversibilité** est démontrée (§7.8).

### 7.6.3 Garantie et maintenance

| Phase | Durée | Contenu | Engagement de délai |
|---|---|---|---|
| **Garantie de parfait achèvement** | 3 mois après réception | Correction de toute anomalie sans surcoût | Bloquant : 24 h · Majeur : 3 jours ouvrés |
| **Maintenance corrective** | Contrat annuel reconductible | Correction des anomalies, mises à jour de sécurité, adaptation des paramètres légaux | Bloquant : 48 h · Majeur : 5 jours |
| **Maintenance évolutive** | À la demande, au forfait ou en jours | Nouvelles fonctions (lots P2/P3, modules innovants restants) | Devis préalable |
| **Assistance** | Contrat annuel | Support téléphonique et à distance en heures ouvrées, priorité absolue en période de rentrée et de bulletins | Rappel sous 4 h |

> **Points de vigilance à inscrire au contrat** : la période de rentrée (septembre) et les trois semaines suivant chaque clôture de séquence sont des **périodes critiques** justifiant un niveau d'assistance renforcé. À l'inverse, aucune mise à jour non corrective ne doit être déployée durant ces périodes (EN-MAJ-04).

---

## 7.7 Registre des risques projet

| Réf | Risque | Prob. | Impact | Mitigation | Indicateur d'alerte |
|---|---|---|---|---|---|
| RP-01 | **Indisponibilité des utilisateurs clés** pour les ateliers et la recette (le principal et le censeur sont accaparés par la gestion quotidienne) | Élevée | Élevé | Ateliers courts et planifiés longtemps à l'avance, hors périodes de pointe ; référent applicatif interne comme relais permanent | Report de plus de deux ateliers consécutifs |
| RP-02 | **Paramétrage réel non fourni** (grille des frais officielle, coefficients, maquette du bulletin) — PR-09 | Élevée | **Bloquant** | Prérequis contractuel de démarrage du lot concerné ; valeurs par défaut fournies dans `seed_parametrage.sql` pour ne pas bloquer le développement | Absence de la grille des frais à la fin de L0 |
| RP-03 | **Paramètres de paie non validés par le comptable** — PR-10 | Moyenne | **Bloquant** pour L5 | Identifier le comptable dès L0 ; lui faire signer les taux avant le début du développement du moteur de paie | Aucun interlocuteur comptable identifié à M4 |
| RP-04 | **Dérive du périmètre** : ajout continu de fonctions innovantes en cours de route | Élevée | Élevé | Périmètre V1 verrouillé (chapitre 1 §1.4) ; toute demande nouvelle passe par une demande de changement chiffrée et arbitrée par le promoteur | Plus de 3 demandes de changement par lot |
| RP-05 | **Matériel non conforme** : PC insuffisant, absence d'onduleur, imprimante thermique non ESC/POS | Moyenne | Élevé | Liste de prérequis PR-01 à PR-07 validée et matériel **testé pendant L0**, pas à la mise en production | Matériel non livré à la fin de L0 |
| RP-06 | **Résistance au changement** du personnel habitué au papier | Moyenne | Élevé | Association du personnel dès L1 ; double saisie transitoire rassurante ; ergonomie clavier réduisant le temps de guichet ; démonstration du gain concret sur les bulletins | Refus d'utiliser le système au-delà du premier mois |
| RP-07 | **Reprise des données plus longue que prévu** (registres papier illisibles, soldes incertains) | Élevée | Élevé | Répétition à blanc sur 30 élèves (RG-RP-03) ; provision de charge dédiée dans L9 ; possibilité de démarrage progressif classe par classe | Écarts inexpliqués sur plus de 5 % des soldes lors de la répétition |
| RP-08 | **Connectivité trop rare** pour que les PWA et les notifications apportent de la valeur | Moyenne | Moyen | Fenêtres de synchronisation programmées (IN-11) ; synchronisation par clé USB en secours ; les fonctions cœur restent indépendantes du réseau par conception | Moins d'une synchronisation par semaine sur un mois |
| RP-09 | **Coût des SMS/WhatsApp** dépassant la capacité de l'établissement | Moyenne | Faible | Plafond mensuel paramétrable, priorisation, regroupement, WhatsApp privilégié ; mesure du coût réel dès le premier mois | Budget mensuel atteint avant le 20 du mois |
| RP-10 | **Départ du développeur clé** en cours de projet | Faible | Très élevé | Documentation d'architecture et ADR à jour, revue de code croisée, couverture de tests élevée rendant le code reprenable, aucun savoir non écrit | Absence d'ADR sur un choix structurant |
| RP-11 | **Sous-estimation du lot caisse** | Moyenne | Élevé | Charge de test renforcée provisionnée dès l'estimation ; développement en début de projet pour disposer de marge ; revue de code obligatoire | Dépassement de 20 % de la charge à mi-lot |
| RP-12 | **Maquette officielle du bulletin modifiée** par la tutelle en cours de projet | Faible | Moyen | Maquette pilotée par paramétrage (RG-344) : une évolution se traite par configuration, sans nouvelle version logicielle | Circulaire de la délégation |

---

## 7.8 Réversibilité et propriété

| Réf | Exigence |
|---|---|
| RV-01 | Le **code source complet** est remis au client à chaque jalon, avec l'historique de version. La propriété intellectuelle sur les développements spécifiques est cédée à l'établissement (clause à porter au contrat). |
| RV-02 | Aucun **verrouillage fournisseur** : format de base standard (SQLite/PostgreSQL), aucune dépendance à un service propriétaire pour le cœur de métier, passerelles de messagerie interchangeables par paramétrage (EN-NOT-10). |
| RV-03 | **Export intégral** des données en formats ouverts (CSV, XLSX, JSON) disponible depuis l'interface, sans intervention du prestataire. Un établissement doit pouvoir partir avec ses données en une opération. |
| RV-04 | Documentation de la structure de la base (le présent chapitre 5 et `sql/schema.sql`) livrée et maintenue à jour, afin qu'un tiers puisse reprendre la maintenance. |
| RV-05 | **Test de réversibilité** exécuté lors de la réception définitive : export complet, puis relecture et contrôle de cohérence des fichiers exportés par un tiers, sans assistance du prestataire. |
| RV-06 | Les clés cryptographiques (signature des documents, sceau des classeurs, chiffrement des sauvegardes) sont **remises au client sous enveloppe scellée** et conservées au coffre. Sans elles, les sauvegardes et les vérifications de documents anciens seraient inexploitables : c'est le point de réversibilité le plus souvent oublié, et le plus irréparable. |

---

## 7.9 Gouvernance et gestion des changements

| Instance | Participants | Fréquence | Objet |
|---|---|---|---|
| **Point d'avancement** | Chef de projet prestataire + référent applicatif | Hebdomadaire, 30 min | Avancement, blocages, décisions courantes |
| **Comité de pilotage** | Promoteur, Principal, Censeur, Économe, Chef de projet, Architecte | À chaque fin de lot | Recette du lot, arbitrages de périmètre, validation du lot suivant |
| **Atelier fonctionnel** | Utilisateurs clés du module concerné | Au début de chaque lot | Détail des écrans, des états et des cas particuliers |
| **Revue de recette** | Testeur, référent applicatif, utilisateurs clés | À chaque fin de lot | Exécution du cahier de recette, qualification des anomalies |

### Procédure de demande de changement

1. Formalisation écrite de la demande (besoin, justification métier, urgence).
2. Analyse d'impact par l'architecte : effort, risque, effet sur le planning et sur les lots suivants.
3. Arbitrage en comité de pilotage : **acceptée** (avec ajustement chiffré du planning et du budget), **reportée** en V2, ou **refusée** avec motif écrit.
4. Mise à jour du CdCFT (le présent document reste la référence unique) et de la matrice de traçabilité.

> Une demande de changement acceptée sans ajustement du planning est la première cause de retard des projets de ce type. Le refus d'arbitrer est en soi une décision — la plus coûteuse.

---

**Suite** → [Annexes : glossaire, formules, paramètres de paie, traçabilité](08-annexes.md)
