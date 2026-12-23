using System.Collections.ObjectModel;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;

namespace NsandaGest.App.ViewModels;

public sealed record RoleOptionItem(string Code, string Libelle)
{
    public override string ToString() => Libelle;
}

public sealed record UtilisateurItem(
    string Id,
    string Identifiant,
    string NomComplet,
    string RoleCode,
    string RoleLibelle,
    bool EstActif,
    bool DoitChangerMdp)
{
    public string StatutTexte => EstActif ? "Actif" : "Désactivé";
    public string NoteSecurite => DoitChangerMdp
        ? "Mot de passe à changer"
        : "Mot de passe personnel";
    public bool EstParent => RoleCode == Roles.Parent;
}

public partial class UtilisateursViewModel : ViewModelBase
{
    private readonly IAuthService _authService;
    private readonly IScolariteService? _scolariteService;

    [ObservableProperty]
    private string _nouvelIdentifiant = string.Empty;

    [ObservableProperty]
    private string _nouveauNomComplet = string.Empty;

    [ObservableProperty]
    private string _nouveauMotDePasse = string.Empty;

    [ObservableProperty]
    private RoleOptionItem _roleSelectionne;

    [ObservableProperty]
    private bool _forcerChangementMdp = true;

    [ObservableProperty]
    private string _messageStatut = string.Empty;

    [ObservableProperty]
    private bool _estSucces;

    [ObservableProperty]
    private bool _aStatut;

    public bool EstEchec => AStatut && !EstSucces;

    public ObservableCollection<RoleOptionItem> RolesDisponibles { get; } = new();
    public ObservableCollection<UtilisateurItem> Utilisateurs { get; } = new();

    // Gestion des liens parent-élèves
    [ObservableProperty]
    private UtilisateurItem? _utilisateurSelectionne;

    public ObservableCollection<EleveInscrit> EnfantsLies { get; } = new();

    [ObservableProperty]
    private string _rechercheEleveLien = string.Empty;

    public ObservableCollection<EleveInscrit> ResultatsRechercheEleve { get; } = new();

    public bool FicheOuverte => UtilisateurSelectionne != null;

    public UtilisateursViewModel(IAuthService authService, IScolariteService? scolariteService = null)
    {
        _authService = authService;
        _scolariteService = scolariteService;

        ChargerRolesDisponibles();
        _roleSelectionne = RolesDisponibles[0];
    }

    private void ChargerRolesDisponibles()
    {
        RolesDisponibles.Clear();
        var primaire = ContexteSession.Courant?.EstPrimaire == true;
        var secondaire = ContexteSession.Courant?.EstSecondaire == true;
        foreach (var (code, libelle) in Roles.RolesCreables)
        {
            if (primaire && code is Roles.Censeur or Roles.Principal)
                continue;
            if (secondaire && code is Roles.DirecteurPrimaire or Roles.DirecteurMaternelle or Roles.ResponsableMaternelle)
                continue;
            RolesDisponibles.Add(new RoleOptionItem(code, libelle));
        }
        if (RolesDisponibles.Count > 0)
            RoleSelectionne = RolesDisponibles[0];
    }

    public void Charger()
    {
        AStatut = false;
        EstSucces = false;
        MessageStatut = string.Empty;
        OnPropertyChanged(nameof(EstEchec));
        ChargerRolesDisponibles();
        ActualiserListe();
    }

    partial void OnUtilisateurSelectionneChanged(UtilisateurItem? value)
    {
        OnPropertyChanged(nameof(FicheOuverte));
        ActualiserEnfantsLies();
    }

    [RelayCommand]
    public void FermerFiche()
    {
        UtilisateurSelectionne = null;
    }

    [RelayCommand]
    private void Creer()
    {
        AStatut = false;
        MessageStatut = string.Empty;

        if (string.IsNullOrWhiteSpace(NouvelIdentifiant))
        {
            MessageStatut = "L'identifiant est obligatoire.";
            Signaler(false);
            return;
        }

        if (string.IsNullOrWhiteSpace(NouveauNomComplet))
        {
            MessageStatut = "Le nom complet est obligatoire.";
            Signaler(false);
            return;
        }

        if (string.IsNullOrWhiteSpace(NouveauMotDePasse) || NouveauMotDePasse.Length < 6)
        {
            MessageStatut = "Le mot de passe provisoire doit comporter au moins 6 caractères.";
            Signaler(false);
            return;
        }

        try
        {
            var user = _authService.CreerUtilisateur(
                NouvelIdentifiant,
                NouveauNomComplet,
                NouveauMotDePasse,
                RoleSelectionne.Code,
                ForcerChangementMdp);

            MessageStatut = $"Le compte de {user.NomComplet} ({RoleSelectionne.Libelle}) a été créé.";
            Signaler(true);

            NouvelIdentifiant = string.Empty;
            NouveauNomComplet = string.Empty;
            NouveauMotDePasse = string.Empty;

            ActualiserListe();
        }
        catch (InvariantException ex)
        {
            MessageStatut = ex.Message;
            Signaler(false);
        }
        catch (Exception ex)
        {
            MessageStatut = $"Impossible de créer le compte : {ex.Message}";
            Signaler(false);
        }
    }

    [RelayCommand]
    private void Actualiser()
    {
        ActualiserListe();
        ActualiserEnfantsLies();
    }

    private void ActualiserListe()
    {
        Utilisateurs.Clear();
        try
        {
            var liste = _authService.ListerUtilisateurs();
            foreach (var u in liste)
            {
                Utilisateurs.Add(new UtilisateurItem(
                    u.Id,
                    u.Identifiant,
                    u.NomComplet,
                    u.Role,
                    Roles.LibelleFrancais(u.Role),
                    u.Actif,
                    u.DoitChangerMdp));
            }
        }
        catch
        {
            // Liste vide si lecture impossible.
        }
    }

    [RelayCommand]
    public void SelectionnerUtilisateur(UtilisateurItem? item)
    {
        UtilisateurSelectionne = item;
    }

    public void ActualiserEnfantsLies()
    {
        EnfantsLies.Clear();
        ResultatsRechercheEleve.Clear();

        if (UtilisateurSelectionne == null || !UtilisateurSelectionne.EstParent || _scolariteService == null)
            return;

        try
        {
            var eleveIds = _authService.ObtenirEleveIdsParParent(UtilisateurSelectionne.Id);
            var tous = _scolariteService.Rechercher();
            foreach (var el in tous.Where(e => eleveIds.Contains(e.EleveId)))
            {
                EnfantsLies.Add(el);
            }
        }
        catch { }
    }

    partial void OnRechercheEleveLienChanged(string value) => RechercherElevePourLiaison();

    [RelayCommand]
    public void RechercherElevePourLiaison()
    {
        ResultatsRechercheEleve.Clear();
        if (_scolariteService == null || string.IsNullOrWhiteSpace(RechercheEleveLien))
            return;

        try
        {
            var resultats = _scolariteService.Rechercher(texte: RechercheEleveLien.Trim());
            var dejaLies = EnfantsLies.Select(e => e.EleveId).ToHashSet();
            foreach (var r in resultats.Where(e => !dejaLies.Contains(e.EleveId)).Take(15))
            {
                ResultatsRechercheEleve.Add(r);
            }
        }
        catch { }
    }

    [RelayCommand]
    public void LierEleve(EleveInscrit? eleve)
    {
        if (UtilisateurSelectionne == null || eleve == null) return;

        try
        {
            _authService.LierParentEleve(UtilisateurSelectionne.Id, eleve.EleveId);
            MessageStatut = $"Élève {eleve.NomComplet} rattaché au compte parent {UtilisateurSelectionne.Identifiant}.";
            Signaler(true);
            ActualiserEnfantsLies();
            ResultatsRechercheEleve.Remove(eleve);
        }
        catch (Exception ex)
        {
            MessageStatut = $"Erreur lors de la liaison : {ex.Message}";
            Signaler(false);
        }
    }

    [RelayCommand]
    public void DelierEleve(EleveInscrit? eleve)
    {
        if (UtilisateurSelectionne == null || eleve == null) return;

        try
        {
            _authService.DelierParentEleve(UtilisateurSelectionne.Id, eleve.EleveId);
            MessageStatut = $"Élève {eleve.NomComplet} retiré du compte parent.";
            Signaler(true);
            ActualiserEnfantsLies();
        }
        catch (Exception ex)
        {
            MessageStatut = $"Erreur lors du retrait : {ex.Message}";
            Signaler(false);
        }
    }

    private void Signaler(bool succes)
    {
        EstSucces = succes;
        AStatut = true;
        OnPropertyChanged(nameof(EstEchec));
    }
}
