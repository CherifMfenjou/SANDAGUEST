using NsandaGest.App.ViewModels;
using NsandaGest.Core.Domain;
using NsandaGest.Data;

namespace NsandaGest.Tests;

public class ScenarioLot1Tests : IDisposable
{
    private readonly string _tempDbPath;
    private readonly Database _db;
    private readonly AuthService _authService;
    private readonly SauvegardeService _sauvegardeService;
    private readonly EtablissementService _etablissementService;
    private readonly ScolariteService _scolariteService;
    private readonly string _racine;

    public ScenarioLot1Tests()
    {
        _tempDbPath = Path.Combine(Path.GetTempPath(), $"nsanda_scenario_lot1_{Guid.NewGuid():N}.db");
        _db = new Database(_tempDbPath);

        _racine = TrouverRacine();
        var schema = Path.Combine(_racine, "sql", "schema.sql");
        var seed = Path.Combine(_racine, "sql", "seed_parametrage.sql");
        _db.InitialiserSiVide(schema, seed, "Admin123456!");

        _authService = new AuthService(_db);
        _sauvegardeService = new SauvegardeService(_db);
        _etablissementService = new EtablissementService(_db, _sauvegardeService);
        _scolariteService = new ScolariteService(_db);
    }

    [Fact]
    public async Task Scenario_Complet_Lot1_Admin_Inscriptions_NouvelEleve_Recherche_Mutation_Import()
    {
        // 1. Initialisation de l'application (MainViewModel / ShellViewModel)
        var impressionService = new ImpressionService();
        var caisseService = new CaisseService(_db, impressionService);
        var mainVm = new MainViewModel(
            _authService,
            _sauvegardeService,
            _etablissementService,
            _scolariteService,
            caisseService,
            _tempDbPath,
            () => { });

        // 2. Connexion en tant que admin (Principal)
        Assert.IsType<ConnexionViewModel>(mainVm.VueActive);
        mainVm.ConnexionVm.Identifiant = "admin";
        mainVm.ConnexionVm.MotDePasse = "Admin123456!";
        mainVm.ConnexionVm.SeConnecterCommand.Execute(null);

        // Premier démarrage admin force le changement de mot de passe
        if (mainVm.VueActive is ChangerMotDePasseViewModel pwdVm)
        {
            pwdVm.AncienMotDePasse = "Admin123456!";
            pwdVm.NouveauMotDePasse = "PrincipalMagba2026!";
            pwdVm.ConfirmationMotDePasse = "PrincipalMagba2026!";
            pwdVm.ValiderCommand.Execute(null);
        }

        var choix = Assert.IsType<ChoixEtablissementViewModel>(mainVm.VueActive);
        choix.ChoisirSecondaireCommand.Execute(null);
        choix.ChoisirGeneraleCommand.Execute(null);
        choix.ChoisirFrancophoneCommand.Execute(null);
        Assert.IsType<ShellViewModel>(mainVm.VueActive);
        var shell = mainVm.ShellVm;

        // 3. Navigation : Inscriptions existe et est accessible
        var itemInscriptions = shell.MenuItems.FirstOrDefault(m => m.Libelle == "Inscriptions");
        Assert.NotNull(itemInscriptions);
        itemInscriptions.ActionCommande.Execute(null);

        Assert.IsType<ScolariteViewModel>(shell.VueCourante);
        Assert.Equal("Élèves et inscriptions", shell.TitrePageCourante);
        var scolVm = shell.ScolariteVm;

        // État initial vide
        Assert.True(scolVm.AucunEleve);
        Assert.Empty(scolVm.Eleves);

        // 4. Nouvel élève : saisie et enregistrement
        scolVm.AfficherNouveauCommand.Execute(null);
        Assert.False(scolVm.EstModeFiche);

        scolVm.FormulaireNom = "MBALLA";
        scolVm.FormulairePrenoms = "Jean Luc";
        scolVm.FormulaireSexe = "Garçon";
        scolVm.FormulaireDateNaissance = "12/03/2013";
        scolVm.FormulaireTuteurNom = "MBALLA Zacharie";
        scolVm.FormulaireTuteurTelephone = "699112233";
        scolVm.FormulaireClasse = scolVm.ClassesDisponibles.First(c => c.Libelle == "6eme A");
        scolVm.FormulaireTypeInscription = "Nouveau";

        scolVm.InscrireCommand.Execute(null);

        Assert.True(scolVm.EstSucces);
        Assert.Contains("CPBN-26-0001", scolVm.MessageStatut);
        Assert.Single(scolVm.Eleves);

        // 5. Recherche par nom
        scolVm.TexteRecherche = "MBALLA";
        scolVm.RechercherCommand.Execute(null);
        Assert.Single(scolVm.Eleves);
        var eleveTrouve = scolVm.Eleves[0];
        Assert.Equal("MBALLA", eleveTrouve.Nom);
        Assert.Equal("6eme A", eleveTrouve.ClasseLibelle);
        Assert.Equal(108000, eleveTrouve.Solde);

        // 6. Clic sur la fiche de l'élève
        scolVm.SelectionnerEleveCommand.Execute(eleveTrouve);
        Assert.True(scolVm.EstModeFiche);
        Assert.Equal("CPBN-26-0001", scolVm.EleveSelectionne?.Matricule);
        Assert.Equal("MBALLA", scolVm.FormulaireNom);

        // 7. Changement de classe (mutation de 6eme A vers 6eme B)
        var classe6B = scolVm.ClassesDisponibles.First(c => c.Libelle == "6eme B");
        scolVm.MutationNouvelleClasse = classe6B;
        scolVm.ChangerClasseCommand.Execute(null);

        Assert.True(scolVm.EstSucces);
        Assert.Contains("6eme B", scolVm.MessageStatut);
        Assert.Equal("6eme B", scolVm.EleveSelectionne?.ClasseLibelle);
        Assert.Equal("CPBN-26-0001", scolVm.EleveSelectionne?.Matricule); // Matricule inchangé

        // 8. Import du fichier gabarit
        var cheminGabarit = Path.Combine(_racine, "templates", "import_eleves_modele.csv");
        Assert.True(File.Exists(cheminGabarit), "Le gabarit templates/import_eleves_modele.csv doit exister.");

        // Simuler le sélecteur de fichier
        scolVm.DialogueSelectionFichier = () => Task.FromResult<string?>(cheminGabarit);
        await scolVm.ImporterFichierCsvAsync();

        Assert.True(scolVm.EstSucces);
        Assert.Contains("4 élève(s) inscrit(s)", scolVm.MessageStatut);

        // Total après import = 1 élève inscrit manuellement + 4 importés = 5 élèves
        scolVm.ReinitialiserRechercheCommand.Execute(null);
        Assert.Equal(5, scolVm.Eleves.Count);

        // Vérifier que DJOUMESSI a gardé son matricule historique CPBN-24-0058
        var djoumessi = scolVm.Eleves.FirstOrDefault(e => e.Nom == "DJOUMESSI");
        Assert.NotNull(djoumessi);
        Assert.Equal("CPBN-24-0058", djoumessi.Matricule);

        // Vérifier qu'aucune écriture caisse n'a été insérée
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = "SELECT COUNT(*) FROM ecriture_caisse";
        Assert.Equal(0, Convert.ToInt32(cmd.ExecuteScalar()));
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
        throw new InvalidOperationException("Racine introuvable (templates + sql/schema.sql).");
    }
}
