using Microsoft.Data.Sqlite;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;
using NsandaGest.Data;

namespace NsandaGest.Tests;

public class VieScolaireTests : IDisposable
{
    private readonly string _tempDbPath;
    private readonly Database _db;
    private readonly ScolariteService _scolariteService;
    private readonly AuthService _authService;
    private readonly VieScolaireService _vieScolaireService;
    private readonly EvaluationService _evalService;
    private readonly SessionUtilisateur _sessionPrincipal;
    private readonly SessionUtilisateur _sessionSurvGen;

    public VieScolaireTests()
    {
        _tempDbPath = Path.Combine(Path.GetTempPath(), $"nsanda_test_viescol_{Guid.NewGuid():N}.db");
        _db = new Database(_tempDbPath);

        var racine = TrouverRacine();
        var schema = Path.Combine(racine, "sql", "schema.sql");
        var seed = Path.Combine(racine, "sql", "seed_parametrage.sql");
        _db.InitialiserSiVide(schema, seed, "Admin123456!");

        _scolariteService = new ScolariteService(_db);
        _authService = new AuthService(_db);
        _vieScolaireService = new VieScolaireService(_db);
        _evalService = new EvaluationService(_db);

        // Utilisateurs pour les tests
        var userPrincipal = _authService.CreerUtilisateur("principal1", "Dr TCHINDA Principal", "Mdp123456!", Roles.Principal);
        _sessionPrincipal = new SessionUtilisateur(userPrincipal);

        var userSurvGen = _authService.CreerUtilisateur("survgen1", "M. FOPA Surveillant", "Mdp123456!", Roles.SurvGen);
        _sessionSurvGen = new SessionUtilisateur(userSurvGen);
    }

    public void Dispose()
    {
        _db.Dispose();
        try
        {
            if (File.Exists(_tempDbPath))
                File.Delete(_tempDbPath);
        }
        catch { }
    }

    private (EleveInscrit e1, EleveInscrit e2, EleveInscrit e3) InscrireTroisEleves()
    {
        var el1 = _scolariteService.Inscrire(
            new Eleve("", "", "KAMDEM", "Jean", "M", "2012-01-01", "KAMDEM Père", "699000001"),
            "CLS6A", "NOUVEAU", 0);

        var el2 = _scolariteService.Inscrire(
            new Eleve("", "", "FOTSO", "Alain", "M", "2012-02-02", "FOTSO Père", "699000002"),
            "CLS6A", "NOUVEAU", 0);

        var el3 = _scolariteService.Inscrire(
            new Eleve("", "", "NGUEMO", "Claire", "F", "2012-03-03", "NGUEMO Père", "699000003"),
            "CLS6A", "NOUVEAU", 0);

        var inscrits = _scolariteService.Rechercher();
        var i1 = inscrits.First(i => i.EleveId == el1.Id);
        var i2 = inscrits.First(i => i.EleveId == el2.Id);
        var i3 = inscrits.First(i => i.EleveId == el3.Id);

        return (i1, i2, i3);
    }

    [Fact]
    public void Appel_UnAbsentSurTrois_CreeUneSeuleLigneAbsence_EtSilencePourLesPresents()
    {
        var (i1, i2, i3) = InscrireTroisEleves();

        // Appel avec seulement i1 absent
        _vieScolaireService.EnregistrerAppel("CLS6A", "2026-10-12", new[] { i1.InscriptionId }, _sessionSurvGen);

        var absences = _vieScolaireService.ListerAbsences("CLS6A", "2026-10-12", "2026-10-12");

        Assert.Single(absences);
        Assert.Equal(i1.InscriptionId, absences[0].InscriptionId);
        Assert.Equal("KAMDEM Jean", absences[0].NomEleve);
        Assert.False(absences[0].Justifiee);
        Assert.Null(absences[0].Motif);
    }

    [Fact]
    public void Appel_MemeJourMemeAbsent_NeCreePasDeDoublon()
    {
        var (i1, i2, i3) = InscrireTroisEleves();

        // Premier appel
        _vieScolaireService.EnregistrerAppel("CLS6A", "2026-10-12", new[] { i1.InscriptionId }, _sessionSurvGen);

        // Deuxième appel le même jour avec le même absent
        _vieScolaireService.EnregistrerAppel("CLS6A", "2026-10-12", new[] { i1.InscriptionId }, _sessionSurvGen);

        var absences = _vieScolaireService.ListerAbsences("CLS6A", "2026-10-12", "2026-10-12");
        Assert.Single(absences);
    }

    [Fact]
    public void JustifierAbsence_MetJustifieeAUnEtGardeLigne_PasDeDelete()
    {
        var (i1, _, _) = InscrireTroisEleves();

        _vieScolaireService.EnregistrerAppel("CLS6A", "2026-10-12", new[] { i1.InscriptionId }, _sessionSurvGen);
        var abs = _vieScolaireService.ListerAbsences("CLS6A").First();

        _vieScolaireService.JustifierAbsence(abs.Id, "Certificat médical du dispensaire de Magba", _sessionSurvGen);

        var absApres = _vieScolaireService.ObtenirAbsence(abs.Id);
        Assert.NotNull(absApres);
        Assert.True(absApres.Justifiee);
        Assert.Equal("Certificat médical du dispensaire de Magba", absApres.Motif);

        // Appel réitéré ne doit pas écraser la justification
        _vieScolaireService.EnregistrerAppel("CLS6A", "2026-10-12", new[] { i1.InscriptionId }, _sessionSurvGen);
        var absRe = _vieScolaireService.ObtenirAbsence(abs.Id);
        Assert.NotNull(absRe);
        Assert.True(absRe.Justifiee);
        Assert.Equal("Certificat médical du dispensaire de Magba", absRe.Motif);
    }

    [Fact]
    public void JustifierAbsence_SansMotif_DeclencheInvariantException()
    {
        var (i1, _, _) = InscrireTroisEleves();

        _vieScolaireService.EnregistrerAppel("CLS6A", "2026-10-12", new[] { i1.InscriptionId }, _sessionSurvGen);
        var abs = _vieScolaireService.ListerAbsences("CLS6A").First();

        Assert.Throws<InvariantException>(() =>
            _vieScolaireService.JustifierAbsence(abs.Id, "   ", _sessionSurvGen));
    }

    [Fact]
    public void Sanction_Avertissement_ParSurvGen_Reussit()
    {
        var (i1, _, _) = InscrireTroisEleves();

        _vieScolaireService.EnregistrerSanction(
            i1.InscriptionId,
            "2026-10-12",
            NatureSanction.Avertissement,
            "Bavardages répétés et perturbation du cours d'anglais",
            _sessionSurvGen);

        var sanctions = _vieScolaireService.ListerSanctions("CLS6A");
        Assert.Single(sanctions);
        Assert.Equal(NatureSanction.Avertissement, sanctions[0].Nature);
        Assert.Equal("Avertissement", sanctions[0].NatureLibelle);
        Assert.Equal("Bavardages répétés et perturbation du cours d'anglais", sanctions[0].Motif);
    }

    [Fact]
    public void Sanction_ExclusionTemporaire_ParSurvGen_Echoue_EtParPrincipal_Reussit()
    {
        var (i1, _, _) = InscrireTroisEleves();

        // Par SURVGEN -> refus
        Assert.Throws<InvariantException>(() =>
            _vieScolaireService.EnregistrerSanction(
                i1.InscriptionId,
                "2026-10-12",
                NatureSanction.ExclusionTemp,
                "Bagarre dans la cour de récréation",
                _sessionSurvGen));

        // Par PRINCIPAL -> succès
        _vieScolaireService.EnregistrerSanction(
            i1.InscriptionId,
            "2026-10-12",
            NatureSanction.ExclusionTemp,
            "Bagarre dans la cour de récréation",
            _sessionPrincipal);

        var sanctions = _vieScolaireService.ListerSanctions("CLS6A");
        Assert.Single(sanctions);
        Assert.Equal(NatureSanction.ExclusionTemp, sanctions[0].Nature);
    }

    [Fact]
    public void MutationClasse_ConserveAbsencesSurInscription()
    {
        var (i1, _, _) = InscrireTroisEleves();

        _vieScolaireService.EnregistrerAppel("CLS6A", "2026-10-12", new[] { i1.InscriptionId }, _sessionSurvGen);
        var absencesAvant = _vieScolaireService.ListerAbsences("CLS6A");
        Assert.Single(absencesAvant);

        // Muter l'élève en 6eme B (même inscription I5)
        _scolariteService.MuterClasse(i1.InscriptionId, "CLS6B");

        // L'absence est toujours là pour la nouvelle classe de l'inscription
        var absencesApres6B = _vieScolaireService.ListerAbsences("CLS6B");
        Assert.Single(absencesApres6B);
        Assert.Equal(i1.InscriptionId, absencesApres6B[0].InscriptionId);
    }

    [Fact]
    public void CalculerBulletin_CompteAbsencesDansIntervalleSequence_EtIgnoreHorsSequence()
    {
        var (i1, _, _) = InscrireTroisEleves();

        // Période SEQ1 dans seed : 2026-09-07 au 2026-10-23
        // 1 absence dans la séquence (2026-10-12)
        _vieScolaireService.EnregistrerAppel("CLS6A", "2026-10-12", new[] { i1.InscriptionId }, _sessionSurvGen);

        // 1 absence hors de la séquence SEQ1 (2026-11-15)
        _vieScolaireService.EnregistrerAppel("CLS6A", "2026-11-15", new[] { i1.InscriptionId }, _sessionSurvGen);

        // 1 sanction dans SEQ1
        _vieScolaireService.EnregistrerSanction(
            i1.InscriptionId,
            "2026-10-15",
            NatureSanction.Avertissement,
            "Devoir non rendu",
            _sessionSurvGen);

        // 1 sanction hors SEQ1
        _vieScolaireService.EnregistrerSanction(
            i1.InscriptionId,
            "2026-11-20",
            NatureSanction.Blame,
            "Retard répété",
            _sessionSurvGen);

        var bulletins = _evalService.CalculerBulletinsClasse("CLS6A", "SEQ1");
        var b1 = bulletins.First(b => b.InscriptionId == i1.InscriptionId);

        // Doit compter exactement 1 jour d'absence et 1 sanction pour SEQ1
        Assert.Equal(1, b1.TotalAbsences);
        Assert.Equal(1, b1.TotalSanctions);
    }

    [Fact]
    public void ScenarioDoD_SurvGen_AppelDeuxAbsents_JustifieUn_Sanction_BulletinJour()
    {
        var (i1, i2, i3) = InscrireTroisEleves();

        // 1. Surv. gén. fait l'appel de la classe en désignant 2 absents
        _vieScolaireService.EnregistrerAppel(
            "CLS6A",
            "2026-10-12",
            new[] { i1.InscriptionId, i2.InscriptionId },
            _sessionSurvGen);

        var absences = _vieScolaireService.ListerAbsences("CLS6A", "2026-10-12", "2026-10-12");
        Assert.Equal(2, absences.Count);

        // 2. Justifier l'un des deux absents
        var absI1 = absences.First(a => a.InscriptionId == i1.InscriptionId);
        _vieScolaireService.JustifierAbsence(absI1.Id, "Certificat médical de repos", _sessionSurvGen);

        var absI1Apres = _vieScolaireService.ObtenirAbsence(absI1.Id);
        Assert.NotNull(absI1Apres);
        Assert.True(absI1Apres.Justifiee);
        Assert.Equal("Certificat médical de repos", absI1Apres.Motif);

        var absI2Apres = _vieScolaireService.ObtenirAbsence(absences.First(a => a.InscriptionId == i2.InscriptionId).Id);
        Assert.NotNull(absI2Apres);
        Assert.False(absI2Apres.Justifiee);

        // 3. Enregistrer une sanction avertissement
        _vieScolaireService.EnregistrerSanction(
            i1.InscriptionId,
            "2026-10-14",
            NatureSanction.Avertissement,
            "Retards répétés au rassemblement du matin",
            _sessionSurvGen);

        var sanctions = _vieScolaireService.ListerSanctions("CLS6A");
        Assert.Single(sanctions);

        // 4. Calculer le bulletin de la classe pour SEQ1
        var bulletins = _evalService.CalculerBulletinsClasse("CLS6A", "SEQ1");
        var b1 = bulletins.First(b => b.InscriptionId == i1.InscriptionId);
        var b2 = bulletins.First(b => b.InscriptionId == i2.InscriptionId);
        var b3 = bulletins.First(b => b.InscriptionId == i3.InscriptionId);

        Assert.Equal(1, b1.TotalAbsences);
        Assert.Equal(1, b1.TotalSanctions);

        Assert.Equal(1, b2.TotalAbsences);
        Assert.Equal(0, b2.TotalSanctions);

        Assert.Equal(0, b3.TotalAbsences);
        Assert.Equal(0, b3.TotalSanctions);

        // 5. Générer le bulletin PDF et vérifier qu'il contient jour(s)
        var etbService = new EtablissementService(_db, new SauvegardeService(_db));
        var etb = etbService.ObtenirEtablissement();
        var annee = etbService.ObtenirAnneeEnCours();

        var pdfBytes = PdfBulletinRenderer.GenererBulletin(b1, etb, annee.Code);
        Assert.NotNull(pdfBytes);
        Assert.True(pdfBytes.Length > 0);

        // Le PDF contient le texte "jour(s)" (échappé en PDF sous la forme jour\(s\))
        var pdfTexte = System.Text.Encoding.Latin1.GetString(pdfBytes);
        Assert.Contains(@"jour\(s\)", pdfTexte);
        Assert.DoesNotContain("heure", pdfTexte);
    }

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
