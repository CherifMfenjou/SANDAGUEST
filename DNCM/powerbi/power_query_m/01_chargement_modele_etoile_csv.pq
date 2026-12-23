// ============================================================================
// POWER QUERY M — CHARGEMENT PARAMÉTRÉ DU MODÈLE EN ÉTOILE DNCM (CSV UTF-8)
// ============================================================================
// Étape 1 : Créez un paramètre Power Query nommé "CheminDossier" (Type Texte)
//           pointant vers le dossier output_powerbi\csv\ (ex: C:\DNCM\output_powerbi\csv\)
// Étape 2 : Utilisez la fonction utilitaire fn_ChargerCSV ci-dessous pour chaque table.
// ============================================================================

// --- PARAMÈTRE : CheminDossier ---
// "C:\Users\VotreNom\DNCM\output_powerbi\csv\" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]

// --- FONCTION : fn_ChargerCSV ---
let
    fn_ChargerCSV = (NomFichier as text) as table =>
    let
        CheminPropre = if Text.EndsWith(CheminDossier, "\") or Text.EndsWith(CheminDossier, "/")
                       then CheminDossier
                       else CheminDossier & "\",
        Source = Csv.Document(
            File.Contents(CheminPropre & NomFichier),
            [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]
        ),
        EnTetesPromus = Table.PromoteHeaders(Source, [PromoteAllScalars=true])
    in
        EnTetesPromus
in
    fn_ChargerCSV

/*
// --- EXEMPLES D'APPELS POUR LES 9 TABLES DU MODÈLE ---

// 1. Dim_Localisation
let
    Source = fn_ChargerCSV("Dim_Localisation.csv"),
    Types = Table.TransformColumnTypes(Source, {
        {"id_localisation", Int64.Type}, {"Region", type text}, {"Code_ISO_Region", type text},
        {"Region_Map_Query", type text}, {"Departement", type text}, {"Arrondissement", type text},
        {"Lieu", type text}, {"Latitude_Region", type number}, {"Longitude_Region", type number}
    }, "en-US")
in
    Types

// 2. Dim_Structure
let
    Source = fn_ChargerCSV("Dim_Structure.csv"),
    Types = Table.TransformColumnTypes(Source, {
        {"id_structure", Int64.Type}, {"Sigle_Structure", type text},
        {"Libelle_Complet_Administration", type text}, {"Type_Structure_Canonique", type text},
        {"Secteur_Ministeriel", type text}
    })
in
    Types

// 3. Dim_ComptableMatieres
let
    Source = fn_ChargerCSV("Dim_ComptableMatieres.csv"),
    Types = Table.TransformColumnTypes(Source, {
        {"id_cm", Int64.Type}, {"Nom_Complet_Normalise", type text}, {"Telephone_Normalise", type text},
        {"Diplome_Consolide", type text}, {"Ecole_Formation_Consolidee", type text}, {"Est_Forme", type logical},
        {"Sexe", type text}, {"Langue", type text}, {"Position_RH", type text},
        {"Anciennete_Annees", Int64.Type}, {"Tranche_Anciennete", type text}, {"Source_Presence", type text},
        {"Nb_Postes_Controles_Reels", Int64.Type}, {"Tranche_Cumul", type text},
        {"Tri_Tranche_Cumul", Int64.Type}, {"Niveau_Risque_Cumul", type text},
        {"Nb_Regions_Intervention", Int64.Type}, {"Nb_Departements_Intervention", Int64.Type},
        {"Nb_Structures_Intervention", Int64.Type}
    })
in
    Types

// 4. Dim_Ordonnateur
let
    Source = fn_ChargerCSV("Dim_Ordonnateur.csv"),
    Types = Table.TransformColumnTypes(Source, {
        {"id_ordonnateur", Int64.Type}, {"Nom_Ordonnateur", type text},
        {"Matricule_Normalise", type text}, {"Qualite_Fonction_Normalisee", type text},
        {"Telephone_Ordonnateur", type text}
    })
in
    Types

// 5. Dim_TypePoste
let
    Source = fn_ChargerCSV("Dim_TypePoste.csv"),
    Types = Table.TransformColumnTypes(Source, {
        {"id_type_poste", Int64.Type}, {"Categorie_Poste_Normalisee", type text}
    })
in
    Types

// 6. Fact_Postes_Controles_Brigade
let
    Source = fn_ChargerCSV("Fact_Postes_Controles_Brigade.csv"),
    Types = Table.TransformColumnTypes(Source, {
        {"id_controle", Int64.Type}, {"id_localisation", Int64.Type}, {"id_structure", Int64.Type},
        {"id_cm", Int64.Type}, {"id_ordonnateur", Int64.Type}, {"id_type_poste", Int64.Type},
        {"Poste_Gestion_Complet", type text}, {"Poste_CM_Brut", type text},
        {"Est_Poste_Vacant", type logical}, {"A_Acte_Nomination", type logical},
        {"A_Acte_Designation", type logical}, {"A_Fiche_Accreditation", type logical},
        {"A_PV_Passation", type logical}, {"Statut_Conformite_DNCM", type text},
        {"Diplome_Row", type text}, {"Institution_Formation_Row", type text},
        {"Est_Forme_Row", type logical}, {"Alerte_Incoherence_Formation", type logical},
        {"Commentaire_Autres_Nettoye", type text}
    })
in
    Types

// 7. Fact_Recensement_Historique_CM
let
    Source = fn_ChargerCSV("Fact_Recensement_Historique_CM.csv"),
    Types = Table.TransformColumnTypes(Source, {
        {"id_cm", Int64.Type}, {"id_localisation", Int64.Type}, {"id_structure", Int64.Type},
        {"Nb_Soumissions_Brutes", Int64.Type}, {"Sexe", type text}, {"Langue", type text},
        {"Position_RH", type text}, {"Est_Forme_Recensement", type logical},
        {"Ecole_Formation_Recensement", type text}, {"Anciennete_Annees", Int64.Type},
        {"Nb_Postes_Declares", Int64.Type}, {"Nb_Postes_Extraits", Int64.Type},
        {"Lien_Pieces_Justificatives", type text}, {"Tranche_Anciennete", type text},
        {"Ecart_Parsing", Int64.Type}
    })
in
    Types

// 8. Fact_Postes_Recensement_Eclates
let
    Source = fn_ChargerCSV("Fact_Postes_Recensement_Eclates.csv"),
    Types = Table.TransformColumnTypes(Source, {
        {"id_poste_eclate", Int64.Type}, {"id_soumission_recensement", Int64.Type},
        {"id_cm", Int64.Type}, {"id_localisation", Int64.Type}, {"id_structure", Int64.Type},
        {"Rang_Poste", Int64.Type}, {"Intitule_Poste_Extrait", type text},
        {"Categorie_Poste_Deduit", type text}, {"Confiance_Extraction", type text}
    })
in
    Types

// 9. Fact_Inventaire_Biens_2026
let
    Source = fn_ChargerCSV("Fact_Inventaire_Biens_2026.csv"),
    Types = Table.TransformColumnTypes(Source, {
        {"id_inventaire", Int64.Type}, {"Date_Inventaire", type date},
        {"id_localisation", Int64.Type}, {"id_structure", Int64.Type}, {"id_cm", Int64.Type},
        {"Categorie_Bien", type text}, {"Designation_Bien", type text}, {"Code_Patrimoine", type text},
        {"Quantite", Int64.Type}, {"Etat_Bien", type text}, {"Valeur_Estimee_FCFA", Int64.Type},
        {"Observations", type text}
    })
in
    Types
*/

