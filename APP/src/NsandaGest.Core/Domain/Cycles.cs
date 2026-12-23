namespace NsandaGest.Core.Domain;

public static class EtablissementOuvert
{
    public const string Primaire = "PRIMAIRE";
    public const string Secondaire = "SECONDAIRE";
}

public static class FiliereScolaire
{
    public const string Generale = "GENERALE";
    public const string Technique = "TECHNIQUE";
    public const string Commun = "COMMUN";

    public static string Libelle(string code, string langue = "fr") => (code, langue) switch
    {
        (Technique, "en") => "Technical",
        (Technique, _) => "Technique",
        (Commun, "en") => "Common",
        (Commun, _) => "Commun",
        (_, "en") => "General",
        _ => "Général"
    };
}

public sealed record ContexteScolaire(
    string Etablissement,
    string SousSysteme,
    string? Filiere = null)
{
    public bool EstPrimaire => Etablissement == EtablissementOuvert.Primaire;
    public bool EstSecondaire => Etablissement == EtablissementOuvert.Secondaire;

    public string Libelle(string langue = "fr")
    {
        if (EstPrimaire)
            return langue == "en"
                ? $"Nursery & Primary · {SousSystemeScolaire.Libelle(SousSysteme, langue)}"
                : $"Maternelle & Primaire · {SousSystemeScolaire.Libelle(SousSysteme, langue)}";
        var fil = FiliereScolaire.Libelle(Filiere ?? FiliereScolaire.Generale, langue);
        return langue == "en"
            ? $"Secondary · {fil} · {SousSystemeScolaire.Libelle(SousSysteme, langue)}"
            : $"Secondaire · {fil} · {SousSystemeScolaire.Libelle(SousSysteme, langue)}";
    }

    public string ResumePedagogie(string langue = "fr")
    {
        if (string.Equals(SousSysteme, SousSystemeScolaire.Anglophone, StringComparison.OrdinalIgnoreCase))
            return langue == "en"
                ? "3 terms · CA 30% + Exam 70% · grades A–U"
                : "3 trimestres · CA 30 % + Exam 70 % · notes A–U";
        return langue == "en"
            ? "6 sequences · marks /20 · mentions"
            : "6 séquences · notation /20 · mentions";
    }

    public bool ClasseAdmise(ClasseInfo classe)
    {
        if (!string.Equals(classe.SousSysteme, SousSysteme, StringComparison.OrdinalIgnoreCase))
            return false;
        if (EstPrimaire)
            return classe.Cycle is CycleScolaire.Maternelle or CycleScolaire.Primaire;
        if (classe.Cycle != CycleScolaire.College)
            return false;
        if (!string.IsNullOrWhiteSpace(Filiere)
            && !string.Equals(classe.Filiere, Filiere, StringComparison.OrdinalIgnoreCase))
            return false;
        return true;
    }

    /// <summary>Clé d'isolement pédagogique : établissement | sous-système | filière.</summary>
    public string PorteeVerrou => ComposerPortee(Etablissement, SousSysteme, EstPrimaire ? "" : Filiere);

    public const string PorteeGlobale = "*";

    public static string ComposerPortee(string etablissement, string sousSysteme, string? filiere)
        => string.Equals(etablissement, EtablissementOuvert.Primaire, StringComparison.OrdinalIgnoreCase)
            ? $"{EtablissementOuvert.Primaire}|{sousSysteme}|"
            : $"{EtablissementOuvert.Secondaire}|{sousSysteme}|{filiere ?? FiliereScolaire.Generale}";

    public static string PorteeDepuisClasse(string cycle, string sousSysteme, string filiere)
    {
        var etb = cycle is CycleScolaire.Maternelle or CycleScolaire.Primaire
            ? EtablissementOuvert.Primaire
            : EtablissementOuvert.Secondaire;
        return ComposerPortee(etb, sousSysteme, etb == EtablissementOuvert.Primaire ? "" : filiere);
    }

    public static ContexteScolaire DepuisClasse(ClasseInfo classe)
        => new(
            classe.Cycle is CycleScolaire.Maternelle or CycleScolaire.Primaire
                ? EtablissementOuvert.Primaire
                : EtablissementOuvert.Secondaire,
            classe.SousSysteme,
            classe.Cycle == CycleScolaire.College ? classe.Filiere : null);

    public static string PorteeEffective()
        => CourantOrGlobale(ContexteSession.Courant);

    private static string CourantOrGlobale(ContexteScolaire? ctx)
        => ctx?.PorteeVerrou ?? PorteeGlobale;
}

public static class ContexteSession
{
    public static ContexteScolaire? Courant { get; set; }

    public static bool ClasseVisible(ClasseInfo classe)
        => Courant is null || Courant.ClasseAdmise(classe);
}

public static class AccesMetier
{
    public static bool Finances(string role)
        => role is Roles.Promoteur or Roles.Econome or Roles.Principal or Roles.DirecteurPrimaire;

    public static bool Inscriptions(string role)
        => role is Roles.Promoteur or Roles.Principal or Roles.DirecteurPrimaire;

    public static bool Notes(string role)
        => role is Roles.Promoteur or Roles.Principal or Roles.Censeur or Roles.Enseignant
            or Roles.DirecteurPrimaire or Roles.DirecteurMaternelle or Roles.ResponsableMaternelle;

    public static bool EmploiDuTemps(string role)
        => role is Roles.Promoteur or Roles.Principal or Roles.Censeur or Roles.Enseignant
            or Roles.SurvGen or Roles.DirecteurPrimaire;

    public static bool VieScolaire(string role)
        => role is Roles.Promoteur or Roles.Principal or Roles.Censeur or Roles.SurvGen
            or Roles.Enseignant or Roles.DirecteurPrimaire or Roles.DirecteurMaternelle;

    public static bool Paie(string role)
        => role is Roles.Promoteur or Roles.Econome or Roles.Censeur;

    public static bool Transport(string role)
        => role is Roles.Promoteur or Roles.Principal or Roles.Censeur or Roles.SurvGen
            or Roles.Econome or Roles.DirecteurPrimaire;

    public static bool Comptes(string role)
        => role is Roles.Promoteur or Roles.Principal or Roles.DirecteurPrimaire;

    public static bool Sauvegarde(string role)
        => role is Roles.Promoteur or Roles.Econome or Roles.Principal or Roles.DirecteurPrimaire;

    public static bool CartesIdentite(string role)
        => Inscriptions(role);

    public static bool Parametrage(string role)
        => role is Roles.Promoteur or Roles.Econome or Roles.Principal;

    public static bool ParametrageClasses(string role)
        => role is Roles.Promoteur or Roles.Principal;

    public static bool PeutOuvrirPrimaire(string role)
        => role is Roles.Promoteur or Roles.Econome or Roles.Enseignant or Roles.Parent
            or Roles.Principal or Roles.DirecteurPrimaire or Roles.DirecteurMaternelle
            or Roles.ResponsableMaternelle or Roles.SurvGen;

    public static bool PeutOuvrirSecondaire(string role)
        => role is Roles.Promoteur or Roles.Econome or Roles.Enseignant or Roles.Parent
            or Roles.Principal or Roles.Censeur or Roles.SurvGen;
}

public static class CycleScolaire
{
    public const string Maternelle = "MATERNELLE";
    public const string Primaire = "PRIMAIRE";
    public const string College = "COLLEGE";
    public const string Commun = "COMMUN";

    public static IReadOnlyList<string> Tous { get; } = [Maternelle, Primaire, College];

    public static string Libelle(string code, string langue = "fr") => (code, langue) switch
    {
        (Maternelle, "en") => "Nursery",
        (Maternelle, _) => "Maternelle",
        (Primaire, "en") => "Primary",
        (Primaire, _) => "Primaire",
        (College, "en") => "Secondary",
        (Commun, "en") => "Common",
        (Commun, _) => "Commun",
        _ => langue == "en" ? "College" : "Collège"
    };

    public static string Sigle(string code) => code switch
    {
        Maternelle => "MAT",
        Primaire => "PRI",
        _ => "COL"
    };
}

public static class SousSystemeScolaire
{
    public const string Francophone = "FRANCOPHONE";
    public const string Anglophone = "ANGLOPHONE";

    public static IReadOnlyList<string> Tous { get; } = [Francophone, Anglophone];

    public static string Libelle(string code, string langue = "fr") =>
        code == Anglophone ? "Anglophone" : "Francophone";

    public static string Sigle(string code) => code == Anglophone ? "EN" : "FR";
}

public static class TarifsTransport
{
    public const int Mensuel = 5000;
    public const int MoisParTrimestre = 3;
    public const int Trimestre = Mensuel * MoisParTrimestre;
    public const int TrimestresParAnnee = 3;
    public const int Annuel = Trimestre * TrimestresParAnnee;
    public const string PrefixeCode = "TRANSPORT";

    public static bool EstPoste(string? code)
        => !string.IsNullOrWhiteSpace(code)
           && code.StartsWith(PrefixeCode, StringComparison.OrdinalIgnoreCase);

    public static string Formater(int montant)
        => montant.ToString("N0", new System.Globalization.CultureInfo("fr-FR")) + " FCFA";
}

public static class StatutTransport
{
    public const string Embarque = "EMBARQUE";
    public const string ALecole = "A_LECOLE";
    public const string Retour = "RETOUR";
    public const string Depose = "DEPOSE";
    public const string Absent = "ABSENT";

    public static IReadOnlyList<string> Tous { get; } =
        [Embarque, ALecole, Retour, Depose, Absent];

    public static string Libelle(string code, string langue = "fr") => (code, langue) switch
    {
        (Embarque, "en") => "On the bus",
        (Embarque, _) => "Embarqué",
        (ALecole, "en") => "At school",
        (ALecole, _) => "À l'école",
        (Retour, "en") => "Returning",
        (Retour, _) => "Retour",
        (Depose, "en") => "Dropped off",
        (Depose, _) => "Déposé",
        (Absent, "en") => "Absent",
        (Absent, _) => "Absent",
        _ => langue == "en" ? "No update today" : "Pas de pointage aujourd'hui"
    };
}

public sealed record CircuitTransport(
    string Id,
    string Code,
    string LibelleFr,
    string LibelleEn,
    string? Vehicule,
    string? Chauffeur,
    string? TelephoneChauffeur)
{
    public string Libelle(string langue) => langue == "en" ? LibelleEn : LibelleFr;
}

public sealed record ArretTransport(
    string Id,
    string CircuitId,
    int Ordre,
    string LibelleFr,
    string LibelleEn,
    string HeureAller,
    string HeureRetour)
{
    public string Libelle(string langue) => langue == "en" ? LibelleEn : LibelleFr;
}

public sealed record InscriptionTransportInfo(
    string Id,
    string InscriptionId,
    string EleveNom,
    string ClasseLibelle,
    string CircuitId,
    string CircuitLibelle,
    string ArretId,
    string ArretLibelle,
    string HeureAller,
    string HeureRetour,
    bool Actif,
    int TransportDu = 0,
    int TransportRegle = 0)
{
    public int TransportSolde => TransportDu - TransportRegle;
}

public sealed record PointageTransportInfo(
    string Id,
    string DateIso,
    string Statut,
    string? Heure,
    string? Commentaire);

public sealed record SuiviTransportEnfant(
    bool Inscrit,
    string CircuitLibelle,
    string ArretLibelle,
    string HeureAller,
    string HeureRetour,
    string? Vehicule,
    string? Chauffeur,
    string? TelephoneChauffeur,
    string StatutDuJour,
    string? HeureStatut,
    IReadOnlyList<PointageTransportInfo> Historique)
{
    public static SuiviTransportEnfant Vide { get; } = new(
        false, string.Empty, string.Empty, string.Empty, string.Empty,
        null, null, null, string.Empty, null, Array.Empty<PointageTransportInfo>());
}
