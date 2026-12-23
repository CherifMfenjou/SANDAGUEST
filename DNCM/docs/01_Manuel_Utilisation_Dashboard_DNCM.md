# Manuel d'utilisation du tableau de bord décisionnel de la DNCM

**République du Cameroun**  
Ministère des Finances (MINFI)  
Direction de la Normalisation et de la Comptabilité-Matières (DNCM)  
Application : `Dashboard_DNCM_MINFI.pbix` (Microsoft Power BI)  
Auteur : **Mfenjou Anas Cherif**, Ing. DevOps & Étudiant Chercheur en IA  
Édition 2026

---

## 1. Objet du document et prise en main

### 1.1 Finalité de l'outil
Le tableau de bord décisionnel de la Direction de la Normalisation et de la Comptabilité-Matières a été conçu pour offrir aux responsables de la Direction, aux chefs de cellules et aux inspecteurs de la Brigade de contrôle (`BD_BCOGM`) une lecture consolidée, fiable et immédiatement exploitable de la situation nationale de la comptabilité-matières.

Il rassemble au sein d'une interface unique trois ensembles d'informations complémentaires :
1. Les résultats des missions de contrôle de terrain conduites par la Brigade sur **2 220 postes de gestion**, répartis dans les **10 régions du Cameroun**, **47 départements**, **159 arrondissements** et **52 administrations ou établissements publics**.
2. Les données issues du recensement historique des ressources humaines, couvrant **663 comptables-matières distincts** (correspondant à 829 fiches soumises et 2 018 postes déclarés).
3. Un module d'accueil déjà structuré pour suivre en continu les **missions d'inventaire physique des biens et matériels de l'exercice 2026** (`mission_invetaire_2026`).

L'outil ne remplace pas les registres réglementaires ni les procès-verbaux de contrôle. Il permet en revanche d'interroger instantanément l'ensemble de la base nationale sans manipulation de formules Excel, d'identifier les situations à risque et d'extraire en quelques secondes les listes nominatives nécessaires à la prise de décision.

### 1.2 Ouverture de l'application
Deux modes de consultation sont possibles selon l'environnement de travail de l'utilisateur :
* **En local sur Microsoft Power BI Desktop** : il suffit de double-cliquer sur le fichier `Dashboard_DNCM_MINFI.pbix`. Le chargement complet du modèle prend généralement entre cinq et dix secondes. Aucune connaissance technique particulière n'est requise pour naviguer et filtrer les résultats.
* **En ligne sur Power BI Service** : si le rapport est publié sur l'espace institutionnel, l'utilisateur ouvre simplement le lien communiqué par l'administrateur dans son navigateur habituel.

### 1.3 Organisation générale d'une page
Par souci d'homogénéité, toutes les pages du rapport adoptent la même disposition :
* En partie supérieure, un **bandeau institutionnel vert** identifie le thème de la page consultée.
* Juste en dessous, une **barre de filtres déroulants** permet de restreindre l'analyse à une région précise, un département, un ministère ou un type de structure. Les sélections sont cumulables : pour sélectionner plusieurs régions à la fois, il suffit de maintenir la touche `Ctrl` enfoncée tout en cliquant.
* Un **bandeau d'indicateurs synthétiques** affiche les chiffres clés du périmètre sélectionné.
* La partie centrale rassemble les **cartes, graphiques et tableaux détaillés**. Tous les éléments d'une même page sont interactifs entre eux : un clic sur une région de la carte ou sur une barre d'un graphique filtre automatiquement l'ensemble des autres visuels de la page. Pour revenir à la vue nationale, il suffit de cliquer une seconde fois sur l'élément sélectionné.
* En bas de fenêtre, la **barre d'onglets** permet de passer d'une page d'analyse à l'autre.

---

## 2. Présentation détaillée des pages du tableau de bord

### 2.1 Page 1 : Vue Exécutive DNCM
Cette première page est destinée au pilotage stratégique d'ensemble. Elle synthétise en un coup d'œil l'activité de contrôle de la Brigade sur l'ensemble du territoire.

Le bandeau supérieur affiche six indicateurs de référence : le volume total des postes contrôlés (**2 220**), le nombre de comptables-matières actifs distincts (**894**), le ratio moyen de postes gérés par agent (**2,47**), l'indice global de conformité réglementaire (**50,1 %**), la part des postes tenus par un agent formé (**91,4 %**) et le nombre de postes vacants (**14**).

La carte proportionnelle située à gauche représente la répartition géographique des contrôles sur les dix régions. Elle met immédiatement en évidence le poids prépondérant de la région du Centre (1 191 postes contrôlés), suivie de l'Est (198), du Nord (190), de l'Adamaoua (173) et du Littoral (170), tandis que certaines régions comme le Nord-Ouest (1 poste) et le Sud (31 postes) restent encore peu couvertes dans la base actuelle.

Au centre, le classement des quinze principales administrations contrôlées fait apparaître en tête le MINESEC (237 postes), le MINTP (186), le MINSANTE (154), le MINDDEVEL (124) et le MINEDUB (91). Le graphique circulaire situé en dessous ventile les postes selon la catégorie de structure. Enfin, les deux jauges placées à droite permettent de mesurer l'écart entre la situation actuelle et les objectifs de gestion fixés à 80 % pour la conformité juridique et à 90 % pour la couverture en personnel formé.

### 2.2 Page 2 : Cumul de postes et maîtrise des risques
Cette page répond à une préoccupation majeure de contrôle interne : l'accumulation excessive de postes de comptabilité-matières entre les mains d'un même agent.

Les indicateurs supérieurs révèlent l'ampleur réelle du phénomène : sur les 894 comptables-matières actifs contrôlés, **320 agents** cumulent au moins deux postes (soit 35,8 % de l'effectif), **122 agents** se trouvent en situation de surcharge avec cinq postes ou plus, et **41 agents** atteignent le seuil critique d'hyper-cumul avec dix postes ou davantage. Le cumul maximal constaté atteint **28 postes** pour un seul comptable-matières. En outre, **41 agents** exercent simultanément dans plusieurs départements.

L'histogramme de gauche classe les agents par tranche de cumul, du niveau normal (1 poste) au niveau critique (20 postes et plus). À droite, la matrice croisée par région permet de localiser les zones où la tension sur les effectifs est la plus forte. En partie inférieure, le tableau des vingt plus forts cumuls fournit l'identité normalisée de chaque agent concerné, son numéro de téléphone, le nombre exact de postes contrôlés, le nombre de départements et de structures couverts ainsi que son diplôme. Cette page sert directement à préparer les décisions de redéploiement et d'affectation des nouveaux lauréats du CFCM.

### 2.3 Page 3 : Normalisation, actes réglementaires et formation
La troisième page est dédiée à la régularité juridique des affectations et à la planification des besoins de formation.

Le bandeau supérieur présente la couverture des principaux actes réglementaires : **41,8 %** des postes disposent d'un acte de nomination (928 postes) et **20,9 %** d'une fiche d'accréditation (465 postes). À l'inverse, **973 postes** reposent uniquement sur une désignation simple et **155 postes** ne comportent aucun acte renseigné dans la rubrique dédiée. Le taux de comptables-matières uniques non formés s'élève à **6,8 %** (61 agents).

Le graphique en barres empilées à 100 % compare le niveau de conformité réglementaire d'une région à l'autre, ce qui permet d'identifier rapidement les circonscriptions où la régularisation administrative est prioritaire. Le graphique voisin compare les volumes des différents actes, y compris les procès-verbaux de passation technique (111 postes). En partie inférieure, deux tableaux opérationnels sont immédiatement exploitables : à gauche, la matrice des postes tenus par des agents non formés, ventilée par région et par ministère pour organiser les futures sessions du CFCM ; à droite, la liste nominative des **14 postes vacants** recensés par la Brigade.

### 2.4 Page 4 : Profil RH et comparatif avec le recensement historique
Cette page exploite les données sociodémographiques du recensement antérieur et les confronte aux résultats des contrôles de la Brigade.

On y retrouve les caractéristiques globales des **663 comptables-matières uniques** recensés (représentant **2 018 postes** éclatés) : une proportion de **28,2 % de femmes** (187 agents), **13,7 % d'anglophones** (91 agents) et une ancienneté moyenne au poste de **6,7 ans**. Le taux de recouvrement entre le recensement historique et les contrôles de la Brigade s'établit à **29,9 %** (198 agents présents dans les deux bases).

Le graphique comparatif central oppose, région par région, le nombre de postes contrôlés par la Brigade au nombre de postes déclarés lors du recensement. Cette mise en regard met clairement en lumière les zones où un vivier important de postes avait été recensé sans avoir encore fait l'objet d'un passage complet de la Brigade, notamment dans l'Ouest et le Nord-Ouest. À droite, un tableau d'alerte recense les **62 agents en position de retraité** (cumulant 268 postes déclarés), en précisant s'ils apparaissent également dans la base de la Brigade afin d'engager sans délai les vérifications de passation technique.

### 2.5 Page 5 : Annuaire opérationnel et Fiche individuelle Agent CM
La cinquième page constitue un annuaire complet et filtrable de tous les postes contrôlés. Grâce aux quatre listes déroulantes placées en tête de page (Région, Département, Sigle de la structure, Statut de conformité), un inspecteur ou un chef de cellule peut retrouver en quelques secondes l'ordonnateur d'un poste, son matricule, le comptable-matières affecté, son contact téléphonique, ses actes et son diplôme.

À cet annuaire est rattachée une page masquée dédiée à l'analyse individuelle : la **Fiche Agent CM**. Pour l'ouvrir, il suffit de procéder ainsi :
1. Depuis n'importe quel tableau contenant le nom d'un agent (Pages 2, 4 ou 5), effectuer un **clic droit** sur le nom souhaité (par exemple `AHMED MESSEME`).
2. Dans le menu qui s'affiche, choisir **Extraire**, puis cliquer sur **Fiche Agent CM**.
3. La fiche s'ouvre immédiatement et présente en haut l'identité consolidée de l'agent (téléphone, diplôme, niveau de risque, position RH), en bas à gauche la liste intégrale de ses postes contrôlés par la Brigade (avec leurs ordonnateurs respectifs) et en bas à droite les postes qu'il avait déclarés lors du recensement historique.
4. Pour revenir à la page d'origine, maintenir la touche **`Ctrl`** enfoncée et cliquer sur la flèche verte de retour située en haut à gauche (un simple clic suffit dans Power BI Service).

### 2.6 Page 6 : Audit qualité des données et module Inventaire 2026
Cette dernière page remplit un double rôle. Sa moitié gauche assure le suivi permanent de la qualité des données collectées sur le terrain : elle affiche le **score global de complétude (91,7 %)** et dresse la liste nominative des **96 incohérences** détectées entre le diplôme déclaré et l'établissement de formation renseigné.

Sa moitié droite prépare la campagne d'inventaire physique des biens et matériels de l'exercice 2026. Les compteurs (nombre total de biens inventoriés, valeur estimée du patrimoine en francs CFA, part des biens hors service ou à réformer) ainsi que les graphiques de répartition par état physique et par catégorie de bien sont déjà configurés. Ils affichent actuellement zéro et s'alimenteront automatiquement dès la connexion du flux de collecte terrain 2026.

---

## 3. Cas pratiques d'utilisation au quotidien

Le tableau ci-dessous résume les manipulations courantes pour répondre aux besoins opérationnels des services de la DNCM.

| Besoin opérationnel | Procédure pas à pas dans Power BI |
| :--- | :--- |
| **Constituer une liste de candidats pour le CFCM dans une région** | Ouvrir la Page 3, sélectionner la région dans le filtre supérieur, consulter la matrice en bas à gauche (agents non formés par ministère), puis cliquer sur les trois points en haut à droite du tableau et choisir **Exporter les données**. |
| **Extraire la liste officielle des 14 postes vacants** | Ouvrir la Page 3, pointer le tableau situé en bas à droite, cliquer sur les trois points en haut à droite du visuel puis sur **Exporter les données** afin d'obtenir un fichier Excel exploitable. |
| **Examiner en détail le portefeuille d'un agent en hyper-cumul** | Ouvrir la Page 2, repérer l'agent dans le tableau inférieur, effectuer un clic droit sur son nom puis sélectionner **Extraire** et **Fiche Agent CM**. |
| **Vérifier les agents retraités dans une région donnée** | Ouvrir la Page 4, filtrer sur la région souhaitée et examiner le tableau de droite. Les lignes portant la mention *Commun aux deux bases* dans la colonne `Source_Presence` doivent être traitées en priorité. |
| **Produire un support imprimable pour une réunion de direction** | Dans le menu **Fichier**, sélectionner **Exporter** puis **Exporter au format PDF**. Power BI génère automatiquement un document de six pages reprenant l'état exact des filtres actifs. |

---

## 4. Définitions et règles de calcul des indicateurs

Afin de garantir une interprétation homogène entre tous les services, chaque indicateur affiché dans le tableau de bord répond à une règle de calcul précise et vérifiable.

| Indicateur | Valeur nationale | Définition et méthode de calcul |
| :--- | :---: | :--- |
| **Total Postes Contrôlés** | 2 220 | Nombre total de postes de comptabilité-matières enregistrés dans la base de contrôle `BD_BCOGM`. |
| **Postes Pourvus / Vacants** | 2 206 / 14 | Un poste est considéré comme vacant lorsque le nom du comptable-matières est absent ou lorsqu'une mention explicite en observation confirme qu'aucun agent n'est désigné. |
| **Nb Comptables-Matières Uniques** | 894 | Nombre d'agents distincts effectivement affectés aux postes pourvus, après harmonisation des espaces, de la casse et des accents. |
| **Ratio Postes / CM** | 2,47 | Nombre moyen de postes contrôlés par comptable-matières actif (`2 206` divisé par `894`). |
| **Indice Global de Conformité DNCM** | 50,1 % | Moyenne pondérée mesurant la régularité juridique des postes : 100 % pour un poste *Conforme complet* (nomination et accréditation, 412 postes), 60 % pour un poste *Partiellement conforme* (nomination, accréditation ou PV seul, 680 postes), 30 % pour une *Désignation simple* (973 postes) et 0 % pour un poste *Sans acte* (155 postes). |
| **Taux de postes gérés par un CM formé** | 91,4 % | Pourcentage des postes contrôlés confiés à un agent titulaire d'une formation reconnue (CFCM, ENAM ou autre diplôme assimilé), soit 2 030 postes sur 2 220. |
| **Niveaux de risque de cumul** | 41 critiques | Classification par agent selon le cumul réel recalculé : *Normal* (1 poste), *Modéré* (2 à 4 postes), *Élevé* (5 à 9 postes) et *Critique* (10 postes et plus). |
| **Score de Complétude** | 91,7 % | Taux moyen de renseignement effectif (hors mentions parasites de type `RAS` ou `/`) calculé sur cinq champs clés : structure, arrondissement, ordonnateur, comptable-matières et acte réglementaire. |
| **Taux de recouvrement inter-bases** | 29,9 % | Part des 663 agents du recensement historique également identifiés dans les contrôles de la Brigade (198 agents sur 663). |

---

**Rédigé et élaboré par :**  
**Mfenjou Anas Cherif**  
Ing. DevOps & Étudiant Chercheur en IA
