using Microsoft.Data.Sqlite;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;
using NsandaGest.Data;

namespace NsandaGest.Tests;

public class CaisseTests : IDisposable
{
    private readonly string _tempDbPath;
    private readonly string _tempRecusDir;
    private readonly Database _db;
    private readonly AuthService _authService;
    private readonly ScolariteService _scolariteService;
    private readonly ImpressionService _impressionService;
    private readonly CaisseService _caisseService;
    private readonly SessionUtilisateur _eco;

    public CaisseTests()
    {
        _tempDbPath = Path.Combine(Path.GetTempPath(), $"nsanda_test_caisse_{Guid.NewGuid():N}.db");
        _tempRecusDir = Path.Combine(Path.GetTempPath(), $"nsanda_test_recus_{Guid.NewGuid():N}");
        _db = new Database(_tempDbPath);

        var racine = TrouverRacine();
        var schema = Path.Combine(racine, "sql", "schema.sql");
        var seed = Path.Combine(racine, "sql", "seed_parametrage.sql");
        _db.InitialiserSiVide(schema, seed, "Admin123456!");

        _authService = new AuthService(_db);
        _scolariteService = new ScolariteService(_db);
        _impressionService = new ImpressionService(_tempRecusDir);
        _caisseService = new CaisseService(_db, _impressionService);
        var eco = _authService.CreerUtilisateur("eco_int", "M. Économe", "Econome123!", Roles.Econome);
        _eco = new SessionUtilisateur(eco);
    }

    [Fact]
    public void Encaisser_40000_ventile_correctement_echeancier_et_solde_68000()
    {
        var eleve = new Eleve(string.Empty, string.Empty, "TCHOUPO", "Ange", "F", "02/09/2013", "TCHOUPO B.", "699001122");
        var inscrit = _scolariteService.Inscrire(eleve, "CLS4A", "NOUVEAU", 0);

        var fiche = _scolariteService.Rechercher(inscrit.Matricule).Single();
        Assert.Equal(108000, fiche.Solde);

        // Encaissement de 40 000 FCFA
        var recu = _caisseService.Encaisser(fiche.InscriptionId, 40000, "ESPECES", "TCHOUPO Bernard", _eco);

        Assert.Equal("26-000001", recu.NumeroPiece);
        Assert.Equal(40000, recu.Montant);

        // Vérifier l'échéancier : Inscription 10 000 / 10 000, APEE 8 000 / 8 000, Pension 22 000 / 90 000
        var echeances = _caisseService.ObtenirEcheancier(fiche.InscriptionId);
        Assert.Equal(3, echeances.Count);

        var ins = echeances.Single(e => e.PosteCode == "INSCRIPTION");
        Assert.Equal(10000, ins.MontantDu);
        Assert.Equal(10000, ins.MontantRegle);
        Assert.Equal(0, ins.Solde);

        var apee = echeances.Single(e => e.PosteCode == "APEE");
        Assert.Equal(8000, apee.MontantDu);
        Assert.Equal(8000, apee.MontantRegle);
        Assert.Equal(0, apee.Solde);

        var pension = echeances.Single(e => e.PosteCode == "PENSION");
        Assert.Equal(90000, pension.MontantDu);
        Assert.Equal(22000, pension.MontantRegle);
        Assert.Equal(68000, pension.Solde);

        var ficheApres = _scolariteService.Rechercher(inscrit.Matricule).Single();
        Assert.Equal(40000, ficheApres.TotalRegle);
        Assert.Equal(68000, ficheApres.Solde);

        // Reçu généré sur disque
        Assert.NotNull(_impressionService.DernierFichierGenere);
        Assert.True(File.Exists(_impressionService.DernierFichierGenere));
    }

    [Fact]
    public void Deux_encaissements_attribuent_26_000001_puis_26_000002_sans_trou()
    {
        var e1 = _scolariteService.Inscrire(new Eleve(string.Empty, string.Empty, "E1", "P1", "M", "01/01/2012", "T1", "670000001"), "CLS6A", "NOUVEAU", 0);
        var e2 = _scolariteService.Inscrire(new Eleve(string.Empty, string.Empty, "E2", "P2", "M", "01/01/2012", "T2", "670000002"), "CLS6A", "NOUVEAU", 0);

        var f1 = _scolariteService.Rechercher(e1.Matricule).Single();
        var f2 = _scolariteService.Rechercher(e2.Matricule).Single();

        var recu1 = _caisseService.Encaisser(f1.InscriptionId, 10000, "ESPECES", null, _eco);
        var recu2 = _caisseService.Encaisser(f2.InscriptionId, 15000, "MOBILE_MONEY", null, _eco);

        Assert.Equal("26-000001", recu1.NumeroPiece);
        Assert.Equal("26-000002", recu2.NumeroPiece);
    }

    [Fact]
    public void ContrePassation_sans_motif_declenche_InvariantException_I2()
    {
        var admin = _authService.Connecter("admin", "Admin123456!");
        var econome = _authService.CreerUtilisateur("econome_test", "M. Tchoupo", "Pass123456", Roles.Econome);
        var sessionEconome = new SessionUtilisateur(econome);

        var e = _scolariteService.Inscrire(new Eleve(string.Empty, string.Empty, "BELLO", "A", "M", "01/01/2012", "B", "670000001"), "CLS6A", "NOUVEAU", 0);
        var f = _scolariteService.Rechercher(e.Matricule).Single();

        var recu = _caisseService.Encaisser(f.InscriptionId, 10000, "ESPECES", null, _eco);

        var ex = Assert.Throws<InvariantException>(() =>
            _caisseService.ContrePasser(recu.Id, "", sessionEconome));

        Assert.Equal("I2", ex.Code);
    }

    [Fact]
    public void ContrePassation_par_meme_utilisateur_declenche_InvariantException_I8()
    {
        var admin = _authService.Connecter("admin", "Admin123456!");

        var e = _scolariteService.Inscrire(new Eleve(string.Empty, string.Empty, "KAMGA", "P", "M", "01/01/2012", "K", "670000001"), "CLS6A", "NOUVEAU", 0);
        var f = _scolariteService.Rechercher(e.Matricule).Single();

        var recu = _caisseService.Encaisser(f.InscriptionId, 10000, "ESPECES", null, _eco);

        var ex = Assert.Throws<InvariantException>(() =>
            _caisseService.ContrePasser(recu.Id, "Erreur de montant saisi", _eco));

        Assert.Equal("I8", ex.Code);
        Assert.Contains("ne peut pas contre-passer seul", ex.Message);
    }

    [Fact]
    public void ContrePassation_par_second_utilisateur_reinitialise_echeancier_via_rejeu()
    {
        var admin = _authService.Connecter("admin", "Admin123456!");
        var eco = _authService.CreerUtilisateur("eco_cp", "M. Njoya Économe", "Pass123456", Roles.Econome);
        var sessionSecr = new SessionUtilisateur(eco);

        var e = _scolariteService.Inscrire(new Eleve(string.Empty, string.Empty, "NJOYA", "Ibrahim", "M", "01/01/2012", "N", "670000001"), "CLS6A", "NOUVEAU", 0);
        var f = _scolariteService.Rechercher(e.Matricule).Single();

        // 1. Premier versement de 10 000 par admin
        var recu1 = _caisseService.Encaisser(f.InscriptionId, 10000, "ESPECES", null, _eco);

        var fApresRecu1 = _scolariteService.Rechercher(e.Matricule).Single();
        Assert.Equal(10000, fApresRecu1.TotalRegle);
        Assert.Equal(98000, fApresRecu1.Solde);

        // 2. Contre-passation du versement par le second agent (secrétaire)
        var cp = _caisseService.ContrePasser(recu1.Id, "Chèque sans provision annulé", sessionSecr);

        Assert.Equal("CONTRE_PASSATION", cp.Type);
        Assert.Equal(10000, cp.Montant);
        Assert.Equal("26-000002", cp.NumeroPiece);

        // 3. Le solde est intégralement restauré à 108 000
        var fApresCp = _scolariteService.Rechercher(e.Matricule).Single();
        Assert.Equal(0, fApresCp.TotalRegle);
        Assert.Equal(108000, fApresCp.Solde);

        var echeances = _caisseService.ObtenirEcheancier(f.InscriptionId);
        Assert.All(echeances, ech => Assert.Equal(0, ech.MontantRegle));
    }

    [Fact]
    public void Impaye_disparait_quand_solde_atteint_zero()
    {
        var e = _scolariteService.Inscrire(new Eleve(string.Empty, string.Empty, "SOLDE_ZERO", "Test", "M", "01/01/2012", "T", "670000001"), "CLS6A", "NOUVEAU", 0);
        var f = _scolariteService.Rechercher(e.Matricule).Single();

        // Initialement dans les impayés
        var impayesAvant = _caisseService.Impayes("CLS6A");
        Assert.Contains(impayesAvant, el => el.Matricule == e.Matricule);

        // Encaisser la totalité (108 000 FCFA)
        _caisseService.Encaisser(f.InscriptionId, 108000, "ESPECES", null, _eco);

        var fApres = _scolariteService.Rechercher(e.Matricule).Single();
        Assert.Equal(0, fApres.Solde);

        // N'apparaît plus dans les impayés
        var impayesApres = _caisseService.Impayes("CLS6A");
        Assert.DoesNotContain(impayesApres, el => el.Matricule == e.Matricule);
    }

    public void Dispose()
    {
        _db.Dispose();
        try
        {
            if (File.Exists(_tempDbPath)) File.Delete(_tempDbPath);
            var wal = _tempDbPath + "-wal";
            if (File.Exists(wal)) File.Delete(wal);
            var shm = _tempDbPath + "-shm";
            if (File.Exists(shm)) File.Delete(shm);

            if (Directory.Exists(_tempRecusDir))
                Directory.Delete(_tempRecusDir, true);
        }
        catch { }
    }

    private static string TrouverRacine()
    {
        var d = new DirectoryInfo(AppContext.BaseDirectory);
        while (d is not null)
        {
            if (Directory.Exists(Path.Combine(d.FullName, "templates")) &&
                File.Exists(Path.Combine(d.FullName, "sql", "schema.sql")))
            {
                return d.FullName;
            }
            d = d.Parent;
        }
        throw new InvalidOperationException("Racine introuvable.");
    }
}
