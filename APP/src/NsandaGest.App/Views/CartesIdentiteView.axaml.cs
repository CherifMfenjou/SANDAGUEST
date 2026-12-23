using Avalonia;
using Avalonia.Controls;
using Avalonia.Platform.Storage;
using NsandaGest.App.ViewModels;

namespace NsandaGest.App.Views;

public partial class CartesIdentiteView : UserControl
{
    public CartesIdentiteView()
    {
        InitializeComponent();
    }

    protected override void OnAttachedToVisualTree(VisualTreeAttachmentEventArgs e)
    {
        base.OnAttachedToVisualTree(e);
        if (DataContext is not CartesIdentiteViewModel vm)
            return;
        vm.DialogueSauvegardeFichier = async nomSuggere =>
        {
            var topLevel = TopLevel.GetTopLevel(this);
            if (topLevel is null) return null;
            var fichier = await topLevel.StorageProvider.SaveFilePickerAsync(new FilePickerSaveOptions
            {
                Title = "Enregistrer la carte scolaire (PDF)",
                SuggestedFileName = nomSuggere,
                DefaultExtension = "pdf",
                FileTypeChoices =
                [
                    new FilePickerFileType("Document PDF (*.pdf)") { Patterns = ["*.pdf"] }
                ]
            });
            return fichier?.Path.LocalPath;
        };
    }
}
