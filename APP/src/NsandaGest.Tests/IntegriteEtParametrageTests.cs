using Microsoft.Data.Sqlite;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;
using NsandaGest.Data;

namespace NsandaGest.Tests;

public class IntegriteEtParametrageTests : IDisposable
{
    private readonly string _dir;
    private readonly Database _db;
    private readonly ScolariteService _scolarite;
    private readonly CaisseService _caisse;
    private readonly ParametrageService _param;
    private readonly AuthService _auth;
    private readonly SessionUtilisateur _eco;

    public IntegriteEtParametrageTests()
    {
        _dir = Path.Combine(Path.GetTempPath(), "nsanda-int-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(_dir);
        _db = new Database(Path.Combine(_dir, "nsanda.db"));
        var racine = TrouverRacine();
        _db.InitialiserSiVide(
            Path.Combine(racine, "sql", "schema.sql"),
            Path.Combine(racine, "sql", "seed_parametrage.sql"),
            "Admin123456!");
        _scolarite = new ScolariteService(_db);
        _caisse = new CaisseService(_db, new ImpressionService(Path.Combine(_dir, "recus")));
        _param = new ParametrageService(_db);
        _auth = new AuthService(_db);
        _eco = new SessionUtilisateur(_auth.CreerUtilisateur("eco_p", "Économe", "Econome123!", Roles.Econome));
    }

    public void Dispose()
    {
        _db.Dispose();
        try { Directory.Delete(_dir, true); } catch { }
    }

    [Fact]
    public void Encaisser_refuse_un_versement_superieur_au_reste()
    {
        var eleve = _scolarite.Inscrire(
            new Eleve("", "", "AZANGA", "Gervais", "M", "2011-01-01", "AZANGA PIERRE", "677000001"),
            "CLS3A", "NOUVEAU", 0);
        var fiche = _scolarite.Rechercher(eleve.Matricule).Single();
        _caisse.Encaisser(fiche.InscriptionId, 100000, "ESPECES", "AZANGA PIERRE", _eco);
        var apres = _scolarite.Rechercher(eleve.Matricule).Single();
        Assert.Equal(8000, apres.Solde);

        var ex = Assert.Throws<InvariantException>(() =>
            _caisse.Encaisser(fiche.InscriptionId, 120000, "ESPECES", "AZANGA PIERRE", _eco));
        Assert.Equal("I2", ex.Code);
        Assert.Contains("8000", ex.Message.Replace(" ", ""));

        var encore = _scolarite.Rechercher(eleve.Matricule).Single();
        Assert.Equal(8000, encore.Solde);
        Assert.Equal(100000, encore.TotalRegle);
    }

    [Fact]
    public void Principal_peut_encaisser()
    {
        var principal = _auth.Connecter("admin", "Admin123456!");
        var eleve = _scolarite.Inscrire(
            new Eleve("", "", "TEST", "Principal", "M", "2011-01-01", "Tuteur", "677000002"),
            "CLS6A", "NOUVEAU", 0);
        var fiche = _scolarite.Rechercher(eleve.Matricule).Single();
        var recu = _caisse.Encaisser(fiche.InscriptionId, 10000, "ESPECES", null, principal);
        Assert.Equal(10000, recu.Montant);
        Assert.Equal("ENCAISSEMENT", recu.Type);
        var apres = _scolarite.Rechercher(eleve.Matricule).Single();
        Assert.Equal(10000, apres.TotalRegle);
    }

    [Fact]
    public void Trigger_sqlite_refuse_aussi_le_trop_percu()
    {
        var eleve = _scolarite.Inscrire(
            new Eleve("", "", "TRIGGER", "Solde", "M", "2011-01-01", "Tuteur", "677000003"),
            "CLS6A", "NOUVEAU", 0);
        var fiche = _scolarite.Rechercher(eleve.Matricule).Single();
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            INSERT INTO ecriture_caisse
                (id, numero_piece, type_ecriture, montant, inscription_id, mode_reglement, date_operation, cree_par)
            VALUES ('X1', '26-999999', 'ENCAISSEMENT', 999999, $ins, 'ESPECES', '2026-10-14', 'USR')
            """;
        cmd.Parameters.AddWithValue("$ins", fiche.InscriptionId);
        var ex = Assert.Throws<SqliteException>(() => cmd.ExecuteNonQuery());
        Assert.Contains("solde restant", ex.Message, StringComparison.OrdinalIgnoreCase);
    }

    [Fact]
    public void Promoteur_ajoute_une_classe_et_change_la_pension()
    {
        var classe = _param.CreerClasse("2NDE", "2nde A", CycleScolaire.College, SousSystemeScolaire.Francophone, FiliereScolaire.Generale);
        Assert.Contains(_scolarite.ListerClasses(), c => c.Id == classe.Id);

        var pension = _param.ListerPostes().Single(p => p.Code == "PENSION");
        _param.EnregistrerTarif(classe.Id, pension.Id, 120000);

        var inscrit = _scolarite.Inscrire(
            new Eleve("", "", "NOUVEAU", "Tarif", "F", "2010-01-01", "Tuteur", "677000004"),
            classe.Id, "NOUVEAU", 0);
        var fiche = _scolarite.Rechercher(inscrit.Matricule).Single();
        Assert.Equal(10000 + 8000 + 120000, fiche.TotalDu);

        _param.EnregistrerTarif(classe.Id, pension.Id, 150000);
        var apres = _scolarite.Rechercher(inscrit.Matricule).Single();
        Assert.Equal(10000 + 8000 + 150000, apres.TotalDu);
        Assert.Equal(0, apres.TotalRegle);
    }

    [Fact]
    public void Baisser_la_pension_ne_descend_pas_sous_le_deja_verse()
    {
        var classe = _param.CreerClasse("1ERE", "1ere A", CycleScolaire.College, SousSystemeScolaire.Francophone, FiliereScolaire.Generale);
        var pension = _param.ListerPostes().Single(p => p.Code == "PENSION");
        _param.EnregistrerTarif(classe.Id, pension.Id, 90000);
        var inscrit = _scolarite.Inscrire(
            new Eleve("", "", "PAYE", "Deja", "M", "2010-01-01", "Tuteur", "677000005"),
            classe.Id, "NOUVEAU", 0);
        var fiche = _scolarite.Rechercher(inscrit.Matricule).Single();
        _caisse.Encaisser(fiche.InscriptionId, 108000, "ESPECES", null, _eco);

        _param.EnregistrerTarif(classe.Id, pension.Id, 10000);
        var apres = _scolarite.Rechercher(inscrit.Matricule).Single();
        Assert.True(apres.TotalDu >= apres.TotalRegle);
        Assert.Equal(0, apres.Solde);
    }

    [Fact]
    public void Promoteur_ajoute_une_matiere_technique()
    {
        var creee = _param.EnregistrerMatiere(new MatiereInfo(
            string.Empty, "ROBOT", "Robotique", "Sciences", 2, "Robotics",
            FiliereScolaire.Technique, CycleScolaire.College));
        Assert.Equal("ROBOT", creee.Code);
        Assert.Contains(_param.ListerMatieres(), m => m.Code == "ROBOT" && m.Filiere == FiliereScolaire.Technique);

        var doublon = Assert.Throws<InvariantException>(() =>
            _param.EnregistrerMatiere(new MatiereInfo(
                string.Empty, "ROBOT", "Autre", "Sciences", 1, "Other",
                FiliereScolaire.Commun, CycleScolaire.Commun)));
        Assert.Equal("I9", doublon.Code);
    }

    private static string TrouverRacine()
    {
        var d = new DirectoryInfo(AppContext.BaseDirectory);
        while (d is not null)
        {
            if (File.Exists(Path.Combine(d.FullName, "sql", "schema.sql")))
                return d.FullName;
            d = d.Parent;
        }
        throw new InvalidOperationException("Racine introuvable.");
    }
}
