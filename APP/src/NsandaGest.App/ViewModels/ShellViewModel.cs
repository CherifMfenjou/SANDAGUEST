using System.Collections.ObjectModel;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Langue;
using NsandaGest.Core.Services;

namespace NsandaGest.App.ViewModels;

public sealed class ItemMenuViewModel : ObservableObject
{
    public string Cle { get; }
    public string Libelle { get; }
    public string Icone { get; }
    public IRelayCommand ActionCommande { get; }
    public bool EstEnTete { get; }

    private bool _estSelectionne;
    public bool EstSelectionne
    {
        get => _estSelectionne;
        set => SetProperty(ref _estSelectionne, value);
    }

    public ItemMenuViewModel(string libelle, Action action, string? icone = null, string? cle = null)
    {
        Libelle = libelle;
        Cle = cle ?? libelle;
        Icone = icone ?? IconePour(Cle);
        ActionCommande = new RelayCommand(action);
        EstEnTete = false;
    }

    private ItemMenuViewModel(string libelle)
    {
        Libelle = libelle;
        Cle = libelle;
        Icone = string.Empty;
        ActionCommande = new RelayCommand(static () => { });
        EstEnTete = true;
    }

    public static ItemMenuViewModel Section(string libelle) => new(libelle);

    public static string IconePour(string libelle) => libelle switch
    {
        "Tableau de bord" => "M10,20V14H14V20H19V12H22L12,3L2,12H5V20H10Z",
        "Inscriptions" => "M16 17V19H2V17S2 13 9 13 16 17 16 17M12.5 7.5A3.5 3.5 0 1 0 9 11A3.5 3.5 0 0 0 12.5 7.5M15.94 13A5.32 5.32 0 0 1 18 17V19H22V17S22 13.37 15.94 13M15 4A3.39 3.39 0 0 0 13.07 4.59A5 5 0 0 1 13.07 10.41A3.39 3.39 0 0 0 15 11A3.5 3.5 0 0 0 15 4Z",
        "Caisse" => "M5,6H19A2,2 0 0,1 21,8V16A2,2 0 0,1 19,18H5A2,2 0 0,1 3,16V8A2,2 0 0,1 5,6M12,9A3,3 0 0,0 9,12A3,3 0 0,0 12,15A3,3 0 0,0 15,12A3,3 0 0,0 12,9Z",
        "Encaissements et reçus" => "M5,6H19A2,2 0 0,1 21,8V16A2,2 0 0,1 19,18H5A2,2 0 0,1 3,16V8A2,2 0 0,1 5,6M12,9A3,3 0 0,0 9,12A3,3 0 0,0 12,15A3,3 0 0,0 15,12A3,3 0 0,0 12,9Z",
        "Notes et bulletins" => "M19,3H14.82C14.4,1.84 13.3,1 12,1C10.7,1 9.6,1.84 9.18,3H5A2,2 0 0,0 3,5V19A2,2 0 0,0 5,21H19A2,2 0 0,0 21,19V5A2,2 0 0,0 19,3M12,3A1,1 0 0,1 13,4A1,1 0 0,1 12,5A1,1 0 0,1 11,4A1,1 0 0,1 12,3M17,9H7V7H17M17,13H7V11H17M14,17H7V15H14Z",
        "Emploi du temps" => "M19,19H5V8H19M16,1V3H8V1H6V3H5C3.89,3 3,3.89 3,5V19A2,2 0 0,0 5,21H19A2,2 0 0,0 21,19V5C21,3.89 20.1,3 19,3H18V1M17,12H12V17H17V12Z",
        "Assiduité et discipline" => "M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2M10,17L5,12L6.41,10.59L10,14.17L17.59,6.58L19,8L10,17Z",
        "Heures et paie" => "M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2M16.2,16.2L11,13V7H12.5V12.2L17,14.9L16.2,16.2Z",
        "Comptes utilisateurs" => "M12,4A4,4 0 0,1 16,8A4,4 0 0,1 12,12A4,4 0 0,1 8,8A4,4 0 0,1 12,4M12,14C16.42,14 20,15.79 20,18V20H4V18C4,15.79 7.58,14 12,14Z",
        "Sauvegarde des données" => "M15,9H5V5H15M12,19A3,3 0 0,1 9,16A3,3 0 0,1 12,13A3,3 0 0,1 15,16A3,3 0 0,1 12,19M17,3H5C3.89,3 3,3.9 3,5V19A2,2 0 0,0 5,21H19A2,2 0 0,0 21,19V7L17,3Z",
        "Transport" => "M18,18.5A1.5 1.5 0 0,1 16.5,17A1.5 1.5 0 0,1 18,15.5A1.5 1.5 0 0,1 19.5,17A1.5 1.5 0 0,1 18,18.5M6,18.5A1.5 1.5 0 0,1 4.5,17A1.5 1.5 0 0,1 6,15.5A1.5 1.5 0 0,1 7.5,17A1.5 1.5 0 0,1 6,18.5M20,8L18,4H8L6,8H4A2,2 0 0,0 2,10V17H4A3,3 0 0,0 7,20A3,3 0 0,0 10,17H14A3,3 0 0,0 17,20A3,3 0 0,0 20,17H22V10A2,2 0 0,0 20,8Z",
        "Cartes d'identité" => "M2,3H22V21H2V3M4,5V19H20V5H4M6,7H18V9H6V7M6,11H14V13H6V11M6,15H12V17H6V15Z",
        "Paramétrage" => "M12,15.5A3.5,3.5 0 0,1 8.5,12A3.5,3.5 0 0,1 12,8.5A3.5,3.5 0 0,1 15.5,12A3.5,3.5 0 0,1 12,15.5M19.43,12.97C19.47,12.65 19.5,12.33 19.5,12C19.5,11.67 19.47,11.34 19.43,11L21.54,9.37L19.54,5.91L17.15,6.96C16.61,6.54 16.02,6.18 15.38,5.91L15,3.36H9L8.62,5.91C7.98,6.18 7.39,6.54 6.85,6.96L4.46,5.91L2.46,9.37L4.57,11C4.53,11.34 4.5,11.67 4.5,12C4.5,12.33 4.53,12.65 4.57,12.97L2.46,14.63L4.46,18.09L6.85,17.04C7.39,17.46 7.98,17.82 8.62,18.09L9,20.64H15L15.38,18.09C16.02,17.82 16.61,17.46 17.15,17.04L19.54,18.09L21.54,14.63L19.43,12.97Z",
        _ => "M12,2A10,10 0 0,1 22,12A10,10 0 0,1 12,22A10,10 0 0,1 2,12A10,10 0 0,1 12,2Z"
    };
}

public partial class ShellViewModel : ViewModelBase
{
    private readonly Action _surDeconnexion;
    private readonly Action _surQuitter;
    private readonly ISynchroService? _synchroService;
    private static System.Diagnostics.Process? _processPortail;
    private SessionUtilisateur _session = null!;

    public TableauDeBordViewModel TableauDeBordVm { get; }
    public SauvegardeViewModel SauvegardeVm { get; }
    public UtilisateursViewModel UtilisateursVm { get; }
    public ScolariteViewModel ScolariteVm { get; }
    public CaisseViewModel CaisseVm { get; }
    public NotesViewModel NotesVm { get; }
    public PaieViewModel PaieVm { get; }
    public VieScolaireViewModel VieScolaireVm { get; }
    public EmploiDuTempsViewModel EmploiDuTempsVm { get; }
    public TransportViewModel? TransportVm { get; }
    public CartesIdentiteViewModel? CartesIdentiteVm { get; }
    public ParametrageViewModel? ParametrageVm { get; }

    [ObservableProperty]
    private ViewModelBase _vueCourante;

    [ObservableProperty]
    private string _titrePageCourante = "Tableau de bord";

    [ObservableProperty]
    private string _sousTitrePage = "Pilotage de l'établissement";

    [ObservableProperty]
    private string _deviseEtablissement = "Excellence - Discipline - Reussite";

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(Initiales))]
    private string _nomUtilisateur = string.Empty;

    public string Initiales
    {
        get
        {
            var parties = NomUtilisateur.Split(' ', StringSplitOptions.RemoveEmptyEntries);
            if (parties.Length == 0) return "N";
            if (parties.Length == 1) return char.ToUpperInvariant(parties[0][0]).ToString();
            return string.Concat(
                char.ToUpperInvariant(parties[0][0]),
                char.ToUpperInvariant(parties[^1][0]));
        }
    }

    [ObservableProperty]
    private string _libelleRole = string.Empty;

    [ObservableProperty]
    private string _sigleEtablissement = string.Empty;

    [ObservableProperty]
    private string _denominationEtablissement = string.Empty;

    [ObservableProperty]
    private string _codeAnneeScolaire = string.Empty;

    [ObservableProperty]
    private bool _peutSynchroniser;

    [ObservableProperty]
    private string _texteDerniereSynchro = "Aucune copie publiée";

    [ObservableProperty]
    private string? _messageSynchro;

    [ObservableProperty]
    private bool _estSuccesSynchro;

    [ObservableProperty]
    private bool _estSynchroEnCours;

    public string AnneeScolaireTexte => string.IsNullOrWhiteSpace(CodeAnneeScolaire)
        ? (LangueUi.EstAnglais ? "Current year" : "Année en cours")
        : $"{LangueUi.T("shell.annee")} {CodeAnneeScolaire}";

    public string LibelleContexte => ContexteSession.Courant?.Libelle(LangueUi.Code) ?? string.Empty;

    public string LibelleDeconnexion => LangueUi.T("shell.deconnexion");
    public string LibelleFermer => LangueUi.T("shell.fermer");
    public string LibellePublier => LangueUi.T("shell.publier");
    public string LibellePortail => LangueUi.T("shell.portail");
    public string LibelleLangueBouton => LangueUi.EstAnglais ? "FR" : "EN";
    public bool AfficherBasculeLangue => false;

    public ObservableCollection<ItemMenuViewModel> MenuItems { get; } = new();

    public ShellViewModel(
        TableauDeBordViewModel tableauDeBordVm,
        SauvegardeViewModel sauvegardeVm,
        UtilisateursViewModel utilisateursVm,
        ScolariteViewModel scolariteVm,
        CaisseViewModel caisseVm,
        NotesViewModel notesVm,
        PaieViewModel paieVm,
        VieScolaireViewModel vieScolaireVm,
        EmploiDuTempsViewModel emploiDuTempsVm,
        IEtablissementService etablissementService,
        Action surDeconnexion,
        Action surQuitter,
        ISynchroService? synchroService = null,
        TransportViewModel? transportVm = null,
        CartesIdentiteViewModel? cartesIdentiteVm = null,
        ParametrageViewModel? parametrageVm = null)
    {
        TableauDeBordVm = tableauDeBordVm;
        SauvegardeVm = sauvegardeVm;
        UtilisateursVm = utilisateursVm;
        ScolariteVm = scolariteVm;
        CaisseVm = caisseVm;
        NotesVm = notesVm;
        PaieVm = paieVm;
        VieScolaireVm = vieScolaireVm;
        EmploiDuTempsVm = emploiDuTempsVm;
        TransportVm = transportVm;
        CartesIdentiteVm = cartesIdentiteVm;
        ParametrageVm = parametrageVm;
        LangueUi.Changee += SurLangueChangee;
        _vueCourante = tableauDeBordVm;
        _surDeconnexion = surDeconnexion;
        _surQuitter = surQuitter;
        _synchroService = synchroService;

        try
        {
            var etb = etablissementService.ObtenirEtablissement();
            SigleEtablissement = etb.Sigle;
            DenominationEtablissement = etb.Denomination;
            DeviseEtablissement = string.IsNullOrWhiteSpace(etb.Devise)
                ? "Excellence - Discipline - Reussite"
                : etb.Devise.Replace('–', '-').Replace(" - ", " - ");

            var annee = etablissementService.ObtenirAnneeEnCours();
            CodeAnneeScolaire = annee.Code;
            OnPropertyChanged(nameof(AnneeScolaireTexte));
        }
        catch
        {
            SigleEtablissement = "CPB NSANDAMOUN";
            DenominationEtablissement = "COLLÈGE POLYVALENT BILINGUE NSANDAMOUN";
            DeviseEtablissement = "Excellence - Discipline - Reussite";
            CodeAnneeScolaire = "2026-2027";
        }
    }

    public void Initialiser(SessionUtilisateur session)
    {
        _session = session;
        NomUtilisateur = session.Utilisateur.NomComplet;
        LibelleRole = Roles.Libelle(session.Utilisateur.Role, LangueUi.Code);
        PeutSynchroniser = session.Utilisateur.Role is Roles.Promoteur or Roles.Principal or Roles.DirecteurPrimaire;
        OnPropertyChanged(nameof(LibelleContexte));
        ActualiserEtatSynchro();

        TableauDeBordVm.NaviguerVers = NaviguerDepuisAccueil;
        TableauDeBordVm.Charger(session.Utilisateur);
        ConstruireMenu(session.Utilisateur.Role);
        OuvrirPageAccueil(session.Utilisateur.Role);
    }

    private void OuvrirPageAccueil(string role)
    {
        if (role is Roles.Enseignant or Roles.DirecteurMaternelle or Roles.ResponsableMaternelle)
            BasculerVersNotes();
        else if (role == Roles.SurvGen)
            BasculerVersVieScolaire();
        else if (role == Roles.Econome)
            BasculerVersCaisse();
        else
            BasculerVersTableauDeBord();
    }

    private void NaviguerDepuisAccueil(string cible)
    {
        switch (cible)
        {
            case "inscriptions": BasculerVersInscriptions(); break;
            case "caisse": BasculerVersCaisse(); break;
            case "notes": BasculerVersNotes(); break;
            case "paie": BasculerVersPaie(); break;
            case "viescolaire": BasculerVersVieScolaire(); break;
            case "edt": BasculerVersEmploiDuTemps(); break;
            case "utilisateurs": BasculerVersUtilisateurs(); break;
            case "sauvegarde": BasculerVersSauvegarde(); break;
            case "portail": OuvrirPortail(); break;
            case "transport": BasculerVersTransport(); break;
            case "cartes": BasculerVersCartesIdentite(); break;
            case "parametrage": BasculerVersParametrage(); break;
        }
    }

    private void SurLangueChangee()
    {
        OnPropertyChanged(nameof(AnneeScolaireTexte));
        OnPropertyChanged(nameof(LibelleDeconnexion));
        OnPropertyChanged(nameof(LibelleFermer));
        OnPropertyChanged(nameof(LibellePublier));
        OnPropertyChanged(nameof(LibellePortail));
        OnPropertyChanged(nameof(LibelleLangueBouton));
        OnPropertyChanged(nameof(LibelleContexte));
        if (_session is not null)
        {
            LibelleRole = Roles.Libelle(_session.Utilisateur.Role, LangueUi.Code);
            ConstruireMenu(_session.Utilisateur.Role);
            if (VueCourante == TransportVm) BasculerVersTransport();
            else if (VueCourante == ScolariteVm) BasculerVersInscriptions();
            else if (VueCourante == NotesVm) BasculerVersNotes();
            else if (VueCourante == CaisseVm) BasculerVersCaisse();
            else if (VueCourante == SauvegardeVm) BasculerVersSauvegarde();
            else if (VueCourante == EmploiDuTempsVm) BasculerVersEmploiDuTemps();
            else if (VueCourante == VieScolaireVm) BasculerVersVieScolaire();
            else if (VueCourante == PaieVm) BasculerVersPaie();
            else if (VueCourante == UtilisateursVm) BasculerVersUtilisateurs();
            else if (VueCourante == CartesIdentiteVm) BasculerVersCartesIdentite();
            else if (VueCourante == ParametrageVm) BasculerVersParametrage();
            else BasculerVersTableauDeBord();
        }
    }

    [RelayCommand]
    private void BasculerLangue() => LangueUi.Basculer();

    public void ActualiserEtatSynchro()
    {
        if (_synchroService?.DerniereExportation is { } date)
        {
            TexteDerniereSynchro = $"Dernière copie : {date:dd/MM/yyyy à HH:mm}";
        }
        else
        {
            TexteDerniereSynchro = "Aucune copie publiée";
        }
    }


    private void ConstruireMenu(string role)
    {
        MenuItems.Clear();

        AjouterSection(LangueUi.T("menu.pilotage"),
            ("Tableau de bord", LangueUi.T("menu.tdb"), BasculerVersTableauDeBord, role is not Roles.Enseignant && role is not Roles.DirecteurMaternelle && role is not Roles.ResponsableMaternelle));

        AjouterSection(LangueUi.T("menu.eleves"),
            ("Inscriptions", LangueUi.T("menu.inscriptions"), BasculerVersInscriptions, AccesMetier.Inscriptions(role)),
            ("Cartes d'identité", LangueUi.T("menu.cartes"), BasculerVersCartesIdentite, AccesMetier.CartesIdentite(role) && CartesIdentiteVm is not null));

        AjouterSection(LangueUi.T("menu.finances"),
            ("Caisse", LangueUi.T("menu.caisse"), BasculerVersCaisse, AccesMetier.Finances(role)));

        AjouterSection(LangueUi.T("menu.pedagogie"),
            ("Notes et bulletins", LangueUi.T("menu.notes"), BasculerVersNotes, AccesMetier.Notes(role)),
            ("Emploi du temps", LangueUi.T("menu.edt"), BasculerVersEmploiDuTemps, AccesMetier.EmploiDuTemps(role)));

        AjouterSection(LangueUi.T("menu.viescolaire"),
            ("Assiduité et discipline", LangueUi.T("menu.assiduite"), BasculerVersVieScolaire, AccesMetier.VieScolaire(role)),
            ("Transport", LangueUi.T("menu.transport"), BasculerVersTransport, TransportVm is not null && AccesMetier.Transport(role)));

        AjouterSection(LangueUi.T("menu.personnel"),
            ("Heures et paie", LangueUi.T("menu.paie"), BasculerVersPaie, AccesMetier.Paie(role)),
            ("Comptes utilisateurs", LangueUi.T("menu.comptes"), BasculerVersUtilisateurs, AccesMetier.Comptes(role)));

        AjouterSection(LangueUi.T("menu.admin"),
            ("Paramétrage", LangueUi.T("menu.param"), BasculerVersParametrage, AccesMetier.Parametrage(role) && ParametrageVm is not null),
            ("Sauvegarde des données", LangueUi.T("menu.sauvegarde"), BasculerVersSauvegarde, AccesMetier.Sauvegarde(role)));
    }

    private void AjouterSection(string titre, params (string Cle, string Libelle, Action Action, bool Visible)[] items)
    {
        var visibles = items.Where(i => i.Visible).ToArray();
        if (visibles.Length == 0)
            return;

        MenuItems.Add(ItemMenuViewModel.Section(titre));
        foreach (var item in visibles)
            MenuItems.Add(new ItemMenuViewModel(item.Libelle, item.Action, cle: item.Cle));
    }

    public void BasculerVersTableauDeBord()
    {
        MettreAJourSelection("Tableau de bord");
        TitrePageCourante = LangueUi.T("page.tdb");
        SousTitrePage = AnneeScolaireTexte;
        TableauDeBordVm.Charger(_session.Utilisateur);
        VueCourante = TableauDeBordVm;
    }

    public void BasculerVersInscriptions()
    {
        MettreAJourSelection("Inscriptions");
        TitrePageCourante = LangueUi.T("page.insc");
        SousTitrePage = ContexteSession.Courant is { } ctx
            ? $"{ctx.Libelle(LangueUi.Code)}  ·  {ctx.ResumePedagogie(LangueUi.Code)}"
            : LangueUi.T("page.insc.sous");
        ScolariteVm.Charger();
        VueCourante = ScolariteVm;
    }

    public void BasculerVersCaisse()
    {
        MettreAJourSelection("Caisse");
        TitrePageCourante = LangueUi.T("page.caisse");
        SousTitrePage = LangueUi.T("page.caisse.sous");
        CaisseVm.Charger(_session);
        VueCourante = CaisseVm;
    }

    public void BasculerVersNotes()
    {
        MettreAJourSelection("Notes et bulletins");
        TitrePageCourante = LangueUi.T("page.notes");
        SousTitrePage = LangueUi.T("page.notes.sous");
        NotesVm.Charger(_session);
        VueCourante = NotesVm;
    }

    public void BasculerVersPaie()
    {
        MettreAJourSelection("Heures et paie");
        TitrePageCourante = LangueUi.T("page.paie");
        SousTitrePage = LangueUi.T("page.paie.sous");
        PaieVm.Initialiser(_session);
        VueCourante = PaieVm;
    }

    public void BasculerVersVieScolaire()
    {
        MettreAJourSelection("Assiduité et discipline");
        TitrePageCourante = LangueUi.T("page.vie");
        SousTitrePage = LangueUi.T("page.vie.sous");
        VieScolaireVm.Initialiser(_session);
        VueCourante = VieScolaireVm;
    }

    public void BasculerVersEmploiDuTemps()
    {
        MettreAJourSelection("Emploi du temps");
        TitrePageCourante = LangueUi.T("page.edt");
        SousTitrePage = LangueUi.T("page.edt.sous");
        EmploiDuTempsVm.Charger(_session);
        VueCourante = EmploiDuTempsVm;
    }

    public void BasculerVersUtilisateurs()
    {
        MettreAJourSelection("Comptes utilisateurs");
        TitrePageCourante = LangueUi.T("page.users");
        SousTitrePage = LangueUi.T("page.users.sous");
        UtilisateursVm.Charger();
        VueCourante = UtilisateursVm;
    }

    public void BasculerVersSauvegarde()
    {
        MettreAJourSelection("Sauvegarde des données");
        TitrePageCourante = LangueUi.T("page.svg");
        SousTitrePage = LangueUi.T("page.svg.sous");
        SauvegardeVm.DefinirDroitSignataires(_session.Utilisateur.Role is Roles.Principal or Roles.Promoteur);
        SauvegardeVm.Charger();
        VueCourante = SauvegardeVm;
    }

    public void BasculerVersParametrage()
    {
        if (ParametrageVm is null) return;
        MettreAJourSelection("Paramétrage");
        TitrePageCourante = LangueUi.T("page.param");
        SousTitrePage = LangueUi.T("page.param.sous");
        ParametrageVm.Charger(_session);
        VueCourante = ParametrageVm;
    }

    public void BasculerVersCartesIdentite()
    {
        if (CartesIdentiteVm is null) return;
        MettreAJourSelection("Cartes d'identité");
        TitrePageCourante = LangueUi.T("page.cartes");
        SousTitrePage = LangueUi.T("page.cartes.sous");
        CartesIdentiteVm.Charger();
        VueCourante = CartesIdentiteVm;
    }

    public void BasculerVersTransport()
    {
        if (TransportVm is null) return;
        MettreAJourSelection("Transport");
        TitrePageCourante = LangueUi.T("page.transport");
        SousTitrePage = LangueUi.T("page.transport.sous");
        TransportVm.Charger(_session);
        VueCourante = TransportVm;
    }

    private void MettreAJourSelection(string cle)
    {
        foreach (var item in MenuItems)
        {
            item.EstSelectionne = item.Cle == cle || item.Libelle == cle;
        }
    }

    [RelayCommand]
    private void SeDeconnecter()
    {
        ContexteSession.Courant = null;
        _surDeconnexion();
    }

    [RelayCommand]
    private void Quitter()
    {
        _surQuitter();
    }

    [RelayCommand]
    public void Synchroniser()
    {
        if (_synchroService == null) return;
        EstSynchroEnCours = true;
        MessageSynchro = null;
        try
        {
            var chemin = _synchroService.ExporterMiroir();
            bool publie = _synchroService.PublierSiPossible(chemin);
            ActualiserEtatSynchro();
            if (!_synchroService.AUrlDistante)
            {
                MessageSynchro = "Copie enregistrée sur cet ordinateur.";
                EstSuccesSynchro = true;
            }
            else if (publie)
            {
                MessageSynchro = "Copie publiée avec succès.";
                EstSuccesSynchro = true;
            }
            else
            {
                MessageSynchro = "Copie locale faite. La publication à distance n’a pas abouti (pas de réseau ou adresse injoignable).";
                EstSuccesSynchro = false;
            }
        }
        catch
        {
            MessageSynchro = "La création de la copie locale a rencontré une difficulté.";
            EstSuccesSynchro = false;
        }
        finally
        {
            EstSynchroEnCours = false;
        }
    }

    [RelayCommand]
    public void OuvrirPortail()
    {
        DemarrerPortailSiBesoin();
        try
        {
            System.Diagnostics.Process.Start(new System.Diagnostics.ProcessStartInfo
            {
                FileName = "http://127.0.0.1:8080",
                UseShellExecute = true
            });
        }
        catch
        {
            // Échec silencieux
        }
    }

    private static void DemarrerPortailSiBesoin()
    {
        if (_processPortail != null && !_processPortail.HasExited) return;
        try
        {
            using (var client = new System.Net.Sockets.TcpClient())
            {
                try
                {
                    client.Connect("127.0.0.1", 8080);
                    return;
                }
                catch
                {
                    // Non connecté, on démarre
                }
            }

            string? cheminProjet = null;
            var dir = new DirectoryInfo(AppContext.BaseDirectory);
            while (dir != null)
            {
                var fichier = Path.Combine(dir.FullName, "src", "NsandaGest.Portail", "NsandaGest.Portail.csproj");
                if (File.Exists(fichier))
                {
                    cheminProjet = fichier;
                    break;
                }
                dir = dir.Parent;
            }

            if (cheminProjet != null)
            {
                var psi = new System.Diagnostics.ProcessStartInfo
                {
                    FileName = "dotnet",
                    Arguments = $"run --project \"{cheminProjet}\"",
                    UseShellExecute = false,
                    CreateNoWindow = true
                };
                _processPortail = System.Diagnostics.Process.Start(psi);
            }
        }
        catch
        {
            // Échec silencieux
        }
    }
}

