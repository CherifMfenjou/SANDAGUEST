using CommunityToolkit.Mvvm.ComponentModel;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Services;
using NsandaGest.Data;

namespace NsandaGest.App.ViewModels;

public partial class MainViewModel : ViewModelBase
{
    public ConnexionViewModel ConnexionVm { get; }
    public ChangerMotDePasseViewModel ChangerMotDePasseVm { get; }
    public ChoixEtablissementViewModel ChoixEtablissementVm { get; }
    public ShellViewModel ShellVm { get; }

    [ObservableProperty]
    private ViewModelBase _vueActive;

    public MainViewModel(
        IAuthService authService,
        ISauvegardeService sauvegardeService,
        IEtablissementService etablissementService,
        IScolariteService scolariteService,
        ICaisseService caisseService,
        string cheminBaseActive,
        Action surFermerFenetre)
        : this(
            authService,
            sauvegardeService,
            etablissementService,
            scolariteService,
            caisseService,
            new EvaluationService(new Database(cheminBaseActive)),
            new ImpressionService(new Database(cheminBaseActive), etablissementService),
            new PaieService(new Database(cheminBaseActive)),
            new VieScolaireService(new Database(cheminBaseActive)),
            cheminBaseActive,
            surFermerFenetre)
    {
    }

    public MainViewModel(
        IAuthService authService,
        ISauvegardeService sauvegardeService,
        IEtablissementService etablissementService,
        IScolariteService scolariteService,
        ICaisseService caisseService,
        IEvaluationService evaluationService,
        IImpressionService impressionService,
        string cheminBaseActive,
        Action surFermerFenetre)
        : this(
            authService,
            sauvegardeService,
            etablissementService,
            scolariteService,
            caisseService,
            evaluationService,
            impressionService,
            new PaieService(new Database(cheminBaseActive)),
            new VieScolaireService(new Database(cheminBaseActive)),
            cheminBaseActive,
            surFermerFenetre)
    {
    }

    public MainViewModel(
        IAuthService authService,
        ISauvegardeService sauvegardeService,
        IEtablissementService etablissementService,
        IScolariteService scolariteService,
        ICaisseService caisseService,
        IEvaluationService evaluationService,
        IImpressionService impressionService,
        IPaieService paieService,
        IVieScolaireService vieScolaireService,
        string cheminBaseActive,
        Action surFermerFenetre,
        ISynchroService? synchroService = null)
    {
        ConnexionVm = new ConnexionViewModel(authService, etablissementService, OnConnexionReussie);
        ChangerMotDePasseVm = new ChangerMotDePasseViewModel(authService, OnMotDePasseChange);
        ChoixEtablissementVm = new ChoixEtablissementViewModel();

        var tdbVm = new TableauDeBordViewModel(
            etablissementService,
            scolariteService,
            caisseService,
            vieScolaireService,
            evaluationService);
        var svgVm = new SauvegardeViewModel(sauvegardeService, cheminBaseActive, etablissementService);
        var usersVm = new UtilisateursViewModel(authService, scolariteService);
        var scolVm = new ScolariteViewModel(scolariteService);
        var caisseVm = new CaisseViewModel(caisseService, scolariteService, authService, impressionService);
        var notesVm = new NotesViewModel(evaluationService, scolariteService, impressionService, paieService);
        var paieVm = new PaieViewModel(paieService, scolariteService, evaluationService, authService, impressionService);
        var vieScolVm = new VieScolaireViewModel(vieScolaireService, scolariteService);
        var edtVm = new EmploiDuTempsViewModel(
            new EmploiDuTempsService(new Database(cheminBaseActive)),
            scolariteService,
            paieService,
            impressionService);
        var transportService = new TransportService(new Database(cheminBaseActive));
        transportService.AssurerInscriptionDemonstration();
        var transportVm = new TransportViewModel(transportService, scolariteService);
        var cartesVm = new CartesIdentiteViewModel(scolariteService, impressionService);
        var parametrageVm = new ParametrageViewModel(new ParametrageService(new Database(cheminBaseActive)), scolariteService);

        var sync = synchroService ?? new SynchroService(
            new Database(cheminBaseActive),
            etablissementService,
            scolariteService,
            caisseService,
            evaluationService,
            impressionService,
            cheminBaseActive);

        ShellVm = new ShellViewModel(
            tdbVm,
            svgVm,
            usersVm,
            scolVm,
            caisseVm,
            notesVm,
            paieVm,
            vieScolVm,
            edtVm,
            etablissementService,
            OnDeconnexion,
            surFermerFenetre,
            sync,
            transportVm,
            cartesVm,
            parametrageVm);

        _vueActive = ConnexionVm;
    }

    private void OnConnexionReussie(SessionUtilisateur session)
    {
        if (session.Utilisateur.DoitChangerMdp)
        {
            ChangerMotDePasseVm.Initialiser(session.Utilisateur);
            VueActive = ChangerMotDePasseVm;
        }
        else
        {
            OuvrirChoixEtablissement(session);
        }
    }

    private void OnMotDePasseChange(SessionUtilisateur session)
    {
        OuvrirChoixEtablissement(session);
    }

    private void OuvrirChoixEtablissement(SessionUtilisateur session)
    {
        ChoixEtablissementVm.Initialiser(session, (_, _) =>
        {
            ShellVm.Initialiser(session);
            VueActive = ShellVm;
        });
        VueActive = ChoixEtablissementVm;
    }

    private void OnDeconnexion()
    {
        ContexteSession.Courant = null;
        ConnexionVm.Reinitialiser();
        VueActive = ConnexionVm;
    }
}
