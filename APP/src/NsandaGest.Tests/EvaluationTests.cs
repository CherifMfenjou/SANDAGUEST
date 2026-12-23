using System.Text;
using NsandaGest.Core.Calculs;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;
using NsandaGest.Data;

namespace NsandaGest.Tests;

public class EvaluationTests : IDisposable
{
    private readonly string _tempDbPath;
    private readonly Database _db;
    private readonly AuthService _authService;
    private readonly ScolariteService _scolariteService;
    private readonly ImpressionService _impressionService;
    private readonly EvaluationService _evaluationService;

    public EvaluationTests()
    {
        _tempDbPath = Path.Combine(Path.GetTempPath(), $"nsanda_test_eval_{Guid.NewGuid():N}.db");
        _db = new Database(_tempDbPath);

        var racine = TrouverRacine();
        var schema = Path.Combine(racine, "sql", "schema.sql");
        var seed = Path.Combine(racine, "sql", "seed_parametrage.sql");
        _db.InitialiserSiVide(schema, seed, "Admin123456!");
        ContexteSession.Courant = null;

        _authService = new AuthService(_db);
        var etbService = new EtablissementService(_db, new SauvegardeService(_db));
        _scolariteService = new ScolariteService(_db);
        _impressionService = new ImpressionService(_db, etbService);
        _evaluationService = new EvaluationService(_db, _impressionService);
        _impressionService.ConfigurerServices(_db, etbService, _evaluationService);
    }

    [Fact]
    public void NoteBornee_24_refuse()
    {
        Assert.Throws<InvariantException>(() => Invariants.NoteBornee(24));
    }

    [Fact]
    public void Saisir_INT_12_5_DEV_14_SEQ_11_donne_MoyenneMatiere_12_50()
    {
        var admin = _authService.Connecter("admin", "Admin123456!");
        var censeurUser = _authService.CreerUtilisateur("censeur1", "M. Censeur", "Censeur123!", Roles.Censeur);
        var sessionCenseur = new SessionUtilisateur(censeurUser);

        var eleve = _scolariteService.Inscrire(
            new Eleve(string.Empty, string.Empty, "MBALLA", "Jean", "M", "2012-01-01", "Tuteur", "699000001"),
            "CLS6A", "NOUVEAU", 0);

        var fiche = _scolariteService.Rechercher(eleve.Matricule).Single();

        // Saisir INT 12.5, DEV 14, SEQ 11 sur Français (MFR)
        _evaluationService.SaisirNote(new NoteSaisie("SEQ1", "MFR", fiche.EleveId, TypeEval.Interrogation, 12.5m), sessionCenseur);
        _evaluationService.SaisirNote(new NoteSaisie("SEQ1", "MFR", fiche.EleveId, TypeEval.Devoir, 14.0m), sessionCenseur);
        _evaluationService.SaisirNote(new NoteSaisie("SEQ1", "MFR", fiche.EleveId, TypeEval.Sequentialle, 11.0m), sessionCenseur);

        var bulletin = _evaluationService.CalculerBulletin(fiche.InscriptionId, "SEQ1");
        var ligneFr = bulletin.LignesMatieres.Single(l => l.MatiereId == "MFR");

        Assert.Equal(12.50m, ligneFr.Moyenne);
        Assert.True(ligneFr.Evaluee);
        Assert.Equal("Assez Bien", ligneFr.Appreciation);
    }

    [Fact]
    public void Matiere_sans_note_est_exclue_du_general_rejoue_11_73()
    {
        var censeurUser = _authService.CreerUtilisateur("censeur2", "M. Censeur 2", "Censeur123!", Roles.Censeur);
        var session = new SessionUtilisateur(censeurUser);

        var eleve = _scolariteService.Inscrire(
            new Eleve(string.Empty, string.Empty, "TCHINDA", "Paul", "M", "2012-02-02", "Tuteur", "699000002"),
            "CLS6A", "NOUVEAU", 0);
        var fiche = _scolariteService.Rechercher(eleve.Matricule).Single();

        // 12.50 (coeff 4: Français MFR)
        _evaluationService.SaisirNote(new NoteSaisie("SEQ1", "MFR", fiche.EleveId, TypeEval.Sequentialle, 12.50m), session);
        // 11.00 (coeff 4: Anglais MAN)
        _evaluationService.SaisirNote(new NoteSaisie("SEQ1", "MAN", fiche.EleveId, TypeEval.Sequentialle, 11.00m), session);
        // 13.50 (coeff 4: Maths MMA)
        _evaluationService.SaisirNote(new NoteSaisie("SEQ1", "MMA", fiche.EleveId, TypeEval.Sequentialle, 13.50m), session);
        // 9.50 (coeff 2: SVT MSV)
        _evaluationService.SaisirNote(new NoteSaisie("SEQ1", "MSV", fiche.EleveId, TypeEval.Sequentialle, 9.50m), session);
        // 10.00 (coeff 2: PCT MPC)
        _evaluationService.SaisirNote(new NoteSaisie("SEQ1", "MPC", fiche.EleveId, TypeEval.Sequentialle, 10.00m), session);
        // 14.00 (coeff 2: INFO MIN)
        _evaluationService.SaisirNote(new NoteSaisie("SEQ1", "MIN", fiche.EleveId, TypeEval.Sequentialle, 14.00m), session);
        // Matières restantes sans aucune note : exclues

        var bulletin = _evaluationService.CalculerBulletin(fiche.InscriptionId, "SEQ1");

        // Calcul exact de Pedagogie.MoyenneGenerale sur ces notes avec coefficients du seed (4, 4, 4, 2, 2, 2)
        Assert.NotNull(bulletin.MoyenneGenerale);
        Assert.Equal(11.94m, bulletin.MoyenneGenerale); // 215 / 18 = 11.94
    }

    [Fact]
    public void Sequence_verrouillee_refuse_saisie_et_import_I6()
    {
        var censeurUser = _authService.CreerUtilisateur("censeur3", "Censeur 3", "Censeur123!", Roles.Censeur);
        var session = new SessionUtilisateur(censeurUser);

        var eleve = _scolariteService.Inscrire(
            new Eleve(string.Empty, string.Empty, "FOTSO", "Alain", "M", "2012-03-03", "Tuteur", "699000003"),
            "CLS6A", "NOUVEAU", 0);
        var fiche = _scolariteService.Rechercher(eleve.Matricule).Single();

        // Verrouiller la séquence 1
        _evaluationService.VerrouillerSequence("SEQ1", session);

        // Tentative de saisie unitaire -> exception I6
        var exSaisie = Assert.Throws<InvariantException>(() =>
            _evaluationService.SaisirNote(new NoteSaisie("SEQ1", "MFR", fiche.EleveId, TypeEval.Interrogation, 15m), session));
        Assert.Equal("I6", exSaisie.Code);

        // Tentative d'import CSV -> exception I6
        var csv = $"""
            # SEQUENCE_ID=SEQ1
            # CLASSE_ID=CLS6A
            # MATIERE_ID=MFR
            MATRICULE;NOM;PRENOMS;SEXE;NOTE_1;NOTE_2;NOTE_3;OBSERVATION
            {fiche.Matricule};FOTSO;Alain;M;15;;;
            """;

        var exImport = Assert.Throws<InvariantException>(() =>
            _evaluationService.ImporterFeuilleNotesCsv(csv, session));
        Assert.Equal("I6", exImport.Code);
    }

    [Fact]
    public void Upsert_remplace_la_note_sans_doublon()
    {
        var admin = _authService.Connecter("admin", "Admin123456!");
        var eleve = _scolariteService.Inscrire(
            new Eleve(string.Empty, string.Empty, "KAMDEM", "Boris", "M", "2012-04-04", "Tuteur", "699000004"),
            "CLS6A", "NOUVEAU", 0);
        var fiche = _scolariteService.Rechercher(eleve.Matricule).Single();

        _evaluationService.SaisirNote(new NoteSaisie("SEQ1", "MFR", fiche.EleveId, TypeEval.Interrogation, 12m), admin);
        _evaluationService.SaisirNote(new NoteSaisie("SEQ1", "MFR", fiche.EleveId, TypeEval.Interrogation, 16m), admin);

        var notes = _evaluationService.ObtenirNotesClasseMatiere("SEQ1", "CLS6A", "MFR");
        var notesEleve = notes.Where(n => n.EleveId == fiche.EleveId && n.TypeEval == TypeEval.Interrogation).ToList();

        Assert.Single(notesEleve);
        Assert.Equal(16m, notesEleve[0].Valeur);

        var journal = _evaluationService.ListerJournalAudit();
        Assert.Contains(journal, j => j.Action == "SAISIE" && j.Utilisateur == "admin");
    }

    [Fact]
    public void Mutation_classe_Lot1_garde_les_notes_sur_eleve_id_I5()
    {
        var admin = _authService.Connecter("admin", "Admin123456!");
        var eleve = _scolariteService.Inscrire(
            new Eleve(string.Empty, string.Empty, "MUTE", "Eleve", "M", "2012-05-05", "Tuteur", "699000005"),
            "CLS6A", "NOUVEAU", 0);
        var ficheInit = _scolariteService.Rechercher(eleve.Matricule).Single();

        _evaluationService.SaisirNote(new NoteSaisie("SEQ1", "MFR", ficheInit.EleveId, TypeEval.Interrogation, 18m), admin);

        // Mutation de 6ème A vers 6ème B
        _scolariteService.MuterClasse(ficheInit.InscriptionId, "CLS6B");

        var ficheApres = _scolariteService.Rechercher(eleve.Matricule).Single();
        Assert.Equal("6eme B", ficheApres.ClasseLibelle);

        // Le bulletin en 6ème B retrouve bien la note saisie
        var bulletin = _evaluationService.CalculerBulletin(ficheApres.InscriptionId, "SEQ1");
        var noteFr = bulletin.LignesMatieres.Single(l => l.MatiereId == "MFR");
        Assert.Equal(18m, noteFr.NoteInt);
    }

    [Fact]
    public void Import_CSV_atomique_note_24_importe_zero()
    {
        var admin = _authService.Connecter("admin", "Admin123456!");
        var e1 = _scolariteService.Inscrire(new Eleve(string.Empty, string.Empty, "CSV1", "A", "M", "2012-06-06", "T", "699000006"), "CLS6A", "NOUVEAU", 0);
        var e2 = _scolariteService.Inscrire(new Eleve(string.Empty, string.Empty, "CSV2", "B", "M", "2012-06-06", "T", "699000007"), "CLS6A", "NOUVEAU", 0);

        var f1 = _scolariteService.Rechercher(e1.Matricule).Single();
        var f2 = _scolariteService.Rechercher(e2.Matricule).Single();

        var csvInvalide = $"""
            # NSANDA-GEST — FEUILLE DE NOTES
            # SEQUENCE_ID=SEQ2
            # CLASSE_ID=CLS6A
            # MATIERE_ID=MFR
            MATRICULE;NOM;PRENOMS;SEXE;NOTE_1;NOTE_2;NOTE_3;OBSERVATION
            {f1.Matricule};CSV1;A;M;14;15;16;
            {f2.Matricule};CSV2;B;M;12;24;10;
            """;

        var (importees, erreurs) = _evaluationService.ImporterFeuilleNotesCsv(csvInvalide, admin);

        Assert.Equal(0, importees);
        Assert.NotEmpty(erreurs);
        Assert.Contains(erreurs, e => e.Contains("24") && e.Contains("maximum 20"));

        // Vérifier que la note de f1 n'a pas été insérée (atomique)
        var notes = _evaluationService.ObtenirNotesClasseMatiere("SEQ2", "CLS6A", "MFR");
        Assert.Empty(notes);
    }

    [Fact]
    public void ABS_enregistre_0_et_ABJ_est_ignore_de_la_moyenne()
    {
        var admin = _authService.Connecter("admin", "Admin123456!");
        var e1 = _scolariteService.Inscrire(new Eleve(string.Empty, string.Empty, "ABS1", "A", "M", "2012-07-07", "T", "699000008"), "CLS6A", "NOUVEAU", 0);
        var f1 = _scolariteService.Rechercher(e1.Matricule).Single();

        var csv = $"""
            # SEQUENCE_ID=SEQ3
            # CLASSE_ID=CLS6A
            # MATIERE_ID=MFR
            MATRICULE;NOM;PRENOMS;SEXE;NOTE_1;NOTE_2;NOTE_3;OBSERVATION
            {f1.Matricule};ABS1;A;M;10;ABS;ABJ;
            """;

        var (importees, erreurs) = _evaluationService.ImporterFeuilleNotesCsv(csv, admin);
        Assert.Empty(erreurs);
        Assert.Equal(3, importees);

        var bulletin = _evaluationService.CalculerBulletin(f1.InscriptionId, "SEQ3");
        var ligne = bulletin.LignesMatieres.Single(l => l.MatiereId == "MFR");

        Assert.Equal(10m, ligne.NoteInt);
        Assert.Equal(0m, ligne.NoteDev);
        Assert.Null(ligne.NoteSeq);

        // INT (10 * 1) + DEV (0 * 2) = 10 / 3 = 3.33 (ABJ ignoré)
        Assert.Equal(3.33m, ligne.Moyenne);
    }

    [Fact]
    public void Rang_classe_avec_ex_aequo_et_non_classe()
    {
        var admin = _authService.Connecter("admin", "Admin123456!");
        var censeur = _authService.CreerUtilisateur("censeur_rang", "Censeur Rang", "Pass123456!", Roles.Censeur);
        var session = new SessionUtilisateur(censeur);

        // 6 élèves dans 5ème A
        var ea = _scolariteService.Inscrire(new Eleve(string.Empty, string.Empty, "A", "A", "M", "2011-01-01", "T", "6991"), "CLS5A", "NOUVEAU", 0);
        var eb = _scolariteService.Inscrire(new Eleve(string.Empty, string.Empty, "B", "B", "M", "2011-01-01", "T", "6992"), "CLS5A", "NOUVEAU", 0);
        var ec = _scolariteService.Inscrire(new Eleve(string.Empty, string.Empty, "C", "C", "M", "2011-01-01", "T", "6993"), "CLS5A", "NOUVEAU", 0);
        var ed = _scolariteService.Inscrire(new Eleve(string.Empty, string.Empty, "D", "D", "M", "2011-01-01", "T", "6994"), "CLS5A", "NOUVEAU", 0);
        var ee = _scolariteService.Inscrire(new Eleve(string.Empty, string.Empty, "E", "E", "M", "2011-01-01", "T", "6995"), "CLS5A", "NOUVEAU", 0);
        var ef = _scolariteService.Inscrire(new Eleve(string.Empty, string.Empty, "F", "F", "M", "2011-01-01", "T", "6996"), "CLS5A", "NOUVEAU", 0);

        var fa = _scolariteService.Rechercher(ea.Matricule).Single();
        var fb = _scolariteService.Rechercher(eb.Matricule).Single();
        var fc = _scolariteService.Rechercher(ec.Matricule).Single();
        var fd = _scolariteService.Rechercher(ed.Matricule).Single();
        var fe = _scolariteService.Rechercher(ee.Matricule).Single();
        var ff = _scolariteService.Rechercher(ef.Matricule).Single();

        // 15.20 / 13.45 / 13.45 / 13.45 / 11.73 / sans note
        _evaluationService.SaisirNote(new NoteSaisie("SEQ4", "MMA", fa.EleveId, TypeEval.Sequentialle, 15.20m), session);
        _evaluationService.SaisirNote(new NoteSaisie("SEQ4", "MMA", fb.EleveId, TypeEval.Sequentialle, 13.45m), session);
        _evaluationService.SaisirNote(new NoteSaisie("SEQ4", "MMA", fc.EleveId, TypeEval.Sequentialle, 13.45m), session);
        _evaluationService.SaisirNote(new NoteSaisie("SEQ4", "MMA", fd.EleveId, TypeEval.Sequentialle, 13.45m), session);
        _evaluationService.SaisirNote(new NoteSaisie("SEQ4", "MMA", fe.EleveId, TypeEval.Sequentialle, 11.73m), session);
        // ff sans aucune note

        var bulletins = _evaluationService.CalculerBulletinsClasse("CLS5A", "SEQ4");

        var ba = bulletins.Single(b => b.EleveId == fa.EleveId);
        var bb = bulletins.Single(b => b.EleveId == fb.EleveId);
        var bc = bulletins.Single(b => b.EleveId == fc.EleveId);
        var bd = bulletins.Single(b => b.EleveId == fd.EleveId);
        var be = bulletins.Single(b => b.EleveId == fe.EleveId);
        var bf = bulletins.Single(b => b.EleveId == ff.EleveId);

        Assert.Equal(1, ba.Rang);
        Assert.Equal(2, bb.Rang);
        Assert.Equal(2, bc.Rang);
        Assert.Equal(2, bd.Rang);
        Assert.Equal(5, be.Rang);

        Assert.True(bb.ExAequo);
        Assert.True(bc.ExAequo);
        Assert.True(bd.ExAequo);

        Assert.True(bf.NonClasse);
        Assert.Null(bf.Rang);
    }

    [Fact]
    public void Deverrouillage_par_auteur_des_notes_echoue_I8_mais_par_autre_principal_reussit()
    {
        var principalAuteur = _authService.Connecter("admin", "Admin123456!");
        var censeur = _authService.CreerUtilisateur("censeur_dev", "Censeur Dev", "Pass123456!", Roles.Censeur);
        var sessionCenseur = new SessionUtilisateur(censeur);

        var eleve = _scolariteService.Inscrire(
            new Eleve(string.Empty, string.Empty, "LOCK", "Test", "M", "2012-08-08", "T", "699000009"),
            "CLS6A", "NOUVEAU", 0);
        var fiche = _scolariteService.Rechercher(eleve.Matricule).Single();

        // Le principal saisit une note
        _evaluationService.SaisirNote(new NoteSaisie("SEQ5", "MFR", fiche.EleveId, TypeEval.Interrogation, 14m), principalAuteur);

        // Le censeur verrouille la séquence
        _evaluationService.VerrouillerSequence("SEQ5", sessionCenseur);

        // Le principal auteur tente de déverrouiller -> I8
        var ex = Assert.Throws<InvariantException>(() =>
            _evaluationService.DeverrouillerSequence("SEQ5", principalAuteur));
        Assert.Equal("I8", ex.Code);
        Assert.Contains("Celui qui a saisi les notes ne peut pas déverrouiller", ex.Message);

        // Créer un second utilisateur Principal
        var secondPrincipal = _authService.CreerUtilisateur("principal2", "M. Le Principal Adjoint", "SecretAdmin999!", Roles.Principal);
        var sessionSecondPrincipal = new SessionUtilisateur(secondPrincipal);

        // Le second Principal déverrouille -> succès
        _evaluationService.DeverrouillerSequence("SEQ5", sessionSecondPrincipal);

        var sequences = _evaluationService.ListerSequences();
        var seq5 = sequences.Single(s => s.Id == "SEQ5");
        Assert.False(seq5.Verrouillee);
    }

    [Fact]
    public void Edition_bulletin_pdf_genere_fichier_valide_et_non_vide()
    {
        var admin = _authService.Connecter("admin", "Admin123456!");
        var eleve = _scolariteService.Inscrire(
            new Eleve(string.Empty, string.Empty, "PDF", "Test", "M", "2012-09-09", "T", "699000010"),
            "CLS6A", "NOUVEAU", 0);
        var fiche = _scolariteService.Rechercher(eleve.Matricule).Single();

        _evaluationService.SaisirNote(new NoteSaisie("SEQ1", "MFR", fiche.EleveId, TypeEval.Interrogation, 15m), admin);

        byte[] pdf = _impressionService.BulletinPdf(fiche.InscriptionId, "SEQ1");

        Assert.NotNull(pdf);
        Assert.True(pdf.Length > 500);

        // Vérifier l'en-tête PDF standard
        string entete = System.Text.Encoding.ASCII.GetString(pdf.Take(8).ToArray());
        Assert.StartsWith("%PDF-1.4", entete);

        Assert.NotNull(_impressionService.DernierFichierGenere);
        Assert.True(File.Exists(_impressionService.DernierFichierGenere));
    }

    [Fact]
    public void Edition_groupee_produit_un_pdf_multipage()
    {
        var admin = _authService.Connecter("admin", "Admin123456!");
        var a = _scolariteService.Inscrire(
            new Eleve(string.Empty, string.Empty, "MBIADA", "Steve", "M", "2012-01-01", "T", "699000011"),
            "CLS6A", "NOUVEAU", 0);
        var b = _scolariteService.Inscrire(
            new Eleve(string.Empty, string.Empty, "TALLA", "Ines", "F", "2012-02-02", "T", "699000012"),
            "CLS6A", "NOUVEAU", 0);
        var fa = _scolariteService.Rechercher(a.Matricule).Single();
        var fb = _scolariteService.Rechercher(b.Matricule).Single();
        _evaluationService.SaisirNote(new NoteSaisie("SEQ1", "MFR", fa.EleveId, TypeEval.Interrogation, 14m), admin);
        _evaluationService.SaisirNote(new NoteSaisie("SEQ1", "MFR", fb.EleveId, TypeEval.Interrogation, 12m), admin);

        var pdf = _impressionService.BulletinsClassePdf(new[]
        {
            (fa.InscriptionId, "SEQ1"),
            (fb.InscriptionId, "SEQ1")
        });

        Assert.True(pdf.Length > 1000);
        var texte = System.Text.Encoding.Latin1.GetString(pdf);
        Assert.Contains("/Count 2", texte);
        Assert.Contains("MBIADA", texte);
        Assert.Contains("TALLA", texte);
        Assert.NotNull(_impressionService.DernierFichierGenere);
        Assert.True(File.Exists(_impressionService.DernierFichierGenere));
    }

    [Fact]
    public void Enseignant_ne_peut_saisir_que_sa_classe_et_sa_matiere()
    {
        var ens = _authService.CreerUtilisateur("ens_portee", "M. TCHINDA Paul", "Enseignant123", Roles.Enseignant);
        var session = new SessionUtilisateur(ens);
        var paie = new PaieService(_db);
        var agent = paie.EnregistrerAgent(new AgentInfo("", "TCHINDA", "Paul", null, "VACATAIRE", 0, 1200, ens.Id));
        paie.Affecter(agent.Id, "MMA", "CLS6A");

        var eleve6 = _scolariteService.Inscrire(
            new Eleve(string.Empty, string.Empty, "NANA", "Luc", "M", "2012-03-03", "Tuteur", "699000021"),
            "CLS6A", "NOUVEAU", 0);
        var eleve5 = _scolariteService.Inscrire(
            new Eleve(string.Empty, string.Empty, "FOKOU", "Awa", "F", "2011-04-04", "Tuteur", "699000022"),
            "CLS5A", "NOUVEAU", 0);
        var fiche6 = _scolariteService.Rechercher(eleve6.Matricule).Single();
        var fiche5 = _scolariteService.Rechercher(eleve5.Matricule).Single();

        _evaluationService.SaisirNote(
            new NoteSaisie("SEQ1", "MMA", fiche6.EleveId, TypeEval.Sequentialle, 12m), session);

        var refuseMatiere = Assert.Throws<InvariantException>(() =>
            _evaluationService.SaisirNote(
                new NoteSaisie("SEQ1", "MFR", fiche6.EleveId, TypeEval.Sequentialle, 12m), session));
        Assert.Equal("I9", refuseMatiere.Code);

        var refuseClasse = Assert.Throws<InvariantException>(() =>
            _evaluationService.SaisirNote(
                new NoteSaisie("SEQ1", "MMA", fiche5.EleveId, TypeEval.Sequentialle, 12m), session));
        Assert.Equal("I9", refuseClasse.Code);
    }

    [Fact]
    public void Verrou_francophone_ne_bloque_pas_saisie_anglophone_sur_la_meme_sequence()
    {
        var censeur = new SessionUtilisateur(
            _authService.CreerUtilisateur("censeur_iso", "Censeur Iso", "Censeur123!", Roles.Censeur));
        var franco = _scolariteService.Inscrire(
            new Eleve("", "", "FOKOU", "Marc", "M", "2012-01-01", "Tuteur", "677100001"),
            "CLS6A", "NOUVEAU", 0);
        var anglo = _scolariteService.Inscrire(
            new Eleve("", "", "NFOR", "John", "M", "2012-02-02", "Guardian", "677100002"),
            "CLSF1", "NOUVEAU", 0);
        var ficheF = _scolariteService.Rechercher(franco.Matricule).Single();
        var ficheA = _scolariteService.Rechercher(anglo.Matricule).Single();

        try
        {
            ContexteSession.Courant = new ContexteScolaire(
                EtablissementOuvert.Secondaire, SousSystemeScolaire.Francophone, FiliereScolaire.Generale);
            _evaluationService.VerrouillerSequence("SEQ1", censeur);

            var refuse = Assert.Throws<InvariantException>(() =>
                _evaluationService.SaisirNote(
                    new NoteSaisie("SEQ1", "MFR", ficheF.EleveId, TypeEval.Interrogation, 12m), censeur));
            Assert.Equal("I6", refuse.Code);

            ContexteSession.Courant = new ContexteScolaire(
                EtablissementOuvert.Secondaire, SousSystemeScolaire.Anglophone, FiliereScolaire.Generale);
            var seq1 = _evaluationService.ListerSequences().Single(s => s.Id == "SEQ1");
            Assert.False(seq1.Verrouillee);

            _evaluationService.SaisirNote(
                new NoteSaisie("SEQ1", "MAN", ficheA.EleveId, TypeEval.Ca, 14m), censeur);
            _evaluationService.SaisirNote(
                new NoteSaisie("SEQ1", "MAN", ficheA.EleveId, TypeEval.Exam, 16m), censeur);
            var notes = _evaluationService.ObtenirNotesClasseMatiere("SEQ1", "CLSF1", "MAN");
            Assert.Contains(notes, n => n.TypeEval == TypeEval.Ca && n.Valeur == 14m);
            Assert.Contains(notes, n => n.TypeEval == TypeEval.Exam && n.Valeur == 16m);
        }
        finally
        {
            ContexteSession.Courant = null;
        }
    }

    [Fact]
    public void ExporterFeuilleNotesPdf_respecte_entete_officiel_et_charte_graphique()
    {
        var pdf = _evaluationService.ExporterFeuilleNotesPdf("SEQ1", "CLS6A", "MANGL");
        Assert.NotNull(pdf);
        Assert.True(pdf.Length > 2000);
        var txt = Encoding.GetEncoding("ISO-8859-1").GetString(pdf);
        Assert.StartsWith("%PDF-1.4", txt);
        Assert.Contains("REPUBLIQUE DU CAMEROUN", txt);
        Assert.Contains("REPUBLIC OF CAMEROON", txt);
        Assert.Contains("FEUILLE DE NOTES OFFICIELLE", txt);
        Assert.Contains("NSANDA-GEST", txt);
        Assert.Contains("/Logo", txt);
    }

    public void Dispose()
    {
        ContexteSession.Courant = null;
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
        throw new InvalidOperationException("Racine introuvable.");
    }
}
