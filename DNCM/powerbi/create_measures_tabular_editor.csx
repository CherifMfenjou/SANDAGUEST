// ============================================================================
// SCRIPT TABULAR EDITOR 2 — INJECTION AUTOMATIQUE DES MESURES DAX DNCM
// ============================================================================
// Mode d'emploi :
//   1. Dans Power BI Desktop, créez une table vide "_Mesures" (Entrer des données).
//   2. Ouvrez Tabular Editor 2 depuis Outils externes.
//   3. Onglet "Advanced Scripting" -> Collez ce script -> Cliquez sur "Run" (F5).
//   4. Enregistrez (Ctrl+S) pour pousser les 42 mesures dans Power BI Desktop.
// ============================================================================

var measureTableName = "_Mesures";
Table mTable = null;

if (Model.Tables.Contains(measureTableName)) {
    mTable = Model.Tables[measureTableName];
} else {
    mTable = Model.AddCalculatedTable(measureTableName, "{ 0 }");
}

// Définition : Tuple(Nom, Expression, DisplayFolder, FormatString)
var measures = new[] {
    // 01 - Couverture & Missions Brigade
    Tuple.Create("Total Postes Contrôlés", "COUNTROWS( Fact_Postes_Controles_Brigade )", "01 - Couverture & Missions Brigade", "#,##0"),
    Tuple.Create("Postes Pourvus", "CALCULATE( COUNTROWS( Fact_Postes_Controles_Brigade ), Fact_Postes_Controles_Brigade[Est_Poste_Vacant] = FALSE() )", "01 - Couverture & Missions Brigade", "#,##0"),
    Tuple.Create("Postes Vacants", "CALCULATE( COUNTROWS( Fact_Postes_Controles_Brigade ), Fact_Postes_Controles_Brigade[Est_Poste_Vacant] = TRUE() )", "01 - Couverture & Missions Brigade", "#,##0"),
    Tuple.Create("% Postes Vacants", "DIVIDE( [Postes Vacants], [Total Postes Contrôlés], 0 )", "01 - Couverture & Missions Brigade", "0.0 %"),
    Tuple.Create("Nb Comptables-Matières Uniques", "CALCULATE( DISTINCTCOUNT( Fact_Postes_Controles_Brigade[id_cm] ), Fact_Postes_Controles_Brigade[id_cm] > 0 )", "01 - Couverture & Missions Brigade", "#,##0"),
    Tuple.Create("Nb Ordonnateurs Uniques", "CALCULATE( DISTINCTCOUNT( Fact_Postes_Controles_Brigade[id_ordonnateur] ), Fact_Postes_Controles_Brigade[id_ordonnateur] > 0 )", "01 - Couverture & Missions Brigade", "#,##0"),
    Tuple.Create("Nb Ministères / Structures Couverts", "CALCULATE( DISTINCTCOUNT( Dim_Structure[Sigle_Structure] ), CROSSFILTER( Fact_Postes_Controles_Brigade[id_structure], Dim_Structure[id_structure], Both ), Dim_Structure[Sigle_Structure] <> \"Non renseigné\" )", "01 - Couverture & Missions Brigade", "#,##0"),
    Tuple.Create("Nb Départements Couverts", "CALCULATE( DISTINCTCOUNT( Dim_Localisation[Departement] ), CROSSFILTER( Fact_Postes_Controles_Brigade[id_localisation], Dim_Localisation[id_localisation], Both ), Dim_Localisation[Departement] <> \"Non renseigné\" )", "01 - Couverture & Missions Brigade", "#,##0"),
    Tuple.Create("Nb Arrondissements Couverts", "CALCULATE( DISTINCTCOUNT( Dim_Localisation[Arrondissement] ), CROSSFILTER( Fact_Postes_Controles_Brigade[id_localisation], Dim_Localisation[id_localisation], Both ), Dim_Localisation[Arrondissement] <> \"Non renseigné\" )", "01 - Couverture & Missions Brigade", "#,##0"),
    Tuple.Create("Part Nationale (%)", "DIVIDE( [Total Postes Contrôlés], CALCULATE( [Total Postes Contrôlés], ALL( Dim_Localisation ), ALL( Dim_Structure ) ), 0 )", "01 - Couverture & Missions Brigade", "0.0 %"),

    // 02 - Cumul de Postes & Surcharge
    Tuple.Create("Ratio Postes / CM", "DIVIDE( [Postes Pourvus], [Nb Comptables-Matières Uniques], 0 )", "02 - Cumul de Postes & Surcharge", "0.00"),
    Tuple.Create("Max Postes par CM", "VAR _Agents = FILTER( VALUES( Fact_Postes_Controles_Brigade[id_cm] ), Fact_Postes_Controles_Brigade[id_cm] > 0 ) RETURN MAXX( _Agents, CALCULATE( COUNTROWS( Fact_Postes_Controles_Brigade ) ) )", "02 - Cumul de Postes & Surcharge", "#,##0"),
    Tuple.Create("Nb CM en Cumul (>= 2)", "CALCULATE( DISTINCTCOUNT( Fact_Postes_Controles_Brigade[id_cm] ), Fact_Postes_Controles_Brigade[id_cm] > 0, Dim_ComptableMatieres[Nb_Postes_Controles_Reels] >= 2 )", "02 - Cumul de Postes & Surcharge", "#,##0"),
    Tuple.Create("% CM en Cumul", "DIVIDE( [Nb CM en Cumul (>= 2)], [Nb Comptables-Matières Uniques], 0 )", "02 - Cumul de Postes & Surcharge", "0.0 %"),
    Tuple.Create("Nb CM en Surcharge (>= 5)", "CALCULATE( DISTINCTCOUNT( Fact_Postes_Controles_Brigade[id_cm] ), Fact_Postes_Controles_Brigade[id_cm] > 0, Dim_ComptableMatieres[Nb_Postes_Controles_Reels] >= 5 )", "02 - Cumul de Postes & Surcharge", "#,##0"),
    Tuple.Create("Nb CM en Hyper-Cumul (>= 10)", "CALCULATE( DISTINCTCOUNT( Fact_Postes_Controles_Brigade[id_cm] ), Fact_Postes_Controles_Brigade[id_cm] > 0, Dim_ComptableMatieres[Nb_Postes_Controles_Reels] >= 10 )", "02 - Cumul de Postes & Surcharge", "#,##0"),
    Tuple.Create("% Postes détenus par CM en Surcharge", "VAR _PostesSurcharge = CALCULATE( COUNTROWS( Fact_Postes_Controles_Brigade ), Fact_Postes_Controles_Brigade[id_cm] > 0, Dim_ComptableMatieres[Nb_Postes_Controles_Reels] >= 5 ) RETURN DIVIDE( _PostesSurcharge, [Postes Pourvus], 0 )", "02 - Cumul de Postes & Surcharge", "0.0 %"),
    Tuple.Create("Nb CM Multi-Départements", "CALCULATE( DISTINCTCOUNT( Fact_Postes_Controles_Brigade[id_cm] ), Fact_Postes_Controles_Brigade[id_cm] > 0, Dim_ComptableMatieres[Nb_Departements_Intervention] >= 2 )", "02 - Cumul de Postes & Surcharge", "#,##0"),
    Tuple.Create("Nb CM Multi-Structures", "CALCULATE( DISTINCTCOUNT( Fact_Postes_Controles_Brigade[id_cm] ), Fact_Postes_Controles_Brigade[id_cm] > 0, Dim_ComptableMatieres[Nb_Structures_Intervention] >= 2 )", "02 - Cumul de Postes & Surcharge", "#,##0"),

    // 03 - Normalisation & Conformité Réglementaire
    Tuple.Create("Nb Postes avec Acte de Nomination", "CALCULATE( COUNTROWS( Fact_Postes_Controles_Brigade ), Fact_Postes_Controles_Brigade[A_Acte_Nomination] = TRUE() )", "03 - Normalisation & Conformité Réglementaire", "#,##0"),
    Tuple.Create("% Acte de Nomination", "DIVIDE( [Nb Postes avec Acte de Nomination], [Total Postes Contrôlés], 0 )", "03 - Normalisation & Conformité Réglementaire", "0.0 %"),
    Tuple.Create("Nb Postes Accrédités", "CALCULATE( COUNTROWS( Fact_Postes_Controles_Brigade ), Fact_Postes_Controles_Brigade[A_Fiche_Accreditation] = TRUE() )", "03 - Normalisation & Conformité Réglementaire", "#,##0"),
    Tuple.Create("% Fiche d'Accréditation", "DIVIDE( [Nb Postes Accrédités], [Total Postes Contrôlés], 0 )", "03 - Normalisation & Conformité Réglementaire", "0.0 %"),
    Tuple.Create("Nb Postes Désignation Seule", "CALCULATE( COUNTROWS( Fact_Postes_Controles_Brigade ), Fact_Postes_Controles_Brigade[Statut_Conformite_DNCM] = \"Désignation simple\" )", "03 - Normalisation & Conformité Réglementaire", "#,##0"),
    Tuple.Create("Nb Postes avec PV de Passation", "CALCULATE( COUNTROWS( Fact_Postes_Controles_Brigade ), Fact_Postes_Controles_Brigade[A_PV_Passation] = TRUE() )", "03 - Normalisation & Conformité Réglementaire", "#,##0"),
    Tuple.Create("Nb Postes Sans Acte", "CALCULATE( COUNTROWS( Fact_Postes_Controles_Brigade ), Fact_Postes_Controles_Brigade[Statut_Conformite_DNCM] = \"Irrégulier / Sans acte\" )", "03 - Normalisation & Conformité Réglementaire", "#,##0"),
    Tuple.Create("Indice Global de Conformité DNCM (%)", "VAR _Score = SUMX( Fact_Postes_Controles_Brigade, SWITCH( Fact_Postes_Controles_Brigade[Statut_Conformite_DNCM], \"Conforme complet\", 1.0, \"Partiellement conforme\", 0.6, \"Désignation simple\", 0.3, 0.0 ) ) RETURN DIVIDE( _Score, [Total Postes Contrôlés], 0 )", "03 - Normalisation & Conformité Réglementaire", "0.0 %"),

    // 04 - Qualification & Besoins Formation (CFCM / ENAM)
    Tuple.Create("Nb Postes gérés par CM Formé", "CALCULATE( COUNTROWS( Fact_Postes_Controles_Brigade ), Fact_Postes_Controles_Brigade[Est_Forme_Row] = TRUE() )", "04 - Qualification & Besoins Formation (CFCM / ENAM)", "#,##0"),
    Tuple.Create("% Postes gérés par CM Formé", "DIVIDE( [Nb Postes gérés par CM Formé], [Total Postes Contrôlés], 0 )", "04 - Qualification & Besoins Formation (CFCM / ENAM)", "0.0 %"),
    Tuple.Create("% CM Uniques CFCM", "DIVIDE( CALCULATE( DISTINCTCOUNT( Fact_Postes_Controles_Brigade[id_cm] ), Fact_Postes_Controles_Brigade[id_cm] > 0, Dim_ComptableMatieres[Diplome_Consolide] = \"CFCM\" ), [Nb Comptables-Matières Uniques], 0 )", "04 - Qualification & Besoins Formation (CFCM / ENAM)", "0.0 %"),
    Tuple.Create("% CM Uniques ENAM", "DIVIDE( CALCULATE( DISTINCTCOUNT( Fact_Postes_Controles_Brigade[id_cm] ), Fact_Postes_Controles_Brigade[id_cm] > 0, Dim_ComptableMatieres[Diplome_Consolide] = \"ENAM\" ), [Nb Comptables-Matières Uniques], 0 )", "04 - Qualification & Besoins Formation (CFCM / ENAM)", "0.0 %"),
    Tuple.Create("% CM Uniques Non Formés", "DIVIDE( CALCULATE( DISTINCTCOUNT( Fact_Postes_Controles_Brigade[id_cm] ), Fact_Postes_Controles_Brigade[id_cm] > 0, Dim_ComptableMatieres[Est_Forme] = FALSE() ), [Nb Comptables-Matières Uniques], 0 )", "04 - Qualification & Besoins Formation (CFCM / ENAM)", "0.0 %"),
    Tuple.Create("Nb Anomalies Diplôme vs École", "CALCULATE( COUNTROWS( Fact_Postes_Controles_Brigade ), Fact_Postes_Controles_Brigade[Alerte_Incoherence_Formation] = TRUE() )", "04 - Qualification & Besoins Formation (CFCM / ENAM)", "#,##0"),

    // 05 - Profil RH & Comparatif Recensement
    Tuple.Create("Nb CM Recensés (Historique)", "DISTINCTCOUNT( Fact_Recensement_Historique_CM[id_cm] )", "05 - Profil RH & Comparatif Recensement", "#,##0"),
    Tuple.Create("Total Postes Éclatés (Historique)", "COUNTROWS( Fact_Postes_Recensement_Eclates )", "05 - Profil RH & Comparatif Recensement", "#,##0"),
    Tuple.Create("% Femmes (CM)", "DIVIDE( CALCULATE( DISTINCTCOUNT( Fact_Recensement_Historique_CM[id_cm] ), Fact_Recensement_Historique_CM[Sexe] = \"Féminin\" ), [Nb CM Recensés (Historique)], 0 )", "05 - Profil RH & Comparatif Recensement", "0.0 %"),
    Tuple.Create("% Anglophones (CM)", "DIVIDE( CALCULATE( DISTINCTCOUNT( Fact_Recensement_Historique_CM[id_cm] ), Fact_Recensement_Historique_CM[Langue] = \"Anglais\" ), [Nb CM Recensés (Historique)], 0 )", "05 - Profil RH & Comparatif Recensement", "0.0 %"),
    Tuple.Create("Nb Retraités Recensés", "CALCULATE( DISTINCTCOUNT( Fact_Recensement_Historique_CM[id_cm] ), Fact_Recensement_Historique_CM[Position_RH] = \"Retraité\" )", "05 - Profil RH & Comparatif Recensement", "#,##0"),
    Tuple.Create("% Retraités", "DIVIDE( [Nb Retraités Recensés], [Nb CM Recensés (Historique)], 0 )", "05 - Profil RH & Comparatif Recensement", "0.0 %"),
    Tuple.Create("Ancienneté Moyenne (Ans)", "AVERAGE( Fact_Recensement_Historique_CM[Anciennete_Annees] )", "05 - Profil RH & Comparatif Recensement", "0.0"),
    Tuple.Create("Taux de Recouvrement Brigade vs Recensement", "DIVIDE( CALCULATE( DISTINCTCOUNT( Dim_ComptableMatieres[id_cm] ), Dim_ComptableMatieres[Source_Presence] = \"Commun aux deux bases\" ), [Nb CM Recensés (Historique)], 0 )", "05 - Profil RH & Comparatif Recensement", "0.0 %"),

    // 06 - Qualité de Données & Dynamique UI
    Tuple.Create("Score de Complétude (%)", "VAR _Total = [Total Postes Contrôlés] VAR _S = CALCULATE( COUNTROWS( Fact_Postes_Controles_Brigade ), Dim_Structure[Sigle_Structure] <> \"Non renseigné\" ) VAR _A = CALCULATE( COUNTROWS( Fact_Postes_Controles_Brigade ), Dim_Localisation[Arrondissement] <> \"Non renseigné\" ) VAR _O = CALCULATE( COUNTROWS( Fact_Postes_Controles_Brigade ), Fact_Postes_Controles_Brigade[id_ordonnateur] > 0 ) VAR _C = [Postes Pourvus] VAR _Act = _Total - [Nb Postes Sans Acte] RETURN DIVIDE( _S + _A + _O + _C + _Act, _Total * 5, 0 )", "06 - Qualité de Données & Dynamique UI", "0.0 %"),
    Tuple.Create("Titre Dynamique Filtre", "VAR _Reg = IF( ISFILTERED( Dim_Localisation[Region] ), CONCATENATEX( VALUES( Dim_Localisation[Region] ), Dim_Localisation[Region], \", \" ), \"Toutes les 10 Régions\" ) VAR _Str = IF( ISFILTERED( Dim_Structure[Sigle_Structure] ), CONCATENATEX( VALUES( Dim_Structure[Sigle_Structure] ), Dim_Structure[Sigle_Structure], \", \" ), \"Toutes Structures\" ) RETURN \"Périmètre actif : \" & _Reg & \" | \" & _Str", "06 - Qualité de Données & Dynamique UI", ""),
    Tuple.Create("Couleur Alerte Surcharge", "VAR _M = [Max Postes par CM] RETURN SWITCH( TRUE(), _M >= 10, \"#B03A2E\", _M >= 5, \"#C99700\", _M >= 2, \"#2E86C1\", \"#0B5345\" )", "06 - Qualité de Données & Dynamique UI", ""),

    // 07 - Module Inventaire 2026
    Tuple.Create("Total Biens Inventoriés (2026)", "COALESCE( SUM( Fact_Inventaire_Biens_2026[Quantite] ), 0 )", "07 - Module Inventaire 2026", "#,##0"),
    Tuple.Create("Valeur Patrimoine Estimée FCFA (2026)", "COALESCE( SUM( Fact_Inventaire_Biens_2026[Valeur_Estimee_FCFA] ), 0 )", "07 - Module Inventaire 2026", "#,##0 \"FCFA\""),
    Tuple.Create("% Biens Hors Service ou À Réformer (2026)", "DIVIDE( CALCULATE( SUM( Fact_Inventaire_Biens_2026[Quantite] ), Fact_Inventaire_Biens_2026[Etat_Bien] IN { \"Hors service\", \"À réformer\" } ), [Total Biens Inventoriés (2026)], 0 )", "07 - Module Inventaire 2026", "0.0 %")
};

foreach (var m in measures) {
    if (mTable.Measures.Contains(m.Item1)) {
        mTable.Measures[m.Item1].Expression = m.Item2;
        mTable.Measures[m.Item1].DisplayFolder = m.Item3;
        if (!string.IsNullOrEmpty(m.Item4)) mTable.Measures[m.Item1].FormatString = m.Item4;
    } else {
        var nm = mTable.AddMeasure(m.Item1, m.Item2, m.Item3);
        if (!string.IsNullOrEmpty(m.Item4)) nm.FormatString = m.Item4;
    }
}

Info("Succès : " + measures.Length + " mesures DAX DNCM injectées dans la table " + measureTableName + ".");

