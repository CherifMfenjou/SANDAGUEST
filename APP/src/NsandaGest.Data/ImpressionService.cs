using NsandaGest.Core.Domain;
using NsandaGest.Core.Services;

namespace NsandaGest.Data;

public sealed class ImpressionService : IImpressionService
{
    private Database? _db;
    private IEtablissementService? _etablissementService;
    private IEvaluationService? _evaluationService;
    private readonly string _dossierRecus;
    private readonly string _dossierBulletins;
    private readonly List<string> _fileAttente = new();

    public IReadOnlyList<string> FileAttente => _fileAttente.AsReadOnly();
    public string? DernierFichierGenere { get; private set; }

    public ImpressionService() : this(null, null, null, null) { }

    public ImpressionService(string? dossierRecus) : this(null, null, dossierRecus, null) { }

    public ImpressionService(
        Database? db,
        IEtablissementService? etablissementService = null,
        string? dossierRecus = null,
        string? dossierBulletins = null)
    {
        _db = db;
        _etablissementService = etablissementService;

        var baseData = Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
            "NsandaGest");

        _dossierRecus = string.IsNullOrWhiteSpace(dossierRecus)
            ? Path.Combine(baseData, "Recus")
            : dossierRecus;

        _dossierBulletins = string.IsNullOrWhiteSpace(dossierBulletins)
            ? Path.Combine(baseData, "Bulletins")
            : dossierBulletins;

        try
        {
            Directory.CreateDirectory(_dossierRecus);
            Directory.CreateDirectory(_dossierBulletins);
        }
        catch
        {
            // Prise en charge sans blocage si les droits sont restreints
        }
    }

    public void ConfigurerServices(Database db, IEtablissementService? etbService = null, IEvaluationService? evalService = null)
    {
        _db = db;
        if (etbService is not null) _etablissementService = etbService;
        if (evalService is not null) _evaluationService = evalService;
    }

    public void ImprimerRecu(EcritureCaisse ecriture)
    {
        try
        {
            Directory.CreateDirectory(_dossierRecus);

            RecuDetail? detail = null;
            Etablissement etb = new(
                "ETB",
                "Collège Polyvalent Bilingue NSANDAMOUN",
                "CPBN",
                "Excellence - Discipline - Réussite",
                null,
                LocaliteEcole.Affichee,
                null,
                null);
            var annee = DateTime.Now.Year + "-" + (DateTime.Now.Year + 1);

            if (_db is not null)
            {
                try
                {
                    var caisse = new CaisseService(_db, this);
                    detail = caisse.ObtenirRecuDetail(ecriture.Id);
                }
                catch
                {
                    // Le reçu reste imprimable même si le détail élève est indisponible
                }

                try
                {
                    var etbService = _etablissementService ?? new EtablissementService(_db, new SauvegardeService(_db));
                    etb = etbService.ObtenirEtablissement();
                    annee = etbService.ObtenirAnneeEnCours().Code;
                }
                catch
                {
                    // En-tête par défaut
                }
            }

            var pdf = PdfRecuRenderer.Generer(ecriture, detail, etb, annee);
            var nomFichier = $"recu_{ecriture.NumeroPiece.Replace('/', '_')}.pdf";
            var cheminComplet = Path.Combine(_dossierRecus, nomFichier);
            File.WriteAllBytes(cheminComplet, pdf);
            DernierFichierGenere = cheminComplet;
        }
        catch (Exception ex)
        {
            _fileAttente.Add($"Reçu {ecriture.NumeroPiece} ({ecriture.Montant} FCFA) : échec d'écriture ({ex.Message})");
        }
    }

    public byte[] BulletinPdf(string inscriptionId, string sequenceId)
    {
        if (_db is null && _evaluationService is null)
            throw new InvalidOperationException("Base de données ou service d'évaluation non configuré pour l'impression des bulletins.");

        var evalService = _evaluationService ?? new EvaluationService(_db!);
        var bulletin = evalService.CalculerBulletin(inscriptionId, sequenceId);

        var etbService = _etablissementService ?? new EtablissementService(_db!, new SauvegardeService(_db!));
        var etb = etbService.ObtenirEtablissement();
        var annee = etbService.ObtenirAnneeEnCours();

        byte[] pdfBytes = PdfBulletinRenderer.GenererBulletin(bulletin, etb, annee.Code);

        try
        {
            var nomFichier = $"bulletin_{bulletin.Matricule}_{bulletin.SequenceId}.pdf";
            Directory.CreateDirectory(_dossierBulletins);
            var cheminComplet = Path.Combine(_dossierBulletins, nomFichier);
            File.WriteAllBytes(cheminComplet, pdfBytes);
            DernierFichierGenere = cheminComplet;

            var dossierVisible = PreparationDemoPedagogie.DossierBulletinsVisible;
            Directory.CreateDirectory(dossierVisible);
            File.Copy(cheminComplet, Path.Combine(dossierVisible, nomFichier), overwrite: true);
        }
        catch (Exception ex)
        {
            _fileAttente.Add($"Bulletin {bulletin.Matricule} : échec d'écriture ({ex.Message})");
        }

        return pdfBytes;
    }

    public byte[] BulletinsClassePdf(IReadOnlyList<(string InscriptionId, string SequenceId)> cibles)
    {
        if (cibles.Count == 0)
            throw new InvalidOperationException("Aucun bulletin à éditer.");
        if (_db is null && _evaluationService is null)
            throw new InvalidOperationException("Base de données ou service d'évaluation non configuré pour l'impression des bulletins.");

        var evalService = _evaluationService ?? new EvaluationService(_db!);
        var etbService = _etablissementService ?? new EtablissementService(_db!, new SauvegardeService(_db!));
        var etb = etbService.ObtenirEtablissement();
        var annee = etbService.ObtenirAnneeEnCours();

        var bulletins = new List<BulletinSynthese>(cibles.Count);
        foreach (var cible in cibles)
            bulletins.Add(evalService.CalculerBulletin(cible.InscriptionId, cible.SequenceId));

        var pdfBytes = PdfBulletinRenderer.GenererBulletins(bulletins, etb, annee.Code);
        try
        {
            var nomFichier = $"bulletins_{bulletins[0].ClasseLibelle}_{bulletins[0].SequenceId}.pdf";
            foreach (var c in Path.GetInvalidFileNameChars())
                nomFichier = nomFichier.Replace(c, '_');
            Directory.CreateDirectory(_dossierBulletins);
            var cheminComplet = Path.Combine(_dossierBulletins, nomFichier);
            File.WriteAllBytes(cheminComplet, pdfBytes);
            DernierFichierGenere = cheminComplet;

            var dossierVisible = PreparationDemoPedagogie.DossierBulletinsVisible;
            Directory.CreateDirectory(dossierVisible);
            File.Copy(cheminComplet, Path.Combine(dossierVisible, nomFichier), overwrite: true);
        }
        catch (Exception ex)
        {
            _fileAttente.Add($"Bulletins classe : échec d'écriture ({ex.Message})");
        }

        return pdfBytes;
    }

    public byte[] CarnetCompletPdf(string inscriptionId, string sequenceId)
    {
        if (_db is null && _evaluationService is null)
            throw new InvalidOperationException("Base de données ou service d'évaluation non configuré pour l'impression des bulletins.");

        var evalService = _evaluationService ?? new EvaluationService(_db!);
        var bulletin = evalService.CalculerBulletin(inscriptionId, sequenceId);

        var etbService = _etablissementService ?? new EtablissementService(_db!, new SauvegardeService(_db!));
        var etb = etbService.ObtenirEtablissement();
        var annee = etbService.ObtenirAnneeEnCours();

        byte[] pdfBytes = PdfBulletinRenderer.GenererCarnetComplet(bulletin, etb, annee.Code);

        try
        {
            var prefix = bulletin.Cycle == CycleScolaire.Maternelle ? "carnet_maternelle" : "carnet_secondaire";
            var nomFichier = $"{prefix}_{bulletin.Matricule}_{bulletin.SequenceId}.pdf";
            Directory.CreateDirectory(_dossierBulletins);
            var cheminComplet = Path.Combine(_dossierBulletins, nomFichier);
            File.WriteAllBytes(cheminComplet, pdfBytes);
            DernierFichierGenere = cheminComplet;

            var dossierVisible = PreparationDemoPedagogie.DossierBulletinsVisible;
            Directory.CreateDirectory(dossierVisible);
            File.Copy(cheminComplet, Path.Combine(dossierVisible, nomFichier), overwrite: true);
        }
        catch (Exception ex)
        {
            _fileAttente.Add($"Carnet {bulletin.Matricule} : échec d'écriture ({ex.Message})");
        }

        return pdfBytes;
    }

    public byte[] CarnetsClassePdf(IReadOnlyList<(string InscriptionId, string SequenceId)> cibles)
    {
        if (cibles.Count == 0)
            throw new InvalidOperationException("Aucun carnet à éditer.");
        if (_db is null && _evaluationService is null)
            throw new InvalidOperationException("Base de données ou service d'évaluation non configuré pour l'impression des bulletins.");

        var evalService = _evaluationService ?? new EvaluationService(_db!);
        var etbService = _etablissementService ?? new EtablissementService(_db!, new SauvegardeService(_db!));
        var etb = etbService.ObtenirEtablissement();
        var annee = etbService.ObtenirAnneeEnCours();

        var bulletins = new List<BulletinSynthese>(cibles.Count);
        foreach (var cible in cibles)
            bulletins.Add(evalService.CalculerBulletin(cible.InscriptionId, cible.SequenceId));

        var pdfBytes = PdfBulletinRenderer.GenererBulletins(bulletins, etb, annee.Code, carnetComplet: true);
        try
        {
            var nomFichier = $"carnets_{bulletins[0].ClasseLibelle}_{bulletins[0].SequenceId}.pdf";
            foreach (var c in Path.GetInvalidFileNameChars())
                nomFichier = nomFichier.Replace(c, '_');
            Directory.CreateDirectory(_dossierBulletins);
            var cheminComplet = Path.Combine(_dossierBulletins, nomFichier);
            File.WriteAllBytes(cheminComplet, pdfBytes);
            DernierFichierGenere = cheminComplet;

            var dossierVisible = PreparationDemoPedagogie.DossierBulletinsVisible;
            Directory.CreateDirectory(dossierVisible);
            File.Copy(cheminComplet, Path.Combine(dossierVisible, nomFichier), overwrite: true);
        }
        catch (Exception ex)
        {
            _fileAttente.Add($"Carnets classe : échec d'écriture ({ex.Message})");
        }

        return pdfBytes;
    }

    public string ImprimerFichePaie(BulletinPaieInfo fiche)
    {
        Etablissement etb = new(
            "ETB",
            "College Polyvalent Bilingue NSANDAMOUN",
            "CPBN",
            "Excellence - Discipline - Reussite",
            null,
            LocaliteEcole.Affichee,
            null,
            null);
        var annee = DateTime.Now.Year + "-" + (DateTime.Now.Year + 1);
        if (_etablissementService is not null)
        {
            try
            {
                etb = _etablissementService.ObtenirEtablissement();
                annee = _etablissementService.ObtenirAnneeEnCours().Code;
            }
            catch { }
        }

        var dossier = Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
            "NsandaGest",
            "Paie");
        Directory.CreateDirectory(dossier);
        var pdf = PdfFichePaieRenderer.Generer(fiche, etb, annee);
        var nom = $"fiche_paie_{fiche.Periode}_{fiche.AgentNomComplet.Replace(' ', '_')}.pdf";
        foreach (var c in Path.GetInvalidFileNameChars())
            nom = nom.Replace(c, '_');
        var chemin = Path.Combine(dossier, nom);
        File.WriteAllBytes(chemin, pdf);
        DernierFichierGenere = chemin;
        return chemin;
    }

    public byte[] EmploiDuTempsPdf(GrilleEdt grille)
    {
        Etablissement etb = new(
            "ETB",
            "College Polyvalent Bilingue NSANDAMOUN",
            "CPBN",
            "Excellence - Discipline - Reussite",
            null,
            LocaliteEcole.Affichee,
            null,
            null);
        var annee = DateTime.Now.Year + "-" + (DateTime.Now.Year + 1);
        if (_etablissementService is not null)
        {
            try
            {
                etb = _etablissementService.ObtenirEtablissement();
                annee = _etablissementService.ObtenirAnneeEnCours().Code;
            }
            catch { }
        }

        return PdfEmploiDuTempsRenderer.Generer(grille, etb, annee);
    }

    public string ImprimerEmploiDuTemps(GrilleEdt grille)
    {
        var pdf = EmploiDuTempsPdf(grille);
        var dossier = Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
            "NsandaGest",
            "EmploisDuTemps");
        Directory.CreateDirectory(dossier);
        var nom = $"emploi_du_temps_{grille.ClasseLibelle}.pdf";
        foreach (var c in Path.GetInvalidFileNameChars())
            nom = nom.Replace(c, '_');
        var chemin = Path.Combine(dossier, nom);
        File.WriteAllBytes(chemin, pdf);
        DernierFichierGenere = chemin;
        return chemin;
    }

    public string ImprimerCartesIdentite(IReadOnlyList<EleveInscrit> eleves)
    {
        var pdf = CartesIdentitePdf(eleves);
        var dossier = Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
            "NsandaGest",
            "CartesIdentite");
        Directory.CreateDirectory(dossier);
        var nom = $"cartes_identite_{DateTime.Now:yyyyMMdd_HHmmss}.pdf";
        var chemin = Path.Combine(dossier, nom);
        File.WriteAllBytes(chemin, pdf);
        DernierFichierGenere = chemin;
        return chemin;
    }

    public byte[] CartesIdentitePdf(IReadOnlyList<EleveInscrit> eleves)
    {
        Etablissement etb = new(
            "ETB",
            "College Polyvalent Bilingue NSANDAMOUN",
            "CPBN",
            "Excellence - Discipline - Reussite",
            null,
            LocaliteEcole.Affichee,
            null,
            null);
        var annee = DateTime.Now.Year + "-" + (DateTime.Now.Year + 1);
        if (_etablissementService is not null)
        {
            try
            {
                etb = _etablissementService.ObtenirEtablissement();
                annee = _etablissementService.ObtenirAnneeEnCours().Code;
            }
            catch { }
        }

        var ministere = ContexteSession.Courant?.EstPrimaire == true ? "MINEDUB" : "MINESEC";
        return PdfCarteIdentiteRenderer.Generer(eleves, etb, annee, ministere);
    }
}
