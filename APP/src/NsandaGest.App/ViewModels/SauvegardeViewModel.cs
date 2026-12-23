using System.Collections.ObjectModel;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;

namespace NsandaGest.App.ViewModels;

public sealed record ElementSauvegardeItem(string Nom, string Taille, string Date);

public partial class SauvegardeViewModel : ViewModelBase
{
    private readonly ISauvegardeService _sauvegardeService;
    private readonly IEtablissementService? _etablissementService;
    private readonly string _cheminBaseActive;

    [ObservableProperty]
    private string _cheminFichierActif = string.Empty;

    [ObservableProperty]
    private string _dossierCible = string.Empty;

    [ObservableProperty]
    private string _messageStatut = string.Empty;

    [ObservableProperty]
    private bool _estSucces;

    [ObservableProperty]
    private bool _aStatut;

    [ObservableProperty]
    private bool _listeVide = true;

    [ObservableProperty]
    private bool _peutEditerSignataires;

    [ObservableProperty]
    private string _nomPromoteur = string.Empty;

    [ObservableProperty]
    private string _nomPrincipal = string.Empty;

    public bool EstEchec => AStatut && !EstSucces;

    public ObservableCollection<ElementSauvegardeItem> Sauvegardes { get; } = new();

    public SauvegardeViewModel(
        ISauvegardeService sauvegardeService,
        string cheminBaseActive,
        IEtablissementService? etablissementService = null)
    {
        _sauvegardeService = sauvegardeService;
        _etablissementService = etablissementService;
        _cheminBaseActive = cheminBaseActive;
        CheminFichierActif = _cheminBaseActive;
        DossierCible = _sauvegardeService.ObtenirDossierSauvegardeParDefaut();
    }

    public void Charger()
    {
        AStatut = false;
        MessageStatut = string.Empty;
        ChargerSignataires();
        ActualiserListe();
    }

    public void DefinirDroitSignataires(bool autorise)
    {
        PeutEditerSignataires = autorise && _etablissementService is not null;
        if (PeutEditerSignataires)
            ChargerSignataires();
    }

    private void ChargerSignataires()
    {
        if (_etablissementService is null) return;
        var etb = _etablissementService.ObtenirEtablissement();
        NomPromoteur = etb.NomPromoteur ?? string.Empty;
        NomPrincipal = etb.NomPrincipal ?? string.Empty;
    }

    [RelayCommand]
    private void Sauvegarder()
    {
        AStatut = false;
        MessageStatut = string.Empty;

        try
        {
            var chemin = _sauvegardeService.Sauvegarder(DossierCible);
            var fi = new FileInfo(chemin);
            var tailleKo = fi.Length / 1024.0;
            MessageStatut = $"Copie enregistrée : {fi.Name} ({tailleKo:F1} Ko) dans {fi.DirectoryName}.";
            Signaler(true);
            ActualiserListe();
        }
        catch (InvariantException ex)
        {
            MessageStatut = ex.Message;
            Signaler(false);
        }
        catch (Exception)
        {
            MessageStatut = "Le dossier de copie n'est pas accessible. Vérifiez le chemin, ou choisissez un autre dossier sur cet ordinateur.";
            Signaler(false);
        }
    }

    [RelayCommand]
    private void EnregistrerSignataires()
    {
        if (_etablissementService is null)
            return;

        AStatut = false;
        MessageStatut = string.Empty;
        try
        {
            _etablissementService.EnregistrerSignataires(NomPromoteur, NomPrincipal);
            MessageStatut = "Noms du promoteur et du principal enregistrés. Ils apparaîtront sur les prochains bulletins.";
            Signaler(true);
        }
        catch (InvariantException ex)
        {
            MessageStatut = ex.Message;
            Signaler(false);
        }
    }

    [RelayCommand]
    private void Actualiser()
    {
        ActualiserListe();
    }

    private void ActualiserListe()
    {
        Sauvegardes.Clear();
        try
        {
            var liste = _sauvegardeService.ListerSauvegardes(DossierCible);
            foreach (var s in liste)
            {
                var tailleStr = s.TailleOctets >= 1024 * 1024
                    ? $"{s.TailleOctets / (1024.0 * 1024.0):F2} Mo"
                    : $"{s.TailleOctets / 1024.0:F1} Ko";

                Sauvegardes.Add(new ElementSauvegardeItem(
                    s.NomFichier,
                    tailleStr,
                    s.DateCreation.ToString("dd/MM/yyyy HH:mm:ss")));
            }
        }
        catch
        {
            // Ignorer si dossier inaccessible
        }

        ListeVide = Sauvegardes.Count == 0;
    }

    private void Signaler(bool succes)
    {
        EstSucces = succes;
        AStatut = true;
        OnPropertyChanged(nameof(EstEchec));
    }

    partial void OnDossierCibleChanged(string value)
    {
        if (!string.IsNullOrWhiteSpace(value))
            ActualiserListe();
    }
}
