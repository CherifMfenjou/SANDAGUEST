using NsandaGest.Core.Domain;

namespace NsandaGest.Core.Calculs;

public readonly record struct MoyenneMatiere(decimal? Valeur, int Coefficient, bool Evaluee);
public readonly record struct RangEleve(string EleveId, decimal Moyenne, int Rang, bool ExAequo, bool NonClasse);

public static class Pedagogie
{
    /// <summary>Moyenne pondérée d'une matière. Les évaluations nulles (ABJ) sont ignorées.</summary>
    public static decimal? MoyenneMatiere(IEnumerable<(string TypeEval, decimal? Note)> evaluations)
    {
        var retenu = evaluations
            .Select(e => (Poids: TypeEval.Poids(e.TypeEval), e.Note))
            .Where(e => e.Note is not null)
            .ToList();
        if (retenu.Count == 0) return null;
        var num = retenu.Sum(e => e.Note!.Value * e.Poids);
        var den = retenu.Sum(e => e.Poids);
        return Math.Round(num / den, 2, MidpointRounding.AwayFromZero);
    }

    /// <summary>Moyenne générale : matières non évaluées exclues du diviseur.</summary>
    public static decimal? MoyenneGenerale(IEnumerable<MoyenneMatiere> matieres)
    {
        var retenues = matieres.Where(m => m.Evaluee && m.Valeur is not null).ToList();
        if (retenues.Count == 0) return null;
        var num = retenues.Sum(m => m.Valeur!.Value * m.Coefficient);
        var den = retenues.Sum(m => m.Coefficient);
        return Math.Round(num / den, 2, MidpointRounding.AwayFromZero);
    }

    /// <summary>Classement avec ex æquo (1, 2, 2, 2, 5). Les non classés sont exclus.</summary>
    public static IReadOnlyList<RangEleve> Ranger(IEnumerable<(string EleveId, decimal? Moyenne)> eleves)
    {
        var classes = eleves
            .Where(e => e.Moyenne is not null)
            .OrderByDescending(e => e.Moyenne)
            .ToList();
        var nonClasses = eleves.Where(e => e.Moyenne is null)
            .Select(e => new RangEleve(e.EleveId, 0, 0, false, true));

        var resultat = new List<RangEleve>();
        for (var i = 0; i < classes.Count; i++)
        {
            var rang = i + 1;
            if (i > 0 && classes[i].Moyenne == classes[i - 1].Moyenne)
                rang = resultat[i - 1].Rang;
            var ex = (i > 0 && classes[i].Moyenne == classes[i - 1].Moyenne)
                     || (i + 1 < classes.Count && classes[i].Moyenne == classes[i + 1].Moyenne);
            resultat.Add(new RangEleve(classes[i].EleveId, classes[i].Moyenne!.Value, rang, ex, false));
        }
        return resultat.Concat(nonClasses).ToList();
    }

    public static string Mention(decimal moyenne) => Mention(moyenne, SousSystemeScolaire.Francophone);

    public static string Mention(decimal moyenne, string? sousSysteme)
    {
        if (EstAnglophone(sousSysteme))
            return GradeAnglophone(moyenne);
        return moyenne switch
        {
            >= 18 => "Excellent",
            >= 16 => "Très Bien",
            >= 14 => "Bien",
            >= 12 => "Assez Bien",
            >= 10 => "Passable",
            _ => "Insuffisant"
        };
    }

    public static string Appreciation(decimal moyenne, string? sousSysteme)
    {
        if (!EstAnglophone(sousSysteme))
            return Mention(moyenne, sousSysteme);
        return moyenne switch
        {
            >= 16 => "Excellent",
            >= 14 => "Very Good",
            >= 12 => "Good",
            >= 10 => "Average",
            >= 8 => "Below Average",
            _ => "Fail"
        };
    }

    public static string GradeAnglophone(decimal moyenne) => moyenne switch
    {
        >= 16 => "A",
        >= 14 => "B",
        >= 12 => "C",
        >= 10 => "D",
        >= 8 => "E",
        _ => "U"
    };

    public static string Ordinal(int rang, string? sousSysteme)
    {
        if (!EstAnglophone(sousSysteme))
            return rang == 1 ? "1er" : $"{rang}e";
        var dizaine = rang % 100;
        if (dizaine is 11 or 12 or 13)
            return $"{rang}th";
        return (rang % 10) switch
        {
            1 => $"{rang}st",
            2 => $"{rang}nd",
            3 => $"{rang}rd",
            _ => $"{rang}th"
        };
    }

    public static bool EstAnglophone(string? sousSysteme)
        => string.Equals(sousSysteme, SousSystemeScolaire.Anglophone, StringComparison.OrdinalIgnoreCase);
}
