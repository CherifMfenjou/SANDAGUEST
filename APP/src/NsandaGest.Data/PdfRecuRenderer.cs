using System.Globalization;
using System.Text;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Langue;

namespace NsandaGest.Data;

public static class PdfRecuRenderer
{
    private static readonly Encoding WinAnsi = Encoding.GetEncoding("ISO-8859-1");
    private static readonly CultureInfo Fr = CultureInfo.GetCultureInfo("fr-FR");

    public static byte[] Generer(
        EcritureCaisse ecriture,
        RecuDetail? detail,
        Etablissement etablissement,
        string anneeCode)
    {
        var logo = RessourcesEcole.LogoJpeg();
        using var ms = new MemoryStream();
        var streamContent = new MemoryStream();
        EcrireContenu(streamContent, ecriture, detail, etablissement, anneeCode, logo is not null);
        byte[] pageContentBytes = streamContent.ToArray();

        var offsets = new List<long>();
        var writer = new StreamWriter(ms, Encoding.ASCII, leaveOpen: true);

        writer.Write("%PDF-1.4\n%\xE2\xE3\xCF\xD3\n");
        writer.Flush();

        offsets.Add(ms.Position);
        writer.Write("1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n");
        writer.Flush();

        offsets.Add(ms.Position);
        writer.Write("2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n");
        writer.Flush();

        var xobj = logo is not null ? "/XObject << /Logo 8 0 R >>" : "";
        offsets.Add(ms.Position);
        writer.Write(
            "3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 419.53 595.28] " +
            $"/Resources << /Font << /F1 4 0 R /F2 5 0 R /F3 6 0 R >> {xobj} >> " +
            "/Contents 7 0 R >>\nendobj\n");
        writer.Flush();

        offsets.Add(ms.Position);
        writer.Write("4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>\nendobj\n");
        writer.Flush();

        offsets.Add(ms.Position);
        writer.Write("5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>\nendobj\n");
        writer.Flush();

        offsets.Add(ms.Position);
        writer.Write("6 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Oblique /Encoding /WinAnsiEncoding >>\nendobj\n");
        writer.Flush();

        offsets.Add(ms.Position);
        writer.Write($"7 0 obj\n<< /Length {pageContentBytes.Length} >>\nstream\n");
        writer.Flush();
        ms.Write(pageContentBytes, 0, pageContentBytes.Length);
        writer.Write("\nendstream\nendobj\n");
        writer.Flush();

        if (logo is JpegInfo lg)
        {
            offsets.Add(ms.Position);
            writer.Write($"8 0 obj\n<< /Type /XObject /Subtype /Image /Width {lg.Largeur} /Height {lg.Hauteur} " +
                         $"/ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length {lg.Octets.Length} >>\nstream\n");
            writer.Flush();
            ms.Write(lg.Octets, 0, lg.Octets.Length);
            writer.Write("\nendstream\nendobj\n");
            writer.Flush();
        }

        long startXref = ms.Position;
        writer.Write($"xref\n0 {offsets.Count + 1}\n");
        writer.Write("0000000000 65535 f \n");
        foreach (var off in offsets)
            writer.Write($"{off:D10} 00000 n \n");

        writer.Write($"trailer\n<< /Size {offsets.Count + 1} /Root 1 0 R >>\n");
        writer.Write($"startxref\n{startXref}\n%%EOF\n");
        writer.Flush();

        return ms.ToArray();
    }

    private static void EcrireContenu(
        Stream output,
        EcritureCaisse ecr,
        RecuDetail? detail,
        Etablissement etb,
        string annee,
        bool avecLogo)
    {
        var sb = new StringBuilder();
        float pageW = 419.53f;
        float left = 28f;
        float right = 391.53f;
        float width = right - left;

        float navyR = 0.055f, navyG = 0.090f, navyB = 0.149f; // #0E1726
        float orangeR = 0.902f, orangeG = 0.353f, orangeB = 0.122f; // #E65A1F
        float encreR = 0.118f, encreG = 0.161f, encreB = 0.231f; // #1E293B
        float grisR = 0.88f, grisG = 0.90f, grisB = 0.93f;

        var ecrEff = detail?.Ecriture ?? ecr;
        var eleve = detail?.Eleve;
        var vents = detail?.Ventilation ?? Array.Empty<VentilationPoste>();
        int? solde = detail is null ? null : detail.SoldeRestant;

        bool estAnglais = LangueUi.EstAnglais
            || ContexteSession.Courant?.SousSysteme == SousSystemeScolaire.Anglophone
            || (eleve?.ClasseLibelle?.StartsWith("Form", StringComparison.OrdinalIgnoreCase) == true)
            || (eleve?.ClasseLibelle?.StartsWith("Class", StringComparison.OrdinalIgnoreCase) == true);

        // Liseré supérieur aux couleurs du CSPBN
        AppendColorFill(sb, orangeR, orangeG, orangeB);
        sb.AppendLine($"{left.Inv()} 584 m {right.Inv()} 584 l 2.5 w S");
        sb.AppendLine("0.5 w");

        // Section En-tête : 3 blocs parfaitement proportionnés sans aucun chevauchement
        // 1. Logo officiel à gauche
        if (avecLogo)
        {
            float logoDim = 50f;
            float logoX = left;
            float logoY = 524f;
            sb.AppendLine("q");
            sb.AppendLine($"{logoDim.Inv()} 0 0 {logoDim.Inv()} {logoX.Inv()} {logoY.Inv()} cm /Logo Do");
            sb.AppendLine("Q");
        }

        // 2. Bloc Établissement au centre-gauche (découpé sur 2 lignes pour ne jamais déborder)
        float etabX = avecLogo ? left + 58f : left;
        AppendColorFill(sb, navyR, navyG, navyB);
        if (estAnglais)
        {
            AppendText(sb, "F2", 8.5f, etabX, 568, "BILINGUAL SECONDARY COLLEGE");
            AppendText(sb, "F2", 8.5f, etabX, 557, "NSANDAMOUN");
        }
        else
        {
            AppendText(sb, "F2", 8.5f, etabX, 568, "COLLEGE POLYVALENT BILINGUE");
            AppendText(sb, "F2", 8.5f, etabX, 557, "NSANDAMOUN");
        }
        AppendColorFill(sb, orangeR, orangeG, orangeB);
        var devise = estAnglais ? "Excellence - Discipline - Success" : Nettoyer(etb.Devise);
        AppendText(sb, "F3", 7f, etabX, 546, $"{Nettoyer(etb.Sigle)}  ·  {devise}");
        AppendColorFill(sb, encreR, encreG, encreB);
        var localite = string.IsNullOrWhiteSpace(etb.Localite) ? LocaliteEcole.Affichee : etb.Localite;
        AppendText(sb, "F1", 7f, etabX, 536, $"{localite}  ·  {(estAnglais ? "P.O. Box 72 Magba" : "BP 72 Magba")}");
        if (!string.IsNullOrWhiteSpace(etb.Telephone))
            AppendText(sb, "F1", 7f, etabX, 526, $"Tel: {etb.Telephone}");

        // 3. Bloc Officiel Cameroun à droite (aligné à droite)
        AppendColorFill(sb, navyR, navyG, navyB);
        AppendTextRightApprox(sb, "F2", 7.5f, right, 568, estAnglais ? "REPUBLIC OF CAMEROON" : "REPUBLIQUE DU CAMEROUN");
        AppendColorFill(sb, encreR, encreG, encreB);
        AppendTextRightApprox(sb, "F1", 6.5f, right, 557, estAnglais ? "Peace - Work - Fatherland" : "Paix - Travail - Patrie");
        AppendColorStroke(sb, orangeR, orangeG, orangeB);
        sb.AppendLine($"{(right - 40f).Inv()} 551 m {right.Inv()} 551 l 1 w S");
        sb.AppendLine("0.5 w");
        AppendColorFill(sb, encreR, encreG, encreB);
        AppendTextRightApprox(sb, "F1", 6.5f, right, 543, estAnglais ? "MINESEC / SDO NOUN" : "MINESEC / DDES NOUN");

        // Filet séparateur en-tête
        AppendColorStroke(sb, grisR, grisG, grisB);
        sb.AppendLine($"{left.Inv()} 518 m {right.Inv()} 518 l 0.7 w S");
        AppendColorStroke(sb, orangeR, orangeG, orangeB);
        sb.AppendLine($"{left.Inv()} 518 m {(left + 48f).Inv()} 518 l 1.6 w S");
        sb.AppendLine("0.5 w");

        // Bloc Titre REÇU DE CAISSE / CASH RECEIPT
        float cardY = 512f;
        AppendColorFill(sb, navyR, navyG, navyB);
        AppendText(sb, "F2", 13, left, cardY - 14, estAnglais ? "OFFICIAL CASH RECEIPT" : "RECU DE CAISSE");
        AppendColorFill(sb, orangeR, orangeG, orangeB);
        AppendText(sb, "F2", 8, left, cardY - 26, LibelleType(ecrEff.Type, estAnglais).ToUpperInvariant());

        AppendColorFill(sb, 0.45f, 0.49f, 0.55f);
        AppendText(sb, "F1", 7.5f, right - 110, cardY - 14, estAnglais ? "Receipt No" : "N de piece");
        AppendColorFill(sb, navyR, navyG, navyB);
        AppendText(sb, "F2", 11, right - 110, cardY - 26, ecrEff.NumeroPiece);

        AppendColorStroke(sb, grisR, grisG, grisB);
        sb.AppendLine($"{left.Inv()} {(cardY - 34f).Inv()} m {right.Inv()} {(cardY - 34f).Inv()} l 0.5 w S");

        float infoY = cardY - 44f;

        float col2 = left + 190f;
        LigneInfo(sb, left + 8, infoY - 14, estAnglais ? "Date" : "Date", FormaterDate(ecrEff.DateOperation));
        LigneInfo(sb, col2, infoY - 14, estAnglais ? "Academic year" : "Annee", string.IsNullOrWhiteSpace(annee) ? "" : annee);
        LigneInfo(sb, left + 8, infoY - 30, estAnglais ? "Student" : "Eleve", eleve?.NomComplet ?? "");
        LigneInfo(sb, col2, infoY - 30, estAnglais ? "Student ID" : "Matricule", eleve?.Matricule ?? "");
        LigneInfo(sb, left + 8, infoY - 46, estAnglais ? "Class" : "Classe", eleve?.ClasseLibelle ?? "");
        LigneInfo(sb, col2, infoY - 46, estAnglais ? "Method" : "Mode", LibelleMode(ecrEff.ModeReglement, estAnglais));
        LigneInfo(sb, left + 8, infoY - 62, estAnglais ? "Payer" : "Payeur", string.IsNullOrWhiteSpace(ecrEff.NomPayeur) ? "" : ecrEff.NomPayeur!);
        LigneInfo(sb, col2, infoY - 62, estAnglais ? "Guardian" : "Tuteur", eleve is null ? "" : eleve.TuteurNom);

        float montantY = infoY - 84f;
        AppendColorStroke(sb, grisR, grisG, grisB);
        sb.AppendLine($"{left.Inv()} {montantY.Inv()} m {right.Inv()} {montantY.Inv()} l 0.7 w S");
        AppendColorFill(sb, 0.45f, 0.49f, 0.55f);
        AppendText(sb, "F1", 7.5f, left, montantY - 14, estAnglais ? "AMOUNT RECEIVED" : "MONTANT ENCAISSE");
        AppendColorFill(sb, navyR, navyG, navyB);
        AppendText(sb, "F2", 17, left, montantY - 34, FormaterMontant(ecrEff.Montant));
        AppendColorStroke(sb, grisR, grisG, grisB);
        sb.AppendLine($"{left.Inv()} {(montantY - 42f).Inv()} m {right.Inv()} {(montantY - 42f).Inv()} l 0.5 w S");

        float tableY = montantY - 60f;
        AppendText(sb, "F2", 9, left, tableY, estAnglais ? "Payment breakdown" : "Ventilation du versement");

        float rowY = tableY - 16f;
        AppendText(sb, "F2", 8, left + 8, rowY, estAnglais ? "Item" : "Poste");
        AppendText(sb, "F2", 8, right - 90, rowY, estAnglais ? "Amount" : "Montant");

        if (vents.Count == 0)
        {
            rowY -= 16f;
            AppendColorFill(sb, 0.37f, 0.40f, 0.45f);
            AppendText(sb, "F1", 8, left + 8, rowY, estAnglais ? "Direct payment" : "Versement unique");
            AppendText(sb, "F1", 8, right - 90, rowY, FormaterMontant(ecrEff.Montant));
        }
        else
        {
            foreach (var v in vents)
            {
                rowY -= 16f;
                AppendColorFill(sb, 0.17f, 0.20f, 0.25f);
                var libPoste = estAnglais ? FraisScolaires.LibellePoste(v.PosteLibelle, "en") : v.PosteLibelle;
                AppendText(sb, "F1", 8, left + 8, rowY, libPoste);
                AppendText(sb, "F1", 8, right - 90, rowY, FormaterMontant(v.MontantImpute));
            }
        }

        rowY -= 10f;
        AppendColorStroke(sb, 0.82f, 0.84f, 0.86f);
        sb.AppendLine("0.6 w");
        sb.AppendLine($"{left.Inv()} {rowY.Inv()} m {right.Inv()} {rowY.Inv()} l S");

        rowY -= 16f;
        AppendColorFill(sb, 0, 0, 0);
        AppendText(sb, "F2", 9, left + 8, rowY, estAnglais ? "Total received" : "Total encaisse");
        AppendText(sb, "F2", 9, right - 90, rowY, FormaterMontant(ecrEff.Montant));

        if (solde.HasValue)
        {
            rowY -= 16f;
            AppendColorFill(sb, 0.17f, 0.20f, 0.25f);
            AppendText(sb, "F2", 9, left + 8, rowY, estAnglais ? "Remaining balance after payment" : "Solde restant apres ce versement");
            AppendText(sb, "F2", 9, right - 90, rowY, FormaterMontant(solde.Value));
        }

        if (!string.IsNullOrWhiteSpace(ecrEff.Motif))
        {
            rowY -= 18f;
            AppendColorFill(sb, 0.37f, 0.40f, 0.45f);
            AppendText(sb, "F3", 8, left + 8, rowY, (estAnglais ? "Reason : " : "Motif : ") + ecrEff.Motif);
        }

        // Signatures
        float sigY = Math.Max(78f, rowY - 48f);
        AppendColorFill(sb, 0.29f, 0.33f, 0.39f);
        AppendText(sb, "F2", 8, left + 8, sigY, estAnglais ? "Payer's signature" : "Le payeur");
        AppendText(sb, "F2", 8, right - 110, sigY, estAnglais ? "Cashier's signature" : "Le caissier");
        AppendColorStroke(sb, 0.82f, 0.84f, 0.86f);
        sb.AppendLine("0.6 w");
        sb.AppendLine($"{(left + 8f).Inv()} {(sigY - 28f).Inv()} m {(left + 130f).Inv()} {(sigY - 28f).Inv()} l S");
        sb.AppendLine($"{(right - 130f).Inv()} {(sigY - 28f).Inv()} m {right.Inv()} {(sigY - 28f).Inv()} l S");

        sb.AppendLine("0.4 w");
        sb.AppendLine($"{left.Inv()} 36 m {right.Inv()} 36 l S");
        AppendColorFill(sb, 0, 0, 0);
        AppendTextCenter(sb, "F1", 8, pageW / 2f, 22, estAnglais ? "Please keep this receipt." : "Conservez ce recu.");
        AppendTextCenter(sb, "F1", 7, pageW / 2f, 11, estAnglais ? $"Issued on {DateTime.Now:dd/MM/yyyy HH:mm}" : $"Edite le {DateTime.Now:dd/MM/yyyy HH:mm}");

        byte[] rawBytes = WinAnsi.GetBytes(sb.ToString());
        output.Write(rawBytes, 0, rawBytes.Length);
    }

    private static void LigneInfo(StringBuilder sb, float x, float y, string label, string valeur)
    {
        AppendColorFill(sb, 0.45f, 0.49f, 0.55f);
        AppendText(sb, "F1", 7, x, y, label.ToUpperInvariant());
        AppendColorFill(sb, 0.12f, 0.16f, 0.22f);
        AppendText(sb, "F2", 9, x + 52, y, string.IsNullOrWhiteSpace(valeur) ? "" : valeur);
    }

    private static string LibelleType(string type, bool estAnglais = false) => type switch
    {
        "ENCAISSEMENT" => estAnglais ? "Collection" : "Encaissement",
        "CONTRE_PASSATION" => estAnglais ? "Reversal" : "Contre-passation",
        "SORTIE" => estAnglais ? "Cash outlay" : "Sortie de caisse",
        _ => type
    };

    private static string LibelleMode(string mode, bool estAnglais = false) => mode.Trim().ToUpperInvariant() switch
    {
        "ESPECES" or "ESPÈCES" or "CASH" => estAnglais ? "Cash" : "Espèces",
        "MOBILE_MONEY" or "MOBILE" => "Mobile Money",
        "CHEQUE" or "CHÈQUE" => estAnglais ? "Cheque" : "Chèque",
        _ => mode
    };

    private static string FormaterMontant(int montant)
        => montant.ToString("#,##0", CultureInfo.InvariantCulture).Replace(',', ' ') + " FCFA";

    private static List<string> CouperLignes(string texte, int max)
    {
        var lignes = new List<string>();
        if (string.IsNullOrWhiteSpace(texte)) return lignes;
        texte = texte.Trim();
        if (texte.Length <= max)
        {
            lignes.Add(texte);
            return lignes;
        }
        var idx = texte.LastIndexOf(' ', Math.Min(max, texte.Length - 1));
        if (idx < 8) idx = max;
        lignes.Add(texte[..idx].Trim());
        var reste = texte[idx..].Trim();
        if (reste.Length > 0) lignes.Add(reste);
        return lignes;
    }

    private static string FormaterDate(string date)
    {
        if (DateTime.TryParse(date, CultureInfo.InvariantCulture, DateTimeStyles.None, out var d)
            || DateTime.TryParseExact(date, new[] { "yyyy-MM-dd", "yyyy-MM-dd HH:mm:ss", "dd/MM/yyyy" },
                CultureInfo.InvariantCulture, DateTimeStyles.None, out d))
            return d.ToString("dd/MM/yyyy", Fr);
        return date;
    }

    private static void AppendColorStroke(StringBuilder sb, float r, float g, float b)
        => sb.AppendLine($"{r.Inv()} {g.Inv()} {b.Inv()} RG");

    private static void AppendColorFill(StringBuilder sb, float r, float g, float b)
        => sb.AppendLine($"{r.Inv()} {g.Inv()} {b.Inv()} rg");

    private static void AppendText(StringBuilder sb, string font, float size, float x, float y, string text)
    {
        var escaped = NettoyerEtEchapper(text);
        sb.AppendLine($"BT /{font} {size.Inv(1)} Tf {x.Inv()} {y.Inv()} Td ({escaped}) Tj ET");
    }

    private static void AppendTextRightApprox(StringBuilder sb, string font, float size, float rightX, float y, string text)
    {
        if (string.IsNullOrEmpty(text)) return;
        var k = text.Count(char.IsUpper) >= text.Length * 0.45 ? 0.68f : 0.52f;
        AppendText(sb, font, size, rightX - text.Length * size * k, y, text);
    }

    private static void AppendTextCenter(StringBuilder sb, string font, float size, float centerX, float y, string text)
    {
        if (string.IsNullOrEmpty(text)) return;
        float estimatedCharWidth = size * 0.50f;
        float x = centerX - (text.Length * estimatedCharWidth / 2f);
        AppendText(sb, font, size, x, y, text);
    }

    private static string Nettoyer(string? text)
    {
        if (string.IsNullOrWhiteSpace(text)) return string.Empty;
        return text.Replace('–', '-').Replace('—', '-').Trim();
    }

    private static string NettoyerEtEchapper(string text)
    {
        if (string.IsNullOrEmpty(text)) return string.Empty;
        var sb = new StringBuilder();
        foreach (char c in text)
        {
            if (c == '\\') sb.Append("\\\\");
            else if (c == '(') sb.Append("\\(");
            else if (c == ')') sb.Append("\\)");
            else if (c == '\r' || c == '\n') sb.Append(' ');
            else if (c == '–' || c == '—') sb.Append('-');
            else sb.Append(c);
        }
        return sb.ToString();
    }

    private static string Inv(this float v, int decimals = 2)
        => v.ToString(decimals == 1 ? "0.#" : "0.##", CultureInfo.InvariantCulture);
}
