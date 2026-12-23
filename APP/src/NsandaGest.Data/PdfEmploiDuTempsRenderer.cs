using System.Globalization;
using System.Text;
using NsandaGest.Core.Domain;

namespace NsandaGest.Data;

public static class PdfEmploiDuTempsRenderer
{
    private static readonly Encoding WinAnsi = Encoding.GetEncoding("ISO-8859-1");

    public static byte[] Generer(GrilleEdt grille, Etablissement etb, string annee)
    {
        var logo = RessourcesEcole.LogoJpeg();
        using var ms = new MemoryStream();
        var contenu = new MemoryStream();
        Ecrire(contenu, grille, etb, annee, logo is not null);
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
        offsets.Add(ms.Position);
        var xobj = logo is not null ? "/XObject << /Logo 8 0 R >>" : "";
        writer.Write(
            "3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 841.89 595.28] " +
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

    private static void Ecrire(Stream output, GrilleEdt grille, Etablissement etb, string annee, bool avecLogo)
    {
        var sb = new StringBuilder();
        float pageW = 841.89f, pageH = 595.28f;
        float left = 24f;
        float right = pageW - 24f;
        float width = right - left;
        float centre = pageW / 2f;
        float navyR = 0.055f, navyG = 0.090f, navyB = 0.149f;     // #0E1726 Navy
        float orangeR = 0.902f, orangeG = 0.353f, orangeB = 0.122f; // #E65A1F Orange safran
        float encreR = 0.118f, encreG = 0.161f, encreB = 0.231f;   // #1E293B Encre
        float grisR = 0.88f, grisG = 0.89f, grisB = 0.93f;         // Bordures
        float papierR = 0.97f, papierG = 0.98f, papierB = 0.99f;   // Fond alterné
        var anglo = ContexteSession.Courant?.SousSysteme == SousSystemeScolaire.Anglophone;
        var primaire = ContexteSession.Courant?.EstPrimaire == true;
        var langue = anglo ? "en" : "fr";
        var localite = string.IsNullOrWhiteSpace(etb.Localite) ? LocaliteEcole.Affichee : etb.Localite;

        // Fond de page blanc pur
        Remplir(sb, 1, 1, 1, 0, 0, pageW, pageH);

        // Bandeau fin institutionnel supérieur (Navy + Orange)
        Remplir(sb, navyR, navyG, navyB, 0, pageH - 4, pageW, 4);
        Remplir(sb, orangeR, orangeG, orangeB, 0, pageH - 6, pageW, 2);

        // 1. En-tête officiel gauche (Français)
        RemplirTexte(sb, navyR, navyG, navyB);
        Texte(sb, "F2", 8f, left, pageH - 22, "REPUBLIQUE DU CAMEROUN");
        RemplirTexte(sb, encreR, encreG, encreB);
        Texte(sb, "F1", 7f, left, pageH - 33, "Paix - Travail - Patrie");
        Texte(sb, "F1", 6.5f, left, pageH - 44,
            primaire ? "MINISTERE DE L'EDUCATION DE BASE" : "MINISTERE DES ENSEIGNEMENTS SECONDAIRES");
        RemplirTexte(sb, 0.42f, 0.45f, 0.50f);
        Texte(sb, "F3", 6f, left, pageH - 54, "DELEGATION REGIONALE DE L'OUEST  ·  DDE DU NOUN");

        // 2. En-tête officiel droite (Anglais)
        RemplirTexte(sb, navyR, navyG, navyB);
        TexteDroite(sb, "F2", 8f, right, pageH - 22, "REPUBLIC OF CAMEROON");
        RemplirTexte(sb, encreR, encreG, encreB);
        TexteDroite(sb, "F1", 7f, right, pageH - 33, "Peace - Work - Fatherland");
        TexteDroite(sb, "F1", 6.5f, right, pageH - 44,
            primaire ? "MINISTRY OF BASIC EDUCATION" : "MINISTRY OF SECONDARY EDUCATION");
        RemplirTexte(sb, 0.42f, 0.45f, 0.50f);
        TexteDroite(sb, "F3", 6f, right, pageH - 54, "REGIONAL DELEGATION FOR THE WEST  ·  NOUN");

        // 3. Logo officiel au sommet, centré entre les deux blocs républicains
        if (avecLogo)
        {
            float logoDim = 52f;
            float logoX = centre - logoDim / 2f;
            float logoY = pageH - 62f;
            sb.AppendLine("q");
            sb.AppendLine($"{Inv(logoDim)} 0 0 {Inv(logoDim)} {Inv(logoX)} {Inv(logoY)} cm /Logo Do");
            sb.AppendLine("Q");
        }

        // Filet séparateur sous l'en-tête officiel
        Trait(sb, grisR, grisG, grisB, left, pageH - 68, right, pageH - 68, 0.6f);

        // 4. Bloc Identité de l'établissement
        var denomination = etb.Denomination ?? "COLLEGE POLYVALENT BILINGUE NSANDAMOUN";
        RemplirTexte(sb, navyR, navyG, navyB);
        TexteCentre(sb, "F2", 12.5f, centre, 510, denomination);

        RemplirTexte(sb, orangeR, orangeG, orangeB);
        var sigleDevise = $"{etb.Sigle}   ·   {(etb.Devise ?? string.Empty).Replace('–', '-').Replace('—', '-')}";
        TexteCentre(sb, "F2", 8.5f, centre, 497, sigleDevise);

        RemplirTexte(sb, 0.42f, 0.45f, 0.50f);
        TexteCentre(sb, "F3", 7.5f, centre, 485, $"{localite}  ·  Cameroun");

        // 5. Bannière Emploi du Temps
        Remplir(sb, navyR, navyG, navyB, left, 454, width, 22);
        Remplir(sb, orangeR, orangeG, orangeB, left, 452, width, 2);
        RemplirTexte(sb, 1, 1, 1);
        TexteCentre(sb, "F2", 11, centre, 461,
            $"{(anglo ? "TIMETABLE" : "EMPLOI DU TEMPS")}   ·   {grille.ClasseLibelle}   ·   {annee}");

        float gridTop = 446f;
        float gridBottom = 36f;
        float colHeure = 86f;
        float colJour = (width - colHeure) / 5f;
        int nbLignes = Math.Max(1, grille.Creneaux.Count);
        float headerH = 22f;
        float rowH = Math.Min(38f, (gridTop - gridBottom - headerH) / nbLignes);
        float tableH = headerH + rowH * nbLignes;
        float tableY = gridTop - tableH;

        Remplir(sb, navyR, navyG, navyB, left, gridTop - headerH, width, headerH);
        RemplirTexte(sb, 0.78f, 0.82f, 0.93f);
        Texte(sb, "F2", 8, left + 10, gridTop - 15, anglo ? "TIME" : "HORAIRE");
        for (int j = 0; j < 5; j++)
        {
            float x = left + colHeure + j * colJour;
            Trait(sb, 0.18f, 0.22f, 0.38f, x, tableY, x, gridTop, 0.5f);
            RemplirTexte(sb, 1, 1, 1);
            TexteCentre(sb, "F2", 9, x + colJour / 2f, gridTop - 15, JourSemaine.Libelle(j + 1, langue).ToUpperInvariant());
        }

        var parCellule = grille.Seances.ToDictionary(s => (s.Jour, s.CreneauId));

        for (int i = 0; i < grille.Creneaux.Count; i++)
        {
            var creneau = grille.Creneaux[i];
            float y = gridTop - headerH - (i + 1) * rowH;
            if (i % 2 == 0 && !creneau.EstPause)
                Remplir(sb, papierR, papierG, papierB, left, y, width, rowH);
            if (creneau.EstPause)
                Remplir(sb, 0.07f, 0.07f, 0.11f, left, y, width, rowH);

            Trait(sb, grisR, grisG, grisB, left, y, right, y, 0.35f);

            RemplirTexte(sb, creneau.EstPause ? 1f : encreR, creneau.EstPause ? 1f : encreG, creneau.EstPause ? 1f : encreB);
            Texte(sb, "F2", 7, left + 8, y + rowH - 13, creneau.Plage);
            RemplirTexte(sb, creneau.EstPause ? 0.78f : 0.42f, creneau.EstPause ? 0.82f : 0.45f, creneau.EstPause ? 0.93f : 0.50f);
            Texte(sb, "F1", 6.5f, left + 8, y + 6, creneau.LibellePour(langue));

            if (creneau.EstPause)
            {
                RemplirTexte(sb, 1, 1, 1);
                TexteCentre(sb, "F2", 9, centre, y + rowH / 2f - 3, creneau.LibellePour(langue).ToUpperInvariant());
                continue;
            }

            for (int j = 1; j <= 5; j++)
            {
                float x = left + colHeure + (j - 1) * colJour;
                if (!parCellule.TryGetValue((j, creneau.Id), out var seance))
                    continue;

                Remplir(sb, 1, 1, 1, x + 2, y + 2, colJour - 4, rowH - 4);
                Remplir(sb, orangeR, orangeG, orangeB, x + 2, y + 2, 3.2f, rowH - 4);
                RemplirTexte(sb, navyR, navyG, navyB);
                Texte(sb, "F2", 8, x + 9, y + rowH - 14, Tronquer(seance.MatiereLibelle, 24));
                RemplirTexte(sb, 0.35f, 0.38f, 0.42f);
                Texte(sb, "F1", 6.5f, x + 9, y + rowH - 25, Tronquer(seance.AgentNomComplet, 26));
                if (!string.IsNullOrWhiteSpace(seance.Salle) && rowH >= 32)
                {
                    RemplirTexte(sb, orangeR, orangeG, orangeB);
                    Texte(sb, "F3", 6, x + 9, y + 6, Tronquer(seance.Salle, 22));
                }
            }
        }

        Cadre(sb, navyR, navyG, navyB, left, tableY, width, tableH, 1.1f);
        Trait(sb, navyR, navyG, navyB, left + colHeure, tableY, left + colHeure, gridTop, 0.8f);

        // Pied de page institutionnel
        Remplir(sb, navyR, navyG, navyB, 0, 0, pageW, 26);
        Remplir(sb, orangeR, orangeG, orangeB, 0, 26, pageW, 2);
        RemplirTexte(sb, 1, 1, 1);
        Texte(sb, "F1", 7.5f, left, 10, $"{localite}   ·   NSANDA-GEST");
        TexteCentre(sb, "F1", 7.5f, centre, 10, anglo ? "Internal document" : "Document interne");
        var signataire = primaire
            ? (anglo ? "The Head teacher" : "Le directeur")
            : (anglo ? "The Principal" : "Le principal");
        TexteDroite(sb, "F2", 8, right, 10,
            string.IsNullOrWhiteSpace(etb.NomPrincipal) ? signataire : $"{signataire}  ·  {etb.NomPrincipal}");

        var bytes = WinAnsi.GetBytes(sb.ToString());
        output.Write(bytes, 0, bytes.Length);
    }

    private static void TexteDroite(StringBuilder sb, string font, float size, float xDroit, float y, string text)
    {
        if (string.IsNullOrEmpty(text)) return;
        var k = text.Count(char.IsUpper) >= text.Length * 0.45 ? 0.66f : 0.52f;
        Texte(sb, font, size, xDroit - text.Length * size * k, y, text);
    }

    private static string Tronquer(string? texte, int max)
    {
        if (string.IsNullOrWhiteSpace(texte)) return string.Empty;
        return texte.Length <= max ? texte : texte[..(max - 1)] + ".";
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
        sb.AppendLine($"BT /{font} {Inv(size, 1)} Tf {Inv(x)} {Inv(y)} Td ({Nettoyer(text)}) Tj ET");
    }

    private static void TexteCentre(StringBuilder sb, string font, float size, float cx, float y, string text)
    {
        if (string.IsNullOrEmpty(text)) return;
        var k = text.Count(char.IsUpper) >= text.Length * 0.45 ? 0.33f : 0.25f;
        Texte(sb, font, size, cx - text.Length * size * k, y, text);
    }

    private static string Nettoyer(string? text)
    {
        if (string.IsNullOrEmpty(text)) return string.Empty;
        var sb = new StringBuilder();
        foreach (char c in text)
        {
            if (c == '\\') sb.Append("\\\\");
            else if (c == '(') sb.Append("\\(");
            else if (c == ')') sb.Append("\\)");
            else if (c is '\r' or '\n') sb.Append(' ');
            else if (c is '–' or '—') sb.Append('-');
            else sb.Append(c);
        }
        return sb.ToString();
    }

    private static string Inv(float v, int d = 2)
        => v.ToString(d == 1 ? "0.#" : "0.##", CultureInfo.InvariantCulture);
}
