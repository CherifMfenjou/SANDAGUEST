// ============================================================================
// POWER QUERY M — CONNECTEUR LIVE JOTFORM -> GOOGLE SHEETS (INVENTAIRE 2026)
// ============================================================================
// Formulaire source : https://form.jotform.com/ambiserge/mission_invetaire_2026
// Remplace la table modèle vide Fact_Inventaire_Biens_2026 dès que l'intégration
// JotForm -> Google Sheets est activée.
// ============================================================================

let
    // Remplacez par l'ID de votre Google Sheet connecté à JotForm
    GoogleSheetID = "VOTRE_GOOGLE_SHEET_ID_ICI",
    GidOnglet = "0",
    UrlCsv = "https://docs.google.com/spreadsheets/d/" & GoogleSheetID & "/export?format=csv&gid=" & GidOnglet,

    Source = Csv.Document(Web.Contents(UrlCsv), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    EnTetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    NomsPropres = Table.TransformColumnNames(EnTetes, each Text.Trim(_)),

    // Standardisation des types vers le schéma cible Fact_Inventaire_Biens_2026
    IndexId = Table.AddIndexColumn(NomsPropres, "id_inventaire", 1, 1, Int64.Type),
    Types = Table.TransformColumnTypes(IndexId, {
        {"Date_Inventaire", type date},
        {"Quantite", Int64.Type},
        {"Valeur_Estimee_FCFA", Int64.Type}
    })
in
    Types

