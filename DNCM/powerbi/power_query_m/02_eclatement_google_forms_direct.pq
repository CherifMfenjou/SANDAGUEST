// ============================================================================
// POWER QUERY M — ÉCLATEMENT AUTOMATIQUE EN DIRECT D'UN EXPORT GOOGLE FORMS
// ============================================================================
// Permet d'éclater automatiquement une colonne multi-postes ("1- ...\n2- ...")
// sans aucune manipulation manuelle sous Excel (Text.Split + Table.ExpandListColumn).
// Remplacez CheminFichierGoogleForms par le chemin de votre export Excel/CSV
// ou par un connecteur Google Sheets.
// ============================================================================

let
    // 1. Chargement de l'export brut Google Forms
    CheminFichierGoogleForms = "C:\DNCM\Collecte d_information.xlsx",
    Source = Excel.Workbook(File.Contents(CheminFichierGoogleForms), null, true),
    Feuille = Source{[Item="Réponses au formulaire 1", Kind="Sheet"]}[Data],
    EnTetes = Table.PromoteHeaders(Feuille, [PromoteAllScalars=true]),

    // 2. Nettoyage systématique des noms de colonnes (suppression des espaces finaux)
    NomsNettoyes = Table.TransformColumnNames(EnTetes, each Text.Trim(_)),

    // 3. Normalisation de la région (EXTRÊME-NORD) et du nom CM
    ColPostes = "Bien vouloir lister les postes occupés suivant l'ordre des références",
    RegionNorm = Table.TransformColumns(NomsNettoyes, {
        {"REGION", each if Text.Upper(Text.Trim(Text.From(_))) = "EXTREME-NORD" then "EXTRÊME-NORD" else Text.Upper(Text.Trim(Text.From(_))), type text},
        {"Noms et Prénoms (Comptable-Matières)", each Text.Upper(Text.Trim(Text.From(_))), type text}
    }),

    // 4. Fonction M de nettoyage et découpage multi-postes
    fn_DecouperPostes = (texteBrut as nullable text) as list =>
        let
            t0 = if texteBrut = null then "" else Text.Replace(Text.Replace(texteBrut, "#(cr)#(lf)", "#(lf)"), "#(cr)", "#(lf)"),
            tTrim = Text.Trim(t0),
            estBruit = List.Contains({"", "ras", "/", "//", "-", ".", "aucun", "néant", "neant", "0"}, Text.Lower(tTrim)),
            // Remplace les points-virgules par des sauts de ligne pour un découpage uniforme
            tUnifie = Text.Replace(tTrim, ";", "#(lf)"),
            lignes = if estBruit then {} else Text.Split(tUnifie, "#(lf)"),
            // Supprime les préfixes numérotés simples ("1-", "01-", "1.", "1)") et espaces
            nettoyees = List.Transform(lignes, each
                let
                    s = Text.Trim(_),
                    s1 = if Text.Length(s) >= 2 and List.Contains({"-", ".", ")"}, Text.Middle(s, 1, 1)) and Text.Select(Text.Start(s, 1), {"0".."9"}) <> ""
                         then Text.Trim(Text.Range(s, 2))
                         else if Text.Length(s) >= 3 and List.Contains({"-", ".", ")"}, Text.Middle(s, 2, 1)) and Text.Length(Text.Select(Text.Start(s, 2), {"0".."9"})) = 2
                         then Text.Trim(Text.Range(s, 3))
                         else s
                in
                    Text.Trim(s1, {" ", ";", ".", "-", ":"})
            ),
            valides = List.Select(nettoyees, each _ <> "" and not List.Contains({"ras", "/", "//", "aucun", "néant"}, Text.Lower(_)))
        in
            valides,

    // 5. Ajout de la liste de postes et éclatement automatique en lignes
    AjoutListe = Table.AddColumn(RegionNorm, "Liste_Postes", each fn_DecouperPostes(Record.Field(_, ColPostes)), type list),
    AjoutNbExtraits = Table.AddColumn(AjoutListe, "Nb_Postes_Extraits_M", each List.Count([Liste_Postes]), Int64.Type),
    PostesEclates = Table.ExpandListColumn(AjoutNbExtraits, "Liste_Postes"),
    Renomme = Table.RenameColumns(PostesEclates, {{"Liste_Postes", "Intitule_Poste_Extrait"}}),
    FiltreNonVide = Table.SelectRows(Renomme, each [Intitule_Poste_Extrait] <> null and [Intitule_Poste_Extrait] <> ""),

    // 6. Sélection finale prête pour Power BI
    ColonnesFinales = Table.SelectColumns(FiltreNonVide, {
        "REGION",
        "Noms et Prénoms (Comptable-Matières)",
        "Administration d'origine",
        "Types de sevirce",
        "Sexe",
        "Langue d'expression",
        "Position",
        "Nombre de poste(s) occupé(s)",
        "Nb_Postes_Extraits_M",
        "Intitule_Poste_Extrait"
    })
in
    ColonnesFinales

