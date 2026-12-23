# Guide de Montage Power BI Desktop & Blueprint du Dashboard DNCM (6 Pages — 16:9)

> **Temps estimé d'assemblage dans Power BI Desktop** : **< 15 minutes** grâce au classeur structuré `DataModel_PowerBI_DNCM.xlsx`, au thème JSON `theme_dncm_minfi.json` et au script Tabular Editor 2 `create_measures_tabular_editor.csx`.

---

## Partie 1 — Importation Pas-à-Pas dans Power BI Desktop (< 15 min)

### Étape 1 : Importer les 9 tables du modèle (3 min)
* **Option rapide (recommandée)** : *Accueil → Obtenir les données → Classeur Excel* → sélectionner `output_powerbi/DataModel_PowerBI_DNCM.xlsx` → cocher les **9 tables structurées** (icône bleue) :
  * `Dim_Localisation`, `Dim_Structure`, `Dim_ComptableMatieres`, `Dim_Ordonnateur`, `Dim_TypePoste`
  * `Fact_Postes_Controles_Brigade`, `Fact_Recensement_Historique_CM`, `Fact_Postes_Recensement_Eclates`, `Fact_Inventaire_Biens_2026`
  * Cliquer sur **Charger**.
* **Option industrialisée (CSV paramétré)** : ouvrir l'Éditeur Power Query et utiliser `powerbi/power_query_m/01_chargement_modele_etoile_csv.pq` avec le paramètre `CheminDossier`.

### Étape 2 : Vérifier le schéma en étoile & le tri (3 min)
1. Ouvrir la **Vue Modèle** : Power BI détecte automatiquement la majorité des relations `1:*` sur les colonnes `id_*`. Vérifier la conformité avec `powerbi/modele_relationnel_dncm.md` (toutes en filtrage **Unique**, `Dimension → Fait`).
2. Sélectionner `Dim_ComptableMatieres[Tranche_Cumul]` → *Outils de colonne → Trier par colonne* → `Tri_Tranche_Cumul`.
3. Définir `Dim_Localisation[Region_Map_Query]` en **État ou province** et `Latitude_Region` / `Longitude_Region` en **Latitude** / **Longitude** (*Ne pas résumer*).

### Étape 3 : Appliquer le thème institutionnel DNCM / MINFI (1 min)
* *Affichage → Thèmes → Parcourir les thèmes* → sélectionner `powerbi/theme_dncm_minfi.json`.
* La palette institutionnelle est immédiatement appliquée : Vert profond `#0B5345`, Bleu marine `#0F2942`, Or alerte `#C99700`, Rouge critique `#B03A2E`, fond `#F5F7FA`.

### Étape 4 : Injecter les 47 mesures DAX en 1 clic (2 min)
* **Avec Tabular Editor 2** *(recommandé)* : *Outils externes → Tabular Editor* → *Advanced Scripting* → copier-coller `powerbi/create_measures_tabular_editor.csx` → **Run (F5)** → **Ctrl+S**.
* **Sans Tabular Editor** : créer une table vide `_Mesures` (*Entrer des données*) et copier les formules depuis `powerbi/mesures_dax_dncm.dax`.

### Étape 5 : Paramétrer le canevas 16:9 (1 min)
* Format de page : **16:9 (1280 × 720 px)** sur les 6 pages.
* Ajouter sur chaque page un **bandeau d'en-tête** `#0F2942` (hauteur 64 px) avec logo MINFI / DNCM, titre de la page, carte `Titre Dynamique Filtre` et segments synchronisés (`Dim_Localisation[Region]`, `Dim_Structure[Type_Structure_Canonique]`, `Dim_Structure[Sigle_Structure]`).

---

## Partie 2 — Blueprint Détaillé Page par Page (1280 × 720 px)

### Page 1 — Vue Exécutive DNCM (Pilotage National)
*Objectif : Offrir au Directeur de la DNCM une vision instantanée de la couverture nationale des contrôles Brigade sur les 10 régions.*

* **Bandeau KPI supérieur (6 Cartes KPI alignées, y = 76 à 160)** :
  1. `Total Postes Contrôlés` (`2 220`)
  2. `Nb Comptables-Matières Uniques` (`895`)
  3. `Ratio Postes / CM` (`2,46`)
  4. `Indice Global de Conformité DNCM (%)`
  5. `% Postes gérés par CM Formé`
  6. `Postes Vacants` (mise en forme conditionnelle rouge `#B03A2E` si > 0)
* **Zone Gauche (x = 16 à 440, y = 172 à 704)** :
  * **Carte Azure / Carte choroplèthe des 10 Régions du Cameroun** : Emplacement = `Dim_Localisation[Region_Map_Query]` (ou Latitude/Longitude), Taille des bulles = `Total Postes Contrôlés`, Info-bulle = `Nb Comptables-Matières Uniques`, `Ratio Postes / CM`, `% Postes gérés par CM Formé`.
* **Zone Centrale (x = 452 à 880, y = 172 à 704)** :
  * **Haut** : Graphique en barres horizontales — **Top 15 Ministères / Structures contrôlés** (`Dim_Structure[Sigle_Structure]` × `Total Postes Contrôlés`, tri décroissant, filtre Top N = 15).
  * **Bas** : Graphique en anneau — **Répartition par Type de Structure** (`Dim_Structure[Type_Structure_Canonique]` × `Total Postes Contrôlés`).
* **Zone Droite (x = 892 à 1264, y = 172 à 704)** :
  * **Jauge 1** : `Indice Global de Conformité DNCM (%)` (Cible = `80 %`).
  * **Jauge 2** : `% Postes gérés par CM Formé` (Cible = `90 %`).
  * **Mini-tableau synthèse** : `Nb Ministères / Structures Couverts`, `Nb Départements Couverts`, `Nb Arrondissements Couverts`, `Nb Ordonnateurs Uniques`.

---

### Page 2 — Cumul de Postes & Maîtrise des Risques
*Objectif : Identifier les goulots d'étranglement et prioriser le redéploiement des comptables-matières en hyper-cumul.*

* **Bandeau KPI (5 Cartes)** : `Max Postes par CM` (`28`, couleur dynamique `Couleur Alerte Surcharge`), `Nb CM en Cumul (>= 2)`, `Nb CM en Surcharge (>= 5)`, `Nb CM en Hyper-Cumul (>= 10)`, `% Postes détenus par CM en Surcharge`, `Nb CM Multi-Départements`.
* **Zone Gauche Haut** : Histogramme empilé — **Distribution des CM par Tranche de Cumul** (`Dim_ComptableMatieres[Tranche_Cumul]` trié par `Tri_Tranche_Cumul` × `Nb Comptables-Matières Uniques`, couleur par `Niveau_Risque_Cumul`).
* **Zone Droite Haut** : **Matrice Heatmap Région × Tranche de Cumul** (Lignes = `Dim_Localisation[Region]`, Colonnes = `Tranche_Cumul`, Valeurs = `Nb Comptables-Matières Uniques`, dégradé de couleur `#EEF4F2` → `#B03A2E`).
* **Zone Basse Pleine Largeur** : **Tableau Top 20 des Comptables-Matières en Hyper-Cumul** :
  * Colonnes : `Nom_Complet_Normalise`, `Telephone_Normalise`, `Nb_Postes_Controles_Reels`, `Nb_Departements_Intervention`, `Nb_Structures_Intervention`, `Diplome_Consolide`, `Niveau_Risque_Cumul`.
  * Activation du **Clic droit → Extraire (Drill-through)** vers la Page 5 (Fiche Comptable-Matières).

---

### Page 3 — Normalisation, Actes Réglementaires & Plan de Formation
*Objectif : Piloter la mise en conformité juridique (nominations, accréditations) et programmer les prochaines cohortes CFCM.*

* **Bandeau KPI (5 Cartes)** : `% Acte de Nomination`, `% Fiche d'Accréditation`, `Nb Postes Désignation Seule`, `Nb Postes Sans Acte`, `% CM Uniques Non Formés`.
* **Zone Gauche Haut** : Barres empilées à 100 % — **Statut de Conformité DNCM par Région** (`Dim_Localisation[Region]` × `Total Postes Contrôlés`, Légende = `Statut_Conformite_DNCM` : Vert `#0B5345` Conforme complet, Bleu `#2E86C1` Partiellement conforme, Or `#C99700` Désignation simple, Rouge `#B03A2E` Sans acte).
* **Zone Droite Haut** : Barres groupées — **Couverture des 4 Actes Réglementaires** (`Nb Postes avec Acte de Nomination`, `Nb Postes Accrédités`, `Nb Postes Désignation Seule`, `Nb Postes avec PV de Passation`).
* **Zone Gauche Bas** : **Matrice de Ciblage Formation CFCM** — `Dim_Localisation[Region]` × `Dim_Structure[Sigle_Structure]` filtrée sur `Est_Forme = FALSE`, triée par nombre de postes non formés décroissant.
* **Zone Droite Bas** : **Liste Opérationnelle des Postes Vacants** (filtrée sur `Est_Poste_Vacant = TRUE`) : Région, Département, Structure, `Poste_Gestion_Complet`, Ordonnateur, `Commentaire_Autres_Nettoye`.

---

### Page 4 — Profil RH & Comparatif Recensement Historique
*Objectif : Exploiter la richesse sociodémographique du recensement historique (Source B) et mesurer le recouvrement avec la Brigade (Source A).*

* **Bandeau KPI (6 Cartes)** : `Nb CM Recensés (Historique)`, `Total Postes Éclatés (Historique)`, `% Femmes (CM)`, `% Anglophones (CM)`, `Nb Retraités Recensés` (alerte `#B03A2E`), `Ancienneté Moyenne (Ans)`, `Taux de Recouvrement Brigade vs Recensement`.
* **Zone Gauche** :
  * Anneau **Parité H/F** (`Fact_Recensement_Historique_CM[Sexe]`).
  * Anneau **Langue d'expression** (`Fact_Recensement_Historique_CM[Langue]`).
* **Zone Centrale** :
  * Histogramme **Pyramide d'ancienneté** (`Tranche_Anciennete` × `Nb CM Recensés (Historique)`).
  * Barres groupées **Comparatif Couverture Territoriale par Région** (`Total Postes Contrôlés` Brigade vs `Total Postes Éclatés (Historique)` Recensement).
* **Zone Droite** : **Tableau d'Alerte Retraités** (filtré sur `Position_RH = "Retraité"`) affichant le nom de l'agent, la région, la structure, `Nb_Postes_Declares`, `Source_Presence` et le lien vers les pièces justificatives.

---

### Page 5 — Annuaire Opérationnel & Fiche Comptable-Matières (Drill-through)
*Objectif : Permettre aux inspecteurs de la Brigade et chefs de cellule de retrouver immédiatement tout poste, ordonnateur ou agent.*

* **Onglet 5A — Annuaire Complet Filtrable** :
  * Barre de segments : Région, Département, Type de Structure, Sigle Structure, Catégorie de Poste, Statut Conformité, Diplôme.
  * Tableau détaillé : `Region`, `Departement`, `Sigle_Structure`, `Poste_Gestion_Complet`, `Nom_Ordonnateur`, `Matricule_Normalise`, `Nom_Complet_Normalise` (CM), `Telephone_Normalise`, `Statut_Conformite_DNCM`, `Diplome_Consolide`.
* **Onglet 5B — Fiche Individuelle Comptable-Matières (Page d'extraction / Drill-through)** :
  * Champ d'extraction : `Dim_ComptableMatieres[Nom_Complet_Normalise]`.
  * En-tête fiche agent : Nom complet, Téléphone, Diplôme, École, Sexe/Langue/Position RH (si présent dans Source B), `Nb_Postes_Controles_Reels`, `Niveau_Risque_Cumul`.
  * Tableau 1 : **Liste intégrale des postes contrôlés par la Brigade** pour cet agent (Localisation, Structure, Poste, Ordonnateur, Actes).
  * Tableau 2 : **Postes déclarés lors du Recensement Historique** (`Fact_Postes_Recensement_Eclates`).

---

### Page 6 — Audit Qualité des Données & Module Inventaire 2026
*Objectif : Suivre l'assainissement continu des bases DNCM et activer en un clic le suivi des missions d'inventaire physique 2026.*

* **Moitié Gauche — Cockpit Qualité des Données** :
  * Cartes : `Score de Complétude (%)`, `Nb Anomalies Diplôme vs École`, `Postes Vacants`, `Nb Postes Sans Acte`.
  * Tableau de suivi des incohérences `Diplôme vs École` (filtré sur `Alerte_Incoherence_Formation = TRUE`) et des écarts de parsing multi-postes (`Ecart_Parsing <> 0`).
* **Moitié Droite — Prévisualisation Module Inventaire Biens & Matériels 2026 (`mission_invetaire_2026`)** :
  * Visuels déjà branchés sur `Fact_Inventaire_Biens_2026` (affichant `0` jusqu'à connexion du flux Google Sheets) :
    * Cartes : `Total Biens Inventoriés (2026)`, `Valeur Patrimoine Estimée FCFA (2026)`, `% Biens Hors Service ou À Réformer (2026)`.
    * Anneau : Répartition par `Etat_Bien` (`Bon`, `Passable`, `Hors service`, `À réformer`).
    * Barres horizontales : Valeur estimée (FCFA) par `Categorie_Bien` et par `Region`.

