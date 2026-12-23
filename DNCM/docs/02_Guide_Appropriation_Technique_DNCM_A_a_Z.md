# Guide complet d'appropriation technique et méthodologique

**Solution d'informatique décisionnelle de la DNCM (MINFI Cameroun)**  
*De la préparation des données brutes à l'exploitation autonome et à l'automatisation des collectes 2026*  
Édition 2026

---

## 1. Comprendre les notions fondamentales sans jargon technique

Avant d'entrer dans le détail des fichiers et des procédures, il est utile de clarifier les termes techniques utilisés tout au long du projet. L'ensemble de la démarche repose sur des principes d'organisation simples, comparables au classement méthodique d'archives administratives.

### 1.1 Glossaire des sigles et concepts clés

**Informatique décisionnelle (BI, pour Business Intelligence)**  
Il s'agit de l'ensemble des méthodes et outils permettant de transformer des fichiers de suivi bruts (souvent des classeurs Excel volumineux et difficiles à croiser) en indicateurs fiables et en tableaux de bord interactifs destinés aux responsables.

**Chaîne de traitement ETL (Extract, Transform, Load)**  
Cet acronyme désigne les trois temps nécessaires avant de construire le moindre graphique : **extraire** les données depuis les fichiers d'origine, les **transformer** (nettoyer les erreurs de saisie, supprimer les doublons, harmoniser les libellés, recalculer les totaux) et les **charger** dans une structure propre prête pour l'analyse. Dans notre projet, cette chaîne est entièrement exécutée par le programme Python `src/etl_dncm.py`.

**Schéma en étoile**  
C'est l'organisation recommandée par Microsoft pour Power BI. Plutôt que de conserver un seul grand tableau plat dans lequel le nom d'un ministère, d'une région ou d'un agent est répété des centaines de fois avec des risques d'incohérence, on sépare les données en deux familles : les **tables de faits** au centre (ce que l'on compte ou mesure) et les **tables de dimensions** autour (ce qui sert à décrire, classer et filtrer). Représenté graphiquement, ce modèle dessine une étoile.

**Tables de dimensions (`Dim_*`)**  
Le préfixe `Dim_` signifie *Dimension*. Une table de dimension joue le rôle d'un **référentiel unique**, sans doublon, qui répond aux questions *Qui ? Où ? Quoi ?*. Par exemple, `Dim_Ordonnateur` rassemble la liste propre des ordonnateurs (nom, matricule, fonction, téléphone) et `Dim_Localisation` la liste des lieux géographiques. C'est à partir des tables `Dim_*` que l'on crée les filtres et les axes de graphiques dans Power BI.

**Tables de faits (`Fact_*`)**  
Le préfixe `Fact_` signifie *Fait* (au sens d'événement ou d'observation enregistrée). Une table de faits contient les enregistrements que l'on compte ou que l'on somme : chaque contrôle réalisé par la Brigade, chaque fiche de recensement, ou chaque bien inventorié. Elle ne répète pas les informations détaillées de l'agent ou de la région ; elle conserve uniquement leur identifiant numérique.

**Clés primaires et clés étrangères (`id_*`)**  
Pour relier une table de faits à une table de dimension sans recopier de texte, on attribue un numéro d'identification unique à chaque fiche de dimension (la **clé primaire**, par exemple `id_cm = 42` pour un comptable-matières donné). Ce même numéro est reporté dans la table de faits (où il devient une **clé étrangère**). Ainsi, si un agent gère 28 postes, ses coordonnées ne sont stockées qu'une seule fois dans `Dim_ComptableMatieres`, et les 28 lignes correspondantes dans `Fact_Postes_Controles_Brigade` pointent vers son identifiant.

**Cardinalité un à plusieurs (`1:*`)**  
Cette notation décrit le lien logique entre deux tables reliées par une clé : **une** fiche unique dans une dimension (côté `1`, par exemple un comptable-matières) peut correspondre à **plusieurs** lignes dans une table de faits (côté `*`, ses différents postes contrôlés). Dans Power BI, le filtrage circule toujours de la dimension vers le fait.

**Langage DAX (Data Analysis Expressions)**  
C'est le langage de calcul utilisé dans Power BI, comparable aux formules d'Excel mais conçu pour recalculer dynamiquement des indicateurs complexes (pourcentages, ratios, comptages distincts) quel que soit le filtre appliqué par l'utilisateur.

**Format TMDL (Tabular Model Definition Language)**  
Il s'agit d'un format texte structuré reconnu nativement par Power BI Desktop. Le fichier `powerbi/mesures_dax_dncm.tmdl` a permis d'injecter en une seule opération les 47 mesures DAX, leurs dossiers de classement et leurs formats d'affichage dans le modèle, sans saisie manuelle fastidieuse.

**Power Query M**  
C'est le moteur d'importation intégré à Power BI. Il permet d'automatiser la lecture d'un dossier de fichiers CSV ou d'une feuille Google Sheets en ligne, et d'appliquer des transformations à chaque actualisation.

**Extraction (Drill-through)**  
Cette fonctionnalité permet à l'utilisateur, par un simple clic droit sur un élément d'un tableau (par exemple le nom d'un agent), d'ouvrir une page dédiée entièrement filtrée sur cet élément précis (`Fiche Agent CM`).

**Thème JSON**  
Un fichier au format JSON (`powerbi/theme_dncm_minfi.json`) regroupe les codes couleurs, polices et styles visuels de l'institution afin de les appliquer uniformément à toutes les pages du rapport.

### 1.2 Inventaire et rôle exact des dix tables du modèle

| Nom de la table | Catégorie | Volume actuel | Rôle précis dans le tableau de bord |
| :--- | :--- | :---: | :--- |
| `Dim_Localisation` | Dimension | 618 lignes | Référentiel géographique : 10 régions (codes ISO et coordonnées GPS pour la carte), 47 départements, 159 arrondissements et lieux. |
| `Dim_Structure` | Dimension | 178 lignes | Référentiel des 52 administrations et établissements harmonisés (sigle officiel, intitulé complet, secteur ministériel et type canonique). |
| `Dim_ComptableMatieres` | Dimension | 1 356 lignes | Annuaire unifié des agents des deux bases (plus une ligne sentinelle `0` dédiée aux postes vacants), avec téléphone normalisé, diplôme consolidé, cumul réel recalculé, tranche de cumul, niveau de risque et attributs RH. |
| `Dim_Ordonnateur` | Dimension | 2 014 lignes | Référentiel des ordonnateurs contrôlés (nom normalisé, matricule, fonction et téléphone, plus une ligne sentinelle `0` pour les absences). |
| `Dim_TypePoste` | Dimension | 15 lignes | Regroupement des 861 intitulés bruts de postes en 15 grandes catégories analytiques (délégations, lycées, communes, hôpitaux, prisons, directions centrales, etc.). |
| `Fact_Postes_Controles_Brigade` | Fait | 2 220 lignes | Base principale des contrôles terrain (`BD_BCOGM`). Contient les clés vers les cinq dimensions, les indicateurs d'actes juridiques, le statut de conformité DNCM, la vacance et les alertes de formation. |
| `Fact_Recensement_Historique_CM` | Fait | 663 lignes | Base dédoublonnée du recensement Google Forms (traçant l'intégralité des 829 soumissions brutes), avec sexe, langue, position RH, ancienneté et lien vers les pièces justificatives. |
| `Fact_Postes_Recensement_Eclates` | Fait | 2 018 lignes | Table obtenue après éclatement automatique des cellules multi-postes du recensement historique (une ligne par poste extrait, accompagnée d'un niveau de confiance). |
| `Fact_Inventaire_Biens_2026` | Fait | 0 ligne | Table d'accueil déjà structurée pour recevoir les données des missions d'inventaire physique 2026 (catégorie de bien, désignation, code patrimoine, quantité, état physique, valeur en FCFA). |
| `_Mesures` | Calculs | 47 mesures | Table virtuelle ne contenant aucune donnée brute ; elle centralise les 47 formules DAX rangées dans sept dossiers thématiques. |

---

## 2. Parcours détaillé de réalisation : de la donnée brute au tableau de bord

### 2.1 Première phase : traitement et assainissement des sources avant Power BI
L'importation directe des deux classeurs Excel bruts dans Power BI aurait produit des indicateurs erronés en raison de nombreuses anomalies de saisie. Le script Python `src/etl_dncm.py` a donc été conçu pour exécuter de manière reproductible sept opérations de préparation :

1. **Détection souple des fichiers et nettoyage des en-têtes** : le programme identifie les fichiers sources malgré les accents ou coquilles dans les noms de fichiers (`DonneÌ_es de la Brigarde.xlsx`) et supprime automatiquement les espaces invisibles en fin de noms de colonnes.
2. **Élimination des valeurs parasites** : toutes les mentions qui ne constituent pas une véritable donnée (`RAS`, `Ras`, `/`, `//`, `///`, `.`, `-`, `T'as`, `Néant`, `Option 1`) sont converties en valeurs vides (`NULL`). Un caractère cyrillique glissé par erreur dans un sigle (`ОВС`) a également été redressé en `OBC`.
3. **Harmonisation géographique et ministérielle** : les variantes régionales (`EXTREME-NORD` et `EXTRÊME-NORD`) ont été unifiées et enrichies avec les coordonnées GPS des chefs-lieux régionaux pour permettre l'affichage cartographique. Les libellés complets de ministères issus du recensement ont été alignés sur les sigles officiels utilisés par la Brigade.
4. **Dédoublonnage des comptables-matières et recalcul des cumuls** : en créant une clé de nom normalisée (majuscules, suppression des accents, de la ponctuation et des espaces multiples), il est apparu que les **1 189 noms distincts** présents dans `BD_BCOGM` correspondaient en réalité à **895 personnes physiques** (dont 894 actives sur des postes pourvus), soit **294 faux doublons** éliminés. Par voie de conséquence, la colonne statique Excel indiquant le nombre de postes occupés était inexacte pour **154 agents**. Le cumul réel, sa tranche et son niveau de risque ont donc été recalculés dynamiquement.
5. **Éclatement automatique des cellules multi-postes** : dans le fichier de recensement Google Forms, un agent listait tous ses postes dans une unique cellule texte sur plusieurs lignes. La fonction `parse_multi_postes()` recolle les mots coupés en fin de ligne, découpe chaque numérotation ou séparateur et génère **2 018 lignes individuelles** dans `Fact_Postes_Recensement_Eclates`, tout en comparant le nombre de postes extraits au nombre déclaré afin d'isoler les rares cas ambigus.
6. **Rapprochement prudent entre les deux bases** : pour enrichir les fiches de la Brigade avec les attributs RH du recensement sans jamais fusionner deux homonymes, le rapprochement procède en trois passes successives : correspondance exacte sur le nom normalisé, correspondance sur un numéro de téléphone camerounais identique à neuf chiffres complétée par une proximité de nom, puis forte similarité orthographique (au moins 88 %) au sein de la même région en l'absence de conflit téléphonique. Ce processus a identifié **198 correspondances fiables**, toutes documentées dans `output/matching_cm_inter_bases.csv`.
7. **Calcul des indicateurs réglementaires et audit automatisé** : le script décompose la colonne des actes réglementaires en quatre drapeaux booléens, attribue le statut de conformité DNCM, isole les **14 postes vacants**, signale les **96 incohérences** entre diplôme et école de formation ainsi que les **62 agents retraités** recensés, et édite automatiquement le rapport `output/audit_qualite_dncm.md` ainsi que le fichier `output/table_anomalies.csv`.

### 2.2 Deuxième phase : constitution du modèle en étoile et contrôle d'intégrité
À l'issue des traitements, le programme exporte les neuf tables au format CSV (UTF-8 avec BOM dans `output_powerbi/csv/`) et assemble le classeur structuré `output_powerbi/DataModel_PowerBI_DNCM.xlsx`. Avant de conclure, il exécute un contrôle automatique d'intégrité référentielle sur les onze liaisons entre tables de faits et dimensions : aucune clé orpheline n'est tolérée. Les postes vacants sont rattachés à la clé sentinelle `0` dans `Dim_ComptableMatieres` afin de préserver la cohérence mathématique du modèle tout en excluant cette ligne sentinelle du comptage des agents uniques.

### 2.3 Troisième phase : assemblage dans Power BI Desktop
Dans Power BI Desktop, l'importation des neuf onglets du classeur `DataModel_PowerBI_DNCM.xlsx` a permis la détection automatique des onze relations en étoile. L'application du thème institutionnel `powerbi/theme_dncm_minfi.json`, suivie de l'exécution du script `powerbi/mesures_dax_dncm.tmdl` dans la Vue TMDL, a mis en place la charte graphique et les 47 mesures DAX. Enfin, le tri personnalisé de `Tranche_Cumul` par `Tri_Tranche_Cumul`, le paramétrage géographique des latitudes et longitudes, le typage entier des colonnes de la table 2026 et la création de la page masquée `Fiche Agent CM` ont parachevé le rapport.

---

## 3. Procédure de mise à jour et d'ajout de nouvelles données

### 3.1 Cas A : intégration de nouvelles données issues de fichiers Excel
Lorsque la Brigade réalise de nouvelles missions de contrôle ou qu'un nouveau lot de fiches de recensement est réceptionné, la mise à jour du tableau de bord s'effectue en trois étapes simples, sans rien reconstruire dans Power BI :

1. **Compléter le fichier source brut** : ajouter les nouvelles lignes à la suite des données existantes dans l'onglet `BD_BCOGM` de `DonneÌ_es de la Brigarde.xlsx` (ou dans `Collecte d_information.xlsx`), en veillant à ne pas modifier les en-têtes de colonnes.
2. **Relancer le pipeline ETL Python** : ouvrir un terminal dans le dossier du projet et exécuter la commande suivante :
   ```bash
   .venv/bin/python src/etl_dncm.py
   ```
   En quelques secondes, le script recalcule tous les cumuls, détecte les nouveaux agents ou nouvelles structures, vérifie l'intégrité référentielle et régénère `output_powerbi/DataModel_PowerBI_DNCM.xlsx` ainsi que les rapports d'audit.
3. **Actualiser Power BI Desktop** : remplacer l'ancien fichier `DataModel_PowerBI_DNCM.xlsx` par le nouveau au même emplacement sur le poste Windows, ouvrir `Dashboard_DNCM_MINFI.pbix` et cliquer sur le bouton **Actualiser** dans l'onglet *Accueil*. L'ensemble des cartes, graphiques et tableaux se met à jour immédiatement.

### 3.2 Cas B : connecter directement un formulaire en ligne à Power BI

#### Faisabilité et principe de fonctionnement
Il est parfaitement possible de mettre en place un formulaire en ligne rempli directement par les comptables-matières ou les équipes de la Brigade, de sorte que chaque soumission alimente automatiquement une feuille **Google Sheets** puis le tableau de bord Power BI. L'architecture technique est déjà prévue dans le projet :

```mermaid
flowchart LR
    A[Formulaire] --> B[Google Sheets]
```

Concrètement, la chaîne s'articule en quatre maillons : le formulaire de collecte (JotForm, KoboToolbox ou Google Forms), la feuille de réception Google Sheets, la requête d'importation Power Query M, et enfin Power BI Desktop (actualisation manuelle en un clic) ou Power BI Service (actualisation automatique programmée jusqu'à huit fois par jour).

#### Choix de l'outil de collecte adapté aux réalités de la DNCM
* **JotForm** : c'est la solution déjà retenue pour le projet d'inventaire 2026 (`mission_invetaire_2026`). Elle offre une connexion native avec Google Sheets : quelques secondes après qu'un agent a validé sa fiche sur smartphone ou ordinateur, la ligne apparaît dans le tableur en ligne. Son widget *Configurable List* permet en outre de saisir plusieurs biens ou plusieurs postes de manière structurée.
* **KoboToolbox (standard ODK)** : c'est l'option la plus robuste pour les contrôles de la Brigade en région. Elle fonctionne **hors connexion** sur téléphone Android (indispensable dans les arrondissements mal couverts en réseau mobile), gère nativement les **groupes répétables** (un agent associé à autant de postes que nécessaire, exportés directement dans deux onglets séparés sans jamais avoir à éclater de cellules texte) et peut être hébergée sur un serveur interne du MINFI ou du CENADI.
* **Google Forms** : gratuit et très simple d'accès, il alimente nativement Google Sheets. Toutefois, il ne fonctionne pas hors ligne et ne dispose pas de groupes répétables. S'il est conservé, deux règles s'imposent : demander **une soumission par poste**, ou brancher le script Power Query M déjà fourni dans `powerbi/power_query_m/02_eclatement_google_forms_direct.pq` qui réalise l'éclatement automatiquement à l'importation.

#### Connexion concrète de Google Sheets dans Power BI
Pour relier la feuille de réception de `mission_invetaire_2026` à la table `Fact_Inventaire_Biens_2026` :
1. Dans les paramètres du formulaire JotForm, activer l'intégration **Google Sheets** afin de générer le classeur en ligne de réception.
2. Dans Power BI Desktop, ouvrir **Transformer les données** (Éditeur Power Query), sélectionner la requête `Fact_Inventaire_Biens_2026` et remplacer sa source locale par le connecteur natif **Google Sheets** (en renseignant l'URL du classeur et en s'authentifiant avec le compte Google autorisé), ou utiliser le modèle de script `powerbi/power_query_m/03_connecteur_inventaire_2026_jotform.pq`.
3. Vérifier que les colonnes `Quantite` et `Valeur_Estimee_FCFA` sont typées en *Nombre entier* et `Date_Inventaire` en *Date*, puis cliquer sur **Fermer et appliquer**. Les visuels de la Page 6 s'animent immédiatement.

#### Précautions indispensables avant tout déploiement national
Une collecte directe par les agents ne produit des chiffres fiables que si quatre garde-fous sont respectés dès la conception du formulaire :
1. **Imposer des listes déroulantes fermées** pour les dix régions, les départements, les types de structures, les sigles ministériels, les actes réglementaires, les diplômes et l'état physique des biens. Toute zone de texte libre sur ces champs réintroduirait immédiatement des variantes orthographiques.
2. **Rendre obligatoire un identifiant fiable** : imposer la saisie d'un numéro de téléphone camerounais à neuf chiffres (validé par expression régulière) et, si possible, du matricule solde afin de fiabiliser le dédoublonnage automatique.
3. **Protéger la confidentialité des données du MINFI** : un Google Sheet contenant des noms, matricules et contacts ne doit jamais être partagé en accès public sur Internet. L'accès doit rester restreint au compte institutionnel connecté à Power BI, ou basculer à moyen terme vers un serveur interne du ministère.
4. **Conserver une étape de contrôle** : pour les indicateurs destinés à la hiérarchie, il est recommandé d'effectuer une revue rapide des nouvelles lignes (ou un passage périodique par `src/etl_dncm.py`) afin de détecter toute saisie aberrante avant diffusion officielle.
