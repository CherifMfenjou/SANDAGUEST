using System.Text;
using NsandaGest.App.ViewModels;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Langue;
using NsandaGest.Data;

namespace NsandaGest.Tests;

public class ContexteEtablissementTests : IDisposable
{
    private readonly string _tempDir;
    private readonly Database _db;
    private readonly ScolariteService _scolarite;
    private readonly AuthService _auth;
    private readonly EtablissementService _etb;
    private readonly ImpressionService _impression;

    public ContexteEtablissementTests()
    {
        ContexteSession.Courant = null;
        _tempDir = Path.Combine(Path.GetTempPath(), "nsanda-ctx-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(_tempDir);
        var dbPath = Path.Combine(_tempDir, "nsanda.db");
        _db = new Database(dbPath);
        var racine = TrouverRacine();
        _db.InitialiserSiVide(
            Path.Combine(racine, "sql", "schema.sql"),
            Path.Combine(racine, "sql", "seed_parametrage.sql"),
            "Admin123456!");
        _scolarite = new ScolariteService(_db);
        _auth = new AuthService(_db);
        _etb = new EtablissementService(_db, new SauvegardeService(_db));
        _impression = new ImpressionService(_db, _etb);
    }

    public void Dispose()
    {
        ContexteSession.Courant = null;
        LangueUi.Definir("fr");
        try { Directory.Delete(_tempDir, true); } catch { }
    }

    [Fact]
    public void Contexte_primaire_francophone_ne_montre_pas_le_college()
    {
        ContexteSession.Courant = new ContexteScolaire(
            EtablissementOuvert.Primaire, SousSystemeScolaire.Francophone);
        var visibles = _scolarite.ListerClasses().Where(ContexteSession.ClasseVisible).ToList();
        Assert.Contains(visibles, c => c.Cycle == CycleScolaire.Maternelle);
        Assert.Contains(visibles, c => c.Cycle == CycleScolaire.Primaire);
        Assert.DoesNotContain(visibles, c => c.Cycle == CycleScolaire.College);
        Assert.All(visibles, c => Assert.Equal(SousSystemeScolaire.Francophone, c.SousSysteme));
    }

    [Fact]
    public void Contexte_technique_anglophone_ne_melange_pas_le_general()
    {
        ContexteSession.Courant = new ContexteScolaire(
            EtablissementOuvert.Secondaire, SousSystemeScolaire.Anglophone, FiliereScolaire.Technique);
        var visibles = _scolarite.ListerClasses().Where(ContexteSession.ClasseVisible).ToList();
        Assert.NotEmpty(visibles);
        Assert.All(visibles, c =>
        {
            Assert.Equal(CycleScolaire.College, c.Cycle);
            Assert.Equal(SousSystemeScolaire.Anglophone, c.SousSysteme);
            Assert.Equal(FiliereScolaire.Technique, c.Filiere);
        });
    }

    [Fact]
    public void Deux_matricules_et_photo_sont_persistes()
    {
        var classe = _scolarite.ListerClasses().First(c => c.Id == "CLSCE1");
        var photo = Path.Combine(_tempDir, "kadija.jpg");
        File.WriteAllBytes(photo, JpegMinimal(8, 8));
        var eleve = _scolarite.Inscrire(
            new Eleve(string.Empty, string.Empty, "BERINGUY", "Kadija", "F", "2018-08-16",
                "NJINGA Maron", "679332714", "MINEDUB-2018-0042", photo),
            classe.Id, "NOUVEAU", 0);

        Assert.False(string.IsNullOrWhiteSpace(eleve.Matricule));
        Assert.Equal("MINEDUB-2018-0042", eleve.MatriculeMinistere);
        Assert.Equal(photo, eleve.PhotoChemin);

        var fiche = _scolarite.Rechercher("BERINGUY").Single();
        Assert.Equal(eleve.Matricule, fiche.Matricule);
        Assert.Equal("MINEDUB-2018-0042", fiche.MatriculeMinistere);
        Assert.Contains(fiche.MatriculeMinistere!, _scolarite.Rechercher("MINEDUB-2018").Select(e => e.MatriculeMinistere));
    }

    [Fact]
    public void Bulletin_primaire_porte_entete_MINEDUB_sans_censeur()
    {
        var classe = _scolarite.ListerClasses().First(c => c.Id == "CLSCE1");
        _scolarite.Inscrire(
            new Eleve(string.Empty, string.Empty, "NANA", "Aisha", "F", "2018-03-01", "NANA Mère", "677000111", "MD-11"),
            classe.Id, "NOUVEAU", 0);
        var fiche = _scolarite.Rechercher("NANA").Single();
        var eval = new EvaluationService(_db, _impression);
        var seq = eval.ListerSequences().First();
        var bulletin = eval.CalculerBulletin(fiche.InscriptionId, seq.Id);
        Assert.True(bulletin.EstPrimaireOuMaternelle);
        Assert.Equal("MD-11", bulletin.MatriculeMinistere);

        var pdf = Encoding.Latin1.GetString(PdfBulletinRenderer.GenererBulletin(
            bulletin, _etb.ObtenirEtablissement(), "2025/2026"));
        Assert.Contains("MINISTERE DE L'EDUCATION DE BASE", pdf);
        Assert.Contains("CARNET DE NOTES", pdf);
        Assert.Contains("COMPLEXE SCOLAIRE POLYVALENT", pdf);
        Assert.Contains("NURSERY & PRIMARY SCHOOL", pdf);
        Assert.Contains("ECOLE MATERNELLE & PRIMAIRE", pdf);
        Assert.Contains("CURRICULUM 2018 DU MINEDUB", pdf);
        Assert.Contains("REPORT BOOKLET", pdf);
        Assert.Contains("INSPECTORATE GENERAL", pdf);
        Assert.Contains("Njigba-koup", pdf);
        Assert.Contains("Pupil's first and last names", pdf);
        Assert.Contains("/Count 3", pdf);
        Assert.Contains("/DCTDecode", pdf);
        Assert.DoesNotContain("SECONDARY SCHOOL", pdf);
        Assert.DoesNotContain("ENSEIGNEMENT SECONDAIRE", pdf);
        Assert.Contains("Le directeur", pdf);
        Assert.DoesNotContain("Le censeur", pdf);
        Assert.Contains("Mat. MINEDUB", pdf);
    }

    [Fact]
    public void Bulletin_college_porte_entete_MINESEC_avec_censeur()
    {
        var classe = _scolarite.ListerClasses().First(c => c.Id == "CLS6A");
        _scolarite.Inscrire(
            new Eleve(string.Empty, string.Empty, "KAMGA", "Paul", "M", "2012-01-01", "KAMGA Père", "677000222", "MS-99"),
            classe.Id, "NOUVEAU", 0);
        var fiche = _scolarite.Rechercher("KAMGA").Single();
        var eval = new EvaluationService(_db, _impression);
        var seq = eval.ListerSequences().First();
        var bulletin = eval.CalculerBulletin(fiche.InscriptionId, seq.Id);
        Assert.False(bulletin.EstPrimaireOuMaternelle);

        var pdf = Encoding.Latin1.GetString(PdfBulletinRenderer.GenererBulletin(
            bulletin, _etb.ObtenirEtablissement(), "2026-2027"));
        Assert.Contains("MINISTERE DES ENSEIGNEMENTS SECONDAIRES", pdf);
        Assert.Contains("BULLETIN DE NOTES", pdf);
        Assert.Contains("ENSEIGNEMENT SECONDAIRE", pdf);
        Assert.Contains("COLLEGE POLYVALENT BILINGUE NSANDAMOUN", pdf);
        Assert.DoesNotContain("COMPLEXE SCOLAIRE POLYVALENT", pdf);
        Assert.DoesNotContain("NURSERY & PRIMARY SCHOOL", pdf);
        Assert.DoesNotContain("CURRICULUM 2018", pdf);
        Assert.Contains("/Count 1", pdf);
        Assert.Contains("Le censeur", pdf);
        Assert.Contains("Le principal", pdf);
        Assert.Contains("Mat. MINESEC", pdf);
    }

    [Fact]
    public void Cartes_identite_recto_verso_deux_par_page()
    {
        var classe = _scolarite.ListerClasses().First(c => c.Id == "CLS6A");
        for (var i = 0; i < 9; i++)
        {
            _scolarite.Inscrire(
                new Eleve(string.Empty, string.Empty, $"ELEVE{i:00}", "Test", "M", "2012-01-01", "Tuteur", "677000000"),
                classe.Id, "NOUVEAU", 0);
        }
        var eleves = _scolarite.Rechercher(null, classe.Id);

        ContexteSession.Courant = new ContexteScolaire(
            EtablissementOuvert.Secondaire, SousSystemeScolaire.Francophone, FiliereScolaire.Generale);
        var chemin = _impression.ImprimerCartesIdentite(eleves);
        Assert.True(File.Exists(chemin));
        var pdf = _impression.CartesIdentitePdf(eleves);
        Assert.True(pdf.Length > 200);
        var texte = Encoding.Latin1.GetString(pdf);
        Assert.Contains("CARTE D'IDENTIFICATION", texte);
        Assert.Contains("REPUBLIQUE DU CAMEROUN", texte);
        Assert.Contains("REPUBLIC OF CAMEROON", texte);
        Assert.Contains("MINISTERE DES ENSEIGNEMENTS", texte);
        Assert.Contains("SECONDAIRES", texte);
        Assert.Contains("MINISTRY OF SECONDARY", texte);
        Assert.Contains("COLLEGE POLYVALENT BILINGUE NSANDAMOUN", texte);
        Assert.Contains("Verso", texte);
        Assert.Contains("Mat. ecole", texte);
        Assert.Contains("Signature", texte);
        Assert.Contains("Tuteur", texte);
        Assert.Contains("Le principal", texte);
        Assert.Contains("NSANDA-GEST", texte);
        Assert.DoesNotContain("Cette carte reste", texte);
        Assert.DoesNotContain("This card remains", texte);
        Assert.DoesNotContain("Le directeur", texte);
        Assert.DoesNotContain("Nsandamoun Souleymane", texte);
        Assert.Contains("NJIKPARA / MAGBA", texte);
        Assert.DoesNotContain("Nsandamoun / Njikpara", texte);
        Assert.Contains($"/Count {eleves.Count}", texte);
    }

    [Fact]
    public void Carte_primaire_signee_par_le_directeur()
    {
        var classe = _scolarite.ListerClasses().First(c => c.Cycle == CycleScolaire.Primaire);
        _scolarite.Inscrire(
            new Eleve(string.Empty, string.Empty, "KAMGA", "Paul", "M", "2016-03-02", "Tuteur", "677000111"),
            classe.Id, "NOUVEAU", 0);
        var eleves = _scolarite.Rechercher(null, classe.Id);
        ContexteSession.Courant = new ContexteScolaire(
            EtablissementOuvert.Primaire, SousSystemeScolaire.Francophone);
        var pdf = _impression.CartesIdentitePdf(eleves);
        var texte = Encoding.Latin1.GetString(pdf);
        Assert.Contains("Le directeur", texte);
        Assert.Contains("MINISTERE DE L'EDUCATION", texte);
        Assert.Contains("DE BASE", texte);
        Assert.Contains("MINISTRY OF BASIC", texte);
        Assert.Contains("NSANDA-GEST", texte);
        Assert.DoesNotContain("Le principal", texte);
        Assert.DoesNotContain("Nsandamoun Souleymane", texte);
    }

    [Fact]
    public void Acces_finances_reserve_au_promoteur_et_econome()
    {
        Assert.True(AccesMetier.Finances(Roles.Promoteur));
        Assert.True(AccesMetier.Finances(Roles.Econome));
        Assert.True(AccesMetier.Finances(Roles.Principal));
        Assert.True(AccesMetier.Finances(Roles.DirecteurPrimaire));
        Assert.False(AccesMetier.Finances(Roles.Censeur));
        Assert.True(AccesMetier.Parametrage(Roles.Promoteur));
        Assert.True(AccesMetier.Parametrage(Roles.Principal));
        Assert.True(AccesMetier.ParametrageClasses(Roles.Promoteur));
        Assert.True(AccesMetier.ParametrageClasses(Roles.Principal));
        Assert.False(AccesMetier.ParametrageClasses(Roles.Econome));
        Assert.True(AccesMetier.PeutOuvrirPrimaire(Roles.Principal));
        Assert.False(AccesMetier.PeutOuvrirSecondaire(Roles.DirecteurPrimaire));
        Assert.True(AccesMetier.Notes(Roles.DirecteurMaternelle));
        Assert.True(AccesMetier.Notes(Roles.ResponsableMaternelle));
        Assert.False(AccesMetier.Inscriptions(Roles.Censeur));
    }

    [Fact]
    public void Directeur_primaire_voit_les_encaissements()
    {
        var tdb = new TableauDeBordViewModel(_etb, _scolarite, new CaisseService(_db, _impression));
        var dir = _auth.CreerUtilisateur("dirp", "Directrice", "DirPrim123", Roles.DirecteurPrimaire);
        tdb.Charger(dir);
        Assert.True(tdb.PeutVoirFinances);
        Assert.True(tdb.PeutCaisse);
        Assert.True(tdb.PeutInscriptions);
        Assert.True(tdb.PeutNotes);
    }

    [Fact]
    public void Bulletin_anglophone_est_un_report_card_sans_censeur()
    {
        var classe = _scolarite.ListerClasses().First(c => c.Id == "CLSF1");
        var eleve = _scolarite.Inscrire(
            new Eleve(string.Empty, string.Empty, "NFOR", "Jane", "F", "2012-04-01", "NFOR Mother", "677000333"),
            classe.Id, "NOUVEAU", 0);
        var fiche = _scolarite.Rechercher(eleve.Matricule).Single();
        var eval = new EvaluationService(_db, _impression);
        var admin = _auth.Connecter("admin", "Admin123456!");
        eval.SaisirNote(new NoteSaisie("SEQ1", "MAN", fiche.EleveId, TypeEval.Ca, 14m), admin);
        eval.SaisirNote(new NoteSaisie("SEQ1", "MAN", fiche.EleveId, TypeEval.Exam, 16m), admin);

        var bulletin = eval.CalculerBulletin(fiche.InscriptionId, "SEQ1");
        Assert.True(bulletin.EstAnglophone);
        Assert.Equal("First Term", bulletin.SequenceLibelle);
        Assert.Equal("English", bulletin.LignesMatieres.Single(l => l.MatiereId == "MAN").MatiereLibelle);
        var ligne = bulletin.LignesMatieres.Single(l => l.MatiereId == "MAN");
        Assert.Equal(15.40m, ligne.Moyenne);
        Assert.Equal("B", ligne.Grade);
        Assert.Equal("Very Good", ligne.Appreciation);
        Assert.DoesNotContain(bulletin.LignesMatieres, l => l.MatiereCode is "TECH" or "ATEL");

        var pdf = Encoding.Latin1.GetString(PdfBulletinRenderer.GenererBulletin(
            bulletin, _etb.ObtenirEtablissement(), "2026-2027"));
        Assert.Contains("REPORT CARD", pdf);
        Assert.Contains("FIRST TERM", pdf);
        Assert.Contains("Exam", pdf);
        Assert.Contains("Grade", pdf);
        Assert.Contains("The Principal", pdf);
        Assert.Contains("Form master", pdf);
        Assert.DoesNotContain("Le censeur", pdf);
        Assert.DoesNotContain("BULLETIN DE NOTES", pdf);
    }

    [Fact]
    public void Principal_voit_maternelle_et_primaire_au_choix()
    {
        var session = _auth.Connecter("admin", "Admin123456!");
        var choix = new ChoixEtablissementViewModel();
        choix.Initialiser(session, (_, _) => { });
        Assert.True(choix.EtapeEtablissement);
        Assert.True(choix.PeutPrimaire);
        Assert.True(choix.PeutSecondaire);
    }

    [Fact]
    public void Anglophone_bascule_l_interface_en_anglais()
    {
        LangueUi.Definir("fr");
        var session = _auth.Connecter("admin", "Admin123456!");
        ContexteScolaire? ctx = null;
        var choix = new ChoixEtablissementViewModel();
        choix.Initialiser(session, (_, c) => ctx = c);
        choix.ChoisirSecondaireCommand.Execute(null);
        choix.ChoisirGeneraleCommand.Execute(null);
        choix.ChoisirAnglophoneCommand.Execute(null);
        Assert.NotNull(ctx);
        Assert.Equal(SousSystemeScolaire.Anglophone, ctx!.SousSysteme);
        Assert.True(LangueUi.EstAnglais);
        Assert.Equal("Marks and reports", LangueUi.T("menu.notes"));
        Assert.Equal("English", new MatiereInfo("MAN", "ANGL", "Anglais", "Langues", 4, "English").LibelleCourant);
        Assert.Equal("Anglophone", SousSystemeScolaire.Libelle(SousSystemeScolaire.Anglophone, "en"));
        Assert.DoesNotContain("English-speaking", SousSystemeScolaire.Libelle(SousSystemeScolaire.Anglophone, "en"));
        Assert.Contains("3 terms", ctx.ResumePedagogie("en"));
    }

    [Fact]
    public void Contexte_anglophone_n_affiche_pas_le_filtre_de_l_autre_systeme()
    {
        ContexteSession.Courant = new ContexteScolaire(
            EtablissementOuvert.Secondaire, SousSystemeScolaire.Anglophone, FiliereScolaire.Generale);
        LangueUi.Definir("en");
        var vm = new ScolariteViewModel(_scolarite);
        vm.Charger();
        Assert.False(vm.AfficherFiltreSousSysteme);
        Assert.False(vm.AfficherFiltreCycle);
        Assert.NotEmpty(vm.ClassesDisponibles);
        Assert.All(vm.ClassesDisponibles, c =>
        {
            Assert.Equal(SousSystemeScolaire.Anglophone, c.SousSysteme);
            Assert.Equal(CycleScolaire.College, c.Cycle);
        });
        Assert.Contains("Boy", vm.SexesDisponibles);
        Assert.DoesNotContain("Garçon", vm.SexesDisponibles);
        Assert.Equal("Enrolment", LangueUi.T("scol.hero"));
        Assert.Equal("Surname", LangueUi.T("scol.nom"));
        Assert.Equal("Save enrolment", LangueUi.T("scol.enregistrer"));
    }

    [Fact]
    public void Matieres_technique_ne_sont_pas_celles_du_general()
    {
        var eval = new EvaluationService(_db);
        var toutes = eval.ListerMatieres();
        Assert.Contains(toutes, m => m.Code == "TECH");
        Assert.Contains(toutes, m => m.Code == "EVEIL");

        var form1t = _scolarite.ListerClasses().First(c => c.Id == "CLSF1T");
        var tech = toutes.Where(m => m.AdmisePour(form1t)).ToList();
        Assert.Contains(tech, m => m.Code is "TECH" or "DESS");
        Assert.Contains(tech, m => m.Code == "ANGL");
        Assert.DoesNotContain(tech, m => m.Code is "HG" or "SVT" or "TM" or "ECM");

        var form1 = _scolarite.ListerClasses().First(c => c.Id == "CLSF1");
        var gen = toutes.Where(m => m.AdmisePour(form1)).ToList();
        Assert.Contains(gen, m => m.Code == "HG");
        Assert.DoesNotContain(gen, m => m.Code is "TECH" or "ATEL");

        var class1 = _scolarite.ListerClasses().First(c => c.Id == "CLSC1");
        var prim = toutes.Where(m => m.AdmisePour(class1)).ToList();
        Assert.Contains(prim, m => m.Code == "EVEIL");
        Assert.DoesNotContain(prim, m => m.Code is "HG" or "TECH");

        var nursery = _scolarite.ListerClasses().First(c => c.Id == "CLSN1");
        var mat = toutes.Where(m => m.AdmisePour(nursery)).ToList();
        Assert.Contains(mat, m => m.Code == "LANG");
        Assert.DoesNotContain(mat, m => m.Code == "MATH");
    }

    [Fact]
    public void Recherche_caisse_respecte_le_contexte_scolaire_actif()
    {
        var classe3A = _scolarite.ListerClasses().First(c => c.Libelle.Contains("3eme") || c.Libelle.Contains("3ème") || c.Id == "CLS3A");
        var classeTech = _scolarite.ListerClasses().First(c => c.Id == "CLSF1T");

        _scolarite.Inscrire(
            new Eleve(string.Empty, string.Empty, "MFENJOU", "Anas", "M", "2010-01-01", "Tuteur", "677000111"),
            classe3A.Id, "NOUVEAU", 50000);

        _scolarite.Inscrire(
            new Eleve(string.Empty, string.Empty, "MFOUAPON", "Ibrahim", "M", "2010-02-02", "Tuteur", "677000222"),
            classeTech.Id, "NOUVEAU", 50000);

        // 1. Contexte Secondaire Technique Anglophone
        ContexteSession.Courant = new ContexteScolaire(
            EtablissementOuvert.Secondaire, SousSystemeScolaire.Anglophone, FiliereScolaire.Technique);

        var caisseService = new CaisseService(_db, _impression);
        var vm = new CaisseViewModel(caisseService, _scolarite, _auth, _impression);
        var session = _auth.Connecter("admin", "Admin123456!");
        vm.Charger(session);

        vm.TexteRecherche = "M";
        Assert.NotEmpty(vm.ResultatsRecherche);
        Assert.Contains(vm.ResultatsRecherche, e => e.Nom == "MFOUAPON" && e.ClasseId == classeTech.Id);
        Assert.DoesNotContain(vm.ResultatsRecherche, e => e.Nom == "MFENJOU" && e.ClasseId == classe3A.Id);

        // Vérification des impayés dans le contexte
        vm.FiltreClasseImpayes = vm.ClassesFiltreImpayes[0]; // Toutes les classes
        vm.ActualiserImpayes();
        Assert.DoesNotContain(vm.ListeImpayes, e => e.Nom == "MFENJOU" && e.ClasseId == classe3A.Id);
        Assert.Contains(vm.ListeImpayes, e => e.Nom == "MFOUAPON" && e.ClasseId == classeTech.Id);

        // 2. Contexte Secondaire Général Francophone
        ContexteSession.Courant = new ContexteScolaire(
            EtablissementOuvert.Secondaire, SousSystemeScolaire.Francophone, FiliereScolaire.Generale);
        vm.Charger(session);

        vm.RechercherEleve();
        Assert.NotEmpty(vm.ResultatsRecherche);
        Assert.Contains(vm.ResultatsRecherche, e => e.Nom == "MFENJOU" && e.ClasseId == classe3A.Id);
        Assert.DoesNotContain(vm.ResultatsRecherche, e => e.Nom == "MFOUAPON" && e.ClasseId == classeTech.Id);
    }

    private static byte[] JpegMinimal(int w, int h)
    {
        // JPEG 1x1 would fail size parse for our test photo path; a tiny real SOF0 is enough.
        using var ms = new MemoryStream();
        ms.WriteByte(0xFF); ms.WriteByte(0xD8);
        ms.WriteByte(0xFF); ms.WriteByte(0xC0);
        ms.WriteByte(0x00); ms.WriteByte(0x0B);
        ms.WriteByte(0x08);
        ms.WriteByte((byte)(h >> 8)); ms.WriteByte((byte)(h & 0xFF));
        ms.WriteByte((byte)(w >> 8)); ms.WriteByte((byte)(w & 0xFF));
        ms.WriteByte(0x01); ms.WriteByte(0x01); ms.WriteByte(0x11); ms.WriteByte(0x00);
        ms.WriteByte(0xFF); ms.WriteByte(0xD9);
        return ms.ToArray();
    }

    private static string TrouverRacine()
    {
        var dir = AppContext.BaseDirectory;
        while (!string.IsNullOrEmpty(dir))
        {
            if (File.Exists(Path.Combine(dir, "sql", "schema.sql")))
                return dir;
            dir = Directory.GetParent(dir)?.FullName ?? string.Empty;
        }
        throw new DirectoryNotFoundException("Racine du dépôt introuvable.");
    }
}
