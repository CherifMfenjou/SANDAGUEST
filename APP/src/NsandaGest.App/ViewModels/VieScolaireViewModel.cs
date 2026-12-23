using System.Collections.ObjectModel;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;

namespace NsandaGest.App.ViewModels;

public sealed class EleveAppelItem : ObservableObject
{
    public string InscriptionId { get; }
    public string Matricule { get; }
    public string NomComplet { get; }

    public Action? SurChangement { get; set; }

    private bool _estAbsent;
    public bool EstAbsent
    {
        get => _estAbsent;
        set
        {
            if (SetProperty(ref _estAbsent, value))
            {
                OnPropertyChanged(nameof(StatutPresenceTexte));
                SurChangement?.Invoke();
            }
        }
    }

    public string StatutPresenceTexte => EstAbsent ? "ABSENT" : "Présent";

    public EleveAppelItem(string inscriptionId, string matricule, string nomComplet, bool estAbsent = false)
    {
        InscriptionId = inscriptionId;
        Matricule = matricule;
        NomComplet = nomComplet;
        _estAbsent = estAbsent;
    }

    public void BasculerPresence()
    {
        EstAbsent = !EstAbsent;
    }
}

public sealed class NatureSanctionOptionItem
{
    public string Code { get; }
    public string Libelle { get; }
    public bool EstLourde { get; }

    public NatureSanctionOptionItem(string code, string libelle, bool estLourde)
    {
        Code = code;
        Libelle = libelle;
        EstLourde = estLourde;
    }
}

public partial class VieScolaireViewModel : ViewModelBase
{
    private readonly IVieScolaireService _vieScolaireService;
    private readonly IScolariteService _scolariteService;
    private SessionUtilisateur _session = null!;

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(EstOngletAppel))]
    [NotifyPropertyChangedFor(nameof(EstOngletAbsences))]
    [NotifyPropertyChangedFor(nameof(EstOngletSanctions))]
    private int _ongletActifIndex;

    public bool EstOngletAppel => OngletActifIndex == 0;
    public bool EstOngletAbsences => OngletActifIndex == 1;
    public bool EstOngletSanctions => OngletActifIndex == 2;

    // Classes disponibles
    public ObservableCollection<ClasseOptionItem> Classes { get; } = new();

    [ObservableProperty]
    private ClasseOptionItem? _classeSelectionnee;

    // Date de l'appel
    [ObservableProperty]
    private string _dateAppelIso = DateTime.Now.ToString("yyyy-MM-dd");

    // Liste des élèves pour l'appel
    public ObservableCollection<EleveAppelItem> ElevesAppel { get; } = new();

    public bool AucunEleveAppel => ElevesAppel.Count == 0;
    public int NombreAbsents => ElevesAppel.Count(e => e.EstAbsent);
    public string ResumeAppel => AucunEleveAppel
        ? "Aucun élève dans cette classe."
        : $"{ElevesAppel.Count} élève(s), {NombreAbsents} absent(s) à enregistrer.";

    // Absences enregistrées
    public ObservableCollection<AbsenceInfo> AbsencesRecentes { get; } = new();

    [ObservableProperty]
    private AbsenceInfo? _absenceSelectionnee;

    // Justification
    [ObservableProperty]
    private bool _afficherPanneauJustification;

    [ObservableProperty]
    private string _motifJustification = string.Empty;

    // Sanctions
    public ObservableCollection<NatureSanctionOptionItem> NaturesSanction { get; } = new();

    [ObservableProperty]
    private NatureSanctionOptionItem? _natureSanctionSelectionnee;

    [ObservableProperty]
    private string _dateSanctionIso = DateTime.Now.ToString("yyyy-MM-dd");

    [ObservableProperty]
    private string _motifSanction = string.Empty;

    public ObservableCollection<AbsenceInfo> AbsentsPourSanction { get; } = new();

    public bool AucunAbsentPourSanction => AbsentsPourSanction.Count == 0;
    public string ResumeAbsentsSanction => AucunAbsentPourSanction
        ? "Aucun élève absent à cette date. Enregistrez d’abord l’appel."
        : $"{AbsentsPourSanction.Count} élève(s) absent(s). Cliquez pour choisir à qui appliquer une sanction.";

    [ObservableProperty]
    private EleveInscrit? _eleveSanctionSelectionne;

    // Liste des sanctions enregistrées
    public ObservableCollection<SanctionInfo> SanctionsRecentes { get; } = new();

    // Messages
    [ObservableProperty]
    private string? _messageSucces;

    [ObservableProperty]
    private string? _messageErreur;

    [ObservableProperty]
    private string? _informationBulletin;

    public bool EstPrincipal => _session?.Utilisateur?.Role == Roles.Principal;
    public bool EstDirection => _session?.Utilisateur?.Role is Roles.Principal or Roles.Promoteur;

    public ObservableCollection<EleveInscrit> ElevesPourSanction { get; } = new();

    [ObservableProperty]
    private string _filtreEleveSanction = string.Empty;

    public VieScolaireViewModel(
        IVieScolaireService vieScolaireService,
        IScolariteService scolariteService)
    {
        _vieScolaireService = vieScolaireService;
        _scolariteService = scolariteService;
    }

    public void Initialiser(SessionUtilisateur session)
    {
        _session = session;
        OnPropertyChanged(nameof(EstPrincipal));
        OnPropertyChanged(nameof(EstDirection));

        ChargerClasses();
        InitialiserNaturesSanctions();
        EffacerMessages();

        if (EstDirection)
            AfficherSanctions();

        if (ClasseSelectionnee != null)
        {
            ChargerAppel();
            ActualiserAbsences();
            ChargerAbsentsPourSanction();
            ChargerElevesPourSanction();
            ActualiserSanctions();
        }
    }

    private void EffacerMessages()
    {
        MessageSucces = null;
        MessageErreur = null;
        InformationBulletin = null;
    }

    private void ChargerClasses()
    {
        Classes.Clear();
        try
        {
            var classes = _scolariteService.ListerClasses().Where(ContexteSession.ClasseVisible);
            foreach (var c in classes)
            {
                Classes.Add(new ClasseOptionItem(c.Id, c.Libelle));
            }

            if (Classes.Count > 0 && ClasseSelectionnee == null)
            {
                ClasseSelectionnee = Classes[0];
            }
        }
        catch (Exception ex)
        {
            MessageErreur = $"Erreur lors du chargement des classes : {ex.Message}";
        }
    }

    private void InitialiserNaturesSanctions()
    {
        NaturesSanction.Clear();
        foreach (var (code, libelle, estLourde) in NatureSanction.Toutes)
        {
            // Les sanctions lourdes (exclusion temporaire, conseil de discipline) ne sont proposées qu'au principal
            if (estLourde && !EstDirection)
                continue;

            NaturesSanction.Add(new NatureSanctionOptionItem(code, libelle, estLourde));
        }

        if (NaturesSanction.Count > 0)
        {
            NatureSanctionSelectionnee = NaturesSanction[0];
        }
    }

    partial void OnClasseSelectionneeChanged(ClasseOptionItem? value)
    {
        if (value != null && _session != null)
        {
            ChargerAppel();
            ActualiserAbsences();
            ChargerAbsentsPourSanction();
            ChargerElevesPourSanction();
            ActualiserSanctions();
        }
    }

    partial void OnDateAppelIsoChanged(string value)
    {
        if (ClasseSelectionnee != null && _session != null)
        {
            ChargerAppel();
            ActualiserAbsences();
            ChargerAbsentsPourSanction();
            ChargerElevesPourSanction();
        }
    }

    [RelayCommand]
    public void AfficherAppel()
    {
        OngletActifIndex = 0;
        ChargerAppelInterne(effacerMessages: false);
    }

    [RelayCommand]
    public void AfficherAbsences()
    {
        OngletActifIndex = 1;
        ActualiserAbsences();
    }

    [RelayCommand]
    public void AfficherSanctions()
    {
        OngletActifIndex = 2;
        ChargerAbsentsPourSanction();
        ChargerElevesPourSanction();
        ActualiserSanctions();
    }

    partial void OnFiltreEleveSanctionChanged(string value) => ChargerElevesPourSanction();

    [RelayCommand]
    public void ChoisirElevePourSanction(EleveInscrit? eleve)
    {
        EleveSanctionSelectionne = eleve;
    }

    private void ChargerElevesPourSanction()
    {
        ElevesPourSanction.Clear();
        if (ClasseSelectionnee is null)
            return;

        try
        {
            var terme = (FiltreEleveSanction ?? string.Empty).Trim();
            var inscrits = _scolariteService.Rechercher(
                string.IsNullOrWhiteSpace(terme) ? null : terme,
                ClasseSelectionnee.Id);
            foreach (var e in inscrits)
                ElevesPourSanction.Add(e);

            if (EleveSanctionSelectionne is null && ElevesPourSanction.Count > 0 && EstDirection)
                EleveSanctionSelectionne = ElevesPourSanction[0];
        }
        catch (Exception ex)
        {
            MessageErreur = $"Impossible de charger les élèves : {ex.Message}";
        }
    }

    [RelayCommand]
    public void ChargerAppel()
    {
        ChargerAppelInterne(effacerMessages: true);
    }

    private void ChargerAppelInterne(bool effacerMessages)
    {
        if (effacerMessages)
            EffacerMessages();

        ElevesAppel.Clear();
        ActualiserResumeAppel();

        if (ClasseSelectionnee == null)
            return;

        try
        {
            var inscrits = _scolariteService.Rechercher(classeId: ClasseSelectionnee.Id);
            // Vérifier s'il y a des absences déjà enregistrées ce jour-là
            var absencesDuJour = _vieScolaireService.ListerAbsences(
                ClasseSelectionnee.Id,
                DateAppelIso,
                DateAppelIso)
                .ToDictionary(a => a.InscriptionId);

            foreach (var el in inscrits.OrderBy(e => e.Nom).ThenBy(e => e.Prenoms))
            {
                var estAbsent = absencesDuJour.ContainsKey(el.InscriptionId);
                ElevesAppel.Add(new EleveAppelItem(el.InscriptionId, el.Matricule, el.NomComplet, estAbsent)
                {
                    SurChangement = ActualiserResumeAppel
                });
            }

            ActualiserResumeAppel();
        }
        catch (Exception ex)
        {
            MessageErreur = $"Impossible de charger la liste d'élèves : {ex.Message}";
        }
    }

    private void ActualiserResumeAppel()
    {
        OnPropertyChanged(nameof(AucunEleveAppel));
        OnPropertyChanged(nameof(NombreAbsents));
        OnPropertyChanged(nameof(ResumeAppel));
    }

    [RelayCommand]
    public void BasculerEleveAbsent(EleveAppelItem? item)
    {
        if (item == null) return;
        item.BasculerPresence();
        OnPropertyChanged(nameof(NombreAbsents));
        OnPropertyChanged(nameof(ResumeAppel));
    }

    [RelayCommand]
    public void MarquerTousPresents()
    {
        foreach (var e in ElevesAppel)
        {
            e.EstAbsent = false;
        }
        OnPropertyChanged(nameof(NombreAbsents));
        OnPropertyChanged(nameof(ResumeAppel));
    }

    [RelayCommand]
    public void EnregistrerAppel()
    {
        EffacerMessages();

        if (ClasseSelectionnee == null)
        {
            MessageErreur = "Veuillez choisir une classe.";
            return;
        }

        if (string.IsNullOrWhiteSpace(DateAppelIso) || !DateOnly.TryParse(DateAppelIso, out _))
        {
            MessageErreur = "La date d'appel est invalide.";
            return;
        }

        try
        {
            var absents = ElevesAppel.Where(e => e.EstAbsent).Select(e => e.InscriptionId).ToList();

            _vieScolaireService.EnregistrerAppel(
                ClasseSelectionnee.Id,
                DateAppelIso,
                absents,
                _session);

            MessageSucces = $"Appel du {DateAppelIso} enregistré avec succès ({absents.Count} absent(s)).";
            ActualiserAbsences();
            ChargerAbsentsPourSanction();
        }
        catch (Exception ex)
        {
            MessageErreur = $"Erreur lors de l'enregistrement de l'appel : {ex.Message}";
        }
    }

    [RelayCommand]
    public void ActualiserAbsences()
    {
        AbsencesRecentes.Clear();
        if (ClasseSelectionnee == null)
            return;

        try
        {
            var liste = _vieScolaireService.ListerAbsences(ClasseSelectionnee.Id);
            foreach (var a in liste)
            {
                AbsencesRecentes.Add(a);
            }
        }
        catch (Exception ex)
        {
            MessageErreur = $"Erreur de chargement des absences : {ex.Message}";
        }
    }

    [RelayCommand]
    public void OuvrirJustification(AbsenceInfo? absence)
    {
        if (absence == null) return;
        AbsenceSelectionnee = absence;
        MotifJustification = absence.Motif ?? string.Empty;
        AfficherPanneauJustification = true;
        EffacerMessages();
    }

    [RelayCommand]
    public void FermerJustification()
    {
        AfficherPanneauJustification = false;
        AbsenceSelectionnee = null;
        MotifJustification = string.Empty;
    }

    [RelayCommand]
    public void ValiderJustification()
    {
        EffacerMessages();

        if (AbsenceSelectionnee == null)
        {
            MessageErreur = "Aucune absence sélectionnée.";
            return;
        }

        if (string.IsNullOrWhiteSpace(MotifJustification))
        {
            MessageErreur = "Le motif est obligatoire pour justifier l'absence.";
            return;
        }

        try
        {
            _vieScolaireService.JustifierAbsence(
                AbsenceSelectionnee.Id,
                MotifJustification.Trim(),
                _session);

            MessageSucces = $"Absence du {AbsenceSelectionnee.DateAbsence} justifiée.";
            InformationBulletin = "Pensez à rééditer le bulletin de la séquence en cours si nécessaire.";

            FermerJustification();
            ActualiserAbsences();
            ChargerAppelInterne(false);
        }
        catch (Exception ex)
        {
            MessageErreur = $"Erreur lors de la justification : {ex.Message}";
        }
    }

    // -------------------------------------------------------------------------
    // Sanctions
    // -------------------------------------------------------------------------

    public void ChargerAbsentsPourSanction()
    {
        AbsentsPourSanction.Clear();
        if (ClasseSelectionnee == null || string.IsNullOrWhiteSpace(DateAppelIso))
        {
            ActualiserResumeAbsents();
            return;
        }

        try
        {
            var liste = _vieScolaireService.ListerAbsences(
                ClasseSelectionnee.Id,
                DateAppelIso,
                DateAppelIso);

            foreach (var a in liste.OrderBy(x => x.NomEleve))
                AbsentsPourSanction.Add(a);

            if (AbsentsPourSanction.Count == 1)
            {
                ChoisirAbsentPourSanction(AbsentsPourSanction[0]);
            }
            else if (EleveSanctionSelectionne is not null
                     && AbsentsPourSanction.All(a => a.InscriptionId != EleveSanctionSelectionne.InscriptionId))
            {
                EleveSanctionSelectionne = null;
            }
        }
        catch (Exception ex)
        {
            MessageErreur = $"Impossible de charger les absents : {ex.Message}";
        }

        ActualiserResumeAbsents();
    }

    private void ActualiserResumeAbsents()
    {
        OnPropertyChanged(nameof(AucunAbsentPourSanction));
        OnPropertyChanged(nameof(ResumeAbsentsSanction));
    }

    [RelayCommand]
    public void ChoisirAbsentPourSanction(AbsenceInfo? absence)
    {
        if (absence == null || ClasseSelectionnee == null) return;

        try
        {
            var inscrits = _scolariteService.Rechercher(classeId: ClasseSelectionnee.Id);
            EleveSanctionSelectionne = inscrits.FirstOrDefault(e => e.InscriptionId == absence.InscriptionId);
            if (!string.IsNullOrWhiteSpace(absence.DateAbsence))
                DateSanctionIso = absence.DateAbsence;
        }
        catch (Exception ex)
        {
            MessageErreur = $"Impossible de sélectionner l’élève : {ex.Message}";
        }
    }

    [RelayCommand]
    public void EnregistrerSanction()
    {
        EffacerMessages();

        if (EleveSanctionSelectionne == null)
        {
            MessageErreur = "Veuillez sélectionner l'élève à sanctionner.";
            return;
        }

        if (NatureSanctionSelectionnee == null)
        {
            MessageErreur = "Veuillez choisir la nature de la sanction.";
            return;
        }

        if (string.IsNullOrWhiteSpace(DateSanctionIso) || !DateOnly.TryParse(DateSanctionIso, out _))
        {
            MessageErreur = "La date de sanction est invalide.";
            return;
        }

        if (string.IsNullOrWhiteSpace(MotifSanction))
        {
            MessageErreur = "Le motif est obligatoire pour toute sanction.";
            return;
        }

        try
        {
            _vieScolaireService.EnregistrerSanction(
                EleveSanctionSelectionne.InscriptionId,
                DateSanctionIso,
                NatureSanctionSelectionnee.Code,
                MotifSanction.Trim(),
                _session);

            MessageSucces = $"Sanction ({NatureSanctionSelectionnee.Libelle}) enregistrée pour {EleveSanctionSelectionne.NomComplet}.";
            MotifSanction = string.Empty;

            ActualiserSanctions();
        }
        catch (Exception ex)
        {
            MessageErreur = $"Erreur d'enregistrement de la sanction : {ex.Message}";
        }
    }

    [RelayCommand]
    public void ActualiserSanctions()
    {
        SanctionsRecentes.Clear();
        try
        {
            var liste = _vieScolaireService.ListerSanctions(ClasseSelectionnee?.Id);
            foreach (var s in liste)
            {
                SanctionsRecentes.Add(s);
            }
        }
        catch (Exception ex)
        {
            MessageErreur = $"Erreur lors de la récupération des sanctions : {ex.Message}";
        }
    }
}
