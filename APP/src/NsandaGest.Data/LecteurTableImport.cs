using System.Globalization;
using System.IO.Compression;
using System.Text;
using System.Text.RegularExpressions;
using System.Xml.Linq;

namespace NsandaGest.Data;

/// <summary>
/// Convertit un fichier tabulaire (CSV, TXT, TSV, XLSX, ODS, PDF) en lignes texte
/// séparées par point-virgule, pour réutiliser les imports existants.
/// </summary>
public static class LecteurTableImport
{
    public static IReadOnlyList<string> LireLignes(string cheminOuContenu)
    {
        if (string.IsNullOrWhiteSpace(cheminOuContenu))
            return Array.Empty<string>();

        if (File.Exists(cheminOuContenu))
            return LireFichier(cheminOuContenu);

        return DecouperTexte(cheminOuContenu);
    }

    public static string LireCommeTexte(string cheminOuContenu)
        => string.Join(Environment.NewLine, LireLignes(cheminOuContenu));

    private static IReadOnlyList<string> LireFichier(string chemin)
    {
        var ext = Path.GetExtension(chemin).ToLowerInvariant();
        var octets = File.ReadAllBytes(chemin);

        if (ext is ".xls")
            throw new InvalidOperationException("Le format Excel .xls (ancien) n'est pas lu. Enregistrez le fichier en .xlsx, .ods, .csv ou .pdf.");

        if (ext is ".xlsx" or ".xlsm" || EstZipXlsx(octets))
            return TableauVersLignes(LireXlsx(octets));

        if (ext == ".ods" || EstZipOds(octets))
            return TableauVersLignes(LireOds(octets));

        if (ext == ".pdf" || EstPdf(octets))
            return LirePdf(octets);

        var texte = DecoderTexte(octets);
        if (ext == ".tsv")
            return TableauVersLignes(DecouperSeparateur(texte, '\t'));

        return DecouperTexte(texte);
    }

    private static bool EstPdf(byte[] octets)
        => octets.Length >= 4 && octets[0] == (byte)'%' && octets[1] == (byte)'P' && octets[2] == (byte)'D' && octets[3] == (byte)'F';

    private static bool EstZipXlsx(byte[] octets)
    {
        if (!EstZip(octets)) return false;
        using var zip = new ZipArchive(new MemoryStream(octets), ZipArchiveMode.Read, leaveOpen: false);
        return zip.GetEntry("xl/workbook.xml") is not null;
    }

    private static bool EstZipOds(byte[] octets)
    {
        if (!EstZip(octets)) return false;
        using var zip = new ZipArchive(new MemoryStream(octets), ZipArchiveMode.Read, leaveOpen: false);
        return zip.GetEntry("content.xml") is not null && zip.GetEntry("xl/workbook.xml") is null;
    }

    private static bool EstZip(byte[] octets)
        => octets.Length >= 2 && octets[0] == (byte)'P' && octets[1] == (byte)'K';

    private static string DecoderTexte(byte[] octets)
    {
        if (octets.Length >= 3 && octets[0] == 0xEF && octets[1] == 0xBB && octets[2] == 0xBF)
            return Encoding.UTF8.GetString(octets, 3, octets.Length - 3);
        return Encoding.UTF8.GetString(octets);
    }

    private static IReadOnlyList<string> DecouperTexte(string texte)
    {
        texte = texte.Replace("\r\n", "\n").Replace('\r', '\n');
        return texte.Split('\n');
    }

    private static List<string[]> DecouperSeparateur(string texte, char sep)
    {
        var lignes = new List<string[]>();
        foreach (var ligne in DecouperTexte(texte))
        {
            if (string.IsNullOrWhiteSpace(ligne)) continue;
            lignes.Add(ligne.Split(sep));
        }
        return lignes;
    }

    private static IReadOnlyList<string> TableauVersLignes(IReadOnlyList<string[]> table)
    {
        var lignes = new List<string>();
        foreach (var row in table)
        {
            if (row.All(string.IsNullOrWhiteSpace))
                continue;
            lignes.Add(string.Join(';', row.Select(NettoyerCellule)));
        }
        return lignes;
    }

    private static string NettoyerCellule(string? valeur)
        => (valeur ?? string.Empty).Replace('\r', ' ').Replace('\n', ' ').Replace(';', ',').Trim();

    private static IReadOnlyList<string[]> LireXlsx(byte[] octets)
    {
        using var zip = new ZipArchive(new MemoryStream(octets), ZipArchiveMode.Read, leaveOpen: false);
        var chaines = LireSharedStrings(zip);
        var feuille = zip.GetEntry("xl/worksheets/sheet1.xml")
                      ?? zip.Entries.FirstOrDefault(e => e.FullName.StartsWith("xl/worksheets/sheet", StringComparison.OrdinalIgnoreCase)
                                                         && e.FullName.EndsWith(".xml", StringComparison.OrdinalIgnoreCase));
        if (feuille is null)
            throw new InvalidOperationException("Aucune feuille Excel n'a été trouvée dans le fichier.");

        using var stream = feuille.Open();
        var doc = XDocument.Load(stream);
        var ns = doc.Root?.Name.Namespace ?? XNamespace.None;
        var table = new List<string[]>();

        foreach (var row in doc.Descendants(ns + "row"))
        {
            var cellules = new SortedDictionary<int, string>();
            foreach (var c in row.Elements(ns + "c"))
            {
                var refCell = (string?)c.Attribute("r") ?? string.Empty;
                var col = IndexColonneExcel(refCell);
                var type = (string?)c.Attribute("t");
                var brut = (c.Element(ns + "v")?.Value ?? c.Element(ns + "is")?.Value ?? string.Empty).Trim();
                var texte = type == "s" && int.TryParse(brut, out var idx) && idx >= 0 && idx < chaines.Count
                    ? chaines[idx]
                    : brut;
                cellules[col] = texte;
            }

            if (cellules.Count == 0) continue;
            var largeur = cellules.Keys.Max() + 1;
            var ligne = new string[largeur];
            foreach (var kv in cellules)
                ligne[kv.Key] = kv.Value;
            table.Add(ligne);
        }

        return table;
    }

    private static List<string> LireSharedStrings(ZipArchive zip)
    {
        var liste = new List<string>();
        var entree = zip.GetEntry("xl/sharedStrings.xml");
        if (entree is null) return liste;

        using var stream = entree.Open();
        var doc = XDocument.Load(stream);
        var ns = doc.Root?.Name.Namespace ?? XNamespace.None;
        foreach (var si in doc.Descendants(ns + "si"))
        {
            var parties = si.Descendants(ns + "t").Select(t => t.Value);
            liste.Add(string.Concat(parties));
        }
        return liste;
    }

    private static int IndexColonneExcel(string reference)
    {
        var lettres = new string(reference.TakeWhile(char.IsLetter).ToArray());
        var n = 0;
        foreach (var ch in lettres.ToUpperInvariant())
            n = n * 26 + (ch - 'A' + 1);
        return Math.Max(0, n - 1);
    }

    private static IReadOnlyList<string[]> LireOds(byte[] octets)
    {
        using var zip = new ZipArchive(new MemoryStream(octets), ZipArchiveMode.Read, leaveOpen: false);
        var entree = zip.GetEntry("content.xml")
                     ?? throw new InvalidOperationException("Le classeur ODS est incomplet (content.xml manquant).");

        using var stream = entree.Open();
        var doc = XDocument.Load(stream);
        var table = new List<string[]>();

        foreach (var row in doc.Descendants().Where(e => e.Name.LocalName == "table-row"))
        {
            var cellules = new List<string>();
            foreach (var cell in row.Elements().Where(e => e.Name.LocalName == "table-cell"))
            {
                var texte = string.Join(" ", cell.Descendants().Where(e => e.Name.LocalName == "p").Select(p => p.Value));
                var repeat = 1;
                var attr = cell.Attributes().FirstOrDefault(a => a.Name.LocalName == "number-columns-repeated");
                if (attr is not null)
                    int.TryParse(attr.Value, NumberStyles.Integer, CultureInfo.InvariantCulture, out repeat);
                for (var i = 0; i < Math.Clamp(repeat, 1, 40); i++)
                    cellules.Add(texte);
            }
            if (cellules.Any(c => !string.IsNullOrWhiteSpace(c)))
                table.Add(cellules.ToArray());
        }

        return table;
    }

    private static IReadOnlyList<string> LirePdf(byte[] octets)
    {
        var brut = Encoding.Latin1.GetString(octets);
        var extraits = new List<(float X, float Y, string Texte)>();
        var motif = new Regex(
            @"(?<x>-?\d+(?:\.\d+)?)\s+(?<y>-?\d+(?:\.\d+)?)\s+Td\s+\((?<t>(?:\\.|[^\\)])*)\)\s+Tj",
            RegexOptions.Compiled);

        foreach (Match m in motif.Matches(brut))
        {
            var x = float.Parse(m.Groups["x"].Value, CultureInfo.InvariantCulture);
            var y = float.Parse(m.Groups["y"].Value, CultureInfo.InvariantCulture);
            extraits.Add((x, y, DecoderChainePdf(m.Groups["t"].Value)));
        }

        if (extraits.Count == 0)
        {
            var simples = Regex.Matches(brut, @"\((?<t>(?:\\.|[^\\)])*)\)\s+Tj");
            var textes = simples.Select(m => DecoderChainePdf(m.Groups["t"].Value))
                .Where(t => !string.IsNullOrWhiteSpace(t))
                .ToList();
            if (textes.Count == 0)
                throw new InvalidOperationException("Ce PDF ne contient pas de texte extractible (scan ou image). Exportez-le en Excel, ODS ou CSV.");
            return textes;
        }

        var lignes = extraits
            .GroupBy(e => Math.Round(e.Y, 0))
            .OrderByDescending(g => g.Key)
            .Select(g => string.Join(';', g.OrderBy(e => e.X).Select(e => NettoyerCellule(e.Texte))))
            .Where(l => !string.IsNullOrWhiteSpace(l))
            .ToList();

        return lignes;
    }

    private static string DecoderChainePdf(string texte)
    {
        var sb = new StringBuilder();
        for (var i = 0; i < texte.Length; i++)
        {
            if (texte[i] == '\\' && i + 1 < texte.Length)
            {
                var n = texte[++i];
                sb.Append(n switch
                {
                    'n' => '\n',
                    'r' => '\r',
                    't' => '\t',
                    '(' => '(',
                    ')' => ')',
                    '\\' => '\\',
                    _ => n
                });
            }
            else sb.Append(texte[i]);
        }
        return sb.ToString();
    }
}
