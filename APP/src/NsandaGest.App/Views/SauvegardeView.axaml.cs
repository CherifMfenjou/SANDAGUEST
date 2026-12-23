using Avalonia.Controls;
using Avalonia.Interactivity;
using Avalonia.Platform.Storage;
using NsandaGest.App.ViewModels;

namespace NsandaGest.App.Views;

public partial class SauvegardeView : UserControl
{
    public SauvegardeView()
    {
        InitializeComponent();
    }

    private async void BtnParcourir_Click(object? sender, RoutedEventArgs e)
    {
        if (DataContext is not SauvegardeViewModel vm)
            return;

        var top = TopLevel.GetTopLevel(this);
        if (top is null)
            return;

        var dossiers = await top.StorageProvider.OpenFolderPickerAsync(new FolderPickerOpenOptions
        {
            Title = "Dossier de copie de sécurité (ce PC, ou une clé USB si vous voulez)",
            AllowMultiple = false
        });

        if (dossiers.Count == 0)
            return;

        var chemin = dossiers[0].TryGetLocalPath();
        if (string.IsNullOrWhiteSpace(chemin))
            return;

        vm.DossierCible = chemin;
    }
}
