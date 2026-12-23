using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;
using NsandaGest.Data;

namespace NsandaGest.Tests;

public class PaieTests : IDisposable
{
    private readonly string _tempDbPath;
    private readonly Database _db;
    private readonly AuthService _authService;
    private readonly PaieService _paieService;

    public PaieTests()
    {
        _tempDbPath = Path.Combine(Path.GetTempPath(), $"nsanda_test_paie_{Guid.NewGuid():N}.db");
        _db = new Database(_tempDbPath);

        var racine = TrouverRacine();
        var schema = Path.Combine(racine, "sql", "schema.sql");
        var seed = Path.Combine(racine, "sql", "seed_parametrage.sql");
        _db.InitialiserSiVide(schema, seed, "Admin123456!");

        _authService = new AuthService(_db);
        _paieService = new PaieService(_db);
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

    [Fact]
    public void Vacataire_heures_visees_calcule_brut_et_net_correctement()
    {
        // 1. Utilisateurs nécessaires
        var principal = _authService.Connecter("admin", "Admin123456!");
        _authService.CreerUtilisateur("censeur1", "Censeur M.", "Censeur123456!", Roles.Censeur);
        _authService.CreerUtilisateur("econome1", "Econome E.", "Econome123456!", Roles.Econome);
        var censeur = _authService.Connecter("censeur1", "Censeur123456!");
        var econome = _authService.Connecter("econome1", "Econome123456!");

        // 2. Créer un vacataire 1 200 FCFA/h
        var vacataire = new AgentInfo(
            string.Empty,
            "FOPA",
            "Armand",
            "677112233",
            "VACATAIRE",
            0,
            1200);
        vacataire = _paieService.EnregistrerAgent(vacataire);

        // 3. Affectation (ex. Mathématiques en 6ème A)
        var affectation = _paieService.Affecter(vacataire.Id, "MMA", "CLS6A");

        // 4. 3 séances de 2 h faites et visées dans 2026-11
        _paieService.EnregistrerSeance(affectation.Id, "2026-11-03", 2, true, "Nombres entiers et opérations", censeur);
        _paieService.EnregistrerSeance(affectation.Id, "2026-11-10", 2, true, "Fractions et simplifications", censeur);
        _paieService.EnregistrerSeance(affectation.Id, "2026-11-17", 2, true, "Exercices d'application", censeur);

        var seances = _paieService.ListerSeances(agentId: vacataire.Id, periodeMois: "2026-11");
        Assert.Equal(3, seances.Count);
        foreach (var s in seances)
        {
            _paieService.ViserSeance(s.Id, censeur);
        }

        // 5. CalculerPaie : heures 6, brut 7 200, net 7 200 si retenues 0
        _paieService.CalculerPaie("2026-11", 0, econome);

        var bulletins = _paieService.ListerBulletinsPaie("2026-11");
        var bulletin = Assert.Single(bulletins, b => b.AgentId == vacataire.Id);
        Assert.Equal(6m, bulletin.Heures);
        Assert.Equal(7200, bulletin.Brut);
        Assert.Equal(0, bulletin.Retenues);
        Assert.Equal(7200, bulletin.Net);
        Assert.Equal("econome1", bulletin.CalculePar);
        Assert.Null(bulletin.ValidePar);
    }

    [Fact]
    public void Seance_faite_non_visee_nest_pas_comptee_dans_la_paie()
    {
        var principal = _authService.Connecter("admin", "Admin123456!");
        _authService.CreerUtilisateur("censeur1", "Censeur M.", "Censeur123456!", Roles.Censeur);
        _authService.CreerUtilisateur("econome1", "Econome E.", "Econome123456!", Roles.Econome);
        var censeur = _authService.Connecter("censeur1", "Censeur123456!");
        var econome = _authService.Connecter("econome1", "Econome123456!");

        var vacataire = _paieService.EnregistrerAgent(new AgentInfo(
            string.Empty, "KAMGA", "Patrick", "699001122", "VACATAIRE", 0, 1500));
        var affectation = _paieService.Affecter(vacataire.Id, "MFR", "CLS5A");

        // 1 séance visée (2h) et 1 séance non visée (2h)
        _paieService.EnregistrerSeance(affectation.Id, "2026-11-04", 2, true, "Grammaire : le groupe nominal", censeur);
        _paieService.EnregistrerSeance(affectation.Id, "2026-11-11", 2, true, "Orthographe : accords", censeur);

        var seances = _paieService.ListerSeances(agentId: vacataire.Id, periodeMois: "2026-11");
        Assert.Equal(2, seances.Count);
        // Viser uniquement la première
        _paieService.ViserSeance(seances[0].Id, censeur);

        _paieService.CalculerPaie("2026-11", 0, econome);

        var bulletins = _paieService.ListerBulletinsPaie("2026-11");
        var b = Assert.Single(bulletins, x => x.AgentId == vacataire.Id);
        Assert.Equal(2m, b.Heures);
        Assert.Equal(3000, b.Brut);
        Assert.Equal(3000, b.Net);
    }

    [Fact]
    public void Titulaire_salaire_fixe_brut_ne_depend_pas_des_heures()
    {
        var principal = _authService.Connecter("admin", "Admin123456!");
        _authService.CreerUtilisateur("censeur1", "Censeur M.", "Censeur123456!", Roles.Censeur);
        _authService.CreerUtilisateur("econome1", "Econome E.", "Econome123456!", Roles.Econome);
        var censeur = _authService.Connecter("censeur1", "Censeur123456!");
        var econome = _authService.Connecter("econome1", "Econome123456!");

        var titulaire = _paieService.EnregistrerAgent(new AgentInfo(
            string.Empty, "NDAM", "Ibrahim", "677554433", "TITULAIRE", 80000, 0));
        var affectation = _paieService.Affecter(titulaire.Id, "MHG", "CLS4A");

        // 5 séances de 2 h = 10 h visées
        for (int i = 1; i <= 5; i++)
        {
            _paieService.EnregistrerSeance(affectation.Id, $"2026-11-{i:D2}", 2, true, $"Leçon d'histoire {i}", censeur);
        }
        foreach (var s in _paieService.ListerSeances(agentId: titulaire.Id, periodeMois: "2026-11"))
        {
            _paieService.ViserSeance(s.Id, censeur);
        }

        _paieService.CalculerPaie("2026-11", 5000, econome);

        var bulletins = _paieService.ListerBulletinsPaie("2026-11");
        var b = Assert.Single(bulletins, x => x.AgentId == titulaire.Id);
        Assert.Equal(80000, b.Brut);
        Assert.Equal(5000, b.Retenues);
        Assert.Equal(75000, b.Net);
    }

    [Fact]
    public void I8_CalculerPaie_puis_ValiderPaie_meme_utilisateur_leve_InvariantException()
    {
        var principal = _authService.Connecter("admin", "Admin123456!");

        var titulaire = _paieService.EnregistrerAgent(new AgentInfo(
            string.Empty, "BELLA", "Jeanne", "655443322", "TITULAIRE", 95000, 0));

        // Le principal calcule la paie
        _paieService.CalculerPaie("2026-11", 0, principal);

        // Le principal tente de valider la paie qu'il a lui-même calculée -> refus I8
        var ex = Assert.Throws<InvariantException>(() => _paieService.ValiderPaie("2026-11", principal));
        Assert.Equal("I8", ex.Code);
    }

    [Fact]
    public void ValiderPaie_par_second_utilisateur_reussit_et_interdit_recalcul()
    {
        var principal = _authService.Connecter("admin", "Admin123456!");
        _authService.CreerUtilisateur("promoteur1", "Promoteur N.", "Promoteur123456!", Roles.Promoteur);
        _authService.CreerUtilisateur("econome1", "Econome E.", "Econome123456!", Roles.Econome);
        var promoteur = _authService.Connecter("promoteur1", "Promoteur123456!");
        var econome = _authService.Connecter("econome1", "Econome123456!");

        var agent = _paieService.EnregistrerAgent(new AgentInfo(
            string.Empty, "TALLA", "Michel", "699112233", "TITULAIRE", 70000, 0));

        // Econome calcule
        _paieService.CalculerPaie("2026-11", 0, econome);

        // Promoteur valide
        _paieService.ValiderPaie("2026-11", promoteur);

        var bulletins = _paieService.ListerBulletinsPaie("2026-11");
        var b = Assert.Single(bulletins, x => x.AgentId == agent.Id);
        Assert.Equal("econome1", b.CalculePar);
        Assert.Equal("promoteur1", b.ValidePar);
        Assert.True(b.EstValide);

        // Tenter de recalculer après validation doit être rejeté
        var ex = Assert.Throws<InvariantException>(() => _paieService.CalculerPaie("2026-11", 0, econome));
        Assert.Equal("I8", ex.Code);
    }

    [Fact]
    public void Seance_faite_sans_contenu_refusee()
    {
        var principal = _authService.Connecter("admin", "Admin123456!");
        var agent = _paieService.EnregistrerAgent(new AgentInfo(
            string.Empty, "KOUAM", "Eric", "677000000", "TITULAIRE", 60000, 0));
        var aff = _paieService.Affecter(agent.Id, "MIN", "CLS6A");

        var ex = Assert.Throws<InvariantException>(() =>
            _paieService.EnregistrerSeance(aff.Id, "2026-11-05", 2, true, "   ", principal));
        Assert.Equal("I9", ex.Code);
    }

    [Fact]
    public void Visa_dune_seance_non_faite_est_refuse()
    {
        var principal = _authService.Connecter("admin", "Admin123456!");
        _authService.CreerUtilisateur("censeur1", "Censeur M.", "Censeur123456!", Roles.Censeur);
        var censeur = _authService.Connecter("censeur1", "Censeur123456!");

        var agent = _paieService.EnregistrerAgent(new AgentInfo(
            string.Empty, "MBALLA", "Sophie", "677999888", "TITULAIRE", 65000, 0));
        var aff = _paieService.Affecter(agent.Id, "MSV", "CLS3A");

        // Séance non faite (faite = false)
        _paieService.EnregistrerSeance(aff.Id, "2026-11-06", 2, false, null, principal);
        var s = _paieService.ListerSeances(agentId: agent.Id, periodeMois: "2026-11").Single();

        var ex = Assert.Throws<InvariantException>(() => _paieService.ViserSeance(s.Id, censeur));
        Assert.Equal("I9", ex.Code);
    }

    [Fact]
    public void Doublon_affectation_leve_InvariantException()
    {
        var agent = _paieService.EnregistrerAgent(new AgentInfo(
            string.Empty, "FOTSO", "David", "699443322", "TITULAIRE", 75000, 0));

        _paieService.Affecter(agent.Id, "MPC", "CLS4A");

        var ex = Assert.Throws<InvariantException>(() =>
            _paieService.Affecter(agent.Id, "MPC", "CLS4A"));
        Assert.Equal("I9", ex.Code);
    }

    [Fact]
    public void ListerAffectationsEnseignant_ne_retourne_que_les_cours_du_compte()
    {
        var ens = _authService.CreerUtilisateur("ens_aff", "M. TCHINDA Paul", "Enseignant123", Roles.Enseignant);
        var agent = _paieService.EnregistrerAgent(new AgentInfo("", "TCHINDA", "Paul", null, "VACATAIRE", 0, 1200, ens.Id));
        _paieService.Affecter(agent.Id, "MMA", "CLS6A");
        var autre = _paieService.EnregistrerAgent(new AgentInfo("", "KAMDEM", "Marie", null, "TITULAIRE", 80000, 0));
        _paieService.Affecter(autre.Id, "MFR", "CLS5A");

        var affs = _paieService.ListerAffectationsEnseignant(ens.Id, ens.NomComplet);
        Assert.Single(affs);
        Assert.Equal("CLS6A", affs[0].ClasseId);
        Assert.Equal("MMA", affs[0].MatiereId);
    }

    [Fact]
    public void Import_csv_personnel_affectations_seances_permet_de_calculer_la_paie()
    {
        var principal = _authService.Connecter("admin", "Admin123456!");
        _authService.CreerUtilisateur("censeur_imp", "Censeur Imp.", "Censeur123456!", Roles.Censeur);
        _authService.CreerUtilisateur("econome_imp", "Econome Imp.", "Econome123456!", Roles.Econome);
        var censeur = _authService.Connecter("censeur_imp", "Censeur123456!");
        var econome = _authService.Connecter("econome_imp", "Econome123456!");

        var (agents, errA) = _paieService.ImporterPersonnelCsv("""
            NOM;PRENOMS;TELEPHONE;CONTRAT;MONTANT
            TCHINDA;Paul;699111001;VACATAIRE;1200
            KAMDEM;Marie;699111002;TITULAIRE;85000
            """);
        Assert.Empty(errA);
        Assert.Equal(2, agents);

        var (aff, errB) = _paieService.ImporterAffectationsCsv("""
            NOM;PRENOMS;MATIERE;CLASSE
            TCHINDA;Paul;MMA;CLS6A
            KAMDEM;Marie;MFR;CLS6A
            """);
        Assert.Empty(errB);
        Assert.Equal(2, aff);

        var (seances, errC) = _paieService.ImporterSeancesCsv("""
            NOM;PRENOMS;MATIERE;CLASSE;DATE;HEURES;FAITE;CONTENU
            TCHINDA;Paul;MMA;CLS6A;04/11/2026;2;OUI;Fractions
            TCHINDA;Paul;MMA;CLS6A;11/11/2026;3;OUI;Equations
            KAMDEM;Marie;MFR;CLS6A;05/11/2026;2;OUI;Grammaire
            """, principal);
        Assert.Empty(errC);
        Assert.Equal(3, seances);

        foreach (var s in _paieService.ListerSeances(periodeMois: "2026-11"))
            _paieService.ViserSeance(s.Id, censeur);

        _paieService.CalculerPaie("2026-11", 0, econome);
        var bulletins = _paieService.ListerBulletinsPaie("2026-11");

        var tchinda = bulletins.Single(b => b.AgentNomComplet.Contains("TCHINDA"));
        Assert.Equal(5, tchinda.Heures);
        Assert.Equal(6000, tchinda.Brut);

        var kamdem = bulletins.Single(b => b.AgentNomComplet.Contains("KAMDEM"));
        Assert.Equal(85000, kamdem.Brut);
    }

    [Fact]
    public void VerserPaie_accepte_une_avance_puis_solde_et_interdit_le_recalcul()
    {
        var principal = _authService.Connecter("admin", "Admin123456!");
        _authService.CreerUtilisateur("econome1", "Econome E.", "Econome123456!", Roles.Econome);
        var econome = _authService.Connecter("econome1", "Econome123456!");

        var agent = _paieService.EnregistrerAgent(new AgentInfo(
            string.Empty, "FOPA", "Armand", "677112233", "TITULAIRE", 80000, 0));

        _paieService.CalculerPaie("2026-11", 0, econome);
        var avant = Assert.Single(_paieService.ListerBulletinsPaie("2026-11"), b => b.AgentId == agent.Id);
        Assert.False(avant.EstPaye);
        Assert.Equal(80000, avant.ResteAPayer);

        _paieService.VerserPaie(avant.Id, 30000, econome);

        var avance = Assert.Single(_paieService.ListerBulletinsPaie("2026-11"), b => b.AgentId == agent.Id);
        Assert.True(avance.EstAvance);
        Assert.False(avance.EstPaye);
        Assert.Equal(30000, avance.MontantVerse);
        Assert.Equal(50000, avance.ResteAPayer);
        Assert.Equal("econome1", avance.PayePar);

        var trop = Assert.Throws<InvariantException>(() => _paieService.VerserPaie(avance.Id, 60000, principal));
        Assert.Equal("I9", trop.Code);

        _paieService.VerserPaie(avance.Id, 50000, principal);
        var solde = Assert.Single(_paieService.ListerBulletinsPaie("2026-11"), b => b.AgentId == agent.Id);
        Assert.True(solde.EstPaye);
        Assert.Equal(80000, solde.MontantVerse);
        Assert.Equal(0, solde.ResteAPayer);

        var dejaSoldé = Assert.Throws<InvariantException>(() => _paieService.VerserPaie(solde.Id, 1000, econome));
        Assert.Equal("I9", dejaSoldé.Code);

        var recalcul = Assert.Throws<InvariantException>(() => _paieService.CalculerPaie("2026-11", 0, econome));
        Assert.Equal("I8", recalcul.Code);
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
