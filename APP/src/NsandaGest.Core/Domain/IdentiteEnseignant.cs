namespace NsandaGest.Core.Domain;

public static class IdentiteEnseignant
{
    public static bool Correspond(string nomCompletCompte, string nomAgent, string prenomsAgent)
    {
        var compte = Normaliser(nomCompletCompte);
        var nom = Normaliser(nomAgent);
        var prenoms = Normaliser(prenomsAgent);
        if (string.IsNullOrEmpty(compte) || string.IsNullOrEmpty(nom))
            return false;

        var agent = string.IsNullOrEmpty(prenoms) ? nom : $"{nom} {prenoms}";
        if (compte.Contains(agent, StringComparison.Ordinal))
            return true;

        return compte.Contains(nom, StringComparison.Ordinal)
               && (string.IsNullOrEmpty(prenoms) || compte.Contains(prenoms, StringComparison.Ordinal));
    }

    public static string Normaliser(string? texte)
    {
        if (string.IsNullOrWhiteSpace(texte))
            return string.Empty;

        var t = texte.Trim().ToUpperInvariant();
        foreach (var titre in new[] { "M.", "MME.", "MLLE.", "DR.", "PR.", "M ", "MME ", "MLLE ", "DR ", "PR " })
        {
            if (t.StartsWith(titre, StringComparison.Ordinal))
                t = t[titre.Length..].Trim();
        }

        return string.Join(' ', t.Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries));
    }
}
