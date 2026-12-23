using NsandaGest.Data;

namespace NsandaGest.Tests;

public class SauvegardeTests : IDisposable
{
    private readonly string _tempDbPath;
    private readonly string _tempBackupDir;
    private readonly Database _db;

    public SauvegardeTests()
    {
        _tempDbPath = Path.Combine(Path.GetTempPath(), $"nsanda_test_{Guid.NewGuid():N}.db");
        _tempBackupDir = Path.Combine(Path.GetTempPath(), $"nsanda_backups_{Guid.NewGuid():N}");
        _db = new Database(_tempDbPath);

        var racine = TrouverRacine();
        var schema = Path.Combine(racine, "sql", "schema.sql");
        var seed = Path.Combine(racine, "sql", "seed_parametrage.sql");
        _db.InitialiserSiVide(schema, seed);
    }

    [Fact]
    public void Sauvegarde_cree_fichier_db_valide()
    {
        var service = new SauvegardeService(_db);
        var cheminSauvegarde = service.Sauvegarder(_tempBackupDir);

        Assert.True(File.Exists(cheminSauvegarde));
        var fi = new FileInfo(cheminSauvegarde);
        Assert.True(fi.Length > 0);

        // Vérifier qu'on peut ouvrir la base sauvegardée et qu'elle contient les tables
        using var dbSauvegardee = new Database(cheminSauvegarde);
        using var c = dbSauvegardee.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = "SELECT count(*) FROM etablissement";
        var count = Convert.ToInt32(cmd.ExecuteScalar());
        Assert.Equal(1, count);
    }

    public void Dispose()
    {
        try
        {
            if (File.Exists(_tempDbPath)) File.Delete(_tempDbPath);
            if (Directory.Exists(_tempBackupDir)) Directory.Delete(_tempBackupDir, true);
        }
        catch { }
    }

    private static string TrouverRacine()
    {
        var d = new DirectoryInfo(AppContext.BaseDirectory);
        while (d is not null)
        {
            if (File.Exists(Path.Combine(d.FullName, "sql", "schema.sql"))) return d.FullName;
            d = d.Parent;
        }
        throw new InvalidOperationException("Racine introuvable.");
    }
}
