using Avalonia.Platform.Storage;

namespace NsandaGest.App.Views;

public static class FiltresImport
{
    public static FilePickerFileType[] TypesFichiers { get; } =
    {
        new("Tous les formats acceptés")
        {
            Patterns = new[] { "*.csv", "*.txt", "*.tsv", "*.xlsx", "*.ods", "*.pdf" }
        },
        new("Excel (*.xlsx)") { Patterns = new[] { "*.xlsx" } },
        new("PDF (*.pdf)") { Patterns = new[] { "*.pdf" } },
        new("Calc / ODS (*.ods)") { Patterns = new[] { "*.ods" } },
        new("CSV / Texte") { Patterns = new[] { "*.csv", "*.txt", "*.tsv" } },
        new("Tous les fichiers") { Patterns = new[] { "*.*" } }
    };
}
