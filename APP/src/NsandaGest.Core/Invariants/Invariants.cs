using NsandaGest.Core.Domain;

namespace NsandaGest.Core.Invariants;

/// <summary>Garde-fous métier. À appeler AVANT toute écriture en base.</summary>
public static class Invariants
{
    public static void NoteBornee(decimal? valeur)
    {
        if (valeur is null) return;
        if (valeur < 0 || valeur > 20)
            throw new InvariantException("I6", "La note doit être comprise entre 0 et 20.");
    }

    public static void SequenceOuverte(bool verrouillee)
    {
        if (verrouillee)
            throw new InvariantException("I6", "La séquence est verrouillée. Saisie interdite.");
    }

    public static void MontantPositif(int montantFcfa)
    {
        if (montantFcfa <= 0)
            throw new InvariantException("I2", "Le montant doit être un entier FCFA strictement positif.");
    }

    public static void VersementDansLeSolde(int versementFcfa, int soldeRestantFcfa)
    {
        MontantPositif(versementFcfa);
        if (soldeRestantFcfa <= 0)
            throw new InvariantException("I2", "La scolarité de cet élève est déjà soldée. Aucun versement supplémentaire n'est possible.");
        if (versementFcfa > soldeRestantFcfa)
            throw new InvariantException("I2",
                $"Impossible d'encaisser {versementFcfa:#,##0} FCFA : il ne reste que {soldeRestantFcfa:#,##0} FCFA à payer."
                    .Replace(',', ' '));
    }

    public static void TarifPositif(int montantFcfa)
    {
        if (montantFcfa < 0)
            throw new InvariantException("I2", "Un tarif ne peut pas être négatif.");
    }

    public static void ContrePassation(string type, string? motif, string auteur, string? auteurOrigine)
    {
        if (type != TypeEcriture.ContrePassation) return;
        if (string.IsNullOrWhiteSpace(motif))
            throw new InvariantException("I2", "Une contre-passation exige un motif.");
        if (!string.IsNullOrEmpty(auteurOrigine) && auteur == auteurOrigine)
            throw new InvariantException("I8", "Celui qui a encaissé ne peut pas contre-passer seul.");
    }

    public static void PaiePasAutoValidee(string? calculePar, string? validePar)
    {
        if (calculePar is not null && validePar is not null && calculePar == validePar)
            throw new InvariantException("I8", "Celui qui calcule la paie ne la valide pas.");
    }

    public static void RoleConnu(string role)
    {
        if (!Roles.Tous.Contains(role))
            throw new InvariantException("I9", $"Rôle inconnu : {role}.");
    }
}
