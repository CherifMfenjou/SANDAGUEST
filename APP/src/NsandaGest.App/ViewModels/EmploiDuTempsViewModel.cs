using System.Collections.ObjectModel;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Langue;
using NsandaGest.Core.Services;

namespace NsandaGest.App.ViewModels;

public sealed partial class CelluleEdtItem : ObservableObject
{
    public int Jour { get; }
    public string JourLibelle { get; }
    public CreneauHoraire Creneau { get; }
    public bool PeutModifier { get; }

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(EstVide))]
    [NotifyPropertyChangedFor(nameof(AfficherAjouter))]
    [NotifyPropertyChangedFor(nameof(EstOccupee))]
    [NotifyPropertyChangedFor(nameof(MatiereTexte))]
    [NotifyPropertyChangedFor(nameof(EnseignantTexte))]
    [NotifyPropertyChangedFor(nameof(SalleTexte))]
    private SeanceEdtInfo? _seance;

    [ObservableProperty]
    private bool _estSelectionnee;

    public CelluleEdtItem(int jour, CreneauHoraire creneau, SeanceEdtInfo? seance, bool peutModifier)
    {
        Jour = jour;
        JourLibelle = JourSemaine.Libelle(jour);
        Creneau = creneau;
        PeutModifier = peutModifier;
        _seance = seance;
    }

    public bool EstPause => Creneau.EstPause;
    public bool EstVide => !EstPause && Seance is null;
    public bool AfficherAjouter => EstVide && PeutModifier;
    public bool EstOccupee => Seance is not null;
    public string MatiereTexte => Seance?.MatiereLibelle ?? string.Empty;
    public string EnseignantTexte => Seance?.AgentNomComplet ?? string.Empty;
    public string SalleTexte => string.IsNullOrWhiteSpace(Seance?.Salle) ? string.Empty : Seance!.Salle!;
}

public sealed class LigneEdtItem
{
    public CreneauHoraire Creneau { get; }
    public IReadOnlyList<CelluleEdtItem> Cellules { get; }
    public bool EstPause => Creneau.EstPause;
    public string HeureTexte => Creneau.Plage;
    public string LibelleTexte => Creneau.LibelleCourant;
    public string PauseTexte => $"{Creneau.LibelleCourant}  ·  {Creneau.Plage}";
    public double HauteurLigne => EstPause ? 38 : 84;

    public LigneEdtItem(CreneauHoraire creneau, IReadOnlyList<CelluleEdtItem> cellules)
    {
        Creneau = creneau;
        Cellules = cellules;
    }
}

public partial class EmploiDuTempsViewModel : ViewModelBase
{
    private readonly IEmploiDuTempsService _edtService;
    private readonly IScolariteService _scolariteService;
    private readonly IPaieService? _paieService;
    private readonly IImpressionService? _impressionService;
    private SessionUtilisateur? _session;
    private bool _chargementEnCours;

    public Func<string, Task<string?>>? DialogueSauvegardeFichier { get; set; }

    public ObservableCollection<ClasseInfo> Classes { get; } = new();
    public ObservableCollection<LigneEdtItem> Lignes { get; } = new();
    public ObservableCollection<AffectationInfo> Affectations { get; } = new();

    [ObservableProperty]
    private ClasseInfo? _classeSelectionnee;

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(PanneauOuvert))]
    [NotifyPropertyChangedFor(nameof(TitrePanneau))]
    [NotifyPropertyChangedFor(nameof(PeutRetirer))]
    private CelluleEdtItem? _celluleSelectionnee;

    [ObservableProperty]
    private AffectationInfo? _affectationChoisie;

    [ObservableProperty]
    private string _salleSaisie = string.Empty;

    [ObservableProperty]
    private bool _peutModifier;

    [ObservableProperty]
    private bool _estPorteeRestreinte;

    [ObservableProperty]
    private string _messageStatut = string.Empty;

    [ObservableProperty]
    private bool _estSucces;

    [ObservableProperty]
    private bool _estEchec;

    [ObservableProperty]
    private string _messagePortee = string.Empty;

    public bool PanneauOuvert => PeutModifier && CelluleSelectionnee is { EstPause: false };
    public bool PeutRetirer => CelluleSelectionnee?.Seance is not null;
    public bool AucuneClasse => Classes.Count == 0;
    public bool AucuneLigne => Lignes.Count == 0;
    public bool AucuneAffectation => Affectations.Count == 0;
    public string TitrePanneau => CelluleSelectionnee is null
        ? string.Empty
        : $"{CelluleSelectionnee.JourLibelle} · {CelluleSelectionnee.Creneau.Plage}";

    public string ConsigneTexte => PeutModifier
        ? LangueUi.T("edt.consigne")
        : LangueUi.T("edt.lecture");

    public EmploiDuTempsViewModel(
        IEmploiDuTempsService edtService,
        IScolariteService scolariteService,
        IPaieService? paieService = null,
        IImpressionService? impressionService = null)
    {
        _edtService = edtService;
        _scolariteService = scolariteService;
        _paieService = paieService;
        _impressionService = impressionService;
    }

    public void Charger(SessionUtilisateur session)
    {
        _session = session;
        EffacerStatut();
        _chargementEnCours = true;

        PeutModifier = session.Utilisateur.Role is Roles.Principal or Roles.Censeur;
        EstPorteeRestreinte = session.Utilisateur.Role == Roles.Enseignant;
        OnPropertyChanged(nameof(ConsigneTexte));

        var classes = _scolariteService.ListerClasses().Where(ContexteSession.ClasseVisible).ToList();
        if (EstPorteeRestreinte && _paieService is not null)
        {
            var ids = _paieService
                .ListerAffectationsEnseignant(session.Utilisateur.Id, session.Utilisateur.NomComplet)
                .Select(a => a.ClasseId)
                .ToHashSet();
            classes = classes.Where(c => ids.Contains(c.Id)).ToList();
        }

        MessagePortee = EstPorteeRestreinte && classes.Count == 0
            ? LangueUi.T("edt.portee.vide")
            : EstPorteeRestreinte
                ? LangueUi.T("edt.portee")
                : string.Empty;

        Classes.Clear();
        foreach (var classe in classes)
            Classes.Add(classe);

        ClasseSelectionnee = Classes.FirstOrDefault();
        _chargementEnCours = false;
        OnPropertyChanged(nameof(AucuneClasse));
        RechargerGrille();
    }

    partial void OnClasseSelectionneeChanged(ClasseInfo? value)
    {
        if (_chargementEnCours) return;
        RechargerGrille();
    }

    private void RechargerGrille()
    {
        Lignes.Clear();
        CelluleSelectionnee = null;
        Affectations.Clear();
        AffectationChoisie = null;
        SalleSaisie = string.Empty;

        if (ClasseSelectionnee is null)
            return;

        try
        {
            _edtService.AssurerCreneauxParDefaut();
            var grille = _edtService.ObtenirGrille(ClasseSelectionnee.Id);
            foreach (var aff in _edtService.ListerAffectationsClasse(ClasseSelectionnee.Id))
                Affectations.Add(aff);

            foreach (var creneau in grille.Creneaux)
            {
                var cellules = new List<CelluleEdtItem>(5);
                for (var jour = 1; jour <= 5; jour++)
                {
                    var seance = grille.Seances.FirstOrDefault(s => s.Jour == jour && s.CreneauId == creneau.Id);
                    cellules.Add(new CelluleEdtItem(jour, creneau, seance, PeutModifier));
                }
                Lignes.Add(new LigneEdtItem(creneau, cellules));
            }
            OnPropertyChanged(nameof(AucuneLigne));
            OnPropertyChanged(nameof(AucuneAffectation));
        }
        catch (Exception ex)
        {
            SignalerErreur(ex.Message);
        }
    }

    [RelayCommand]
    private void SelectionnerCellule(CelluleEdtItem? cellule)
    {
        if (cellule is null || cellule.EstPause)
            return;

        foreach (var ligne in Lignes)
        {
            foreach (var c in ligne.Cellules)
                c.EstSelectionnee = ReferenceEquals(c, cellule);
        }

        CelluleSelectionnee = cellule;
        AffectationChoisie = cellule.Seance is null
            ? Affectations.FirstOrDefault()
            : Affectations.FirstOrDefault(a => a.Id == cellule.Seance.AffectationId)
              ?? Affectations.FirstOrDefault();
        SalleSaisie = cellule.Seance?.Salle ?? string.Empty;
        OnPropertyChanged(nameof(PanneauOuvert));
        OnPropertyChanged(nameof(TitrePanneau));
        OnPropertyChanged(nameof(PeutRetirer));
        EffacerStatut();
    }

    [RelayCommand]
    private void FermerPanneau()
    {
        if (CelluleSelectionnee is not null)
            CelluleSelectionnee.EstSelectionnee = false;
        CelluleSelectionnee = null;
    }

    [RelayCommand]
    private void EnregistrerSeance()
    {
        if (_session is null || CelluleSelectionnee is null || ClasseSelectionnee is null)
            return;
        if (AffectationChoisie is null)
        {
            SignalerErreur(LangueUi.T("edt.erreur.cours"));
            return;
        }

        try
        {
            _edtService.PlacerSeance(
                ClasseSelectionnee.Id,
                CelluleSelectionnee.Jour,
                CelluleSelectionnee.Creneau.Id,
                AffectationChoisie.Id,
                SalleSaisie,
                _session);
            var jour = CelluleSelectionnee.Jour;
            var creneauId = CelluleSelectionnee.Creneau.Id;
            RechargerGrille();
            var cellule = Lignes
                .SelectMany(l => l.Cellules)
                .FirstOrDefault(c => c.Jour == jour && c.Creneau.Id == creneauId);
            SelectionnerCellule(cellule);
            SignalerSucces(LangueUi.T("edt.place"));
        }
        catch (InvariantException ex)
        {
            SignalerErreur(ex.Message);
        }
        catch (Exception ex)
        {
            SignalerErreur(ex.Message);
        }
    }

    [RelayCommand]
    private void RetirerSeance()
    {
        if (_session is null || CelluleSelectionnee?.Seance is null)
            return;

        try
        {
            _edtService.RetirerSeance(CelluleSelectionnee.Seance.Id, _session);
            RechargerGrille();
            SignalerSucces(LangueUi.T("edt.retire"));
        }
        catch (InvariantException ex)
        {
            SignalerErreur(ex.Message);
        }
        catch (Exception ex)
        {
            SignalerErreur(ex.Message);
        }
    }

    [RelayCommand]
    private void Imprimer()
    {
        if (ClasseSelectionnee is null || _impressionService is null)
        {
            SignalerErreur(LangueUi.T("edt.erreur.impression"));
            return;
        }

        try
        {
            var grille = _edtService.ObtenirGrille(ClasseSelectionnee.Id);
            var chemin = _impressionService.ImprimerEmploiDuTemps(grille);
            OuvrirPdf(chemin);
            SignalerSucces(string.Format(LangueUi.T("edt.edite"), chemin));
        }
        catch (Exception ex)
        {
            SignalerErreur(ex.Message);
        }
    }

    [RelayCommand]
    private async Task Telecharger()
    {
        if (ClasseSelectionnee is null || _impressionService is null)
        {
            SignalerErreur(LangueUi.T("edt.erreur.impression"));
            return;
        }

        try
        {
            var grille = _edtService.ObtenirGrille(ClasseSelectionnee.Id);
            var pdf = _impressionService.EmploiDuTempsPdf(grille);
            var nom = $"emploi_du_temps_{ClasseSelectionnee.Libelle}.pdf";
            foreach (var c in Path.GetInvalidFileNameChars())
                nom = nom.Replace(c, '_');

            string? destination = null;
            if (DialogueSauvegardeFichier is not null)
                destination = await DialogueSauvegardeFichier(nom);
            if (string.IsNullOrWhiteSpace(destination))
                return;
            if (!destination.EndsWith(".pdf", StringComparison.OrdinalIgnoreCase))
                destination += ".pdf";

            await File.WriteAllBytesAsync(destination, pdf);
            SignalerSucces(string.Format(LangueUi.T("edt.edite"), destination));
        }
        catch (Exception ex)
        {
            SignalerErreur(ex.Message);
        }
    }

    private static void OuvrirPdf(string? chemin)
    {
        if (string.IsNullOrWhiteSpace(chemin) || !File.Exists(chemin))
            return;
        try
        {
            System.Diagnostics.Process.Start(new System.Diagnostics.ProcessStartInfo
            {
                FileName = chemin,
                UseShellExecute = true
            });
        }
        catch
        {
            // Le fichier reste consultable depuis le dossier local
        }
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

    private void EffacerStatut()
    {
        MessageStatut = string.Empty;
        EstSucces = false;
        EstEchec = false;
    }
}
