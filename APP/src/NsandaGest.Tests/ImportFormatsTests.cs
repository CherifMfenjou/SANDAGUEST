using System.IO.Compression;
using System.Text;
using NsandaGest.Data;

namespace NsandaGest.Tests;

public class ImportFormatsTests
{
    [Fact]
    public void Lire_csv_conserve_les_colonnes()
    {
        var lignes = LecteurTableImport.LireLignes("NOM;PRENOMS\nTCHINDA;Paul");
        Assert.Contains(lignes, l => l.Contains("TCHINDA"));
    }

    [Fact]
    public void Lire_xlsx_extrait_la_premiere_feuille()
    {
        var chemin = Path.Combine(Path.GetTempPath(), $"nsanda_{Guid.NewGuid():N}.xlsx");
        File.WriteAllBytes(chemin, CreerXlsxMinimal());
        try
        {
            var lignes = LecteurTableImport.LireLignes(chemin);
            Assert.Contains(lignes, l => l.StartsWith("NOM;"));
            Assert.Contains(lignes, l => l.Contains("TCHINDA") && l.Contains("Paul"));
        }
        finally
        {
            File.Delete(chemin);
        }
    }

    [Fact]
    public void Lire_pdf_texte_extrait_les_cellules()
    {
        var chemin = Path.Combine(Path.GetTempPath(), $"nsanda_{Guid.NewGuid():N}.pdf");
        File.WriteAllText(chemin, """
            %PDF-1.4
            50 700 Td (NOM) Tj
            150 700 Td (PRENOMS) Tj
            50 680 Td (TCHINDA) Tj
            150 680 Td (Paul) Tj
            """, Encoding.Latin1);
        try
        {
            var lignes = LecteurTableImport.LireLignes(chemin);
            Assert.Contains(lignes, l => l.Contains("NOM") && l.Contains("PRENOMS"));
            Assert.Contains(lignes, l => l.Contains("TCHINDA") && l.Contains("Paul"));
        }
        finally
        {
            File.Delete(chemin);
        }
    }

    [Fact]
    public void Lire_xls_ancien_est_refuse_avec_message_clair()
    {
        var chemin = Path.Combine(Path.GetTempPath(), $"nsanda_{Guid.NewGuid():N}.xls");
        File.WriteAllText(chemin, "placeholder");
        try
        {
            var ex = Assert.Throws<InvalidOperationException>(() => LecteurTableImport.LireLignes(chemin));
            Assert.Contains(".xlsx", ex.Message);
        }
        finally
        {
            File.Delete(chemin);
        }
    }

    private static byte[] CreerXlsxMinimal()
    {
        using var ms = new MemoryStream();
        using (var zip = new ZipArchive(ms, ZipArchiveMode.Create, leaveOpen: true))
        {
            Ecrire(zip, "xl/sharedStrings.xml", """
                <?xml version="1.0" encoding="UTF-8"?>
                <sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
                  <si><t>NOM</t></si><si><t>PRENOMS</t></si><si><t>TCHINDA</t></si><si><t>Paul</t></si>
                </sst>
                """);
            Ecrire(zip, "xl/worksheets/sheet1.xml", """
                <?xml version="1.0" encoding="UTF-8"?>
                <worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
                  <sheetData>
                    <row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1" t="s"><v>1</v></c></row>
                    <row r="2"><c r="A2" t="s"><v>2</v></c><c r="B2" t="s"><v>3</v></c></row>
                  </sheetData>
                </worksheet>
                """);
        }
        return ms.ToArray();
    }

    private static void Ecrire(ZipArchive zip, string nom, string xml)
    {
        var e = zip.CreateEntry(nom);
        using var w = new StreamWriter(e.Open(), Encoding.UTF8);
        w.Write(xml);
    }
}
