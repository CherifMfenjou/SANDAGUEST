using System.IO.Compression;
using System.Text.Json;
using Microsoft.Data.Sqlite;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Services;

namespace NsandaGest.Data;

/// <summary>
/// Service de miroir unidirectionnel et de synchronisation (Lot 6).
/// Conforme aux invariants I1 (bureau 100% hors-ligne, le réseau n'existe que dans ce service et est optionnel)
/// et I10 (aucun SMS ni notification push).
/// </summary>
public sealed class SynchroService : ISynchroService
{
    private static readonly JsonSerializerOptions JsonOptions = new()
    {
        WriteIndented = true,
        PropertyNamingPolicy = JsonNamingPolicy.CamelCase
    };

    private readonly Database _db;
    private readonly IEtablissementService _etablissementService;
    private readonly IScolariteService _scolariteService;
    private readonly ICaisseService _caisseService;
    private readonly IEvaluationService _evaluationService;
    private readonly IImpressionService _impressionService;
    private readonly string _cheminDossierBase;

    public DateTime? DerniereExportation { get; private set; }
    public bool AUrlDistante => !string.IsNullOrWhiteSpace(ObtenirUrlPortail());

    public SynchroService(
        Database db,
        IEtablissementService etablissementService,
        IScolariteService scolariteService,
        ICaisseService caisseService,
        IEvaluationService evaluationService,
        IImpressionService impressionService,
        string? cheminBaseActive = null)
    {
        _db = db;
        _etablissementService = etablissementService;
        _scolariteService = scolariteService;
        _caisseService = caisseService;
        _evaluationService = evaluationService;
        _impressionService = impressionService;

        _cheminDossierBase = !string.IsNullOrEmpty(cheminBaseActive)
            ? Path.GetDirectoryName(cheminBaseActive)!
            : Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "NsandaGest");
    }

    public string ExporterMiroir(string? dossierDestination = null)
    {
        var horodatage = DateTime.Now.ToString("yyyyMMdd_HHmmss");
        var dossierRacine = dossierDestination
            ?? Path.Combine(_cheminDossierBase, "Miroir", horodatage);

        Directory.CreateDirectory(dossierRacine);
        var sousDossierEleves = Path.Combine(dossierRacine, "eleves");
        var sousDossierBulletins = Path.Combine(dossierRacine, "bulletins");
        Directory.CreateDirectory(sousDossierEleves);
        Directory.CreateDirectory(sousDossierBulletins);

        // 1. etablissement.json
        var etb = _etablissementService.ObtenirEtablissement();
        var annee = _etablissementService.ObtenirAnneeEnCours();
        var etbDto = new
        {
            sigle = etb.Sigle,
            denomination = etb.Denomination,
            devise = etb.Devise,
            telephone = etb.Telephone,
            localite = etb.Localite,
            anneeEnCours = annee.Code,
            dateExport = DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss")
        };
        File.WriteAllText(Path.Combine(dossierRacine, "etablissement.json"), JsonSerializer.Serialize(etbDto, JsonOptions));

        // 2. caisse_jour.json
        var etatJour = _caisseService.ObtenirEtatDuJour();
        File.WriteAllText(Path.Combine(dossierRacine, "caisse_jour.json"), JsonSerializer.Serialize(etatJour, JsonOptions));

        // 3. impayes.json
        var impayes = _caisseService.Impayes();
        File.WriteAllText(Path.Combine(dossierRacine, "impayes.json"), JsonSerializer.Serialize(impayes, JsonOptions));

        // 4. eleves/{eleveId}.json
        var elevesInscrits = _scolariteService.Rechercher();
        foreach (var el in elevesInscrits)
        {
            var echeancier = _caisseService.ObtenirEcheancier(el.InscriptionId);
            var eleveMiroir = new EleveMiroir(
                el.EleveId,
                el.InscriptionId,
                el.Matricule,
                el.Nom,
                el.Prenoms,
                el.ClasseLibelle,
                el.TotalDu,
                el.TotalRegle,
                el.Solde,
                echeancier);

            var fichierEleve = Path.Combine(sousDossierEleves, $"{el.EleveId}.json");
            File.WriteAllText(fichierEleve, JsonSerializer.Serialize(eleveMiroir, JsonOptions));
        }

        // 5. bulletins/{inscriptionId}_{sequenceId}.pdf (séquences verrouillées uniquement)
        try
        {
            var sequencesVerrouillees = _evaluationService.ListerSequences().Where(s => s.Verrouillee).ToList();
            foreach (var seq in sequencesVerrouillees)
            {
                foreach (var el in elevesInscrits)
                {
                    try
                    {
                        var pdfBytes = _impressionService.BulletinPdf(el.InscriptionId, seq.Id);
                        if (pdfBytes is { Length: > 0 })
                        {
                            var cheminPdf = Path.Combine(sousDossierBulletins, $"{el.InscriptionId}_{seq.Id}.pdf");
                            File.WriteAllBytes(cheminPdf, pdfBytes);
                        }
                    }
                    catch
                    {
                        // En cas de bulletin non calculable pour un élève spécifique, continuer silencieusement
                    }
                }
            }
        }
        catch
        {
            // Tolérance si aucune séquence n'est configurée
        }

        // 6. liens_parent.json & parents_auth.json (STRICTEMENT filtré aux rôles PARENT et PROMOTEUR)
        using var c = _db.Ouvrir();

        var liens = new List<object>();
        using (var cmdLiens = c.CreateCommand())
        {
            cmdLiens.CommandText = """
                SELECT l.utilisateur_id, l.eleve_id, u.identifiant
                FROM lien_parent_eleve l
                JOIN utilisateur u ON u.id = l.utilisateur_id
                WHERE u.actif = 1;
                """;
            using var r = cmdLiens.ExecuteReader();
            while (r.Read())
            {
                liens.Add(new
                {
                    utilisateurId = r.GetString(0),
                    eleveId = r.GetString(1),
                    identifiant = r.GetString(2)
                });
            }
        }
        File.WriteAllText(Path.Combine(dossierRacine, "liens_parent.json"), JsonSerializer.Serialize(liens, JsonOptions));

        // Authentification portail : STRICTEMENT rôles PARENT et PROMOTEUR. Jamais le personnel administratif/enseignant.
        var comptesPortail = new List<UtilisateurMiroir>();
        using (var cmdAuth = c.CreateCommand())
        {
            cmdAuth.CommandText = """
                SELECT identifiant, nom_complet, role, mot_de_passe_hache
                FROM utilisateur
                WHERE actif = 1 AND (role = 'PARENT' OR role = 'PROMOTEUR');
                """;
            using var r = cmdAuth.ExecuteReader();
            while (r.Read())
            {
                comptesPortail.Add(new UtilisateurMiroir(
                    r.GetString(0),
                    r.GetString(1),
                    r.GetString(2),
                    r.GetString(3)));
            }
        }
        File.WriteAllText(Path.Combine(dossierRacine, "parents_auth.json"), JsonSerializer.Serialize(comptesPortail, JsonOptions));

        DerniereExportation = DateTime.Now;
        return dossierRacine;
    }

    public bool PublierSiPossible(string cheminMiroir)
    {
        var url = ObtenirUrlPortail();
        if (string.IsNullOrWhiteSpace(url))
        {
            // Aucune URL configurée : succès local uniquement
            return true;
        }

        try
        {
            // Préparer une archive ZIP temporaire du miroir
            var zipTemp = Path.Combine(Path.GetTempPath(), $"miroir_{Guid.NewGuid():N}.zip");
            try
            {
                if (Directory.Exists(cheminMiroir))
                {
                    ZipFile.CreateFromDirectory(cheminMiroir, zipTemp);
                }
                else if (File.Exists(cheminMiroir))
                {
                    // Déjà une archive
                    File.Copy(cheminMiroir, zipTemp, overwrite: true);
                }
                else
                {
                    return false;
                }

                using var client = new HttpClient { Timeout = TimeSpan.FromSeconds(6) };
                using var form = new MultipartFormDataContent();
                using var fs = File.OpenRead(zipTemp);
                using var streamContent = new StreamContent(fs);
                form.Add(streamContent, "archive", "miroir.zip");

                var reponse = client.PostAsync(url, form).GetAwaiter().GetResult();
                return reponse.IsSuccessStatusCode;
            }
            finally
            {
                if (File.Exists(zipTemp))
                {
                    try { File.Delete(zipTemp); } catch { }
                }
            }
        }
        catch
        {
            // Tout échec (réseau coupé, 404, DNS, timeout) est silencieux : retourne false sans exception vers l'UI
            return false;
        }
    }

    private string? ObtenirUrlPortail()
    {
        // 1. Variable d'environnement
        var envUrl = Environment.GetEnvironmentVariable("NSANDA_PORTAIL_URL");
        if (!string.IsNullOrWhiteSpace(envUrl))
            return envUrl.Trim();

        // 2. Fichier portail.url à côté de la base
        var fichierUrl = Path.Combine(_cheminDossierBase, "portail.url");
        if (File.Exists(fichierUrl))
        {
            try
            {
                var ligne = File.ReadAllLines(fichierUrl).FirstOrDefault();
                if (!string.IsNullOrWhiteSpace(ligne))
                    return ligne.Trim();
            }
            catch { }
        }

        return null;
    }
}
