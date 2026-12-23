using NsandaGest.App.ViewModels;
using NsandaGest.Core.Domain;
using NsandaGest.Data;

namespace NsandaGest.Tests;

public class ScenarioLot3Tests : IDisposable
{
    private readonly string _tempDbPath;
    private readonly Database _db;
    private readonly AuthService _authService;
    private readonly ScolariteService _scolariteService;
    private readonly ImpressionService _impressionService;
    private readonly EvaluationService _evaluationService;

    public ScenarioLot3Tests()
    {
        _tempDbPath = Path.Combine(Path.GetTempPath(), $"nsanda_scenario3_{Guid.NewGuid():N}.db");
        _db = new Database(_tempDbPath);

        var racine = TrouverRacine();
        var schema = Path.Combine(racine, "sql", "schema.sql");
        var seed = Path.Combine(racine, "sql", "seed_parametrage.sql");
        _db.InitialiserSiVide(schema, seed, "Admin123456!");

        _authService = new AuthService(_db);
        var etbService = new EtablissementService(_db, new SauvegardeService(_db));
        _scolariteService = new ScolariteService(_db);
        _impressionService = new ImpressionService(_db, etbService);
        _evaluationService = new EvaluationService(_db, _impressionService);
        _impressionService.ConfigurerServices(_db, etbService, _evaluationService);
    }

    [Fact]
    public async Task Scenario_Complet_Lot3_Censeur_Saisit_Grille_Verrouille_Importe_USB_Et_Edite_Bulletins()
    {
        // 1. Inscription de 3 élèves (Lot 1)
        var classes = _scolariteService.ListerClasses();
        var classe6A = classes.First(c => c.Libelle == "6eme A");

        var e1 = _scolariteService.Inscrire(
            new Eleve(string.Empty, string.Empty, "DJUIDJE", "Carine", "F", "2012-05-10", "Tuteur 1", "699001101"),
            classe6A.Id, "NOUVEAU", 0);
        var e2 = _scolariteService.Inscrire(
            new Eleve(string.Empty, string.Empty, "TALLA", "Christian", "M", "2012-08-14", "Tuteur 2", "699001102"),
            classe6A.Id, "NOUVEAU", 0);
        var e3 = _scolariteService.Inscrire(
            new Eleve(string.Empty, string.Empty, "NOUMBISSI", "Diane", "F", "2011-12-01", "Tuteur 3", "699001103"),
            classe6A.Id, "NOUVEAU", 0);

        // 2. Connexion du Censeur
        var censeur = _authService.CreerUtilisateur("censeur_magba", "M. Censeur Magba", "CenseurSecret123!", Roles.Censeur);
        var sessionCenseur = _authService.Connecter("censeur_magba", "CenseurSecret123!");

        // 3. Le Censeur ouvre l'écran Notes et bulletins (Mode C)
        var notesVm = new NotesViewModel(_evaluationService, _scolariteService, _impressionService);
        notesVm.Charger(sessionCenseur);

        // Sélection Séquence 1, 6ème A, Mathématiques
        notesVm.SequenceSelectionnee = notesVm.Sequences.First(s => s.Numero == 1);
        notesVm.ClasseSelectionnee = notesVm.Classes.First(c => c.Id == classe6A.Id);
        notesVm.MatiereSelectionnee = notesVm.Matieres.First(m => m.Code == "MATH");

        Assert.Equal(3, notesVm.LignesGrille.Count);

        // Saisie des notes sur la grille
        // Élève 1 (DJUIDJE) : 16 / 15 / 17
        var l1 = notesVm.LignesGrille.First(l => l.Matricule == e1.Matricule);
        l1.NoteInt = "16";
        l1.NoteDev = "15";
        l1.NoteSeq = "17";

        // Élève 2 (TALLA) : 12 / 10 / 14
        var l2 = notesVm.LignesGrille.First(l => l.Matricule == e2.Matricule);
        l2.NoteInt = "12";
        l2.NoteDev = "10";
        l2.NoteSeq = "14";

        // Élève 3 (NOUMBISSI) : 8 / 9 / 7
        var l3 = notesVm.LignesGrille.First(l => l.Matricule == e3.Matricule);
        l3.NoteInt = "8";
        l3.NoteDev = "9";
        l3.NoteSeq = "7";

        // Enregistrer la grille
        notesVm.EnregistrerGrilleCommand.Execute(null);
        Assert.True(notesVm.EstSucces);
        Assert.Contains("9 notes enregistrées", notesVm.MessageStatut);

        // 4. Calcul de la classe et classement
        notesVm.AfficherBulletins();
        notesVm.CalculerClasseCommand.Execute(null);

        Assert.Equal(3, notesVm.BulletinsClasse.Count);
        var b1 = notesVm.BulletinsClasse.First(b => b.Matricule == e1.Matricule);
        var b2 = notesVm.BulletinsClasse.First(b => b.Matricule == e2.Matricule);
        var b3 = notesVm.BulletinsClasse.First(b => b.Matricule == e3.Matricule);

        // DJUIDJE : 16*1 + 15*2 + 17*2 = 16 + 30 + 34 = 80 / 5 = 16.00 -> Rang 1 (Très Bien)
        Assert.Equal(16.00m, b1.MoyenneGenerale);
        Assert.Equal(1, b1.Rang);
        Assert.Equal("Très Bien", b1.Mention);

        // TALLA : 12*1 + 10*2 + 14*2 = 12 + 20 + 28 = 60 / 5 = 12.00 -> Rang 2 (Assez Bien)
        Assert.Equal(12.00m, b2.MoyenneGenerale);
        Assert.Equal(2, b2.Rang);
        Assert.Equal("Assez Bien", b2.Mention);

        // NOUMBISSI : 8*1 + 9*2 + 7*2 = 8 + 18 + 14 = 40 / 5 = 8.00 -> Rang 3 (Insuffisant)
        Assert.Equal(8.00m, b3.MoyenneGenerale);
        Assert.Equal(3, b3.Rang);
        Assert.Equal("Insuffisant", b3.Mention);

        // 5. Édition du bulletin PDF
        notesVm.ImprimerBulletinEleveCommand.Execute(b1);
        Assert.True(notesVm.EstSucces);
        Assert.NotNull(_impressionService.DernierFichierGenere);
        Assert.True(File.Exists(_impressionService.DernierFichierGenere));

        var contenuPdf = File.ReadAllBytes(_impressionService.DernierFichierGenere);
        Assert.StartsWith("%PDF-1.4", System.Text.Encoding.ASCII.GetString(contenuPdf.Take(8).ToArray()));

        // 6. Mode A : Export et Rejet d'un import USB invalide (note 24)
        notesVm.AfficherModeA();
        var tempPdfExport = Path.Combine(Path.GetTempPath(), $"feuille_{Guid.NewGuid():N}.pdf");
        notesVm.DialogueSauvegardeFichier = _ => Task.FromResult<string?>(tempPdfExport);
        await notesVm.ExporterFeuilleCsvAsync();
        Assert.True(notesVm.EstSucces);
        Assert.True(File.Exists(tempPdfExport));
        var entetePdf = System.Text.Encoding.ASCII.GetString(File.ReadAllBytes(tempPdfExport).Take(5).ToArray());
        Assert.Equal("%PDF-", entetePdf);

        // Créer un fichier USB corrompu contenant une note 24
        var tempCsvInvalide = Path.GetTempFileName();
        var csvInvalideContenu = $"""
            # SEQUENCE_ID={notesVm.SequenceSelectionnee.Id}
            # CLASSE_ID={classe6A.Id}
            # MATIERE_ID={notesVm.MatiereSelectionnee.Id}
            MATRICULE;NOM;PRENOMS;SEXE;NOTE_1;NOTE_2;NOTE_3;OBSERVATION
            {e1.Matricule};DJUIDJE;Carine;F;24;15;17;
            """;
        await File.WriteAllTextAsync(tempCsvInvalide, csvInvalideContenu);

        notesVm.DialogueSelectionFichier = () => Task.FromResult<string?>(tempCsvInvalide);
        await notesVm.ImporterFeuilleCsvAsync();

        // Doit être rejeté atomiquement
        Assert.True(notesVm.ARapportErreurs);
        Assert.True(notesVm.EstEchec);
        Assert.Contains(notesVm.RapportErreursImport, err => err.Contains("24") && err.Contains("maximum 20"));

        // 7. Verrouillage de la séquence par le Censeur
        notesVm.VerrouillerSequenceCommand.Execute(null);
        Assert.True(notesVm.EstVerrouillee);
        Assert.True(notesVm.EstSucces);

        // 8. Tentative de déverrouillage par le Censeur (qui a saisi les notes) -> Refus I8
        // Seul le Principal peut déverrouiller
        notesVm.DeverrouillerSequenceCommand.Execute(null);
        Assert.True(notesVm.EstEchec);
        Assert.Contains("Seul le Principal peut déverrouiller", notesVm.MessageStatut);

        // 9. Connexion du Principal
        var principal = _authService.Connecter("admin", "Admin123456!");
        var notesVmPrincipal = new NotesViewModel(_evaluationService, _scolariteService, _impressionService);
        notesVmPrincipal.Charger(principal);
        notesVmPrincipal.SequenceSelectionnee = notesVmPrincipal.Sequences.First(s => s.Numero == 1);

        // Le Principal déverrouille avec succès car ce n'est pas lui qui a saisi les notes (I8)
        notesVmPrincipal.DeverrouillerSequenceCommand.Execute(null);
        Assert.False(notesVmPrincipal.EstVerrouillee);
        Assert.True(notesVmPrincipal.EstSucces);
        Assert.Contains("déverrouillée avec succès", notesVmPrincipal.MessageStatut);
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
