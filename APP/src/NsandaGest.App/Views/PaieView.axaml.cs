using Avalonia;
using Avalonia.Controls;
using Avalonia.Platform.Storage;
using NsandaGest.App.ViewModels;

namespace NsandaGest.App.Views;

public partial class PaieView : UserControl
{
    public PaieView()
    {
        InitializeComponent();
    }

    private void SurSalaireChangee(object? sender, TextChangedEventArgs e)
    {
        if (sender is TextBox zone && DataContext is PaieViewModel vm)
            vm.AgentSalaireOuTaux = zone.Text ?? string.Empty;
    }

    private void SurRetenuesChangee(object? sender, TextChangedEventArgs e)
    {
        if (sender is TextBox zone && DataContext is PaieViewModel vm)
            vm.RetenuesFixes = zone.Text ?? string.Empty;
    }

    private void SurVersementChangee(object? sender, TextChangedEventArgs e)
    {
        if (sender is TextBox zone && DataContext is PaieViewModel vm)
            vm.MontantVersement = zone.Text ?? string.Empty;
    }

    private void SurDureeChangee(object? sender, TextChangedEventArgs e)
    {
        if (sender is TextBox zone && DataContext is PaieViewModel vm)
            vm.SeanceDureeHeures = zone.Text ?? string.Empty;
    }

    protected override void OnAttachedToVisualTree(VisualTreeAttachmentEventArgs e)
    {
        base.OnAttachedToVisualTree(e);

        if (DataContext is PaieViewModel vm)
        {
            vm.DialogueSelectionFichier = async () =>
            {
                var topLevel = TopLevel.GetTopLevel(this);
                if (topLevel == null) return null;

                var fichiers = await topLevel.StorageProvider.OpenFilePickerAsync(new FilePickerOpenOptions
                {
                    Title = "Importer un fichier (CSV, Excel, ODS, PDF, texte)",
                    AllowMultiple = false,
                    FileTypeFilter = FiltresImport.TypesFichiers
                });

                if (fichiers != null && fichiers.Count > 0)
                    return fichiers[0].Path.LocalPath;

                return null;
            };
        }
    }
}
