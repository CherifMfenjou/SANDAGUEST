using System.Text;

namespace NsandaGest.App;

public static class SaisieNombres
{
    public static string Entier(string? valeur)
    {
        if (string.IsNullOrEmpty(valeur))
            return string.Empty;

        var sb = new StringBuilder(valeur.Length);
        foreach (var c in valeur)
        {
            if (char.IsDigit(c))
                sb.Append(c);
        }

        return sb.ToString();
    }

    public static string DecimalPositif(string? valeur)
    {
        if (string.IsNullOrEmpty(valeur))
            return string.Empty;

        var sb = new StringBuilder(valeur.Length);
        var separateurVu = false;
        foreach (var c in valeur)
        {
            if (char.IsDigit(c))
            {
                sb.Append(c);
            }
            else if ((c is ',' or '.') && !separateurVu)
            {
                sb.Append(',');
                separateurVu = true;
            }
        }

        return sb.ToString();
    }

    public static string NoteOuAbsence(string? valeur)
    {
        if (string.IsNullOrWhiteSpace(valeur))
            return string.Empty;

        var brut = valeur.Trim();
        var lettres = new string(brut.Where(char.IsLetter).ToArray()).ToUpperInvariant();
        if (lettres.Length > 0)
        {
            if ("ABSENCEJUSTIFIEE".StartsWith(lettres, StringComparison.Ordinal) || lettres is "ABJ")
                return lettres.Length <= 3 ? lettres : "ABJ";
            if ("ABSENT".StartsWith(lettres, StringComparison.Ordinal) || lettres is "ABS" or "AB" or "A")
                return lettres.Length <= 3 ? lettres : "ABS";
            return DecimalPositif(brut);
        }

        return DecimalPositif(brut);
    }
}
