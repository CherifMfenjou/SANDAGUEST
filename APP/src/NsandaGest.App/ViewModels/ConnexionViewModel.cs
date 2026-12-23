using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Langue;
using NsandaGest.Core.Services;

namespace NsandaGest.App.ViewModels;

public partial class ConnexionViewModel : ViewModelBase
{
    private readonly IAuthService _authService;
    private readonly Action<SessionUtilisateur> _surConnexionReussie;

    [ObservableProperty]
    private string _denomination = "Collège Polyvalent Bilingue NSANDAMOUN";

    [ObservableProperty]
    private string _sigle = "CPB NSANDAMOUN";

    [ObservableProperty]
    private string _devise = "Excellence - Discipline - Reussite";

    [ObservableProperty]
    private string _localite = LocaliteEcole.Affichee;

    [ObservableProperty]
    private string _identifiant = string.Empty;

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(CaractereMasqueMotDePasse))]
    [NotifyPropertyChangedFor(nameof(LibelleVisibiliteMotDePasse))]
    private bool _motDePasseVisible;

    [ObservableProperty]
    private string _motDePasse = string.Empty;

    public char CaractereMasqueMotDePasse => MotDePasseVisible ? '\0' : '●';

    public string LibelleVisibiliteMotDePasse => MotDePasseVisible
        ? LangueUi.T("login.masquer")
        : LangueUi.T("login.afficher");

    public string Accroche => LangueUi.T("login.accroche");
    public string Metier1 => LangueUi.T("login.metier1");
    public string Metier1b => LangueUi.T("login.metier1b");
    public string Metier2 => LangueUi.T("login.metier2");
    public string Metier2b => LangueUi.T("login.metier2b");
    public string Metier3 => LangueUi.T("login.metier3");
    public string Metier3b => LangueUi.T("login.metier3b");
    public string PiedGauche => LangueUi.T("login.pied");
    public string Bienvenue => LangueUi.T("login.bienvenue");
    public string OuvrirSession => LangueUi.T("login.ouvrir");
    public string AideIdentifiant => LangueUi.T("login.aide");
    public string LibelleIdentifiant => LangueUi.T("login.identifiant");
    public string LibelleMotDePasse => LangueUi.T("login.mdp");
    public string Entrer => LangueUi.T("login.entrer");
    public string PremierAcces => LangueUi.T("login.premier");
    public string LibelleLangueBouton => LangueUi.EstAnglais ? "FR" : "EN";

    [ObservableProperty]
    private string _messageErreur = string.Empty;

    [ObservableProperty]
    private bool _aErreur;

    [ObservableProperty]
    private bool _afficherAideAdminInitial;

    public ConnexionViewModel(
        IAuthService authService,
        IEtablissementService etablissementService,
        Action<SessionUtilisateur> surConnexionReussie)
    {
        _authService = authService;
        _surConnexionReussie = surConnexionReussie;
        try
        {
            var etb = etablissementService.ObtenirEtablissement();
            Denomination = etb.Denomination;
            Sigle = etb.Sigle;
            Devise = etb.Devise.Replace('–', '-');
            Localite = etb.Localite;
        }
        catch
        {
            // Libellés par défaut déjà affectés.
        }
        LangueUi.Changee += NotifierTextes;
        Reinitialiser();
    }

    [RelayCommand]
    private void BasculerLangue() => LangueUi.Basculer();

    private void NotifierTextes()
    {
        OnPropertyChanged(nameof(Accroche));
        OnPropertyChanged(nameof(Metier1));
        OnPropertyChanged(nameof(Metier1b));
        OnPropertyChanged(nameof(Metier2));
        OnPropertyChanged(nameof(Metier2b));
        OnPropertyChanged(nameof(Metier3));
        OnPropertyChanged(nameof(Metier3b));
        OnPropertyChanged(nameof(PiedGauche));
        OnPropertyChanged(nameof(Bienvenue));
        OnPropertyChanged(nameof(OuvrirSession));
        OnPropertyChanged(nameof(AideIdentifiant));
        OnPropertyChanged(nameof(LibelleIdentifiant));
        OnPropertyChanged(nameof(LibelleMotDePasse));
        OnPropertyChanged(nameof(Entrer));
        OnPropertyChanged(nameof(PremierAcces));
        OnPropertyChanged(nameof(LibelleLangueBouton));
        OnPropertyChanged(nameof(LibelleVisibiliteMotDePasse));
    }

    public void Reinitialiser()
    {
        Identifiant = string.Empty;
        MotDePasse = string.Empty;
        MotDePasseVisible = false;
        MessageErreur = string.Empty;
        AErreur = false;
        AfficherAideAdminInitial = _authService.EstPremierDemarrageAdmin();
    }

    [RelayCommand]
    private void BasculerVisibiliteMotDePasse()
    {
        MotDePasseVisible = !MotDePasseVisible;
    }

    [RelayCommand]
    private void SeConnecter()
    {
        MessageErreur = string.Empty;
        AErreur = false;

        if (string.IsNullOrWhiteSpace(Identifiant) || string.IsNullOrEmpty(MotDePasse))
        {
            MessageErreur = LangueUi.T("login.erreur.vide");
            AErreur = true;
            return;
        }

        try
        {
            var session = _authService.Connecter(Identifiant, MotDePasse);
            MotDePasse = string.Empty;
            _surConnexionReussie(session);
        }
        catch (InvariantException ex)
        {
            MessageErreur = ex.Message;
            AErreur = true;
        }
        catch (Exception ex)
        {
            MessageErreur = $"{LangueUi.T("login.erreur.echec")} : {ex.Message}";
            AErreur = true;
        }
    }
}
