using Microsoft.Data.Sqlite;
using NsandaGest.Data;

namespace NsandaGest.Tests;

public class CaisseTriggerTests : IDisposable
{
    private readonly string _tempDbPath;
    private readonly Database _db;

    public CaisseTriggerTests()
    {
        _tempDbPath = Path.Combine(Path.GetTempPath(), $"nsanda_test_{Guid.NewGuid():N}.db");
        _db = new Database(_tempDbPath);

        var racine = TrouverRacine();
        var schema = Path.Combine(racine, "sql", "schema.sql");
        var seed = Path.Combine(racine, "sql", "seed_parametrage.sql");
        _db.InitialiserSiVide(schema, seed);
    }

    [Fact]
    public void Update_sur_ecriture_caisse_est_strictement_rejete_par_trigger()
    {
        using var c = _db.Ouvrir();

        // Insérer une écriture directe
        using (var ins = c.CreateCommand())
        {
            ins.CommandText = """
                INSERT INTO ecriture_caisse
                    (id, numero_piece, type_ecriture, montant, inscription_id, mode_reglement, nom_payeur, date_operation, motif, cree_par)
                VALUES ('ECR1', '26-000001', 'ENCAISSEMENT', 25000, NULL, 'ESPECES', 'Parent', '2026-09-10', NULL, 'USR_ADMIN');
                """;
            ins.ExecuteNonQuery();
        }

        // Tenter un UPDATE
        using var up = c.CreateCommand();
        up.CommandText = "UPDATE ecriture_caisse SET montant = 1 WHERE id = 'ECR1'";

        var ex = Assert.Throws<SqliteException>(() => up.ExecuteNonQuery());
        Assert.Contains("Ecriture de caisse : corriger par contre-passation", ex.Message);
    }

    [Fact]
    public void Delete_sur_ecriture_caisse_est_strictement_rejete_par_trigger()
    {
        using var c = _db.Ouvrir();

        using (var ins = c.CreateCommand())
        {
            ins.CommandText = """
                INSERT INTO ecriture_caisse
                    (id, numero_piece, type_ecriture, montant, inscription_id, mode_reglement, nom_payeur, date_operation, motif, cree_par)
                VALUES ('ECR2', '26-000002', 'ENCAISSEMENT', 15000, NULL, 'ESPECES', 'Parent', '2026-09-10', NULL, 'USR_ADMIN');
                """;
            ins.ExecuteNonQuery();
        }

        using var del = c.CreateCommand();
        del.CommandText = "DELETE FROM ecriture_caisse WHERE id = 'ECR2'";

        var ex = Assert.Throws<SqliteException>(() => del.ExecuteNonQuery());
        Assert.Contains("Suppression d'une ecriture de caisse interdite", ex.Message);
    }

    public void Dispose()
    {
        try
        {
            if (File.Exists(_tempDbPath)) File.Delete(_tempDbPath);
            var wal = _tempDbPath + "-wal";
            if (File.Exists(wal)) File.Delete(wal);
            var shm = _tempDbPath + "-shm";
            if (File.Exists(shm)) File.Delete(shm);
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
