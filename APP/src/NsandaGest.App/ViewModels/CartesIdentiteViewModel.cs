using System.Collections.ObjectModel;
using System.Diagnostics;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Langue;
using NsandaGest.Core.Services;

namespace NsandaGest.App.ViewModels;

public sealed class CarteEleveItem : System.ComponentModel.INotifyPropertyChanged
{
    public CarteEleveItem(EleveInscrit eleve) => Eleve = eleve;

    public EleveInscrit Eleve { get; }
    public string NomComplet => Eleve.NomComplet;
    public string Matricule => Eleve.Matricule;
    public string MatriculeMinistere => string.IsNullOrWhiteSpace(Eleve.MatriculeMinistere) ? "—" : Eleve.MatriculeMinistere;
    public string ClasseLibelle => Eleve.ClasseLibelle;
    public string PhotoLibelle => string.IsNullOrWhiteSpace(Eleve.PhotoChemin) ? "Sans photo" : "Photo";

    private bool _estSelectionne = true;
    public bool EstSelectionne
    {
        get => _estSelectionne;
        set
        {
            if (_estSelectionne == value) return;
            _estSelectionne = value;
            PropertyChanged?.Invoke(this, new System.ComponentModel.PropertyChangedEventArgs(nameof(EstSelectionne)));
        }
    }

    public event System.ComponentModel.PropertyChangedEventHandler? PropertyChanged;
}

public partial class CartesIdentiteViewModel : ViewModelBase
{
    private readonly IScolariteService _scolarite;
    private readonly IImpressionService _impression;

    public ObservableCollection<ClasseOptionItem> Classes { get; } = new();
    public ObservableCollection<CarteEleveItem> Eleves { get; } = new();

    [ObservableProperty] private ClasseOptionItem? _classeSelectionnee;
    [ObservableProperty] private string _messageStatut = string.Empty;
    [ObservableProperty] private bool _estSucces;
    [ObservableProperty] private bool _estEchec;

    public Func<string, Task<string?>>? DialogueSauvegardeFichier { get; set; }

    public CartesIdentiteViewModel(IScolariteService scolarite, IImpressionService impression)
    {
        _scolarite = scolarite;
        _impression = impression;
    }

    public void Charger()
    {
        MessageStatut = string.Empty;
        EstSucces = false;
        EstEchec = false;
        Classes.Clear();
        var toutes = new ClasseOptionItem(string.Empty,
            LangueUi.EstAnglais ? "All classes of this school" : "Toutes les classes du contexte");
        Classes.Add(toutes);
        foreach (var c in _scolarite.ListerClasses().Where(ContexteSession.ClasseVisible))
            Classes.Add(new ClasseOptionItem(c.Id, c.Libelle, c.Cycle, c.SousSysteme));
        ClasseSelectionnee = toutes;
        RechargerEleves();
    }

    partial void OnClasseSelectionneeChanged(ClasseOptionItem? value) => RechargerEleves();

    private void RechargerEleves()
    {
        Eleves.Clear();
        try
        {
            var classeId = string.IsNullOrWhiteSpace(ClasseSelectionnee?.Id) ? null : ClasseSelectionnee.Id;
            IEnumerable<EleveInscrit> liste = _scolarite.Rechercher(null, classeId);
            if (classeId is null)
            {
                var ids = _scolarite.ListerClasses().Where(ContexteSession.ClasseVisible).Select(c => c.Id).ToHashSet();
                liste = liste.Where(e => ids.Contains(e.ClasseId));
            }
            foreach (var e in liste)
                Eleves.Add(new CarteEleveItem(e));
        }
        catch (Exception ex)
        {
            EstEchec = true;
            MessageStatut = ex.Message;
        }
    }

    [RelayCommand]
    private void ToutCocher()
    {
        foreach (var e in Eleves) e.EstSelectionne = true;
    }

    [RelayCommand]
    private void ToutDecocher()
    {
        foreach (var e in Eleves) e.EstSelectionne = false;
    }

    [RelayCommand]
    private void Imprimer()
    {
        EstSucces = false;
        EstEchec = false;
        var choisis = Eleves.Where(e => e.EstSelectionne).Select(e => e.Eleve).ToList();
        if (choisis.Count == 0)
        {
            EstEchec = true;
            MessageStatut = "Cochez au moins un élève. Deux cartes recto-verso tiennent sur une feuille A4.";
            return;
        }

        try
        {
            var chemin = _impression.ImprimerCartesIdentite(choisis);
            try
            {
                Process.Start(new ProcessStartInfo { FileName = chemin, UseShellExecute = true });
            }
            catch { }
            EstSucces = true;
            var feuilles = (int)Math.Ceiling(choisis.Count / 2.0);
            MessageStatut = $"{choisis.Count} carte(s) recto-verso sur {feuilles} feuille(s) A4. Le PDF s'ouvre pour imprimer : {chemin}";
        }
        catch (Exception ex)
        {
            EstEchec = true;
            MessageStatut = ex.Message;
        }
    }

    [RelayCommand]
    private async Task Telecharger()
    {
        EstSucces = false;
        EstEchec = false;
        var choisis = Eleves.Where(e => e.EstSelectionne).Select(e => e.Eleve).ToList();
        if (choisis.Count == 0)
        {
            EstEchec = true;
            MessageStatut = "Cochez au moins un élève pour télécharger sa carte.";
            return;
        }

        var nom = choisis.Count == 1
            ? $"carte_{choisis[0].Nom}_{choisis[0].Matricule}.pdf"
            : $"cartes_scolaires_{DateTime.Now:yyyyMMdd}.pdf";
        foreach (var c in Path.GetInvalidFileNameChars())
            nom = nom.Replace(c, '_');

        string? destination = null;
        if (DialogueSauvegardeFichier is not null)
            destination = await DialogueSauvegardeFichier(nom);
        if (string.IsNullOrWhiteSpace(destination))
            return;

        try
        {
            var pdf = _impression.CartesIdentitePdf(choisis);
            File.WriteAllBytes(destination, pdf);
            EstSucces = true;
            MessageStatut = $"Carte(s) enregistrée(s) : {destination}";
        }
        catch (Exception ex)
        {
            EstEchec = true;
            MessageStatut = ex.Message;
        }
    }
}
