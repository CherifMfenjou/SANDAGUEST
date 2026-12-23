using NsandaGest.Core.Domain;
using NsandaGest.Core.Langue;
using NsandaGest.Core.Services;
using NsandaGest.Data;

namespace NsandaGest.Tests;

public class CyclesEtTransportTests : IDisposable
{
    private readonly string _tempDir;
    private readonly string _dbPath;
    private readonly Database _db;
    private readonly ScolariteService _scolarite;
    private readonly TransportService _transport;
    private readonly AuthService _auth;

    public CyclesEtTransportTests()
    {
        LangueUi.Definir("fr");
        _tempDir = Path.Combine(Path.GetTempPath(), "nsanda-cycles-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(_tempDir);
        _dbPath = Path.Combine(_tempDir, "nsanda.db");
        _db = new Database(_dbPath);
        var racine = TrouverRacine();
        _db.InitialiserSiVide(
            Path.Combine(racine, "sql", "schema.sql"),
            Path.Combine(racine, "sql", "seed_parametrage.sql"),
            "Admin123456!");
        _scolarite = new ScolariteService(_db);
        _transport = new TransportService(_db);
        _auth = new AuthService(_db);
    }

    [Fact]
    public void ListerClasses_couvre_maternelle_primaire_college_fr_et_en()
    {
        var classes = _scolarite.ListerClasses();
        Assert.Contains(classes, c => c.Niveau == "PS" && c.Cycle == CycleScolaire.Maternelle && c.SousSysteme == SousSystemeScolaire.Francophone);
        Assert.Contains(classes, c => c.Niveau == "SIL" && c.Cycle == CycleScolaire.Primaire);
        Assert.Contains(classes, c => c.Niveau == "6EME" && c.Cycle == CycleScolaire.College);
        Assert.Contains(classes, c => c.Niveau == "N1" && c.SousSysteme == SousSystemeScolaire.Anglophone);
        Assert.Contains(classes, c => c.Niveau == "CLASS1");
        Assert.Contains(classes, c => c.Niveau == "FORM1");
        Assert.True(classes.Count >= 20);
    }

    [Fact]
    public void On_peut_inscrire_en_maternelle_et_en_primaire()
    {
        var maternelle = _scolarite.ListerClasses().First(c => c.Id == "CLSPS");
        var primaire = _scolarite.ListerClasses().First(c => c.Id == "CLSSIL");
        _scolarite.Inscrire(
            new Eleve(string.Empty, string.Empty, "NANA", "Aisha", "F", "2023-03-01", "NANA Mère", "677000111"),
            maternelle.Id, "NOUVEAU", 0);
        _scolarite.Inscrire(
            new Eleve(string.Empty, string.Empty, "FOTSO", "Noah", "M", "2018-09-01", "FOTSO Père", "677000222"),
            primaire.Id, "NOUVEAU", 0);

        Assert.Equal("Petite section", _scolarite.Rechercher("NANA").Single().ClasseLibelle);
        Assert.Equal("SIL", _scolarite.Rechercher("FOTSO").Single().ClasseLibelle);
    }

    [Fact]
    public void Transport_inscription_pointage_et_suivi_parent()
    {
        var classe = _scolarite.ListerClasses().First(c => c.Id == "CLS6A");
        _scolarite.Inscrire(
            new Eleve(string.Empty, string.Empty, "MBARGA", "Paul", "M", "2012-01-01", "MBARGA Père", "677000333"),
            classe.Id, "NOUVEAU", 0);
        var insc = _scolarite.Rechercher("MBARGA").Single();

        var circuits = _transport.ListerCircuits();
        Assert.Contains(circuits, c => c.Code == "MAGBA");
        var arret = _transport.ListerArrets("CIR-MAGBA").First(a => a.Id == "ARR-MARCHE");

        _transport.InscrireEleve(insc.InscriptionId, "CIR-MAGBA", arret.Id);
        var admin = _auth.ListerUtilisateurs().First(u => u.Role == Roles.Principal);
        var session = new SessionUtilisateur(admin);

        var pointage = _transport.Pointer(
            _transport.ListerInscrits("CIR-MAGBA").First(i => i.InscriptionId == insc.InscriptionId).Id,
            DateTime.Today.ToString("yyyy-MM-dd"),
            StatutTransport.Embarque,
            session);

        var suivi = _transport.ObtenirSuivi(insc.InscriptionId);
        Assert.True(suivi.Inscrit);
        Assert.Equal("Magba Centre", suivi.CircuitLibelle);
        Assert.Equal("Marché central", suivi.ArretLibelle);
        Assert.Equal("06:30", suivi.HeureAller);
        Assert.Equal(StatutTransport.Embarque, suivi.StatutDuJour);
        Assert.Equal(pointage.Heure, suivi.HeureStatut);

        var en = _transport.ObtenirSuivi(insc.InscriptionId, langue: "en");
        Assert.Equal("Magba Town", en.CircuitLibelle);
        Assert.Equal("Central market", en.ArretLibelle);
    }

    [Fact]
    public void Transport_coute_5000_par_mois_paye_par_trimestre()
    {
        var tarif = _transport.ObtenirTarif();
        Assert.Equal(5000, tarif.Mensuel);
        Assert.Equal(15000, tarif.Trimestre);
        Assert.Equal(45000, tarif.Annuel);

        var classe = _scolarite.ListerClasses().First(c => c.Id == "CLS6A");
        var eleve = _scolarite.Inscrire(
            new Eleve(string.Empty, string.Empty, "BUS", "Amina", "F", "2012-01-01", "Tuteur", "677000444"),
            classe.Id, "NOUVEAU", 0);
        var insc = _scolarite.Rechercher(eleve.Matricule).Single();
        Assert.Equal(108000, insc.TotalDu);

        _transport.InscrireEleve(insc.InscriptionId, "CIR-MAGBA", "ARR-MARCHE");
        var avecBus = _scolarite.Rechercher(eleve.Matricule).Single();
        Assert.Equal(108000 + 45000, avecBus.TotalDu);

        var caisse = new CaisseService(_db, new ImpressionService(Path.Combine(_tempDir, "recus")));
        var lignes = caisse.ObtenirEcheancier(insc.InscriptionId);
        Assert.Equal(15000, lignes.Single(l => l.PosteCode == "TRANSPORT_T1").MontantDu);
        Assert.Equal(15000, lignes.Single(l => l.PosteCode == "TRANSPORT_T2").MontantDu);
        Assert.Equal(15000, lignes.Single(l => l.PosteCode == "TRANSPORT_T3").MontantDu);

        var eco = _auth.CreerUtilisateur("eco_bus", "Économe Bus", "Econome123!", Roles.Econome);
        caisse.Encaisser(insc.InscriptionId, 108000, "ESPECES", null, new SessionUtilisateur(eco));
        caisse.Encaisser(insc.InscriptionId, 15000, "ESPECES", null, new SessionUtilisateur(eco));
        var apresT1 = caisse.ObtenirEcheancier(insc.InscriptionId);
        Assert.Equal(0, apresT1.Single(l => l.PosteCode == "TRANSPORT_T1").Solde);
        Assert.Equal(15000, apresT1.Single(l => l.PosteCode == "TRANSPORT_T2").Solde);

        var transportId = _transport.ListerInscrits("CIR-MAGBA").First(i => i.InscriptionId == insc.InscriptionId).Id;
        _transport.RetirerEleve(transportId);
        var retire = _scolarite.Rechercher(eleve.Matricule).Single();
        Assert.Equal(108000 + 15000, retire.TotalDu);
        Assert.Equal(0, retire.Solde);
    }

    public void Dispose()
    {
        LangueUi.Definir("fr");
        _db.Dispose();
        try { Directory.Delete(_tempDir, true); } catch { /* temp */ }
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
