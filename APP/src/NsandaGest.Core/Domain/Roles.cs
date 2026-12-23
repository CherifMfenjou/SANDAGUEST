namespace NsandaGest.Core.Domain;

public static class Roles
{
    public const string Promoteur = "PROMOTEUR";
    public const string Principal = "PRINCIPAL";
    public const string Censeur = "CENSEUR";
    public const string SurvGen = "SURVGEN";
    public const string Econome = "ECONOME";
    public const string Secretaire = "SECRETAIRE";
    public const string Enseignant = "ENSEIGNANT";
    public const string Parent = "PARENT";
    public const string DirecteurPrimaire = "DIRECTEUR_PRIMAIRE";
    public const string DirecteurMaternelle = "DIRECTEUR_MATERNELLE";
    public const string ResponsableMaternelle = "RESPONSABLE_MATERNELLE";

    public static readonly IReadOnlySet<string> Tous = new HashSet<string>
    {
        Promoteur, Principal, Censeur, SurvGen, Econome, Enseignant, Parent,
        DirecteurPrimaire, DirecteurMaternelle, ResponsableMaternelle
    };

    public static string LibelleFrancais(string role) => Libelle(role, "fr");

    public static string Libelle(string role, string langue = "fr")
    {
        var en = string.Equals(langue, "en", StringComparison.OrdinalIgnoreCase);
        return role switch
        {
            Principal => en ? "Principal" : "Principal",
            Promoteur => en ? "Promoter" : "Promoteur",
            Censeur => en ? "Vice-principal" : "Censeur",
            SurvGen => en ? "Senior supervisor" : "Surveillant général",
            Econome => en ? "Bursar" : "Économe",
            Secretaire => en ? "Secretary" : "Secrétaire",
            Enseignant => en ? "Teacher" : "Enseignant",
            Parent => en ? "Parent" : "Parent d'élève",
            DirecteurPrimaire => en ? "Head of primary" : "Directeur du primaire",
            DirecteurMaternelle => en ? "Head of nursery" : "Direction de la maternelle",
            ResponsableMaternelle => en ? "Nursery supervisor" : "Responsable de la maternelle",
            _ => role
        };
    }

    public static IReadOnlyList<(string Code, string Libelle)> RolesCreables => new (string, string)[]
    {
        (Parent, "Parent d'élève"),
        (Censeur, "Censeur (secondaire)"),
        (Econome, "Économe"),
        (SurvGen, "Surveillant général"),
        (Enseignant, "Enseignant"),
        (Promoteur, "Promoteur"),
        (Principal, "Principal (secondaire)"),
        (DirecteurPrimaire, "Directeur du primaire"),
        (DirecteurMaternelle, "Direction de la maternelle"),
        (ResponsableMaternelle, "Responsable de la maternelle")
    };
}

public static class TypeEcriture
{
    public const string Encaissement = "ENCAISSEMENT";
    public const string ContrePassation = "CONTRE_PASSATION";
    public const string Sortie = "SORTIE";
}

public static class TypeEval
{
    public const string Interrogation = "INT";
    public const string Devoir = "DEV";
    public const string Sequentialle = "SEQ";
    public const string Ca = "CA";
    public const string Exam = "EXAM";

    public static int Poids(string type) => type switch
    {
        Interrogation => 1,
        Devoir => 2,
        Sequentialle => 2,
        Ca => 3,
        Exam => 7,
        _ => 1
    };
}
