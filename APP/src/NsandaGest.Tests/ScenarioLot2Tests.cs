using NsandaGest.App.ViewModels;
using NsandaGest.Core.Domain;
using NsandaGest.Data;

namespace NsandaGest.Tests;

public class ScenarioLot2Tests : IDisposable
{
    private readonly string _tempDbPath;
    private readonly Database _db;
    private readonly AuthService _authService;
    private readonly ScolariteService _scolariteService;
    private readonly ImpressionService _impressionService;
    private readonly CaisseService _caisseService;

    public ScenarioLot2Tests()
    {
        _tempDbPath = Path.Combine(Path.GetTempPath(), $"nsanda_scenario2_{Guid.NewGuid():N}.db");
        _db = new Database(_tempDbPath);

        var racine = TrouverRacine();
        var schema = Path.Combine(racine, "sql", "schema.sql");
        var seed = Path.Combine(racine, "sql", "seed_parametrage.sql");
        _db.InitialiserSiVide(schema, seed, "Admin123456!");

        _authService = new AuthService(_db);
        _scolariteService = new ScolariteService(_db);
        _impressionService = new ImpressionService();
        _caisseService = new CaisseService(_db, _impressionService);
    }

    [Fact]
    public void Scenario_Complet_Lot2_Econome_Encaisse_Puis_ContrePasse_Avec_Second_Agent()
    {
        // 1. Inscription d'un élève (Lot 1)
        var classes = _scolariteService.ListerClasses();
        var classe6A = classes.First(c => c.Libelle == "6eme A");
        var nouveauEleve = new Eleve(string.Empty, string.Empty, "NKOUAM", "Serge", "M", "2011-05-10", "NKOUAM Thomas", "699001122");
        var eleve = _scolariteService.Inscrire(nouveauEleve, classe6A.Id, "NOUVEAU", 0);

        var ficheInitiale = _scolariteService.Rechercher(eleve.Matricule).Single();
        Assert.Equal(108000, ficheInitiale.Solde);

        // 2. Création des comptes Économe et Principal
        var ecoUser = _authService.CreerUtilisateur("econome_magba", "M. Kamga Économe", "EcoSecret123!", Roles.Econome);
        var sessionEco = _authService.Connecter("econome_magba", "EcoSecret123!");

        // 3. Économe ouvre l'écran Caisse
        var caisseVm = new CaisseViewModel(_caisseService, _scolariteService, _authService);
        caisseVm.Initialiser(sessionEco);

        // Recherche par nom
        caisseVm.TermeRecherche = "NKOUAM";
        caisseVm.RechercherCommand.Execute(null);
        Assert.Single(caisseVm.ResultatsRecherche);

        // Sélection
        caisseVm.SelectionnerEleveCommand.Execute(caisseVm.ResultatsRecherche[0]);
        Assert.NotNull(caisseVm.EleveSelectionne);
        Assert.Equal(108000, caisseVm.EleveSelectionne.Solde);

        // Encaissement de 40 000 FCFA
        caisseVm.MontantSaisi = "40000";
        caisseVm.ModeSelectionne = "Espèces";
        caisseVm.NomPayeur = "M. NKOUAM Père";
        caisseVm.EncaisserCommand.Execute(null);

        // Vérifications après encaissement
        Assert.True(caisseVm.EstSucces);
        Assert.Contains("40 000 FCFA", caisseVm.MessageSucces);
        Assert.Contains("68 000 FCFA", caisseVm.MessageSucces);
        Assert.Equal(68000, caisseVm.EleveSelectionne.Solde);

        // Le reçu a été généré / imprimé hors-ligne
        Assert.NotEmpty(caisseVm.DernierNumeroRecu);
        Assert.Equal("26-000001", caisseVm.DernierNumeroRecu);

        // Vérification de la création physique du fichier reçu dans le dossier des reçus
        var dossierRecus = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "NsandaGest", "Recus");
        var fichiersRecus = Directory.GetFiles(dossierRecus, $"recu_{caisseVm.DernierNumeroRecu}*.pdf");
        Assert.NotEmpty(fichiersRecus);
        var octets = File.ReadAllBytes(fichiersRecus[0]);
        Assert.True(octets.Length > 5);
        Assert.Equal((byte)'%', octets[0]);
        Assert.Equal((byte)'P', octets[1]);
        Assert.Equal((byte)'D', octets[2]);
        Assert.Equal((byte)'F', octets[3]);
        var contenuRecu = System.Text.Encoding.Latin1.GetString(octets);
        Assert.Contains("26-000001", contenuRecu);
        Assert.Contains("NKOUAM", contenuRecu);
        Assert.Contains("40 000", contenuRecu);

        // Vérification du journal du jour
        Assert.Single(caisseVm.JournalPieces);
        var piece = caisseVm.JournalPieces[0];
        Assert.Equal("26-000001", piece.NumeroPiece);
        Assert.Equal(40000, piece.Montant);
        Assert.Equal(40000, caisseVm.TotalEncaisse);

        // 4. Tentative de contre-passation par le même utilisateur (I8 violé)
        caisseVm.InitierContrePassationCommand.Execute(piece);
        Assert.True(caisseVm.AfficherModaleContrePassation);

        caisseVm.MotifContrePassation = "Erreur de saisie de montant";
        caisseVm.SecondAgentIdentifiant = "econome_magba";
        caisseVm.SecondAgentMotDePasse = "EcoSecret123!";
        caisseVm.ValiderContrePassationCommand.Execute(null);

        // Doit échouer selon la règle I8
        Assert.True(caisseVm.AErreurModale);
        Assert.Contains("second agent est obligatoire", caisseVm.MessageErreurModale);
        Assert.True(caisseVm.AfficherModaleContrePassation);

        // 5. Contre-passation validée par le Principal (Admin123456!)
        caisseVm.SecondAgentIdentifiant = "admin";
        caisseVm.SecondAgentMotDePasse = "Admin123456!";
        caisseVm.ValiderContrePassationCommand.Execute(null);

        // Succès de la contre-passation
        Assert.False(caisseVm.AfficherModaleContrePassation);
        Assert.True(caisseVm.EstSucces);
        Assert.Contains("avec succès", caisseVm.MessageSucces);

        // Le journal compte maintenant 2 pièces : l'encaissement et la contre-passation
        Assert.Equal(2, caisseVm.JournalPieces.Count);
        Assert.Contains(caisseVm.JournalPieces, p => p.TypeOperation == "CONTRE_PASSATION");

        // Le total net du jour est revenu à 0 FCFA
        Assert.Equal(0, caisseVm.TotalEncaisse);

        // Le solde de l'élève a été restauré à 108 000 FCFA (rejeu de l'échéancier)
        var ficheEleveApres = _scolariteService.ObtenirFiche(ficheInitiale.InscriptionId)!;
        Assert.Equal(108000, ficheEleveApres.Solde);
        Assert.Equal(0, ficheEleveApres.TotalRegle);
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
            if (File.Exists(Path.Combine(d.FullName, "sql", "schema.sql"))) return d.FullName;
            d = d.Parent;
        }
        throw new InvalidOperationException("Racine introuvable.");
    }
}
