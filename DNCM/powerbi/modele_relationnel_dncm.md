# Modèle Relationnel Power BI (Schéma en Étoile) — DNCM (MINFI Cameroun)

Ce document décrit l'architecture en étoile générée par `src/etl_dncm.py` et exportée dans `output_powerbi/DataModel_PowerBI_DNCM.xlsx` ainsi que dans `output_powerbi/csv/*.csv`.

---

## 1. Diagramme Entité-Relation (Schéma en Étoile Multi-Faits)

```mermaid
erDiagram
    Dim_Localisation ||--o{ Fact_Postes_Controles_Brigade : "id_localisation (1:*)"
    Dim_Structure ||--o{ Fact_Postes_Controles_Brigade : "id_structure (1:*)"
    Dim_ComptableMatieres ||--o{ Fact_Postes_Controles_Brigade : "id_cm (1:*)"
    Dim_Ordonnateur ||--o{ Fact_Postes_Controles_Brigade : "id_ordonnateur (1:*)"
    Dim_TypePoste ||--o{ Fact_Postes_Controles_Brigade : "id_type_poste (1:*)"

    Dim_ComptableMatieres ||--o{ Fact_Recensement_Historique_CM : "id_cm (1:*)"
    Dim_Localisation ||--o{ Fact_Recensement_Historique_CM : "id_localisation (1:*)"
    Dim_Structure ||--o{ Fact_Recensement_Historique_CM : "id_structure (1:*)"

    Dim_ComptableMatieres ||--o{ Fact_Postes_Recensement_Eclates : "id_cm (1:*)"
    Dim_Localisation ||--o{ Fact_Postes_Recensement_Eclates : "id_localisation (1:*)"
    Dim_Structure ||--o{ Fact_Postes_Recensement_Eclates : "id_structure (1:*)"

    Dim_Localisation ||--o{ Fact_Inventaire_Biens_2026 : "id_localisation (1:*)"
    Dim_Structure ||--o{ Fact_Inventaire_Biens_2026 : "id_structure (1:*)"
    Dim_ComptableMatieres ||--o{ Fact_Inventaire_Biens_2026 : "id_cm (1:*)"

    Dim_Localisation {
        int id_localisation PK
        string Region
        string Code_ISO_Region
        string Region_Map_Query
        string Departement
        string Arrondissement
        string Lieu
        float Latitude_Region
        float Longitude_Region
    }

    Dim_Structure {
        int id_structure PK
        string Sigle_Structure
        string Libelle_Complet_Administration
        string Type_Structure_Canonique
        string Secteur_Ministeriel
    }

    Dim_ComptableMatieres {
        int id_cm PK
        string Nom_Complet_Normalise
        string Telephone_Normalise
        string Diplome_Consolide
        string Ecole_Formation_Consolidee
        bool Est_Forme
        string Sexe
        string Langue
        string Position_RH
        int Anciennete_Annees
        string Source_Presence
        int Nb_Postes_Controles_Reels
        string Tranche_Cumul
        int Tri_Tranche_Cumul
        string Niveau_Risque_Cumul
    }

    Dim_Ordonnateur {
        int id_ordonnateur PK
        string Nom_Ordonnateur
        string Matricule_Normalise
        string Qualite_Fonction_Normalisee
        string Telephone_Ordonnateur
    }

    Dim_TypePoste {
        int id_type_poste PK
        string Categorie_Poste_Normalisee
    }

    Fact_Postes_Controles_Brigade {
        int id_controle PK
        int id_localisation FK
        int id_structure FK
        int id_cm FK
        int id_ordonnateur FK
        int id_type_poste FK
        bool Est_Poste_Vacant
        bool A_Acte_Nomination
        bool A_Acte_Designation
        bool A_Fiche_Accreditation
        bool A_PV_Passation
        string Statut_Conformite_DNCM
        bool Alerte_Incoherence_Formation
    }

    Fact_Recensement_Historique_CM {
        int id_cm FK
        int id_localisation FK
        int id_structure FK
        int Nb_Soumissions_Brutes
        int Nb_Postes_Declares
        int Nb_Postes_Extraits
        int Ecart_Parsing
    }

    Fact_Postes_Recensement_Eclates {
        int id_poste_eclate PK
        int id_cm FK
        int id_localisation FK
        int id_structure FK
        int Rang_Poste
        string Intitule_Poste_Extrait
        string Confiance_Extraction
    }

    Fact_Inventaire_Biens_2026 {
        int id_inventaire PK
        date Date_Inventaire
        int id_localisation FK
        int id_structure FK
        int id_cm FK
        string Categorie_Bien
        int Quantite
        string Etat_Bien
        int Valeur_Estimee_FCFA
    }
```

---

## 2. Tableau Récapitulatif des Relations à Configurer dans Power BI

Toutes les relations suivent la bonne pratique Kimball : **cardinalité `1:*` (Un à plusieurs)** et **sens de filtrage unique (`Dimension → Fait`)** afin d'éviter toute ambiguïté de chemin de filtrage entre les 4 tables de faits.

| Table Dimension (Côté `1`) | Colonne Clé | Table Fait (Côté `*`) | Colonne Clé | Cardinalité | Filtrage | Statut |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| `Dim_Localisation` | `id_localisation` | `Fact_Postes_Controles_Brigade` | `id_localisation` | `1:*` | Unique | Active |
| `Dim_Structure` | `id_structure` | `Fact_Postes_Controles_Brigade` | `id_structure` | `1:*` | Unique | Active |
| `Dim_ComptableMatieres` | `id_cm` | `Fact_Postes_Controles_Brigade` | `id_cm` | `1:*` | Unique | Active |
| `Dim_Ordonnateur` | `id_ordonnateur` | `Fact_Postes_Controles_Brigade` | `id_ordonnateur` | `1:*` | Unique | Active |
| `Dim_TypePoste` | `id_type_poste` | `Fact_Postes_Controles_Brigade` | `id_type_poste` | `1:*` | Unique | Active |
| `Dim_ComptableMatieres` | `id_cm` | `Fact_Recensement_Historique_CM` | `id_cm` | `1:*` | Unique | Active |
| `Dim_Localisation` | `id_localisation` | `Fact_Recensement_Historique_CM` | `id_localisation` | `1:*` | Unique | Active |
| `Dim_Structure` | `id_structure` | `Fact_Recensement_Historique_CM` | `id_structure` | `1:*` | Unique | Active |
| `Dim_ComptableMatieres` | `id_cm` | `Fact_Postes_Recensement_Eclates` | `id_cm` | `1:*` | Unique | Active |
| `Dim_Localisation` | `id_localisation` | `Fact_Postes_Recensement_Eclates` | `id_localisation` | `1:*` | Unique | Active |
| `Dim_Structure` | `id_structure` | `Fact_Postes_Recensement_Eclates` | `id_structure` | `1:*` | Unique | Active |
| `Dim_Localisation` | `id_localisation` | `Fact_Inventaire_Biens_2026` | `id_localisation` | `1:*` | Unique | Active |
| `Dim_Structure` | `id_structure` | `Fact_Inventaire_Biens_2026` | `id_structure` | `1:*` | Unique | Active |
| `Dim_ComptableMatieres` | `id_cm` | `Fact_Inventaire_Biens_2026` | `id_cm` | `1:*` | Unique | Active |

> **Note sur les clés sentinelles (`0`)** : Pour garantir une intégrité référentielle de **100 % (0 clé orpheline)**, les postes vacants (`Est_Poste_Vacant = TRUE`) pointent vers `Dim_ComptableMatieres[id_cm] = 0` (`"POSTE VACANT / NON RENSEIGNÉ"`) et les ordonnateurs absents vers `Dim_Ordonnateur[id_ordonnateur] = 0`. Toutes les mesures DAX de comptage d'agents uniques filtrent explicitement `id_cm > 0`.

---

## 3. Paramétrages Indispensables dans la Vue Modèle Power BI

1. **Tri personnalisé (`Sort by Column`)** :
   * Dans `Dim_ComptableMatieres`, sélectionner la colonne `Tranche_Cumul` → *Trier par colonne* → choisir `Tri_Tranche_Cumul`.
2. **Catégories de données géographiques (pour la carte du Cameroun)** :
   * `Dim_Localisation[Region_Map_Query]` → Catégorie de données : **État ou province** (ou *Lieu*).
   * `Dim_Localisation[Latitude_Region]` → Catégorie : **Latitude** ; Résumé par défaut : *Ne pas résumer*.
   * `Dim_Localisation[Longitude_Region]` → Catégorie : **Longitude** ; Résumé par défaut : *Ne pas résumer*.
3. **Masquage des clés techniques dans la vue Rapport** :
   * Masquer toutes les colonnes `id_*` dans les tables `Fact_*` afin que les utilisateurs filtrent exclusivement par les dimensions (`Dim_*`).
4. **URL Web (Pièces justificatives)** :
   * `Fact_Recensement_Historique_CM[Lien_Pieces_Justificatives]` → Catégorie de données : **URL Web** (permet un clic direct vers Google Drive depuis le tableau).

