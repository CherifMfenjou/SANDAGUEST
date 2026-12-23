using Avalonia;
using Avalonia.Controls;
using Avalonia.Platform.Storage;
using NsandaGest.App.ViewModels;

namespace NsandaGest.App.Views;

public partial class ScolariteView : UserControl
{
    public ScolariteView()
    {
        InitializeComponent();
    }

    private void SurRechercheChangee(object? sender, TextChangedEventArgs e)
    {
        if (sender is TextBox zone && DataContext is ScolariteViewModel vm)
            vm.TexteRecherche = zone.Text ?? string.Empty;
    }

    protected override void OnAttachedToVisualTree(VisualTreeAttachmentEventArgs e)
    {
        base.OnAttachedToVisualTree(e);

        if (DataContext is ScolariteViewModel vm)
        {
            vm.DialogueSelectionFichier = async () =>
            {
                var topLevel = TopLevel.GetTopLevel(this);
                if (topLevel == null) return null;

                var fichiers = await topLevel.StorageProvider.OpenFilePickerAsync(new FilePickerOpenOptions
                {
                    Title = "Importer des élèves (CSV, Excel, ODS, PDF, texte)",
                    AllowMultiple = false,
                    FileTypeFilter = FiltresImport.TypesFichiers
                });

                if (fichiers != null && fichiers.Count > 0)
                {
                    return fichiers[0].Path.LocalPath;
                }

                return null;
            };

            vm.DialogueSelectionPhoto = async () =>
            {
                var topLevel = TopLevel.GetTopLevel(this);
                if (topLevel == null) return null;
                var fichiers = await topLevel.StorageProvider.OpenFilePickerAsync(new FilePickerOpenOptions
                {
                    Title = "Photo de l'élève (JPEG recommandé pour le bulletin)",
                    AllowMultiple = false,
                    FileTypeFilter = new[]
                    {
                        new FilePickerFileType("Photos") { Patterns = new[] { "*.jpg", "*.jpeg", "*.png" } }
                    }
                });
                if (fichiers != null && fichiers.Count > 0)
                    return fichiers[0].Path.LocalPath;
                return null;
            };
        }
    }
}
