using System.Collections.ObjectModel;
using System.Globalization;
using System.IO;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;
using NsandaGest.Data;

namespace NsandaGest.App.ViewModels;

public sealed class SeanceItemViewModel : ObservableObject
{
    public string Id { get; }
    public string AffectationId { get; }
    public string AgentNomComplet { get; }
    public string MatiereLibelle { get; }
    public string ClasseLibelle { get; }
    public string DateSeance { get; }
    public decimal DureeHeures { get; }
    public bool Faite { get; }
    public bool Visee { get; }
    public string? ContenuLecon { get; }

    public string DureeTexte => $"{DureeHeures.ToString("0.##", CultureInfo.InvariantCulture)} h";
    public string StatutTexte => !Faite ? "Non tenue" : (Visee ? "Visée par le censeur" : "En attente de visa");
    public bool PeutEtreVisee => Faite && !Visee;

    public SeanceItemViewModel(SeanceInfo info)
    {
        Id = info.Id;
        AffectationId = info.AffectationId;
        AgentNomComplet = info.AgentNomComplet;
        MatiereLibelle = info.MatiereLibelle;
        ClasseLibelle = info.ClasseLibelle;
        DateSeance = info.DateSeance;
        DureeHeures = info.DureeHeures;
        Faite = info.Faite;
        Visee = info.Visee;
        ContenuLecon = info.ContenuLecon;
    }
}

public sealed class BulletinItemViewModel : ObservableObject
{
    public string Id { get; }
    public string AgentId { get; }
    public string AgentNomComplet { get; }
    public string TypeContrat { get; }
    public int SalaireOuTaux { get; }
    public string Periode { get; }
    public decimal Heures { get; }
    public int Brut { get; }
    public int Retenues { get; }
    public int Net { get; }
    public string? CalculePar { get; }
    public string? ValidePar { get; }
    public string? PayePar { get; }
    public string? DatePaiement { get; }
    public int MontantVerse { get; }
    public bool EstValide => !string.IsNullOrEmpty(ValidePar);
    public int ResteAPayer => Math.Max(0, Net - MontantVerse);
    public bool EstPaye => ResteAPayer <= 0;
    public bool EstAvance => MontantVerse > 0 && ResteAPayer > 0;
    public bool PeutRecevoirVersement => ResteAPayer > 0;
    public bool EstRienAVerser => Net <= 0;
    public bool EstSolde => Net > 0 && EstPaye;
    public bool EstAPayer => Net > 0 && !EstPaye && !EstAvance;

    private static readonly CultureInfo FrCulture = new("fr-FR");

    public string ContratTexte => TypeContrat == "TITULAIRE" ? "Titulaire" : "Vacataire";
    public string BaseTexte => TypeContrat == "TITULAIRE"
        ? $"{SalaireOuTaux.ToString("N0", FrCulture)} FCFA / mois"
        : $"{SalaireOuTaux.ToString("N0", FrCulture)} FCFA / h";

    public string HeuresTexte => TypeContrat == "TITULAIRE"
        ? "salaire fixe"
        : $"{Heures.ToString("0.##", CultureInfo.InvariantCulture)} h";

    public string BrutTexte => FormaterFcfa(Brut);
    public string RetenuesTexte => FormaterFcfa(Retenues);
    public string NetTexte => FormaterFcfa(Net);
    public string VerseTexte => FormaterFcfa(MontantVerse);
    public string ResteTexte => FormaterFcfa(ResteAPayer);

    public string StatutTexte
    {
        get
        {
            if (Net <= 0)
                return "Rien à verser";
            if (EstPaye)
            {
                var date = AfficherDatePaiement();
                return string.IsNullOrEmpty(date) ? "Soldé" : $"Soldé le {date}";
            }
            if (EstAvance)
                return $"Avance {FormaterFcfa(MontantVerse)}";
            return "À payer";
        }
    }

    public BulletinItemViewModel(BulletinPaieInfo info)
    {
        Id = info.Id;
        AgentId = info.AgentId;
        AgentNomComplet = info.AgentNomComplet;
        TypeContrat = info.TypeContrat;
        SalaireOuTaux = info.SalaireOuTaux;
        Periode = info.Periode;
        Heures = info.Heures;
        Brut = info.Brut;
        Retenues = info.Retenues;
        Net = info.Net;
        CalculePar = info.CalculePar;
        ValidePar = info.ValidePar;
        PayePar = info.PayePar;
        DatePaiement = info.DatePaiement;
        MontantVerse = info.MontantVerse;
    }

    internal static string FormaterFcfa(int montant)
        => $"{montant.ToString("N0", FrCulture)} FCFA";

    private string AfficherDatePaiement()
    {
        if (string.IsNullOrWhiteSpace(DatePaiement))
            return string.Empty;
        if (DateTime.TryParseExact(DatePaiement, "yyyy-MM-dd", CultureInfo.InvariantCulture, DateTimeStyles.None, out var d))
            return d.ToString("dd/MM/yyyy", FrCulture);
        return DatePaiement;
    }
}

public partial class PaieViewModel : ViewModelBase
{
    private readonly IPaieService _paieService;
    private readonly IScolariteService _scolariteService;
    private readonly IEvaluationService _evaluationService;
    private readonly IAuthService _authService;
    private readonly IImpressionService? _impressionService;
    private SessionUtilisateur _session = null!;

    public Func<Task<string?>>? DialogueSelectionFichier { get; set; }

    private static readonly CultureInfo FrCulture = new("fr-FR");

    // Notifications de statut
    [ObservableProperty]
    private string? _messageStatut;

    [ObservableProperty]
    private bool _estSucces;

    [ObservableProperty]
    private bool _estEchec;

    // Navigation par onglets
    [ObservableProperty]
    private bool _estOngletPersonnel = true;

    [ObservableProperty]
    private bool _estOngletAffectations;

    [ObservableProperty]
    private bool _estOngletSeances;

    [ObservableProperty]
    private bool _estOngletPaie;

    // Droits par rôles
    [ObservableProperty]
    private bool _peutGererPersonnel;

    [ObservableProperty]
    private bool _peutGererAffectations;

    [ObservableProperty]
    private bool _peutSaisirSeances;

    [ObservableProperty]
    private bool _peutViserSeance;

    [ObservableProperty]
    private bool _peutCalculerPaie;

    [ObservableProperty]
    private bool _peutValiderPaie;

    [ObservableProperty]
    private bool _peutVerserPaie;

    // --- ONGLET 1 : PERSONNEL ---
    public ObservableCollection<AgentInfo> Agents { get; } = new();

    [ObservableProperty]
    private AgentInfo? _agentSelectionne;

    [ObservableProperty]
    private string _agentNom = string.Empty;

    [ObservableProperty]
    private string _agentPrenoms = string.Empty;

    [ObservableProperty]
    private string _agentTelephone = string.Empty;

    [ObservableProperty]
    private string _agentTypeContrat = "VACATAIRE"; // TITULAIRE ou VACATAIRE

    [ObservableProperty]
    private string _agentSalaireOuTaux = "1500";

    public string LibelleSalaireOuTaux => AgentTypeContrat == "TITULAIRE"
        ? "Salaire mensuel fixe (FCFA)"
        : "Taux horaire par heure visée (FCFA/h)";

    // --- ONGLET 2 : AFFECTATIONS ---
    public ObservableCollection<AffectationInfo> Affectations { get; } = new();
    public ObservableCollection<MatiereInfo> MatieresDisponibles { get; } = new();
    public ObservableCollection<ClasseInfo> ClassesDisponibles { get; } = new();

    [ObservableProperty]
    private AgentInfo? _affectationAgentChoisi;

    [ObservableProperty]
    private MatiereInfo? _affectationMatiereChoisie;

    [ObservableProperty]
    private ClasseInfo? _affectationClasseChoisie;

    // --- ONGLET 3 : SÉANCES ---
    public ObservableCollection<SeanceItemViewModel> Seances { get; } = new();

    // Filtres
    [ObservableProperty]
    private AgentInfo? _filtreSeanceAgent;

    [ObservableProperty]
    private ClasseInfo? _filtreSeanceClasse;

    [ObservableProperty]
    private string _filtreSeanceMois = DateTime.Today.ToString("yyyy-MM");

    // Saisie nouvelle séance
    [ObservableProperty]
    private AffectationInfo? _seanceAffectationChoisie;

    [ObservableProperty]
    private string _seanceDateIso = DateTime.Today.ToString("yyyy-MM-dd");

    [ObservableProperty]
    private string _seanceDureeHeures = "2";

    [ObservableProperty]
    private bool _seanceFaite = true;

    [ObservableProperty]
    private string _seanceContenuLecon = string.Empty;

    // --- ONGLET 4 : PAIE DU MOIS ---
    public ObservableCollection<BulletinItemViewModel> Bulletins { get; } = new();

    [ObservableProperty]
    private string _periodePaie = DateTime.Today.ToString("yyyy-MM");

    [ObservableProperty]
    private string _retenuesFixes = "0";

    [ObservableProperty]
    private string _totalBrut = "0 FCFA";

    [ObservableProperty]
    private string _totalRetenues = "0 FCFA";

    [ObservableProperty]
    private string _totalNet = "0 FCFA";

    [ObservableProperty]
    private string _totalHeuresVisees = "0 h";

    [ObservableProperty]
    private string _totalVerse = "0 FCFA";

    [ObservableProperty]
    private string _totalReste = "0 FCFA";

    [ObservableProperty]
    private string _etatPeriode = "Période non calculée";

    [ObservableProperty]
    private bool _periodeEstValidee;

    [ObservableProperty]
    private BulletinItemViewModel? _bulletinVersement;

    [ObservableProperty]
    private string _montantVersement = string.Empty;

    public bool EstFormulaireVersementVisible => BulletinVersement is not null;

    public string LibelleVersement => BulletinVersement is null
        ? string.Empty
        : $"Versement pour {BulletinVersement.AgentNomComplet}";

    public string DetailVersement => BulletinVersement is null
        ? string.Empty
        : $"Net {BulletinVersement.NetTexte}   Déjà versé {BulletinVersement.VerseTexte}   Reste {BulletinVersement.ResteTexte}";

    // Modale I8 pour second compte
    [ObservableProperty]
    private bool _estModaleValidationVisible;

    [ObservableProperty]
    private string _identifiantSecondCompte = string.Empty;

    [ObservableProperty]
    private string _motDePasseSecondCompte = string.Empty;

    [ObservableProperty]
    private string? _messageErreurModale;

    public PaieViewModel(
        IPaieService paieService,
        IScolariteService scolariteService,
        IEvaluationService evaluationService,
        IAuthService authService,
        IImpressionService? impressionService = null)
    {
        _paieService = paieService;
        _scolariteService = scolariteService;
        _evaluationService = evaluationService;
        _authService = authService;
        _impressionService = impressionService;
    }

    public void Initialiser(SessionUtilisateur session)
    {
        _session = session;
        var role = session.Utilisateur.Role;

        PeutGererPersonnel = role is Roles.Principal or Roles.Censeur;
        PeutGererAffectations = role is Roles.Principal or Roles.Censeur;
        PeutSaisirSeances = role is Roles.Principal or Roles.Censeur;
        PeutViserSeance = role is Roles.Censeur or Roles.Principal;
        PeutCalculerPaie = role is Roles.Econome or Roles.Principal;
        PeutValiderPaie = role is Roles.Promoteur or Roles.Principal;
        PeutVerserPaie = role is Roles.Econome or Roles.Principal or Roles.Promoteur;

        // Onglet par défaut selon le rôle
        if (role == Roles.Econome || role == Roles.Promoteur)
        {
            AfficherOngletPaie();
        }
        else if (role == Roles.Censeur)
        {
            AfficherOngletSeances();
        }
        else
        {
            AfficherOngletPersonnel();
        }

        RechargerDonneesRef();
        RechargerAgents();
        RechargerAffectations();
        RechargerSeances();
        RechargerPaie();
    }

    private void RechargerDonneesRef()
    {
        try
        {
            MatieresDisponibles.Clear();
            foreach (var m in _evaluationService.ListerMatieres())
                MatieresDisponibles.Add(m);

            ClassesDisponibles.Clear();
            foreach (var c in _scolariteService.ListerClasses().Where(ContexteSession.ClasseVisible))
                ClassesDisponibles.Add(c);
        }
        catch
        {
            // Mode silencieux
        }
    }

    partial void OnAgentTypeContratChanged(string value)
    {
        OnPropertyChanged(nameof(LibelleSalaireOuTaux));
    }

    partial void OnAgentSelectionneChanged(AgentInfo? value)
    {
        if (value is not null)
        {
            AgentNom = value.Nom;
            AgentPrenoms = value.Prenoms;
            AgentTelephone = value.Telephone ?? string.Empty;
            AgentTypeContrat = value.TypeContrat;
            AgentSalaireOuTaux = value.EstTitulaire
                ? value.SalaireMensuel.ToString(CultureInfo.InvariantCulture)
                : value.TauxHoraire.ToString(CultureInfo.InvariantCulture);
        }
    }

    // --- NAVIGATION ONGLETS ---
    [RelayCommand]
    public void AfficherOngletPersonnel()
    {
        EffacerStatut();
        EstOngletPersonnel = true;
        EstOngletAffectations = false;
        EstOngletSeances = false;
        EstOngletPaie = false;
    }

    [RelayCommand]
    public void AfficherOngletAffectations()
    {
        EffacerStatut();
        EstOngletPersonnel = false;
        EstOngletAffectations = true;
        EstOngletSeances = false;
        EstOngletPaie = false;
        RechargerAffectations();
    }

    [RelayCommand]
    public void AfficherOngletSeances()
    {
        EffacerStatut();
        EstOngletPersonnel = false;
        EstOngletAffectations = false;
        EstOngletSeances = true;
        EstOngletPaie = false;
        RechargerSeances();
    }

    [RelayCommand]
    public void AfficherOngletPaie()
    {
        EffacerStatut();
        EstOngletPersonnel = false;
        EstOngletAffectations = false;
        EstOngletSeances = false;
        EstOngletPaie = true;
        RechargerPaie();
    }

    [RelayCommand]
    public Task ImporterPersonnelCsvAsync() => ImporterFichierAsync("personnel", contenu =>
    {
        var (n, err) = _paieService.ImporterPersonnelCsv(contenu);
        RechargerAgents();
        return (n, err, "enseignant(s)");
    });

    [RelayCommand]
    public Task ImporterAffectationsCsvAsync() => ImporterFichierAsync("affectations", contenu =>
    {
        var (n, err) = _paieService.ImporterAffectationsCsv(contenu);
        RechargerAffectations();
        return (n, err, "affectation(s)");
    });

    [RelayCommand]
    public Task ImporterSeancesCsvAsync() => ImporterFichierAsync("séances", contenu =>
    {
        var (n, err) = _paieService.ImporterSeancesCsv(contenu, _session);
        RechargerSeances();
        RechargerAffectations();
        return (n, err, "séance(s)");
    });

    private async Task ImporterFichierAsync(
        string libelle,
        Func<string, (int Importes, IReadOnlyList<string> Erreurs, string Unite)> importer)
    {
        EffacerStatut();
        if (DialogueSelectionFichier is null)
            return;

        string? chemin;
        try
        {
            chemin = await DialogueSelectionFichier();
        }
        catch (Exception ex)
        {
            SignalerErreur($"Impossible d'ouvrir le fichier : {ex.Message}");
            return;
        }

        if (string.IsNullOrWhiteSpace(chemin))
            return;

        try
        {
            var contenu = LecteurTableImport.LireCommeTexte(chemin);
            var (n, erreurs, unite) = importer(contenu);
            if (erreurs.Count > 0 && n == 0)
                SignalerErreur($"Import {libelle} refusé : {erreurs[0]}");
            else if (erreurs.Count > 0)
                SignalerSucces($"{n} {unite} importé(s). {erreurs.Count} ligne(s) ignorée(s) : {erreurs[0]}");
            else
                SignalerSucces($"{n} {unite} importé(s) depuis le fichier.");
        }
        catch (Exception ex)
        {
            SignalerErreur($"Erreur d'import {libelle} : {ex.Message}");
        }
    }

    // --- ACTIONS PERSONNEL ---
    [RelayCommand]
    public void NouveauAgent()
    {
        AgentSelectionne = null;
        AgentNom = string.Empty;
        AgentPrenoms = string.Empty;
        AgentTelephone = string.Empty;
        AgentTypeContrat = "VACATAIRE";
        AgentSalaireOuTaux = "1500";
        EffacerStatut();
    }

    [RelayCommand]
    public void EnregistrerAgent()
    {
        EffacerStatut();
        try
        {
            if (string.IsNullOrWhiteSpace(AgentNom))
            {
                SignalerErreur("Le nom de l'agent est obligatoire.");
                return;
            }

            if (!int.TryParse(AgentSalaireOuTaux.Trim(), out var montant) || montant <= 0)
            {
                SignalerErreur(AgentTypeContrat == "TITULAIRE"
                    ? "Veuillez saisir un salaire mensuel strictement positif."
                    : "Veuillez saisir un taux horaire strictement positif.");
                return;
            }

            var id = AgentSelectionne?.Id ?? string.Empty;
            int salaire = AgentTypeContrat == "TITULAIRE" ? montant : 0;
            int taux = AgentTypeContrat == "VACATAIRE" ? montant : 0;

            var agent = new AgentInfo(
                id,
                AgentNom.Trim(),
                AgentPrenoms.Trim(),
                string.IsNullOrWhiteSpace(AgentTelephone) ? null : AgentTelephone.Trim(),
                AgentTypeContrat,
                salaire,
                taux,
                AgentSelectionne?.UtilisateurId);

            var enregistre = _paieService.EnregistrerAgent(agent);
            RechargerAgents();
            AgentSelectionne = enregistre;

            SignalerSucces($"L'enseignant {enregistre.NomComplet} a été enregistré avec succès.");
        }
        catch (Exception ex)
        {
            SignalerErreur(ex.Message);
        }
    }

    private void RechargerAgents()
    {
        Agents.Clear();
        foreach (var a in _paieService.ListerAgents())
            Agents.Add(a);
    }

    // --- ACTIONS AFFECTATIONS ---
    [RelayCommand]
    public void Affecter()
    {
        EffacerStatut();
        try
        {
            if (AffectationAgentChoisi is null)
            {
                SignalerErreur("Veuillez sélectionner un enseignant.");
                return;
            }
            if (AffectationMatiereChoisie is null)
            {
                SignalerErreur("Veuillez sélectionner une matière.");
                return;
            }
            if (AffectationClasseChoisie is null)
            {
                SignalerErreur("Veuillez sélectionner une classe.");
                return;
            }

            var aff = _paieService.Affecter(
                AffectationAgentChoisi.Id,
                AffectationMatiereChoisie.Id,
                AffectationClasseChoisie.Id);

            RechargerAffectations();
            SignalerSucces($"Cours de {aff.MatiereLibelle} en {aff.ClasseLibelle} attribué à {aff.AgentNomComplet}.");
        }
        catch (Exception ex)
        {
            SignalerErreur(ex.Message);
        }
    }

    [RelayCommand]
    public void RetirerAffectation(string affectationId)
    {
        EffacerStatut();
        try
        {
            _paieService.RetirerAffectation(affectationId);
            RechargerAffectations();
            SignalerSucces("L'affectation a été retirée.");
        }
        catch (Exception ex)
        {
            SignalerErreur(ex.Message);
        }
    }

    private void RechargerAffectations()
    {
        Affectations.Clear();
        foreach (var af in _paieService.ListerAffectations())
            Affectations.Add(af);
    }

    // --- ACTIONS SÉANCES ---
    [RelayCommand]
    public void FiltrerSeances()
    {
        EffacerStatut();
        RechargerSeances();
    }

    [RelayCommand]
    public void EnregistrerSeance()
    {
        EffacerStatut();
        try
        {
            if (SeanceAffectationChoisie is null)
            {
                SignalerErreur("Veuillez sélectionner le cours dispensé.");
                return;
            }

            if (!decimal.TryParse(SeanceDureeHeures.Replace(',', '.'), NumberStyles.Any, CultureInfo.InvariantCulture, out var heures) || heures <= 0)
            {
                SignalerErreur("La durée en heures doit être un nombre strictement positif (ex. 2 ou 1.5).");
                return;
            }

            if (string.IsNullOrWhiteSpace(SeanceDateIso))
            {
                SignalerErreur("La date de la séance est obligatoire.");
                return;
            }

            if (SeanceFaite && string.IsNullOrWhiteSpace(SeanceContenuLecon))
            {
                SignalerErreur("Indiquez le contenu de la leçon pour une séance faite.");
                return;
            }

            _paieService.EnregistrerSeance(
                SeanceAffectationChoisie.Id,
                SeanceDateIso.Trim(),
                heures,
                SeanceFaite,
                SeanceContenuLecon,
                _session);

            RechargerSeances();
            SeanceContenuLecon = string.Empty;
            SignalerSucces("La séance a été enregistrée au cahier de textes.");
        }
        catch (Exception ex)
        {
            SignalerErreur(ex.Message);
        }
    }

    [RelayCommand]
    public void ViserSeance(string seanceId)
    {
        EffacerStatut();
        try
        {
            _paieService.ViserSeance(seanceId, _session);
            RechargerSeances();
            SignalerSucces("La séance a été visée avec succès.");
        }
        catch (Exception ex)
        {
            SignalerErreur(ex.Message);
        }
    }

    private void RechargerSeances()
    {
        Seances.Clear();
        var agentId = FiltreSeanceAgent?.Id;
        var classeId = FiltreSeanceClasse?.Id;
        var mois = string.IsNullOrWhiteSpace(FiltreSeanceMois) ? null : FiltreSeanceMois.Trim();

        foreach (var s in _paieService.ListerSeances(agentId, classeId, mois))
            Seances.Add(new SeanceItemViewModel(s));
    }

    // --- ACTIONS PAIE DU MOIS ---
    [RelayCommand]
    public void RechargerPaie()
    {
        EffacerStatut();
        Bulletins.Clear();

        if (string.IsNullOrWhiteSpace(PeriodePaie))
            return;

        try
        {
            var liste = _paieService.ListerBulletinsPaie(PeriodePaie.Trim());
            foreach (var b in liste)
                Bulletins.Add(new BulletinItemViewModel(b));

            if (Bulletins.Count == 0)
            {
                EtatPeriode = "Période non calculée";
                PeriodeEstValidee = false;
                TotalBrut = "0 FCFA";
                TotalRetenues = "0 FCFA";
                TotalNet = "0 FCFA";
                TotalHeuresVisees = "0 h";
                TotalVerse = "0 FCFA";
                TotalReste = "0 FCFA";
            }
            else
            {
                int brutCumul = Bulletins.Sum(x => x.Brut);
                int retenuesCumul = Bulletins.Sum(x => x.Retenues);
                int netCumul = Bulletins.Sum(x => x.Net);
                decimal heuresCumul = Bulletins.Where(x => x.TypeContrat == "VACATAIRE").Sum(x => x.Heures);

                var verseCumul = Bulletins.Sum(x => x.MontantVerse);
                var resteCumul = Bulletins.Sum(x => x.ResteAPayer);

                TotalBrut = BulletinItemViewModel.FormaterFcfa(brutCumul);
                TotalRetenues = BulletinItemViewModel.FormaterFcfa(retenuesCumul);
                TotalNet = BulletinItemViewModel.FormaterFcfa(netCumul);
                TotalHeuresVisees = $"{heuresCumul.ToString("0.##", CultureInfo.InvariantCulture)} h";
                TotalVerse = BulletinItemViewModel.FormaterFcfa(verseCumul);
                TotalReste = BulletinItemViewModel.FormaterFcfa(resteCumul);

                var premier = Bulletins[0];
                var nbSoldes = Bulletins.Count(x => x.EstPaye);
                var nbAvances = Bulletins.Count(x => x.EstAvance);
                PeriodeEstValidee = premier.EstValide;
                var suiviPaiement = nbAvances > 0
                    ? $"{nbSoldes} soldé(s), {nbAvances} avance(s), reste {TotalReste}."
                    : $"{nbSoldes} soldé(s) sur {Bulletins.Count}, reste {TotalReste}.";
                EtatPeriode = premier.EstValide
                    ? $"Validée par {premier.ValidePar}. {suiviPaiement}"
                    : $"Calculée par {premier.CalculePar}. En attente de validation. {suiviPaiement}";
            }
        }
        catch (Exception ex)
        {
            SignalerErreur(ex.Message);
        }
    }

    [RelayCommand]
    public void CalculerPaie()
    {
        EffacerStatut();
        try
        {
            if (string.IsNullOrWhiteSpace(PeriodePaie) || PeriodePaie.Trim().Length != 7)
            {
                SignalerErreur("Format de période invalide. Utilisez AAAA-MM (ex. 2026-11).");
                return;
            }

            if (!int.TryParse(RetenuesFixes.Trim(), out var retenues) || retenues < 0)
            {
                SignalerErreur("Le montant des retenues doit être un entier FCFA positif ou nul.");
                return;
            }

            _paieService.CalculerPaie(PeriodePaie.Trim(), retenues, _session);
            RechargerPaie();
            SignalerSucces($"La paie de la période {PeriodePaie.Trim()} a été calculée pour l'ensemble du personnel.");
        }
        catch (Exception ex)
        {
            SignalerErreur(ex.Message);
        }
    }

    partial void OnAgentSalaireOuTauxChanged(string value)
    {
        var propre = SaisieNombres.Entier(value);
        if (propre != value) AgentSalaireOuTaux = propre;
    }

    partial void OnRetenuesFixesChanged(string value)
    {
        var propre = SaisieNombres.Entier(value);
        if (propre != value) RetenuesFixes = propre;
    }

    partial void OnMontantVersementChanged(string value)
    {
        var propre = SaisieNombres.Entier(value);
        if (propre != value) MontantVersement = propre;
    }

    partial void OnSeanceDureeHeuresChanged(string value)
    {
        var propre = SaisieNombres.DecimalPositif(value);
        if (propre != value) SeanceDureeHeures = propre;
    }

    [RelayCommand]
    public void ImprimerFichePaie(BulletinItemViewModel fiche)
    {
        EffacerStatut();
        if (_impressionService is null)
        {
            SignalerErreur("Impression indisponible.");
            return;
        }

        try
        {
            var info = new BulletinPaieInfo(
                fiche.Id, fiche.AgentId, fiche.AgentNomComplet, fiche.TypeContrat, fiche.SalaireOuTaux,
                fiche.Periode, fiche.Heures, fiche.Brut, fiche.Retenues, fiche.Net,
                fiche.CalculePar, fiche.ValidePar, fiche.PayePar, fiche.DatePaiement, fiche.MontantVerse);
            var chemin = _impressionService.ImprimerFichePaie(info);
            SignalerSucces($"Fiche de paie éditée : {chemin}");
            try
            {
                System.Diagnostics.Process.Start(new System.Diagnostics.ProcessStartInfo
                {
                    FileName = chemin,
                    UseShellExecute = true
                });
            }
            catch { }
        }
        catch (Exception ex)
        {
            SignalerErreur(ex.Message);
        }
    }

    [RelayCommand]
    public void OuvrirVersement(BulletinItemViewModel fiche)
    {
        EffacerStatut();
        if (fiche.ResteAPayer <= 0)
        {
            SignalerErreur("Le salaire de cet enseignant est déjà soldé.");
            return;
        }

        BulletinVersement = fiche;
        MontantVersement = fiche.ResteAPayer.ToString(CultureInfo.InvariantCulture);
        OnPropertyChanged(nameof(EstFormulaireVersementVisible));
        OnPropertyChanged(nameof(LibelleVersement));
        OnPropertyChanged(nameof(DetailVersement));
    }

    [RelayCommand]
    public void FermerVersement()
    {
        BulletinVersement = null;
        MontantVersement = string.Empty;
        OnPropertyChanged(nameof(EstFormulaireVersementVisible));
        OnPropertyChanged(nameof(LibelleVersement));
        OnPropertyChanged(nameof(DetailVersement));
    }

    [RelayCommand]
    public void EnregistrerVersement()
    {
        EffacerStatut();
        if (BulletinVersement is null)
        {
            SignalerErreur("Choisissez d'abord l'enseignant à payer.");
            return;
        }

        var brutSaisi = MontantVersement.Replace(" ", "").Replace("\u00A0", "").Trim();
        if (!int.TryParse(brutSaisi, NumberStyles.Integer, CultureInfo.InvariantCulture, out var montant) || montant <= 0)
        {
            SignalerErreur("Saisissez un montant en FCFA, par exemple 40000 pour une avance.");
            return;
        }

        try
        {
            var nom = BulletinVersement.AgentNomComplet;
            _paieService.VerserPaie(BulletinVersement.Id, montant, _session);
            FermerVersement();
            RechargerPaie();
            SignalerSucces($"{BulletinItemViewModel.FormaterFcfa(montant)} versés à {nom}.");
        }
        catch (Exception ex)
        {
            SignalerErreur(ex.Message);
        }
    }

    [RelayCommand]
    public void DemanderValidationPaie()
    {
        EffacerStatut();
        if (Bulletins.Count == 0)
        {
            SignalerErreur("Calculez d'abord la paie du mois avant de procéder à la validation.");
            return;
        }

        if (PeriodeEstValidee)
        {
            SignalerErreur("La paie de cette période est déjà validée.");
            return;
        }

        var calculateur = Bulletins[0].CalculePar;
        var role = _session.Utilisateur.Role;

        // Si l'utilisateur connecté est PROMOTEUR ou PRINCIPAL et n'est PAS le calculateur, validation directe !
        if ((role == Roles.Promoteur || role == Roles.Principal) &&
            !string.Equals(_session.Utilisateur.Identifiant, calculateur, StringComparison.OrdinalIgnoreCase))
        {
            try
            {
                _paieService.ValiderPaie(PeriodePaie.Trim(), _session);
                RechargerPaie();
                SignalerSucces($"La paie du mois {PeriodePaie.Trim()} a été validée avec succès par {_session.Utilisateur.NomComplet}.");
                return;
            }
            catch (Exception ex)
            {
                SignalerErreur(ex.Message);
                return;
            }
        }

        // Sinon (utilisateur courant est le calculateur, ou rôle non habilité comme Économe), ouvrir la modale second compte
        IdentifiantSecondCompte = string.Empty;
        MotDePasseSecondCompte = string.Empty;
        MessageErreurModale = null;
        EstModaleValidationVisible = true;
    }

    [RelayCommand]
    public void ConfirmerValidationSecondCompte()
    {
        MessageErreurModale = null;
        if (string.IsNullOrWhiteSpace(IdentifiantSecondCompte) || string.IsNullOrWhiteSpace(MotDePasseSecondCompte))
        {
            MessageErreurModale = "Veuillez saisir l'identifiant et le mot de passe d'un second compte (Promoteur ou Principal).";
            return;
        }

        SessionUtilisateur secondSession;
        try
        {
            secondSession = _authService.Connecter(IdentifiantSecondCompte.Trim(), MotDePasseSecondCompte);
        }
        catch
        {
            MessageErreurModale = "Échec de connexion. Vérifiez l'identifiant et le mot de passe.";
            return;
        }

        if (secondSession.Utilisateur.Role is not Roles.Promoteur and not Roles.Principal)
        {
            MessageErreurModale = "Le second compte doit être un Promoteur ou un Principal.";
            return;
        }

        var calculateur = Bulletins.Count > 0 ? Bulletins[0].CalculePar : null;
        if (string.Equals(secondSession.Utilisateur.Identifiant, calculateur, StringComparison.OrdinalIgnoreCase))
        {
            MessageErreurModale = "Celui qui calcule la paie ne la valide pas. Veuillez utiliser un compte distinct.";
            return;
        }

        try
        {
            _paieService.ValiderPaie(PeriodePaie.Trim(), secondSession);
            EstModaleValidationVisible = false;
            RechargerPaie();
            SignalerSucces($"La paie du mois {PeriodePaie.Trim()} a été validée avec succès par {secondSession.Utilisateur.NomComplet}.");
        }
        catch (Exception ex)
        {
            MessageErreurModale = ex.Message;
        }
    }

    [RelayCommand]
    public void FermerValidationSecondCompte()
    {
        EstModaleValidationVisible = false;
        MessageErreurModale = null;
    }

    private void EffacerStatut()
    {
        MessageStatut = null;
        EstSucces = false;
        EstEchec = false;
    }

    private void SignalerSucces(string message)
    {
        MessageStatut = message;
        EstSucces = true;
        EstEchec = false;
    }

    private void SignalerErreur(string message)
    {
        MessageStatut = message;
        EstSucces = false;
        EstEchec = true;
    }
}
