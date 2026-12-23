using Microsoft.Data.Sqlite;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;

namespace NsandaGest.Data;

public sealed class SauvegardeService : ISauvegardeService
{
    private readonly Database _db;

    public SauvegardeService(Database db)
    {
        _db = db;
    }

    public string ObtenirDossierSauvegardeParDefaut()
    {
        var appData = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "NsandaGest", "Sauvegardes");
        try
        {
            Directory.CreateDirectory(appData);
        }
        catch
        {
            // Fallback si LocalApplicationData pose problème
            appData = Path.Combine(Directory.GetCurrentDirectory(), "Sauvegardes");
            Directory.CreateDirectory(appData);
        }
        return appData;
    }

    public string Sauvegarder(string? dossierDestination = null)
    {
        var destination = string.IsNullOrWhiteSpace(dossierDestination)
            ? ObtenirDossierSauvegardeParDefaut()
            : dossierDestination.Trim();

        try
        {
            if (!Directory.Exists(destination))
            {
                Directory.CreateDirectory(destination);
            }
        }
        catch (Exception)
        {
            throw new InvariantException("I9", "Le dossier de copie de sécurité n'est pas accessible.");
        }

        var nomFichier = $"nsanda_backup_{DateTime.Now:yyyyMMdd_HHmmss}.db";
        var cheminComplet = Path.Combine(destination, nomFichier);

        try
        {
            using var c = _db.Ouvrir();
            using var cmd = c.CreateCommand();
            cmd.CommandText = "VACUUM INTO $dest";
            cmd.Parameters.AddWithValue("$dest", cheminComplet);
            cmd.ExecuteNonQuery();
        }
        catch (SqliteException ex)
        {
            throw new InvariantException("I9", $"L'écriture de la copie de sécurité a échoué : {ex.Message}");
        }

        if (!File.Exists(cheminComplet))
            throw new InvariantException("I9", "Le fichier de sauvegarde n'a pas pu être créé.");

        return cheminComplet;
    }

    public IReadOnlyList<(string NomFichier, long TailleOctets, DateTime DateCreation)> ListerSauvegardes(string? dossier = null)
    {
        var cheminDossier = string.IsNullOrWhiteSpace(dossier)
            ? ObtenirDossierSauvegardeParDefaut()
            : dossier.Trim();

        if (!Directory.Exists(cheminDossier))
            return Array.Empty<(string, long, DateTime)>();

        try
        {
            return Directory.GetFiles(cheminDossier, "nsanda_backup_*.db")
                .Select(f => new FileInfo(f))
                .OrderByDescending(f => f.CreationTime)
                .Select(f => (f.Name, f.Length, f.CreationTime))
                .ToList();
        }
        catch
        {
            return Array.Empty<(string, long, DateTime)>();
        }
    }
}
