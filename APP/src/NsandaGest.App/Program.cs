using Avalonia;
using Avalonia.Controls.ApplicationLifetimes;
using NsandaGest.App.ViewModels;
using NsandaGest.Data;

namespace NsandaGest.App;

public static class Program
{
    private const string MotDePasseAdminTemporaire = "Admin123456!";

    [STAThread]
    public static int Main(string[] args)
    {
        var dataDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "NsandaGest");
        Directory.CreateDirectory(dataDir);
        var dbPath = Path.Combine(dataDir, "nsanda.db");

        var racine = TrouverRacine();
        var schema = Path.Combine(racine, "sql", "schema.sql");
        var seed = Path.Combine(racine, "sql", "seed_parametrage.sql");

        using var db = new Database(dbPath);
        db.InitialiserSiVide(schema, seed, MotDePasseAdminTemporaire);

        var sauvegardeService = new SauvegardeService(db);
        var authService = new AuthService(db);
        authService.CreerComptesDemonstrationSiAbsents();
        var etablissementService = new EtablissementService(db, sauvegardeService);
        var scolariteService = new ScolariteService(db);
        var impressionService = new ImpressionService(db, etablissementService);
        var caisseService = new CaisseService(db, impressionService);
        var evaluationService = new EvaluationService(db, impressionService);
        var paieService = new PaieService(db);
        var vieScolaireService = new VieScolaireService(db);
        var transportService = new TransportService(db);
        transportService.AssurerInscriptionDemonstration();
        impressionService.ConfigurerServices(db, etablissementService, evaluationService);

        var synchroService = new SynchroService(
            db,
            etablissementService,
            scolariteService,
            caisseService,
            evaluationService,
            impressionService,
            dbPath);

        if (args.Contains("--preparer-demo-parent"))
        {
            var fichiers = PreparationDemoPedagogie.RemplirNotesEtBulletins(
                db, authService, scolariteService, evaluationService, impressionService);
            Console.WriteLine($"Bulletins produits : {fichiers.Count}");
            Console.WriteLine($"Dossier visible : {PreparationDemoPedagogie.DossierBulletinsVisible}");
            foreach (var f in fichiers)
                Console.WriteLine(f);
            return 0;
        }

        if (args.Contains("--test-init"))
        {
            var etb = etablissementService.ObtenirEtablissement();
            var annee = etablissementService.ObtenirAnneeEnCours();
            Console.WriteLine($"NSANDA-GEST : {etb.Denomination} ({etb.Sigle})");
            Console.WriteLine($"Année active : {annee.Code}");
            Console.WriteLine($"Base prête : {dbPath}");
            return 0;
        }

        return BuildAvaloniaApp(() => new App(desktop =>
            new MainViewModel(
                authService,
                sauvegardeService,
                etablissementService,
                scolariteService,
                caisseService,
                evaluationService,
                impressionService,
                paieService,
                vieScolaireService,
                dbPath,
                () => desktop.Shutdown(),
                synchroService)))
            .StartWithClassicDesktopLifetime(args);
    }


    public static AppBuilder BuildAvaloniaApp()
        => BuildAvaloniaApp(() => new App());

    public static AppBuilder BuildAvaloniaApp(Func<App> appFactory)
        => AppBuilder.Configure(appFactory)
            .UsePlatformDetect()
            .LogToTrace();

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
