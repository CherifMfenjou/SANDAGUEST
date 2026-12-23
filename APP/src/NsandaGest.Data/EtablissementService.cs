using Microsoft.Data.Sqlite;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;

namespace NsandaGest.Data;

public sealed class EtablissementService : IEtablissementService
{
    private readonly Database _db;
    private readonly ISauvegardeService _sauvegardeService;

    public EtablissementService(Database db, ISauvegardeService sauvegardeService)
    {
        _db = db;
        _sauvegardeService = sauvegardeService;
    }

    public Etablissement ObtenirEtablissement()
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT id, denomination, sigle, devise, telephone, localite, nom_promoteur, nom_principal
            FROM etablissement
            LIMIT 1
            """;

        using var r = cmd.ExecuteReader();
        if (!r.Read())
            throw new InvariantException("I9", "Les paramètres de l'établissement ne sont pas configurés.");

        var ordId = r.GetOrdinal("id");
        var ordDenom = r.GetOrdinal("denomination");
        var ordSigle = r.GetOrdinal("sigle");
        var ordDevise = r.GetOrdinal("devise");
        var ordTel = r.GetOrdinal("telephone");
        var ordLoc = r.GetOrdinal("localite");
        var ordProm = r.GetOrdinal("nom_promoteur");
        var ordPrinc = r.GetOrdinal("nom_principal");

        return new Etablissement(
            r.GetString(ordId),
            r.GetString(ordDenom),
            r.GetString(ordSigle),
            r.GetString(ordDevise),
            r.IsDBNull(ordTel) ? null : r.GetString(ordTel),
            r.GetString(ordLoc),
            r.IsDBNull(ordProm) ? null : r.GetString(ordProm),
            r.IsDBNull(ordPrinc) ? null : r.GetString(ordPrinc));
    }

    public AnneeScolaire ObtenirAnneeEnCours()
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT id, code, date_debut, date_fin, en_cours
            FROM annee_scolaire
            WHERE en_cours = 1
            ORDER BY code DESC
            LIMIT 1
            """;

        using var r = cmd.ExecuteReader();
        if (!r.Read())
            throw new InvariantException("I9", "Aucune année scolaire active n'a été trouvée.");

        var ordId = r.GetOrdinal("id");
        var ordCode = r.GetOrdinal("code");
        var ordDebut = r.GetOrdinal("date_debut");
        var ordFin = r.GetOrdinal("date_fin");
        var ordEnCours = r.GetOrdinal("en_cours");

        return new AnneeScolaire(
            r.GetString(ordId),
            r.GetString(ordCode),
            r.GetString(ordDebut),
            r.GetString(ordFin),
            r.GetInt32(ordEnCours) == 1);
    }

    public (int TotalUtilisateurs, int TotalElevesInscrits, DateTime? DerniereSauvegarde) ObtenirStatistiquesAccueil()
    {
        using var c = _db.Ouvrir();

        int totalUsers;
        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = "SELECT COUNT(*) FROM utilisateur WHERE actif = 1";
            totalUsers = Convert.ToInt32(cmd.ExecuteScalar());
        }

        int totalInscrits;
        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = "SELECT COUNT(*) FROM inscription";
            totalInscrits = Convert.ToInt32(cmd.ExecuteScalar());
        }

        DateTime? derniereSauvegarde = null;
        try
        {
            var sauvegardes = _sauvegardeService.ListerSauvegardes();
            if (sauvegardes.Count > 0)
            {
                derniereSauvegarde = sauvegardes[0].DateCreation;
            }
        }
        catch
        {
            // Tolérance si le dossier n'existe pas encore
        }

        return (totalUsers, totalInscrits, derniereSauvegarde);
    }

    public void EnregistrerSignataires(string? nomPromoteur, string? nomPrincipal)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            UPDATE etablissement
            SET nom_promoteur = $promoteur,
                nom_principal = $principal
            """;
        cmd.Parameters.AddWithValue("$promoteur", string.IsNullOrWhiteSpace(nomPromoteur) ? DBNull.Value : nomPromoteur.Trim());
        cmd.Parameters.AddWithValue("$principal", string.IsNullOrWhiteSpace(nomPrincipal) ? DBNull.Value : nomPrincipal.Trim());
        if (cmd.ExecuteNonQuery() == 0)
            throw new InvariantException("I9", "Les parametres de l'etablissement ne sont pas configures.");
    }
}
