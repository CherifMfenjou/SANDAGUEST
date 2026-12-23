using System.Globalization;
using System.Text;
using NsandaGest.Core.Domain;

namespace NsandaGest.Data;

public static class PdfFichePaieRenderer
{
    private static readonly Encoding WinAnsi = Encoding.GetEncoding("ISO-8859-1");
    private static readonly CultureInfo Fr = CultureInfo.GetCultureInfo("fr-FR");

    public static byte[] Generer(BulletinPaieInfo fiche, Etablissement etb, string annee)
    {
        var logo = RessourcesEcole.LogoJpeg();
        using var ms = new MemoryStream();
        var contenu = new MemoryStream();
        Ecrire(contenu, fiche, etb, annee, logo is not null);
        var page = contenu.ToArray();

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
            "3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] " +
            $"/Resources << /Font << /F1 4 0 R /F2 5 0 R /F3 6 0 R >> {xobj} >> /Contents 7 0 R >>\nendobj\n");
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
        writer.Write($"7 0 obj\n<< /Length {page.Length} >>\nstream\n");
        writer.Flush();
        ms.Write(page, 0, page.Length);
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

        var xref = ms.Position;
        writer.Write($"xref\n0 {offsets.Count + 1}\n0000000000 65535 f \n");
        foreach (var off in offsets)
            writer.Write($"{off:D10} 00000 n \n");
        writer.Write($"trailer\n<< /Size {offsets.Count + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n");
        writer.Flush();
        return ms.ToArray();
    }

    private static void Ecrire(Stream output, BulletinPaieInfo f, Etablissement etb, string annee, bool avecLogo)
    {
        var sb = new StringBuilder();

        float left = 40f;
        float right = 555f;
        float width = right - left;
        float centre = 297.64f;
        float bleuR = 0.114f, bleuG = 0.306f, bleuB = 0.847f;
        float encreR = 0.07f, encreG = 0.09f, encreB = 0.15f;
        float grisR = 0.82f, grisG = 0.84f, grisB = 0.86f;
        float papierR = 0.95f, papierG = 0.96f, papierB = 0.96f;

        bool titulaire = f.TypeContrat == "TITULAIRE";
        string contrat = titulaire ? "Titulaire" : "Vacataire";
        string baseTexte = titulaire
            ? Fcfa(f.SalaireOuTaux) + " / mois"
            : Fcfa(f.SalaireOuTaux) + " / h";
        string periodeTexte = FormaterPeriode(f.Periode);
        string situation = Situation(f);

        Remplir(sb, bleuR, bleuG, bleuB, 0, 834, 595.28f, 8);
        Trait(sb, bleuR, bleuG, bleuB, left, 822, right, 822, 0.9f);

        RemplirTexte(sb, encreR, encreG, encreB);
        Texte(sb, "F2", 8, left, 808, "REPUBLIQUE DU CAMEROUN");
        Texte(sb, "F1", 7, left, 797, "Paix - Travail - Patrie");
        Texte(sb, "F1", 7, left, 787, "MINISTERE DES ENSEIGNEMENTS SECONDAIRES");

        Texte(sb, "F2", 8, right - 156, 808, "REPUBLIC OF CAMEROON");
        Texte(sb, "F1", 7, right - 156, 797, "Peace - Work - Fatherland");
        Texte(sb, "F1", 7, right - 156, 787, "MINISTRY OF SECONDARY EDUCATION");

        Trait(sb, grisR, grisG, grisB, left, 776, right, 776, 0.4f);

        if (avecLogo)
        {
            float lDim = 44f;
            float lX = left + 144f;
            float lY = 724f;
            sb.AppendLine("q");
            sb.AppendLine($"{Inv(lDim)} 0 0 {Inv(lDim)} {Inv(lX)} {Inv(lY)} cm /Logo Do");
            sb.AppendLine("Q");
        }

        RemplirTexte(sb, bleuR, bleuG, bleuB);
        TexteCentre(sb, "F2", 8, centre, 762, etb.Sigle);
        RemplirTexte(sb, encreR, encreG, encreB);
        TexteCentre(sb, "F2", 12, centre, 746, etb.Denomination);
        TexteCentre(sb, "F3", 8, centre, 733, (etb.Devise ?? string.Empty).Replace('–', '-').Replace('—', '-'));
        TexteCentre(sb, "F1", 8, centre, 721, $"Annee scolaire {annee}");

        Remplir(sb, papierR, papierG, papierB, left, 688, width, 26);
        Trait(sb, bleuR, bleuG, bleuB, left, 714, right, 714, 1.1f);
        Trait(sb, bleuR, bleuG, bleuB, left, 688, right, 688, 1.1f);
        RemplirTexte(sb, bleuR, bleuG, bleuB);
        TexteCentre(sb, "F2", 13, centre, 697, "FICHE DE PAIE");

        float identY = 632f;
        float identH = 46f;
        Remplir(sb, papierR, papierG, papierB, left, identY, width, identH);
        Cadre(sb, grisR, grisG, grisB, left, identY, width, identH, 0.6f);
        float[] identCols = { 210f, 95f, 120f, 90f };
        float ix = left;
        string[] identLabels = { "Enseignant", "Contrat", "Periode", "Situation" };
        string[] identValeurs = { f.AgentNomComplet, contrat, periodeTexte, situation };
        for (int i = 0; i < identCols.Length; i++)
        {
            if (i > 0)
                Trait(sb, grisR, grisG, grisB, ix, identY, ix, identY + identH, 0.4f);
            RemplirTexte(sb, 0.42f, 0.45f, 0.50f);
            Texte(sb, "F1", 7.5f, ix + 8, identY + 30, identLabels[i].ToUpperInvariant());
            RemplirTexte(sb, encreR, encreG, encreB);
            Texte(sb, "F2", 10, ix + 8, identY + 12, identValeurs[i]);
            ix += identCols[i];
        }

        var lignes = new List<(string Libelle, string Detail, string Montant, bool Fort)>
        {
            ("Base de remuneration", baseTexte, "", false),
        };
        if (titulaire)
            lignes.Add(("Heures", "Salaire fixe", "", false));
        else
            lignes.Add(("Heures visees", f.Heures.ToString("0.##", CultureInfo.InvariantCulture) + " h", "", false));
        lignes.Add(("Brut", "", Fcfa(f.Brut), false));
        lignes.Add(("Retenues", "", Fcfa(f.Retenues), false));
        lignes.Add(("Net a payer", "", Fcfa(f.Net), true));
        lignes.Add(("Deja verse", "", Fcfa(f.MontantVerse), false));
        lignes.Add(("Reste a verser", "", Fcfa(f.ResteAPayer), true));

        float[] colW = { 220f, 155f, 140f };
        string[] colT = { "Libelle", "Detail", "Montant" };
        float headH = 20f;
        float rowH = 22f;
        float tableTop = 622f;
        float tableBottom = tableTop - headH - (lignes.Count * rowH);

        Remplir(sb, bleuR, bleuG, bleuB, left, tableTop - headH, width, headH);
        RemplirTexte(sb, 1f, 1f, 1f);
        float hx = left;
        Texte(sb, "F2", 8, hx + 8, tableTop - 13, colT[0]);
        hx += colW[0];
        Texte(sb, "F2", 8, hx + 8, tableTop - 13, colT[1]);
        hx += colW[1];
        TexteDroite(sb, "F2", 8, left + width - 10, tableTop - 13, colT[2]);

        float y = tableTop - headH;
        for (int i = 0; i < lignes.Count; i++)
        {
            var ligne = lignes[i];
            y -= rowH;
            if (i % 2 == 1)
                Remplir(sb, 0.97f, 0.98f, 0.99f, left, y, width, rowH);
            if (ligne.Fort)
                Remplir(sb, papierR, papierG, papierB, left, y, width, rowH);

            RemplirTexte(sb, encreR, encreG, encreB);
            Texte(sb, ligne.Fort ? "F2" : "F1", 9, left + 8, y + 7, ligne.Libelle);
            Texte(sb, "F1", 9, left + colW[0] + 8, y + 7, ligne.Detail);
            if (!string.IsNullOrEmpty(ligne.Montant))
                TexteDroite(sb, ligne.Fort ? "F2" : "F1", 9.5f, left + width - 10, y + 7, ligne.Montant);
        }

        Cadre(sb, bleuR, bleuG, bleuB, left, tableBottom, width, tableTop - tableBottom, 0.8f);
        float vx = left + colW[0];
        Trait(sb, 0.88f, 0.90f, 0.92f, vx, tableBottom, vx, tableTop - headH, 0.35f);
        Trait(sb, 1f, 1f, 1f, vx, tableTop - headH, vx, tableTop, 0.4f);
        vx += colW[1];
        Trait(sb, 0.88f, 0.90f, 0.92f, vx, tableBottom, vx, tableTop - headH, 0.35f);
        Trait(sb, 1f, 1f, 1f, vx, tableTop - headH, vx, tableTop, 0.4f);

        float boxTop = tableBottom - 18f;
        float boxH = 58f;
        float gap = 12f;
        float boxW = (width - 2 * gap) / 3f;
        DessinerResume(sb, left, boxTop - boxH, boxW, boxH, "Net du mois", Fcfa(f.Net), bleuR, bleuG, bleuB, papierR, papierG, papierB, encreR, encreG, encreB);
        DessinerResume(sb, left + boxW + gap, boxTop - boxH, boxW, boxH, "Deja verse", Fcfa(f.MontantVerse), bleuR, bleuG, bleuB, papierR, papierG, papierB, encreR, encreG, encreB);
        DessinerResume(sb, left + 2 * (boxW + gap), boxTop - boxH, boxW, boxH, "Reste a verser", Fcfa(f.ResteAPayer), bleuR, bleuG, bleuB, papierR, papierG, papierB, encreR, encreG, encreB);

        float sigTop = boxTop - boxH - 28f;
        float sigW = (width - 16f) / 2f;
        DessinerVisa(sb, left, sigTop, sigW, "L'enseignant", null, grisR, grisG, grisB, encreR, encreG, encreB);
        DessinerVisa(sb, left + sigW + 16f, sigTop, sigW, "L'econome / Le principal", etb.NomPrincipal, grisR, grisG, grisB, encreR, encreG, encreB);

        Trait(sb, bleuR, bleuG, bleuB, left, 36, right, 36, 0.7f);
        RemplirTexte(sb, bleuR, bleuG, bleuB);
        TexteCentre(sb, "F2", 8, centre, 22, "NSANDA-GEST");

        output.Write(WinAnsi.GetBytes(sb.ToString()));
    }

    private static string Situation(BulletinPaieInfo f)
    {
        if (f.Net <= 0) return "Rien a verser";
        if (f.EstPaye) return "Solde";
        if (f.EstAvance) return "Avance";
        return "A payer";
    }

    private static string FormaterPeriode(string periode)
    {
        if (DateTime.TryParseExact(periode, "yyyy-MM", CultureInfo.InvariantCulture, DateTimeStyles.None, out var d))
            return d.ToString("MMMM yyyy", Fr);
        return periode;
    }

    private static void DessinerResume(
        StringBuilder sb, float x, float y, float w, float h,
        string label, string valeur,
        float bleuR, float bleuG, float bleuB,
        float papierR, float papierG, float papierB,
        float encreR, float encreG, float encreB)
    {
        Remplir(sb, papierR, papierG, papierB, x, y, w, h);
        Cadre(sb, bleuR, bleuG, bleuB, x, y, w, h, 0.7f);
        Remplir(sb, bleuR, bleuG, bleuB, x, y + h - 3, w, 3);
        RemplirTexte(sb, 0.42f, 0.45f, 0.50f);
        Texte(sb, "F1", 8, x + 10, y + h - 20, label.ToUpperInvariant());
        RemplirTexte(sb, encreR, encreG, encreB);
        Texte(sb, "F2", 12, x + 10, y + 12, valeur);
    }

    private static void DessinerVisa(
        StringBuilder sb, float x, float y, float w, string titre, string? nom,
        float grisR, float grisG, float grisB,
        float encreR, float encreG, float encreB)
    {
        Trait(sb, grisR, grisG, grisB, x + 8, y - 46, x + w - 8, y - 46, 0.5f);
        RemplirTexte(sb, encreR, encreG, encreB);
        TexteCentre(sb, "F2", 8, x + w / 2f, y - 60, titre);
        if (!string.IsNullOrWhiteSpace(nom))
        {
            RemplirTexte(sb, 0.42f, 0.45f, 0.50f);
            TexteCentre(sb, "F1", 8, x + w / 2f, y - 72, nom);
        }
    }

    private static void Remplir(StringBuilder sb, float r, float g, float b, float x, float y, float w, float h)
    {
        RemplirTexte(sb, r, g, b);
        sb.AppendLine($"{Inv(x)} {Inv(y)} {Inv(w)} {Inv(h)} re f");
    }

    private static void Cadre(StringBuilder sb, float r, float g, float b, float x, float y, float w, float h, float ep)
    {
        sb.AppendLine($"{Inv(r)} {Inv(g)} {Inv(b)} RG");
        sb.AppendLine($"{Inv(ep)} w");
        sb.AppendLine($"{Inv(x)} {Inv(y)} {Inv(w)} {Inv(h)} re S");
    }

    private static void Trait(StringBuilder sb, float r, float g, float b, float x1, float y1, float x2, float y2, float ep)
    {
        sb.AppendLine($"{Inv(r)} {Inv(g)} {Inv(b)} RG");
        sb.AppendLine($"{Inv(ep)} w");
        sb.AppendLine($"{Inv(x1)} {Inv(y1)} m {Inv(x2)} {Inv(y2)} l S");
    }

    private static void RemplirTexte(StringBuilder sb, float r, float g, float b)
        => sb.AppendLine($"{Inv(r)} {Inv(g)} {Inv(b)} rg");

    private static void Texte(StringBuilder sb, string font, float size, float x, float y, string text)
    {
        var e = Nettoyer(text);
        sb.AppendLine($"BT /{font} {Inv(size, 1)} Tf {Inv(x)} {Inv(y)} Td ({e}) Tj ET");
    }

    private static void TexteCentre(StringBuilder sb, string font, float size, float cx, float y, string text)
    {
        if (string.IsNullOrEmpty(text)) return;
        Texte(sb, font, size, cx - text.Length * size * 0.25f, y, text);
    }

    private static void TexteDroite(StringBuilder sb, string font, float size, float right, float y, string text)
    {
        if (string.IsNullOrEmpty(text)) return;
        Texte(sb, font, size, right - text.Length * size * 0.50f, y, text);
    }

    private static string Fcfa(int n)
        => n.ToString("#,##0", CultureInfo.InvariantCulture).Replace(',', ' ') + " FCFA";

    private static string Nettoyer(string? text)
    {
        if (string.IsNullOrEmpty(text)) return string.Empty;
        var sb = new StringBuilder();
        foreach (char c in text)
        {
            if (c == '\\') sb.Append("\\\\");
            else if (c == '(') sb.Append("\\(");
            else if (c == ')') sb.Append("\\)");
            else if (c == '\r' || c == '\n') sb.Append(' ');
            else if (c is '–' or '—') sb.Append('-');
            else sb.Append(c);
        }
        return sb.ToString();
    }

    private static string Inv(float v, int d = 2)
        => v.ToString(d == 1 ? "0.#" : "0.##", CultureInfo.InvariantCulture);
}
