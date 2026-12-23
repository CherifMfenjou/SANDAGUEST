using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;

namespace NsandaGest.App.ViewModels;

public partial class ChangerMotDePasseViewModel : ViewModelBase
{
    private readonly IAuthService _authService;
    private readonly Action<SessionUtilisateur> _surMotDePasseChange;
    private Utilisateur _utilisateur = null!;

    [ObservableProperty]
    private string _ancienMotDePasse = string.Empty;

    [ObservableProperty]
    private string _nouveauMotDePasse = string.Empty;

    [ObservableProperty]
    private string _confirmationMotDePasse = string.Empty;

    [ObservableProperty]
    private string _messageErreur = string.Empty;

    [ObservableProperty]
    private bool _aErreur;

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(CaractereMasqueMotDePasse))]
    [NotifyPropertyChangedFor(nameof(LibelleVisibiliteMotDePasse))]
    private bool _motDePasseVisible;

    public char CaractereMasqueMotDePasse => MotDePasseVisible ? '\0' : '●';

    public string LibelleVisibiliteMotDePasse => MotDePasseVisible ? "Masquer" : "Afficher";

    public ChangerMotDePasseViewModel(IAuthService authService, Action<SessionUtilisateur> surMotDePasseChange)
    {
        _authService = authService;
        _surMotDePasseChange = surMotDePasseChange;
    }

    public void Initialiser(Utilisateur utilisateur)
    {
        _utilisateur = utilisateur;
        AncienMotDePasse = string.Empty;
        NouveauMotDePasse = string.Empty;
        ConfirmationMotDePasse = string.Empty;
        MessageErreur = string.Empty;
        AErreur = false;
        MotDePasseVisible = false;
    }

    [RelayCommand]
    private void BasculerVisibiliteMotDePasse()
    {
        MotDePasseVisible = !MotDePasseVisible;
    }

    [RelayCommand]
    private void Valider()
    {
        MessageErreur = string.Empty;
        AErreur = false;

        if (string.IsNullOrEmpty(AncienMotDePasse))
        {
            MessageErreur = "Veuillez renseigner votre mot de passe temporaire actuel.";
            AErreur = true;
            return;
        }

        if (string.IsNullOrWhiteSpace(NouveauMotDePasse) || NouveauMotDePasse.Length < 6)
        {
            MessageErreur = "Le nouveau mot de passe doit comporter au moins 6 caractères.";
            AErreur = true;
            return;
        }

        if (NouveauMotDePasse != ConfirmationMotDePasse)
        {
            MessageErreur = "La confirmation ne correspond pas au nouveau mot de passe.";
            AErreur = true;
            return;
        }

        if (NouveauMotDePasse == AncienMotDePasse)
        {
            MessageErreur = "Le nouveau mot de passe doit être différent de l'ancien mot de passe temporaire.";
            AErreur = true;
            return;
        }

        try
        {
            var session = _authService.ChangerMotDePasse(_utilisateur.Id, AncienMotDePasse, NouveauMotDePasse);
            AncienMotDePasse = string.Empty;
            NouveauMotDePasse = string.Empty;
            ConfirmationMotDePasse = string.Empty;
            _surMotDePasseChange(session);
        }
        catch (InvariantException ex)
        {
            MessageErreur = ex.Message;
            AErreur = true;
        }
        catch (Exception ex)
        {
            MessageErreur = $"Erreur lors de la modification : {ex.Message}";
            AErreur = true;
        }
    }
}
