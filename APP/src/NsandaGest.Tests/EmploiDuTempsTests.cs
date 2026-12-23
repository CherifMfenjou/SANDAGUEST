using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;
using NsandaGest.Data;

namespace NsandaGest.Tests;

public class EmploiDuTempsTests : IDisposable
{
    private readonly string _tempDbPath;
    private readonly Database _db;
    private readonly AuthService _authService;
    private readonly PaieService _paieService;
    private readonly EmploiDuTempsService _edtService;
    private readonly SessionUtilisateur _principal;
    private readonly SessionUtilisateur _censeur;

    public EmploiDuTempsTests()
    {
        _tempDbPath = Path.Combine(Path.GetTempPath(), $"nsanda_test_edt_{Guid.NewGuid():N}.db");
        _db = new Database(_tempDbPath);

        var racine = TrouverRacine();
        _db.InitialiserSiVide(
            Path.Combine(racine, "sql", "schema.sql"),
            Path.Combine(racine, "sql", "seed_parametrage.sql"),
            "Admin123456!");

        _authService = new AuthService(_db);
        _paieService = new PaieService(_db);
        _edtService = new EmploiDuTempsService(_db);
        _principal = _authService.Connecter("admin", "Admin123456!");
        var censeur = _authService.CreerUtilisateur("censeur_edt", "M. Le Censeur", "Censeur123456!", Roles.Censeur);
        _censeur = new SessionUtilisateur(censeur);
    }

    public void Dispose()
    {
        _db.Dispose();
        try
        {
            if (File.Exists(_tempDbPath)) File.Delete(_tempDbPath);
        }
        catch { }
    }

    [Fact]
    public void Cree_les_creneaux_par_defaut_avec_pauses()
    {
        var creneaux = _edtService.ListerCreneaux();

        Assert.Equal(10, creneaux.Count);
        Assert.Equal(2, creneaux.Count(c => c.EstPause));
        Assert.Equal("07:30", creneaux[0].HeureDebut);
        Assert.Equal("Recréation", creneaux.Single(c => c.Ordre == 4).Libelle);
        Assert.Equal("Pause de midi", creneaux.Single(c => c.Ordre == 7).Libelle);
    }

    [Fact]
    public void Censeur_place_et_retire_une_seance()
    {
        var agent = _paieService.EnregistrerAgent(new AgentInfo("", "TCHINDA", "Paul", null, "VACATAIRE", 0, 1200));
        var aff = _paieService.Affecter(agent.Id, "MMA", "CLS6A");
        var creneau = _edtService.ListerCreneaux().First(c => !c.EstPause);

        var seance = _edtService.PlacerSeance("CLS6A", 1, creneau.Id, aff.Id, "Salle 2", _censeur);

        Assert.Equal("Mathematiques", seance.MatiereLibelle);
        Assert.Equal("TCHINDA Paul", seance.AgentNomComplet);
        Assert.Equal("Salle 2", seance.Salle);

        var grille = _edtService.ObtenirGrille("CLS6A");
        Assert.Single(grille.Seances);

        _edtService.RetirerSeance(seance.Id, _principal);
        Assert.Empty(_edtService.ObtenirGrille("CLS6A").Seances);
    }

    [Fact]
    public void Refuse_un_cours_sur_une_pause()
    {
        var agent = _paieService.EnregistrerAgent(new AgentInfo("", "FOPA", "Armand", null, "VACATAIRE", 0, 1200));
        var aff = _paieService.Affecter(agent.Id, "MMA", "CLS6A");
        var pause = _edtService.ListerCreneaux().First(c => c.EstPause);

        var ex = Assert.Throws<InvariantException>(() =>
            _edtService.PlacerSeance("CLS6A", 2, pause.Id, aff.Id, null, _censeur));
        Assert.Contains("pause", ex.Message, StringComparison.OrdinalIgnoreCase);
    }

    [Fact]
    public void Detecte_le_conflit_du_meme_enseignant_au_meme_creneau()
    {
        var agent = _paieService.EnregistrerAgent(new AgentInfo("", "TCHINDA", "Paul", null, "VACATAIRE", 0, 1200));
        var affA = _paieService.Affecter(agent.Id, "MMA", "CLS6A");
        var affB = _paieService.Affecter(agent.Id, "MMA", "CLS6B");
        var creneau = _edtService.ListerCreneaux().First(c => !c.EstPause);

        _edtService.PlacerSeance("CLS6A", 1, creneau.Id, affA.Id, null, _censeur);

        var ex = Assert.Throws<InvariantException>(() =>
            _edtService.PlacerSeance("CLS6B", 1, creneau.Id, affB.Id, null, _censeur));
        Assert.Contains("6eme A", ex.Message);
    }

    [Fact]
    public void Enseignant_et_survgen_ne_peuvent_pas_modifier()
    {
        var ens = _authService.CreerUtilisateur("ens_edt", "Mme Njoya", "Enseignant123", Roles.Enseignant);
        var surv = _authService.CreerUtilisateur("surv_edt", "M. FOPA", "SurvGen123456!", Roles.SurvGen);
        var agent = _paieService.EnregistrerAgent(new AgentInfo("", "NJOYA", "Claire", null, "VACATAIRE", 0, 1200, ens.Id));
        var aff = _paieService.Affecter(agent.Id, "MFR", "CLS6A");
        var creneau = _edtService.ListerCreneaux().First(c => !c.EstPause);

        Assert.Throws<InvariantException>(() =>
            _edtService.PlacerSeance("CLS6A", 3, creneau.Id, aff.Id, null, new SessionUtilisateur(ens)));
        Assert.Throws<InvariantException>(() =>
            _edtService.PlacerSeance("CLS6A", 3, creneau.Id, aff.Id, null, new SessionUtilisateur(surv)));
    }

    [Fact]
    public void Remplace_le_cours_deja_place_dans_la_meme_case()
    {
        var math = _paieService.EnregistrerAgent(new AgentInfo("", "TCHINDA", "Paul", null, "VACATAIRE", 0, 1200));
        var fr = _paieService.EnregistrerAgent(new AgentInfo("", "NJOYA", "Claire", null, "TITULAIRE", 85000, 0));
        var affMath = _paieService.Affecter(math.Id, "MMA", "CLS6A");
        var affFr = _paieService.Affecter(fr.Id, "MFR", "CLS6A");
        var creneau = _edtService.ListerCreneaux().First(c => !c.EstPause);

        _edtService.PlacerSeance("CLS6A", 4, creneau.Id, affMath.Id, null, _censeur);
        var remplace = _edtService.PlacerSeance("CLS6A", 4, creneau.Id, affFr.Id, "Salle 3", _censeur);

        Assert.Equal("Francais", remplace.MatiereLibelle);
        Assert.Single(_edtService.ObtenirGrille("CLS6A").Seances);
    }

    [Fact]
    public void Pdf_emploi_du_temps_est_produit()
    {
        var agent = _paieService.EnregistrerAgent(new AgentInfo("", "TCHINDA", "Paul", null, "VACATAIRE", 0, 1200));
        var aff = _paieService.Affecter(agent.Id, "MMA", "CLS6A");
        var creneau = _edtService.ListerCreneaux().First(c => !c.EstPause);
        _edtService.PlacerSeance("CLS6A", 1, creneau.Id, aff.Id, null, _censeur);

        var grille = _edtService.ObtenirGrille("CLS6A");
        var etb = new Etablissement("ETB", "College test", "CPBN", "Excellence", null, LocaliteEcole.Affichee, null, "Principal");
        var pdf = PdfEmploiDuTempsRenderer.Generer(grille, etb, "2026-2027");

        Assert.True(pdf.Length > 800);
        Assert.StartsWith("%PDF-1.4", System.Text.Encoding.ASCII.GetString(pdf, 0, 8));
        var texte = System.Text.Encoding.Latin1.GetString(pdf);
        Assert.Contains("EMPLOI DU TEMPS", texte);
        Assert.Contains("Mathematiques", texte);
        Assert.Contains("LUNDI", texte);
        Assert.Contains("NJIKPARA / MAGBA", texte);
        Assert.Contains("/Logo", texte);
    }

    [Fact]
    public void Systeme_anglophone_affiche_periodes_et_jours_en_anglais()
    {
        ContexteSession.Courant = new ContexteScolaire(
            EtablissementOuvert.Secondaire, SousSystemeScolaire.Anglophone, FiliereScolaire.Generale);
        try
        {
            var creneaux = _edtService.ListerCreneaux();
            Assert.Equal("Period 1", creneaux[0].LibelleCourant);
            Assert.Equal("Break", creneaux.Single(c => c.Ordre == 4).LibelleCourant);
            Assert.Equal("Lunch", creneaux.Single(c => c.Ordre == 7).LibelleCourant);
            Assert.Equal("Period 8", creneaux.Single(c => c.Ordre == 10).LibelleCourant);
            Assert.Equal("Monday", JourSemaine.Libelle(1));
            Assert.Equal("Recréation", creneaux.Single(c => c.Ordre == 4).Libelle);
        }
        finally
        {
            ContexteSession.Courant = null;
        }
    }

    private static string TrouverRacine()
    {
        var d = new DirectoryInfo(AppContext.BaseDirectory);
        while (d is not null)
        {
            if (File.Exists(Path.Combine(d.FullName, "sql", "schema.sql"))) return d.FullName;
            d = d.Parent;
        }
        throw new InvalidOperationException("Racine du dépôt introuvable.");
    }
}
