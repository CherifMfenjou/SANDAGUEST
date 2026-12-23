using System.Text.Json;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Services;
using NsandaGest.Data;

namespace NsandaGest.Tests;

public class SynchroTests : IDisposable
{
    private readonly string _tempDbPath;
    private readonly string _tempMiroirPath;
    private readonly Database _db;
    private readonly EtablissementService _etablissementService;
    private readonly ScolariteService _scolariteService;
    private readonly CaisseService _caisseService;
    private readonly EvaluationService _evalService;
    private readonly ImpressionService _impressionService;
    private readonly AuthService _authService;
    private readonly SynchroService _synchroService;

    public SynchroTests()
    {
        _tempDbPath = Path.Combine(Path.GetTempPath(), $"nsanda_test_synchro_{Guid.NewGuid():N}.db");
        _tempMiroirPath = Path.Combine(Path.GetTempPath(), $"nsanda_test_miroir_{Guid.NewGuid():N}");
        _db = new Database(_tempDbPath);

        var racine = TrouverRacine();
        var schema = Path.Combine(racine, "sql", "schema.sql");
        var seed = Path.Combine(racine, "sql", "seed_parametrage.sql");
        _db.InitialiserSiVide(schema, seed, "Admin123456!");

        var svg = new SauvegardeService(_db);
        _etablissementService = new EtablissementService(_db, svg);
        _scolariteService = new ScolariteService(_db);
        _impressionService = new ImpressionService(_db, _etablissementService);
        _caisseService = new CaisseService(_db, _impressionService);
        _evalService = new EvaluationService(_db, _impressionService);
        _authService = new AuthService(_db);
        _impressionService.ConfigurerServices(_db, _etablissementService, _evalService);

        _synchroService = new SynchroService(
            _db,
            _etablissementService,
            _scolariteService,
            _caisseService,
            _evalService,
            _impressionService,
            _tempDbPath);
    }

    public void Dispose()
    {
        _db.Dispose();
        try
        {
            if (File.Exists(_tempDbPath)) File.Delete(_tempDbPath);
            if (Directory.Exists(_tempMiroirPath)) Directory.Delete(_tempMiroirPath, recursive: true);
        }
        catch { }
    }

    [Fact]
    public void ExporterMiroir_CreeLesFichiersJson_EtIsolationSansReseau()
    {
        // Inscrire un élève et créer un compte parent lié
        var el = _scolariteService.Inscrire(
            new Eleve("", "", "TCHINDA", "Paul", "M", "2012-04-04", "TCHINDA Père", "677112233"),
            "CLS6A", "NOUVEAU", 18000);

        var parentUser = _authService.CreerUtilisateur("parent_paul", "M. TCHINDA", "Parent123!", Roles.Parent);
        _authService.LierParentEleve(parentUser.Id, el.Id);

        // Créer un compte censeur et un compte promoteur
        _authService.CreerUtilisateur("censeur1", "M. Le Censeur", "Censeur123!", Roles.Censeur);
        _authService.CreerUtilisateur("promoteur1", "Dr Promoteur", "Promoteur123!", Roles.Promoteur);

        // Exporter le miroir
        var dossier = _synchroService.ExporterMiroir(_tempMiroirPath);

        Assert.True(Directory.Exists(dossier));
        Assert.True(File.Exists(Path.Combine(dossier, "etablissement.json")));
        Assert.True(File.Exists(Path.Combine(dossier, "caisse_jour.json")));
        Assert.True(File.Exists(Path.Combine(dossier, "impayes.json")));
        Assert.True(File.Exists(Path.Combine(dossier, "liens_parent.json")));
        Assert.True(File.Exists(Path.Combine(dossier, "parents_auth.json")));
        Assert.True(File.Exists(Path.Combine(dossier, "eleves", $"{el.Id}.json")));

        // Vérifier le contenu de parents_auth.json : contient le parent et le promoteur, JAMAIS le censeur ou admin
        var authJson = File.ReadAllText(Path.Combine(dossier, "parents_auth.json"));
        var comptes = JsonSerializer.Deserialize<List<UtilisateurMiroir>>(authJson, new JsonSerializerOptions { PropertyNamingPolicy = JsonNamingPolicy.CamelCase })!;

        Assert.Contains(comptes, c => c.Identifiant == "parent_paul" && c.Role == Roles.Parent);
        Assert.Contains(comptes, c => c.Identifiant == "promoteur1" && c.Role == Roles.Promoteur);
        Assert.DoesNotContain(comptes, c => c.Identifiant == "censeur1");
        Assert.DoesNotContain(comptes, c => c.Identifiant == "admin");

        // Vérifier etablissement.json
        var etbJson = File.ReadAllText(Path.Combine(dossier, "etablissement.json"));
        Assert.Contains("NSANDAMOUN", etbJson);
    }

    [Fact]
    public void PublierSiPossible_VersUrlInvalide_RetourneFalse_SansLeverDException()
    {
        var dossier = _synchroService.ExporterMiroir(_tempMiroirPath);

        // Configurer une URL injoignable
        Environment.SetEnvironmentVariable("NSANDA_PORTAIL_URL", "http://127.0.0.1:54321/portail/sync_inexistant");
        try
        {
            var succes = _synchroService.PublierSiPossible(dossier);
            Assert.False(succes); // Échec silencieux
        }
        finally
        {
            Environment.SetEnvironmentVariable("NSANDA_PORTAIL_URL", null);
        }
    }

    [Fact]
    public void ParentIsole_NeVoitQueSesEnfants_EtPasLesAutres()
    {
        var el1 = _scolariteService.Inscrire(
            new Eleve("", "", "FOPA", "Jean", "M", "2012-01-01", "FOPA Père", "699000111"),
            "CLS6A", "NOUVEAU", 0);

        var el2 = _scolariteService.Inscrire(
            new Eleve("", "", "KENNE", "Claire", "F", "2012-02-02", "KENNE Père", "699000222"),
            "CLS6A", "NOUVEAU", 0);

        var parentFopa = _authService.CreerUtilisateur("parent_fopa", "M. FOPA", "MdpParent123!", Roles.Parent);
        _authService.LierParentEleve(parentFopa.Id, el1.Id);

        var enfantsLies = _authService.ObtenirEleveIdsParParent(parentFopa.Id);

        Assert.Single(enfantsLies);
        Assert.Contains(el1.Id, enfantsLies);
        Assert.DoesNotContain(el2.Id, enfantsLies);
    }

    [Fact]
    public void Promoteur_MiroirContientEtatDuJourEtImpayes_PasDeHashAdministrateurs()
    {
        var eco = _authService.CreerUtilisateur("eco_sync", "Économe", "Econome123!", Roles.Econome);

        // Inscrire un élève
        var el = _scolariteService.Inscrire(
            new Eleve("", "", "NGUEFACK", "Alain", "M", "2012-03-03", "NGUEFACK Père", "677998877"),
            "CLS6A", "NOUVEAU", 0);

        var inscrit = _scolariteService.Rechercher("NGUEFACK").First();
        _caisseService.Encaisser(inscrit.InscriptionId, 10000, "ESPECES", "NGUEFACK Père", new SessionUtilisateur(eco));

        var dossier = _synchroService.ExporterMiroir(_tempMiroirPath);

        // Lire caisse_jour.json
        var caisseJson = File.ReadAllText(Path.Combine(dossier, "caisse_jour.json"));
        Assert.Contains("10000", caisseJson);

        // Lire impayes.json
        var impayesJson = File.ReadAllText(Path.Combine(dossier, "impayes.json"));
        Assert.Contains("NGUEFACK", impayesJson);

        // Vérifier l'absence de hash du personnel
        var authJson = File.ReadAllText(Path.Combine(dossier, "parents_auth.json"));
        Assert.DoesNotContain("admin", authJson);
        Assert.DoesNotContain("Admin123456!", authJson);
    }

    [Fact]
    public void MiroirUnidirectionnel_ApresExport_NouvelEleveNonReexporte_MiroirNeChangePas()
    {
        var dossier = _synchroService.ExporterMiroir(_tempMiroirPath);

        // Inscrire un élève APRES l'export
        var elNouveau = _scolariteService.Inscrire(
            new Eleve("", "", "NOUVEAU_VENU", "Marc", "M", "2012-07-07", "Tuteur Marc", "677334455"),
            "CLS6A", "NOUVEAU", 0);

        // Le fichier de ce nouvel élève ne doit pas exister dans le miroir déjà exporté
        var fichierNouveau = Path.Combine(dossier, "eleves", $"{elNouveau.Id}.json");
        Assert.False(File.Exists(fichierNouveau));
    }

    private static string TrouverRacine()
    {
        var d = new DirectoryInfo(AppContext.BaseDirectory);
        while (d is not null)
        {
            if (File.Exists(Path.Combine(d.FullName, "sql", "schema.sql"))) return d.FullName;
            d = d.Parent;
        }
        throw new InvalidOperationException("Racine du dépôt introuvable (sql/schema.sql).");
    }
}
