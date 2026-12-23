using NsandaGest.Core.Domain;

namespace NsandaGest.Core.Calculs;

public readonly record struct Imputation(string EcheancierId, int Montant);

public static class Finance
{
    /// <summary>
    /// Répartit un versement sur les lignes encore dues, dans l'ordre fourni
    /// (inscription, puis APEE, puis pension).
    /// </summary>
    public static IReadOnlyList<Imputation> Imputer(int versement, IReadOnlyList<EcheancierLigne> lignesDansLOrdre)
    {
        if (versement <= 0) return Array.Empty<Imputation>();
        var reste = versement;
        var result = new List<Imputation>();
        foreach (var ligne in lignesDansLOrdre)
        {
            if (reste == 0) break;
            var aPrendre = Math.Min(reste, ligne.Solde);
            if (aPrendre <= 0) continue;
            result.Add(new Imputation(ligne.Id, aPrendre));
            reste -= aPrendre;
        }
        return result;
    }

    public static string NumeroRecu(int anneeCourte, int ordre)
        => $"{anneeCourte:00}-{ordre:000000}";

    public static string Matricule(int anneeCourte, int ordre)
        => $"CPBN-{anneeCourte:00}-{ordre:0000}";
}
