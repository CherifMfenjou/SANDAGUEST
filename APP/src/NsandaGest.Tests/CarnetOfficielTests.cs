using System.IO;
using System.Linq;
using System.Text;
using NsandaGest.Core.Domain;
using NsandaGest.Data;
using Xunit;

namespace NsandaGest.Tests;

public sealed class CarnetOfficielTests : IDisposable
{
    private readonly string _tempDir;
    private readonly Database _db;
    private readonly ScolariteService _scolarite;
    private readonly EtablissementService _etb;
    private readonly EvaluationService _eval;
    private readonly ImpressionService _impression;

    public CarnetOfficielTests()
    {
        _tempDir = Path.Combine(Path.GetTempPath(), "nsanda-carnet-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(_tempDir);
        var dbPath = Path.Combine(_tempDir, "nsanda.db");
        _db = new Database(dbPath);
        var racine = TrouverRacine();
        _db.InitialiserSiVide(
            Path.Combine(racine, "sql", "schema.sql"),
            Path.Combine(racine, "sql", "seed_parametrage.sql"),
            "Admin123456!");
        _scolarite = new ScolariteService(_db);
        _etb = new EtablissementService(_db, new SauvegardeService(_db));
        _eval = new EvaluationService(_db);
        _impression = new ImpressionService(_db, _etb);
    }

    public void Dispose()
    {
        _db.Dispose();
        try { Directory.Delete(_tempDir, true); } catch { }
    }

    [Fact]
    public void Carnet_Secondaire_Complet_Reproduit_Fidelement_Document_Officiel()
    {
        var classe = _scolarite.ListerClasses().First(c => c.Id == "CLS6A");
        _scolarite.Inscrire(
            new Eleve(string.Empty, string.Empty, "FOKOU", "Jean Marc", "M", "2012-05-14", "FOKOU Pierre", "699001122", "MS-2026-01"),
            classe.Id, "NOUVEAU", 0);
        var fiche = _scolarite.Rechercher("FOKOU").Single();
        var seq = _eval.ListerSequences().First();
        var bulletin = _eval.CalculerBulletin(fiche.InscriptionId, seq.Id);

        var pdfBytes = PdfBulletinRenderer.GenererCarnetComplet(bulletin, _etb.ObtenirEtablissement(), "2026/2027");
        Directory.CreateDirectory("/home/cherifmfenjou/Projects/APP/test_output");
        File.WriteAllBytes("/home/cherifmfenjou/Projects/APP/test_output/test_carnet_secondaire.pdf", pdfBytes);
        Assert.NotNull(pdfBytes);
        Assert.True(pdfBytes.Length > 20000, "Le carnet secondaire avec images doit dépasser 20 Ko.");

        var pdf = Encoding.Latin1.GetString(pdfBytes);

        // Planche 1 : Extrait du règlement intérieur FR & Couverture officielle
        Assert.Contains("EXTRAIT DU REGLEMENT INTERIEUR", pdf);
        Assert.Contains("DISCIPLINE", pdf);
        Assert.Contains("De 06 a 09 heures d'absences", pdf);
        Assert.Contains("1 Avertissement", pdf);
        Assert.Contains("blame conduite", pdf);
        Assert.Contains("jours d'exclusion", pdf);
        Assert.Contains("CARNET DE NOTES / REPORT BOOKLET", pdf);
        Assert.Contains("COLLEGE POLYVALENT BILINGUE NSANDAMOUN", pdf);
        Assert.Contains("FOKOU Jean Marc", pdf);
        Assert.Contains("Seule la Moyenne Annuelle Superieure ou egale a 10/20 donne droit a une promotion", pdf);

        // Planche 2 : Fiche de renseignements bilingue & Extract from regulations EN
        Assert.Contains("FICHE DE RENSEIGNEMENTS", pdf);
        Assert.Contains("EXTRACT FROM THE INTERNAL REGULATIONS", pdf);
        Assert.Contains("From 06 to 09 hours of absences or instruction = 1 warning", pdf);
        Assert.Contains("1 conduct blame", pdf);
        Assert.Contains("risk of permanent exclusion", pdf);
        Assert.Contains("Wearing a uniform is obligatory", pdf);

        // 3 pages au total (Planche 1 + Planche 2 + Relevé de notes)
        Assert.Contains("/Count 3", pdf);
        Assert.Contains("/XObject", pdf);
        Assert.Contains("/DCTDecode", pdf);
    }

    [Fact]
    public void Carnet_Maternelle_Reproduit_Fidelement_Curriculum_2018_MINEDUB()
    {
        var classe = _scolarite.ListerClasses().First(c => c.Cycle == CycleScolaire.Maternelle);
        _scolarite.Inscrire(
            new Eleve(string.Empty, string.Empty, "BELLA", "Amina", "F", "2021-03-10", "BELLA Thomas", "677112233", "MAT-001"),
            classe.Id, "NOUVEAU", 0);
        var fiche = _scolarite.Rechercher("BELLA").Single();
        var seq = _eval.ListerSequences().First();
        var bulletin = _eval.CalculerBulletin(fiche.InscriptionId, seq.Id);

        var pdfBytes = PdfBulletinRenderer.GenererBulletin(bulletin, _etb.ObtenirEtablissement(), "2026/2027");
        Directory.CreateDirectory("/home/cherifmfenjou/Projects/APP/test_output");
        File.WriteAllBytes("/home/cherifmfenjou/Projects/APP/test_output/test_carnet_maternelle.pdf", pdfBytes);
        Assert.NotNull(pdfBytes);
        Assert.True(pdfBytes.Length > 25000, "Le carnet de maternelle avec illustrations et grilles doit être substantiel.");

        var pdf = Encoding.Latin1.GetString(pdfBytes);

        // Vérification des 6 planches A5 paysage conformes au document officiel MINEDUB 2018
        Assert.Contains("/Count 6", pdf);
        Assert.Contains("/MediaBox [0 0 841.89 595.28]", pdf);
        Assert.Contains("CONFORME AU CURRICULUM 2018 DU MINEDUB", pdf);
        Assert.Contains("Pupil's first and last names", pdf);
        Assert.Contains("Nom et prenoms de l'eleve", pdf);
        Assert.Contains("Born on", pdf);
        Assert.Contains("Class / Classe", pdf);
        Assert.Contains("NOTE AUX PARENTS", pdf);
        Assert.Contains("NOTE EXPLICATIVE SUR LES EVALUATIONS DES", pdf);
        Assert.Contains("INITIATIONS A LA MATERNELLE", pdf);
        Assert.Contains("la competence est acquise", pdf);
        Assert.Contains("la competence est en cours d'acquisition", pdf);
        Assert.Contains("la competence n'est pas acquise", pdf);
        Assert.Contains("BELLA", pdf);
        Assert.Contains("Amina", pdf);
        Assert.Contains("/XObject", pdf);
        Assert.Contains("/DCTDecode", pdf);
    }

    [Fact]
    public void ImpressionService_CarnetCompletPdf_EcritFichierSurDisque()
    {
        var classe = _scolarite.ListerClasses().First(c => c.Id == "CLS6A");
        _scolarite.Inscrire(
            new Eleve(string.Empty, string.Empty, "TALLA", "David", "M", "2012-07-20", "TALLA André", "670001122", "MS-2026-02"),
            classe.Id, "NOUVEAU", 0);
        var fiche = _scolarite.Rechercher("TALLA").Single();
        var seq = _eval.ListerSequences().First();

        var bytes = _impression.CarnetCompletPdf(fiche.InscriptionId, seq.Id);
        Assert.NotNull(bytes);
        Assert.True(bytes.Length > 10000);

        Assert.NotNull(_impression.DernierFichierGenere);
        Assert.True(File.Exists(_impression.DernierFichierGenere));
    }

    [Fact]
    public void ImpressionService_CarnetsClassePdf_GenereTousLesCarnets()
    {
        var classe = _scolarite.ListerClasses().First(c => c.Id == "CLS6A");
        _scolarite.Inscrire(
            new Eleve(string.Empty, string.Empty, "MBIA", "Samuel", "M", "2012-08-01", "MBIA P", "670001100", "MS-2026-03"),
            classe.Id, "NOUVEAU", 0);
        _scolarite.Inscrire(
            new Eleve(string.Empty, string.Empty, "NGONO", "Chantal", "F", "2012-09-02", "NGONO M", "670001101", "MS-2026-04"),
            classe.Id, "NOUVEAU", 0);

        var cibles = _scolarite.Rechercher(null, classe.Id)
            .Take(2)
            .Select(f => (f.InscriptionId, "SEQ1"))
            .ToList();

        var bytes = _impression.CarnetsClassePdf(cibles);
        Assert.NotNull(bytes);
        Assert.True(bytes.Length > 20000);

        var pdf = Encoding.Latin1.GetString(bytes);
        Assert.Contains("/Count 6", pdf); // 2 élèves * 3 pages par élève
        Assert.Contains("MBIA", pdf);
        Assert.Contains("NGONO", pdf);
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
