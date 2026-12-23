using NsandaGest.Core.Langue;

namespace NsandaGest.Core.Domain;

public sealed record Utilisateur(string Id, string Identifiant, string NomComplet, string Role, bool Actif, bool DoitChangerMdp = false);

public static class LocaliteEcole
{
    public const string Affichee = "NJIKPARA / MAGBA";
}

public sealed record Etablissement(
    string Id, string Denomination, string Sigle, string Devise,
    string? Telephone, string Localite, string? NomPromoteur, string? NomPrincipal);

public sealed record AnneeScolaire(
    string Id, string Code, string DateDebut, string DateFin, bool EnCours);

public sealed record PosteFraisInfo(
    string Id, string Code, string Libelle, int Montant, string Echeance);

public sealed record TarifClasseInfo(
    string ClasseId,
    string ClasseLibelle,
    string PosteId,
    string PosteCode,
    string PosteLibelle,
    int Montant)
{
    public string PosteLibelleAffiche(string langue = "fr") => FraisScolaires.LibellePoste(PosteLibelle, langue);
}

public static class FraisScolaires
{
    public static string LibellePoste(string codeOuLibelle, string langue = "fr")
    {
        if (string.IsNullOrWhiteSpace(codeOuLibelle)) return string.Empty;
        if (!string.Equals(langue, "en", StringComparison.OrdinalIgnoreCase)) return codeOuLibelle;

        var cle = codeOuLibelle.Trim().ToUpperInvariant();
        if (cle.Contains("INSCRIPTION")) return "Registration fee";
        if (cle.Contains("APEE")) return "PTA contribution";
        if (cle.Contains("PENSION")) return "Tuition fees";
        if (cle.Contains("TENUE")) return "School uniform";
        if (cle.Contains("TRANSPORT")) return "School transport";
        return codeOuLibelle;
    }
}

public sealed record Eleve(
    string Id, string Matricule, string Nom, string Prenoms, string Sexe,
    string? DateNaissance, string TuteurNom, string TuteurTelephone,
    string? MatriculeMinistere = null, string? PhotoChemin = null);

public sealed record Inscription(string Id, string EleveId, string AnneeId, string ClasseId, string Type, string Date);

public sealed record EcheancierLigne(string Id, string InscriptionId, string PosteFraisId, int MontantDu, int MontantRegle)
{
    public int Solde => MontantDu - MontantRegle;
}

public sealed record ClasseInfo(
    string Id,
    string Niveau,
    string Libelle,
    string Cycle = CycleScolaire.College,
    string SousSysteme = SousSystemeScolaire.Francophone,
    int OrdreAffichage = 0,
    string Filiere = FiliereScolaire.Generale)
{
    public string LibelleComplet(string langue = "fr")
        => $"{Libelle} · {CycleScolaire.Libelle(Cycle, langue)} · {SousSystemeScolaire.Sigle(SousSysteme)}";

    private static string LangueAffichage =>
        ContexteSession.Courant?.SousSysteme == SousSystemeScolaire.Anglophone ? "en" : "fr";

    public string CycleAffiche => CycleScolaire.Libelle(Cycle, LangueAffichage);
    public string SousSystemeAffiche => SousSystemeScolaire.Libelle(SousSysteme, LangueAffichage);
    public string FiliereAffiche => FiliereScolaire.Libelle(Filiere, LangueAffichage);
}

public sealed record EleveInscrit(
    string InscriptionId,
    string EleveId,
    string Matricule,
    string Nom,
    string Prenoms,
    string Sexe,
    string? DateNaissance,
    string TuteurNom,
    string TuteurTelephone,
    string ClasseId,
    string ClasseLibelle,
    string TypeInscription,
    string DateInscription,
    int TotalDu,
    int TotalRegle,
    string? MatriculeMinistere = null,
    string? PhotoChemin = null)
{
    public int Solde => TotalDu - TotalRegle;
    public string NomComplet => string.IsNullOrWhiteSpace(Prenoms) ? Nom : $"{Nom} {Prenoms}";
    public string SexeLibelle => Sexe == "F" ? "Fille" : "Garçon";
}

public sealed record EcritureCaisse(
    string Id, string NumeroPiece, string Type, int Montant, string? InscriptionId,
    string ModeReglement, string? NomPayeur, string DateOperation, string? Motif, string CreePar);

public sealed record VentilationPoste(string PosteCode, string PosteLibelle, int MontantImpute)
{
    public string PosteLibelleAffiche => FraisScolaires.LibellePoste(PosteCode, LangueUi.Code);
}

public sealed record LigneEcheancierInfo(string PosteCode, string PosteLibelle, int MontantDu, int MontantRegle, int Solde)
{
    public string PosteLibelleAffiche => FraisScolaires.LibellePoste(PosteCode, LangueUi.Code);
}

public sealed record RecuDetail(
    EcritureCaisse Ecriture,
    EleveInscrit? Eleve,
    IReadOnlyList<VentilationPoste> Ventilation,
    int SoldeRestant);

public sealed record EtatJourCaisse(
    string DateIso,
    int TotalEspeces,
    int TotalMobileMoney,
    int TotalCheque,
    int TotalGeneral,
    IReadOnlyList<EcritureCaisse> Ecritures);

public sealed record NoteSaisie(
    string SequenceId, string MatiereId, string EleveId, string TypeEval, decimal? Valeur);

public sealed record SequenceInfo(
    string Id,
    string AnneeId,
    int Numero,
    int Trimestre,
    string Libelle,
    string DateDebut,
    string DateFin,
    bool Verrouillee)
{
    public int TrimestreEffectif => Trimestre > 0 ? Trimestre : Math.Max(1, (Numero + 1) / 2);

    public string LibelleCourant => LibellePour(ContexteSession.Courant?.SousSysteme);

    public string LibellePour(string? sousSysteme)
    {
        if (PedagogieEstAnglophone(sousSysteme))
            return TrimestreEffectif switch
            {
                1 => "First Term",
                2 => "Second Term",
                3 => "Third Term",
                _ => $"Term {TrimestreEffectif}"
            };
        return $"Séquence {Numero}";
    }

    public override string ToString() => LibelleCourant;

    public static IReadOnlyList<SequenceInfo> PeriodesPour(IEnumerable<SequenceInfo> toutes, string? sousSysteme)
    {
        var list = toutes.ToList();
        if (!PedagogieEstAnglophone(sousSysteme))
            return list;
        return list
            .GroupBy(s => s.TrimestreEffectif)
            .OrderBy(g => g.Key)
            .Select(g => g.OrderBy(s => s.Numero).First())
            .ToList();
    }

    private static bool PedagogieEstAnglophone(string? sousSysteme)
        => string.Equals(sousSysteme, SousSystemeScolaire.Anglophone, StringComparison.OrdinalIgnoreCase);
}

public sealed record MatiereInfo(
    string Id,
    string Code,
    string Libelle,
    string Domaine,
    int Coefficient,
    string LibelleEn = "",
    string Filiere = FiliereScolaire.Commun,
    string Cycle = CycleScolaire.College)
{
    public string LibelleCourant => LibellePour(ContexteSession.Courant?.SousSysteme);

    public string CycleAffiche => CycleScolaire.Libelle(
        Cycle,
        ContexteSession.Courant?.SousSysteme == SousSystemeScolaire.Anglophone ? "en" : "fr");

    public string FiliereAffiche => FiliereScolaire.Libelle(
        Filiere,
        ContexteSession.Courant?.SousSysteme == SousSystemeScolaire.Anglophone ? "en" : "fr");

    public string LibellePour(string? sousSysteme) =>
        string.Equals(sousSysteme, SousSystemeScolaire.Anglophone, StringComparison.OrdinalIgnoreCase)
        && !string.IsNullOrWhiteSpace(LibelleEn)
            ? LibelleEn
            : Libelle;

    public bool AdmisePour(ClasseInfo classe)
    {
        if (classe.Cycle == CycleScolaire.Maternelle)
            return string.Equals(Cycle, CycleScolaire.Maternelle, StringComparison.OrdinalIgnoreCase);

        if (string.Equals(Cycle, CycleScolaire.Maternelle, StringComparison.OrdinalIgnoreCase))
            return false;

        if (!string.Equals(Cycle, CycleScolaire.Commun, StringComparison.OrdinalIgnoreCase)
            && !string.Equals(Cycle, classe.Cycle, StringComparison.OrdinalIgnoreCase))
            return false;

        if (classe.Cycle == CycleScolaire.College
            && !string.Equals(Filiere, FiliereScolaire.Commun, StringComparison.OrdinalIgnoreCase)
            && !string.Equals(Filiere, classe.Filiere, StringComparison.OrdinalIgnoreCase))
            return false;

        return true;
    }

    public override string ToString() => LibelleCourant;
}

public sealed record LigneBulletinMatiere(
    string MatiereId,
    string MatiereCode,
    string MatiereLibelle,
    string Domaine,
    int Coefficient,
    decimal? NoteInt,
    decimal? NoteDev,
    decimal? NoteSeq,
    decimal? Moyenne,
    bool Evaluee,
    int? RangMatiere,
    string Appreciation,
    string? Grade = null);

public sealed record BulletinSynthese(
    string InscriptionId,
    string EleveId,
    string Matricule,
    string Nom,
    string Prenoms,
    string ClasseId,
    string ClasseLibelle,
    string SequenceId,
    string SequenceLibelle,
    IReadOnlyList<LigneBulletinMatiere> LignesMatieres,
    decimal? MoyenneGenerale,
    int? Rang,
    int EffectifClasse,
    bool ExAequo,
    bool NonClasse,
    string Mention,
    int TotalAbsences,
    int TotalSanctions,
    string QrTexte,
    string Cycle = CycleScolaire.College,
    string Filiere = FiliereScolaire.Generale,
    string? MatriculeMinistere = null,
    string? PhotoChemin = null,
    string SousSysteme = SousSystemeScolaire.Francophone)
{
    public string NomComplet => string.IsNullOrWhiteSpace(Prenoms) ? Nom : $"{Nom} {Prenoms}";
    public bool EstPrimaireOuMaternelle => Cycle is CycleScolaire.Maternelle or CycleScolaire.Primaire;
    public bool EstAnglophone => SousSysteme == SousSystemeScolaire.Anglophone;
}

public sealed record AgentInfo(
    string Id,
    string Nom,
    string Prenoms,
    string? Telephone,
    string TypeContrat,
    int SalaireMensuel,
    int TauxHoraire,
    string? UtilisateurId = null)
{
    public string NomComplet => string.IsNullOrWhiteSpace(Prenoms) ? Nom : $"{Nom} {Prenoms}";
    public bool EstTitulaire => TypeContrat == "TITULAIRE";
    public bool EstVacataire => TypeContrat == "VACATAIRE";
    public string RemunerationTexte => EstTitulaire
        ? $"{SalaireMensuel.ToString("N0", new System.Globalization.CultureInfo("fr-FR"))} FCFA"
        : $"{TauxHoraire.ToString("N0", new System.Globalization.CultureInfo("fr-FR"))} FCFA/h";
}

public sealed record AffectationInfo(
    string Id,
    string AnneeId,
    string AgentId,
    string AgentNomComplet,
    string MatiereId,
    string MatiereLibelle,
    string ClasseId,
    string ClasseLibelle)
{
    public string DescriptionComplete => $"{AgentNomComplet} - {MatiereLibelle} ({ClasseLibelle})";
    public string LibelleCours => $"{MatiereLibelle} · {AgentNomComplet}";
}

public sealed record SeanceInfo(
    string Id,
    string AffectationId,
    string AgentNomComplet,
    string MatiereLibelle,
    string ClasseLibelle,
    string DateSeance,
    decimal DureeHeures,
    bool Faite,
    bool Visee,
    string? ContenuLecon);

public sealed record BulletinPaieInfo(
    string Id,
    string AgentId,
    string AgentNomComplet,
    string TypeContrat,
    int SalaireOuTaux,
    string Periode,
    decimal Heures,
    int Brut,
    int Retenues,
    int Net,
    string? CalculePar,
    string? ValidePar,
    string? PayePar = null,
    string? DatePaiement = null,
    int MontantVerse = 0)
{
    public bool EstValide => !string.IsNullOrEmpty(ValidePar);
    public int ResteAPayer => Math.Max(0, Net - MontantVerse);
    public bool EstPaye => ResteAPayer <= 0;
    public bool EstAvance => MontantVerse > 0 && ResteAPayer > 0;
}

public sealed record AuditNoteInfo(
    string Id,
    string DateHeure,
    string Utilisateur,
    string Action,
    string? SequenceId,
    string? ClasseId,
    string? MatiereId,
    string Detail);

// -----------------------------------------------------------------------------
// Vie scolaire (Lot 5)
// -----------------------------------------------------------------------------

public sealed record AbsenceInfo(
    string Id,
    string InscriptionId,
    string Matricule,
    string NomEleve,
    string ClasseNom,
    string DateAbsence,
    bool Justifiee,
    string? Motif);

public sealed record SanctionInfo(
    string Id,
    string InscriptionId,
    string Matricule,
    string NomEleve,
    string ClasseNom,
    string DateSanction,
    string Nature,
    string NatureLibelle,
    string Motif);

public static class NatureSanction
{
    public const string Avertissement = "AVERTISSEMENT";
    public const string Blame = "BLAME";
    public const string Travail = "TRAVAIL";
    public const string ExclusionCours = "EXCLUSION_COURS";
    public const string ExclusionTemp = "EXCLUSION_TEMP";
    public const string Conseil = "CONSEIL";

    public static string ObtenirLibelle(string code) => code switch
    {
        Avertissement => "Avertissement",
        Blame => "Blâme",
        Travail => "Travail d’intérêt collectif",
        ExclusionCours => "Exclusion de cours",
        ExclusionTemp => "Exclusion temporaire",
        Conseil => "Conseil de discipline",
        _ => code
    };

    public static bool EstLourde(string code) =>
        code == ExclusionTemp || code == Conseil;

    public static readonly IReadOnlyList<(string Code, string Libelle, bool EstLourde)> Toutes = new[]
    {
        (Avertissement, "Avertissement", false),
        (Blame, "Blâme", false),
        (Travail, "Travail d’intérêt collectif", false),
        (ExclusionCours, "Exclusion de cours", false),
        (ExclusionTemp, "Exclusion temporaire", true),
        (Conseil, "Conseil de discipline", true)
    };
}

// -----------------------------------------------------------------------------
// Portails lecture (Lot 6)
// -----------------------------------------------------------------------------

public sealed record LienParentEleve(string UtilisateurId, string EleveId);

public sealed record EleveMiroir(
    string EleveId,
    string InscriptionId,
    string Matricule,
    string Nom,
    string Prenoms,
    string ClasseLibelle,
    int TotalDu,
    int TotalRegle,
    int Solde,
    IReadOnlyList<LigneEcheancierInfo> Echeancier);

public sealed record UtilisateurMiroir(
    string Identifiant,
    string NomComplet,
    string Role,
    string MotDePasseHache);

// -----------------------------------------------------------------------------
// Emploi du temps (saisie manuelle, RG-411)
// -----------------------------------------------------------------------------

public static class JourSemaine
{
    public static readonly IReadOnlyList<(int Numero, string Libelle)> JoursOuvres = new[]
    {
        (1, "Lundi"),
        (2, "Mardi"),
        (3, "Mercredi"),
        (4, "Jeudi"),
        (5, "Vendredi")
    };

    public static string Libelle(int jour, string? langue = null)
    {
        var en = EstAnglais(langue);
        return jour switch
        {
            1 => en ? "Monday" : "Lundi",
            2 => en ? "Tuesday" : "Mardi",
            3 => en ? "Wednesday" : "Mercredi",
            4 => en ? "Thursday" : "Jeudi",
            5 => en ? "Friday" : "Vendredi",
            _ => en ? $"Day {jour}" : $"Jour {jour}"
        };
    }

    internal static bool EstAnglais(string? langue)
        => string.Equals(langue, "en", StringComparison.OrdinalIgnoreCase)
           || (langue is null && ContexteSession.Courant?.SousSysteme == SousSystemeScolaire.Anglophone);
}

public sealed record CreneauHoraire(
    string Id,
    string AnneeId,
    int Ordre,
    string HeureDebut,
    string HeureFin,
    string Libelle,
    bool EstPause)
{
    public string Plage => $"{HeureDebut} - {HeureFin}";

    public string LibelleCourant => LibellePour(JourSemaine.EstAnglais(null) ? "en" : "fr");

    public string LibellePour(string langue)
    {
        if (!string.Equals(langue, "en", StringComparison.OrdinalIgnoreCase))
            return Libelle;
        if (EstPause)
            return Ordre == 7 || Libelle.Contains("midi", StringComparison.OrdinalIgnoreCase) ? "Lunch" : "Break";
        var numero = Ordre switch
        {
            <= 3 => Ordre,
            <= 6 => Ordre - 1,
            _ => Ordre - 2
        };
        return $"Period {numero}";
    }
}

public sealed record SeanceEdtInfo(
    string Id,
    string AnneeId,
    string ClasseId,
    string ClasseLibelle,
    int Jour,
    string CreneauId,
    string AffectationId,
    string AgentId,
    string AgentNomComplet,
    string MatiereId,
    string MatiereLibelle,
    string? Salle);

public sealed record GrilleEdt(
    string ClasseId,
    string ClasseLibelle,
    IReadOnlyList<CreneauHoraire> Creneaux,
    IReadOnlyList<SeanceEdtInfo> Seances);

