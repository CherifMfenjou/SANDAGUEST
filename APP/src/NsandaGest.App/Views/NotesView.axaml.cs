using Avalonia;
using Avalonia.Controls;
using Avalonia.Platform.Storage;
using NsandaGest.App.ViewModels;

namespace NsandaGest.App.Views;

public partial class NotesView : UserControl
{
    public NotesView()
    {
        InitializeComponent();
    }

    private void SurFiltreClassementChangee(object? sender, TextChangedEventArgs e)
    {
        if (sender is TextBox zone && DataContext is NotesViewModel vm)
            vm.FiltreClassement = zone.Text ?? string.Empty;
    }

    private void SurNoteChangee(object? sender, TextChangedEventArgs e)
    {
        if (sender is not TextBox zone || zone.DataContext is not LigneGrilleNoteItem ligne)
            return;
        var texte = zone.Text ?? string.Empty;
        switch (zone.Tag as string)
        {
            case "Int": ligne.NoteInt = texte; break;
            case "Dev": ligne.NoteDev = texte; break;
            case "Seq": ligne.NoteSeq = texte; break;
        }
    }

    protected override void OnAttachedToVisualTree(VisualTreeAttachmentEventArgs e)
    {
        base.OnAttachedToVisualTree(e);

        if (DataContext is NotesViewModel vm)
        {
            vm.DialogueSelectionFichier = async () =>
            {
                var topLevel = TopLevel.GetTopLevel(this);
                if (topLevel == null) return null;

                var fichiers = await topLevel.StorageProvider.OpenFilePickerAsync(new FilePickerOpenOptions
                {
                    Title = "Importer une feuille de notes (CSV, Excel, ODS, PDF, texte)",
                    AllowMultiple = false,
                    FileTypeFilter = FiltresImport.TypesFichiers
                });

                if (fichiers != null && fichiers.Count > 0)
                {
                    return fichiers[0].Path.LocalPath;
                }

                return null;
            };

            vm.DialogueSauvegardeFichier = async (nomSuggere) =>
            {
                var topLevel = TopLevel.GetTopLevel(this);
                if (topLevel == null) return null;

                var fichier = await topLevel.StorageProvider.SaveFilePickerAsync(new FilePickerSaveOptions
                {
                    Title = "Enregistrer le PDF",
                    SuggestedFileName = nomSuggere,
                    DefaultExtension = "pdf",
                    FileTypeChoices = new[]
                    {
                        new FilePickerFileType("Document PDF (*.pdf)")
                        {
                            Patterns = new[] { "*.pdf" }
                        }
                    }
                });

                return fichier?.Path.LocalPath;
            };
        }
    }
}
