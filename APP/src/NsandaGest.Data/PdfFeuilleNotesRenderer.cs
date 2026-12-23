using System.Globalization;
using System.Text;
using NsandaGest.Core.Domain;

namespace NsandaGest.Data;

public static class PdfFeuilleNotesRenderer
{
    private static readonly Encoding WinAnsi = Encoding.GetEncoding("ISO-8859-1");

    public sealed record LigneFeuille(
        string Matricule,
        string Nom,
        string Prenoms,
        string Int,
        string Dev,
        string Seq);

    public static byte[] Generer(
        string denomination,
        string annee,
        string sequenceLibelle,
        string classeLibelle,
        string matiereLibelle,
        string sequenceId,
        string classeId,
        string matiereId,
        IReadOnlyList<LigneFeuille> lignes,
        string? sigle = null,
        string? devise = null,
        string? localite = null,
        bool estPrimaire = false)
    {
        var logo = RessourcesEcole.LogoJpeg();
        var etbDenom = string.IsNullOrWhiteSpace(denomination)
            ? "COLLEGE POLYVALENT BILINGUE NSANDAMOUN"
            : denomination.ToUpperInvariant();
        var etbSigle = string.IsNullOrWhiteSpace(sigle) ? "CSPBN" : sigle;
        var etbDevise = string.IsNullOrWhiteSpace(devise) ? "Travail - Rigueur - Réussite" : devise;
        var etbLoc = string.IsNullOrWhiteSpace(localite) ? LocaliteEcole.Affichee : localite;

        // Découpage multi-pages intelligent
        // Page 1 : 26 élèves max avec grand en-tête + cartouche + signatures
        // Pages suivantes : 34 élèves max avec en-tête compact
        const int maxPage1 = 26;
        const int maxPageSuivante = 34;

        var pagesLignes = new List<List<LigneFeuille>>();
        if (lignes.Count <= maxPage1)
        {
            pagesLignes.Add(lignes.ToList());
        }
        else
        {
            pagesLignes.Add(lignes.Take(maxPage1).ToList());
            var reste = lignes.Skip(maxPage1).ToList();
            while (reste.Count > 0)
            {
                var paquet = reste.Take(maxPageSuivante).ToList();
                pagesLignes.Add(paquet);
                reste = reste.Skip(maxPageSuivante).ToList();
            }
        }

        var pagesStreams = new List<byte[]>();
        var totalPages = pagesLignes.Count;
        var indexGlobal = 0;

        for (var p = 0; p < totalPages; p++)
        {
            using var pageMs = new MemoryStream();
            var lignesPage = pagesLignes[p];
            var estPremierePage = p == 0;
            var estDernierePage = p == totalPages - 1;

            EcrirePage(
                pageMs,
                p + 1,
                totalPages,
                estPremierePage,
                estDernierePage,
                etbDenom,
                etbSigle,
                etbDevise,
                etbLoc,
                annee,
                sequenceLibelle,
                classeLibelle,
                matiereLibelle,
                sequenceId,
                classeId,
                matiereId,
                lignesPage,
                indexGlobal,
                lignes.Count,
                logo is not null,
                estPrimaire);

            indexGlobal += lignesPage.Count;
            pagesStreams.Add(pageMs.ToArray());
        }

        return AssemblerPdf(pagesStreams, logo);
    }

    private static byte[] AssemblerPdf(IReadOnlyList<byte[]> pages, JpegInfo? logo)
    {
        using var ms = new MemoryStream();
        var writer = new StreamWriter(ms, Encoding.ASCII, leaveOpen: true);
        writer.Write("%PDF-1.4\n%\xE2\xE3\xCF\xD3\n");
        writer.Flush();

        var next = 1;
        var catId = next++;
        var pagesId = next++;
        var f1Id = next++;
        var f2Id = next++;
        var f3Id = next++;
        int? logoId = logo is not null ? next++ : null;

        var pageIds = new List<int>();
        var contentIds = new List<int>();
        for (var i = 0; i < pages.Count; i++)
        {
            pageIds.Add(next++);
            contentIds.Add(next++);
        }

        var offsets = new long[next];
        void DebutObj(int id) => offsets[id] = ms.Position;

        DebutObj(catId);
        writer.Write($"{catId} 0 obj\n<< /Type /Catalog /Pages {pagesId} 0 R >>\nendobj\n");
        writer.Flush();

        var kids = string.Join(" ", pageIds.Select(id => $"{id} 0 R"));
        DebutObj(pagesId);
        writer.Write($"{pagesId} 0 obj\n<< /Type /Pages /Kids [{kids}] /Count {pages.Count} >>\nendobj\n");
        writer.Flush();

        DebutObj(f1Id);
        writer.Write($"{f1Id} 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>\nendobj\n");
        writer.Flush();
        DebutObj(f2Id);
        writer.Write($"{f2Id} 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>\nendobj\n");
        writer.Flush();
        DebutObj(f3Id);
        writer.Write($"{f3Id} 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Oblique /Encoding /WinAnsiEncoding >>\nendobj\n");
        writer.Flush();

        if (logo is JpegInfo lg && logoId.HasValue)
        {
            DebutObj(logoId.Value);
            writer.Write($"{logoId.Value} 0 obj\n<< /Type /XObject /Subtype /Image /Width {lg.Largeur} /Height {lg.Hauteur} " +
                         $"/ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length {lg.Octets.Length} >>\nstream\n");
            writer.Flush();
            ms.Write(lg.Octets, 0, lg.Octets.Length);
            writer.Write("\nendstream\nendobj\n");
            writer.Flush();
        }

        for (var i = 0; i < pages.Count; i++)
        {
            var xobjDict = logoId.HasValue ? $"/XObject << /Logo {logoId.Value} 0 R >>" : "";
            DebutObj(pageIds[i]);
            writer.Write($"{pageIds[i]} 0 obj\n<< /Type /Page /Parent {pagesId} 0 R /MediaBox [0 0 595.28 841.89] " +
                         $"/Resources << /Font << /F1 {f1Id} 0 R /F2 {f2Id} 0 R /F3 {f3Id} 0 R >> {xobjDict} >> " +
                         $"/Contents {contentIds[i]} 0 R >>\nendobj\n");
            writer.Flush();

            var bytes = pages[i];
            DebutObj(contentIds[i]);
            writer.Write($"{contentIds[i]} 0 obj\n<< /Length {bytes.Length} >>\nstream\n");
            writer.Flush();
            ms.Write(bytes, 0, bytes.Length);
            writer.Write("\nendstream\nendobj\n");
            writer.Flush();
        }

        var startXref = ms.Position;
        writer.Write($"xref\n0 {next}\n");
        writer.Write("0000000000 65535 f \n");
        for (var i = 1; i < next; i++)
            writer.Write($"{offsets[i]:D10} 00000 n \n");
        writer.Write($"trailer\n<< /Size {next} /Root {catId} 0 R >>\n");
        writer.Write($"startxref\n{startXref}\n%%EOF\n");
        writer.Flush();
        return ms.ToArray();
    }

    private static void EcrirePage(
        Stream output,
        int pageIndex,
        int totalPages,
        bool premierePage,
        bool dernierePage,
        string denomination,
        string sigle,
        string devise,
        string localite,
        string annee,
        string sequenceLibelle,
        string classeLibelle,
        string matiereLibelle,
        string sequenceId,
        string classeId,
        string matiereId,
        IReadOnlyList<LigneFeuille> lignes,
        int offsetIndex,
        int effectifTotal,
        bool avecLogo,
        bool estPrimaire)
    {
        var sb = new StringBuilder();
        const float pageW = 595.28f;
        const float pageH = 841.89f;
        const float left = 32f;
        const float right = 563.28f;
        const float width = right - left;
        const float centre = pageW / 2f;

        // Palette officielle NSANDA-GEST
        const float navyR = 0.055f, navyG = 0.090f, navyB = 0.149f;     // #0E1726 Navy
        const float orangeR = 0.902f, orangeG = 0.353f, orangeB = 0.122f; // #E65A1F Orange safran
        const float encreR = 0.118f, encreG = 0.161f, encreB = 0.231f;   // #1E293B Encre
        const float muetR = 0.42f, muetG = 0.45f, muetB = 0.50f;         // #6B7280 Muted
        const float grisR = 0.88f, grisG = 0.89f, grisB = 0.93f;         // #E2E8F0 Bordures
        const float papierR = 0.975f, papierG = 0.98f, papierB = 0.99f;  // #F8FAFC Fond alterné

        // 1. Fond blanc
        Remplir(sb, 1, 1, 1, 0, 0, pageW, pageH);

        // 2. Liseré supérieur officiel (Navy + Orange)
        Remplir(sb, navyR, navyG, navyB, 0, pageH - 4, pageW, 4);
        Remplir(sb, orangeR, orangeG, orangeB, 0, pageH - 6, pageW, 2);

        float yTableH;

        if (premierePage)
        {
            // --- EN-TÊTE OFFICIEL BILINGUE (RÉPUBLIQUE DU CAMEROUN) ---
            RemplirTexte(sb, navyR, navyG, navyB);
            Texte(sb, "F2", 8f, left, pageH - 20, "REPUBLIQUE DU CAMEROUN");
            RemplirTexte(sb, encreR, encreG, encreB);
            Texte(sb, "F3", 6.5f, left, pageH - 30, "Paix - Travail - Patrie");
            Texte(sb, "F1", 6.5f, left, pageH - 40,
                estPrimaire ? "MINISTERE DE L'EDUCATION DE BASE" : "MINISTERE DES ENSEIGNEMENTS SECONDAIRES");
            RemplirTexte(sb, muetR, muetG, muetB);
            Texte(sb, "F1", 6f, left, pageH - 50, "DELEGATION REGIONALE DE L'OUEST");
            Texte(sb, "F1", 6f, left, pageH - 59, "DELEGATION DEPARTEMENTALE DU NOUN");

            RemplirTexte(sb, navyR, navyG, navyB);
            TexteDroite(sb, "F2", 8f, right, pageH - 20, "REPUBLIC OF CAMEROON");
            RemplirTexte(sb, encreR, encreG, encreB);
            TexteDroite(sb, "F3", 6.5f, right, pageH - 30, "Peace - Work - Fatherland");
            TexteDroite(sb, "F1", 6.5f, right, pageH - 40,
                estPrimaire ? "MINISTRY OF BASIC EDUCATION" : "MINISTRY OF SECONDARY EDUCATION");
            RemplirTexte(sb, muetR, muetG, muetB);
            TexteDroite(sb, "F1", 6.5f, right, pageH - 50, "REGIONAL DELEGATION FOR THE WEST");
            TexteDroite(sb, "F1", 6.5f, right, pageH - 59, "NOUN DIVISIONAL DELEGATION");

            // --- LOGO OFFICIEL DE L'ÉCOLE AU SOMMET ---
            if (avecLogo)
            {
                const float logoDim = 52f;
                const float logoX = centre - logoDim / 2f;
                const float logoY = pageH - 66f;
                sb.AppendLine("q");
                sb.AppendLine($"{Inv(logoDim)} 0 0 {Inv(logoDim)} {Inv(logoX)} {Inv(logoY)} cm /Logo Do");
                sb.AppendLine("Q");
            }

            // Filet sous l'en-tête officiel
            Trait(sb, grisR, grisG, grisB, left, pageH - 72, right, pageH - 72, 0.6f);

            // --- IDENTITÉ OFFICIELLE DE L'ÉTABLISSEMENT ---
            RemplirTexte(sb, navyR, navyG, navyB);
            TexteCentre(sb, "F2", 11.5f, centre, pageH - 87, denomination);

            RemplirTexte(sb, orangeR, orangeG, orangeB);
            var sigleDevise = $"{sigle}   ·   {devise.Replace('–', '-').Replace('—', '-')}";
            TexteCentre(sb, "F2", 8f, centre, pageH - 99, sigleDevise);

            RemplirTexte(sb, muetR, muetG, muetB);
            TexteCentre(sb, "F3", 7f, centre, pageH - 110, $"{localite}  ·  Cameroun   ·   Année scolaire {annee}");

            // --- BANNIÈRE TITRE INSTITUTIONNELLE ---
            const float yBanniere = pageH - 138;
            Remplir(sb, navyR, navyG, navyB, left, yBanniere, width, 22);
            Remplir(sb, orangeR, orangeG, orangeB, left, yBanniere - 2, width, 2);
            RemplirTexte(sb, 1, 1, 1);
            TexteCentre(sb, "F2", 10.5f, centre, yBanniere + 7, "FEUILLE DE NOTES OFFICIELLE   ·   OFFICIAL MARK SHEET");

            // --- CARTOUCHE D'INFORMATIONS ACADÉMIQUES ---
            const float yCartouche = pageH - 190;
            const float hCartouche = 46f;
            Remplir(sb, papierR, papierG, papierB, left, yCartouche, width, hCartouche);
            Cadre(sb, grisR, grisG, grisB, left, yCartouche, width, hCartouche, 0.6f);

            // Colonne 1 : Classe et Effectif
            RemplirTexte(sb, muetR, muetG, muetB);
            Texte(sb, "F2", 7.5f, left + 10, yCartouche + 32, "CLASSE :");
            RemplirTexte(sb, navyR, navyG, navyB);
            Texte(sb, "F2", 10f, left + 55, yCartouche + 31, classeLibelle);

            RemplirTexte(sb, muetR, muetG, muetB);
            Texte(sb, "F2", 7.5f, left + 10, yCartouche + 14, "EFFECTIF :");
            RemplirTexte(sb, encreR, encreG, encreB);
            Texte(sb, "F1", 8.5f, left + 55, yCartouche + 14, $"{effectifTotal} élève(s) inscrit(s)");

            // Colonne 2 : Discipline et Période
            RemplirTexte(sb, muetR, muetG, muetB);
            Texte(sb, "F2", 7.5f, left + 180, yCartouche + 32, "DISCIPLINE :");
            RemplirTexte(sb, navyR, navyG, navyB);
            Texte(sb, "F2", 10f, left + 242, yCartouche + 31, matiereLibelle);

            RemplirTexte(sb, muetR, muetG, muetB);
            Texte(sb, "F2", 7.5f, left + 180, yCartouche + 14, "PÉRIODE :");
            RemplirTexte(sb, orangeR, orangeG, orangeB);
            Texte(sb, "F2", 9f, left + 242, yCartouche + 14, sequenceLibelle);

            // Colonne 3 : Barème et Coefficients
            RemplirTexte(sb, muetR, muetG, muetB);
            Texte(sb, "F2", 7.5f, left + 370, yCartouche + 32, "BARÈME :");
            RemplirTexte(sb, navyR, navyG, navyB);
            Texte(sb, "F2", 8.5f, left + 418, yCartouche + 32, "Notation officielle sur 20 points");

            RemplirTexte(sb, muetR, muetG, muetB);
            Texte(sb, "F2", 7.5f, left + 370, yCartouche + 14, "COEF. :");
            RemplirTexte(sb, encreR, encreG, encreB);
            Texte(sb, "F1", 7.5f, left + 408, yCartouche + 14, "INT (coef. 1)   DEV (coef. 2)   SEQ (coef. 2)");

            yTableH = yCartouche - 12;
        }
        else
        {
            // --- EN-TÊTE COMPACT POUR LES PAGES SUIVANTES ---
            const float yComp = pageH - 24;
            Remplir(sb, papierR, papierG, papierB, left, yComp - 24, width, 24);
            Cadre(sb, grisR, grisG, grisB, left, yComp - 24, width, 24, 0.5f);

            RemplirTexte(sb, navyR, navyG, navyB);
            Texte(sb, "F2", 8.5f, left + 10, yComp - 15, $"{denomination}   ·   FEUILLE DE NOTES OFFICIELLE");

            RemplirTexte(sb, orangeR, orangeG, orangeB);
            TexteDroite(sb, "F2", 8f, right - 10, yComp - 15, $"{classeLibelle}   ·   {matiereLibelle}   ·   {sequenceLibelle}   ·   {annee}");

            yTableH = yComp - 34;
        }

        // --- EN-TÊTE DU TABLEAU DES NOTES ---
        const float hTableH = 20f;
        yTableH -= hTableH;

        Remplir(sb, navyR, navyG, navyB, left, yTableH, width, hTableH);

        // Définition des largeurs de colonnes :
        // N° (28) | Matricule (88) | Nom et Prénoms (243.28) | INT (56) | DEV (56) | SEQ (60)
        const float wNum = 28f;
        const float wMat = 88f;
        const float wNom = 243.28f;
        const float wInt = 56f;
        const float wDev = 56f;
        const float wSeq = 60f;

        const float col0 = left;                  // N°
        const float col1 = col0 + wNum;           // Matricule
        const float col2 = col1 + wMat;           // Nom
        const float col3 = col2 + wNom;           // INT
        const float col4 = col3 + wInt;           // DEV
        const float col5 = col4 + wDev;           // SEQ

        // Séparateurs d'en-tête verticaux subtils
        Trait(sb, 0.2f, 0.28f, 0.4f, col1, yTableH, col1, yTableH + hTableH, 0.5f);
        Trait(sb, 0.2f, 0.28f, 0.4f, col2, yTableH, col2, yTableH + hTableH, 0.5f);
        Trait(sb, 0.2f, 0.28f, 0.4f, col3, yTableH, col3, yTableH + hTableH, 0.5f);
        Trait(sb, 0.2f, 0.28f, 0.4f, col4, yTableH, col4, yTableH + hTableH, 0.5f);
        Trait(sb, 0.2f, 0.28f, 0.4f, col5, yTableH, col5, yTableH + hTableH, 0.5f);

        RemplirTexte(sb, 1, 1, 1);
        TexteCentre(sb, "F2", 7.5f, col0 + wNum / 2f, yTableH + 6, "N°");
        Texte(sb, "F2", 7.5f, col1 + 8, yTableH + 6, "MATRICULE");
        Texte(sb, "F2", 7.5f, col2 + 8, yTableH + 6, "NOM ET PRÉNOMS DE L'ÉLÈVE");
        TexteCentre(sb, "F2", 7.5f, col3 + wInt / 2f, yTableH + 6, "INT /20");
        TexteCentre(sb, "F2", 7.5f, col4 + wDev / 2f, yTableH + 6, "DEV /20");
        TexteCentre(sb, "F2", 7.5f, col5 + wSeq / 2f, yTableH + 6, "SEQ /20");

        // --- LIGNES D'ÉLÈVES ---
        const float hLigne = 16.5f;
        var yLigne = yTableH;

        for (var i = 0; i < lignes.Count; i++)
        {
            var l = lignes[i];
            var numGlobal = offsetIndex + i + 1;
            yLigne -= hLigne;

            // Fond alterné pour une lecture claire
            if (i % 2 == 1)
            {
                Remplir(sb, papierR, papierG, papierB, left, yLigne, width, hLigne);
            }

            // Filet séparateur horizontal
            Trait(sb, grisR, grisG, grisB, left, yLigne, right, yLigne, 0.4f);

            // Séparateurs verticaux
            Trait(sb, grisR, grisG, grisB, col1, yLigne, col1, yLigne + hLigne, 0.35f);
            Trait(sb, grisR, grisG, grisB, col2, yLigne, col2, yLigne + hLigne, 0.35f);
            Trait(sb, grisR, grisG, grisB, col3, yLigne, col3, yLigne + hLigne, 0.35f);
            Trait(sb, grisR, grisG, grisB, col4, yLigne, col4, yLigne + hLigne, 0.35f);
            Trait(sb, grisR, grisG, grisB, col5, yLigne, col5, yLigne + hLigne, 0.35f);

            // 1. Numéro
            RemplirTexte(sb, muetR, muetG, muetB);
            TexteCentre(sb, "F1", 7.5f, col0 + wNum / 2f, yLigne + 4.5f, numGlobal.ToString());

            // 2. Matricule
            RemplirTexte(sb, navyR, navyG, navyB);
            Texte(sb, "F2", 7.5f, col1 + 8, yLigne + 4.5f, l.Matricule);

            // 3. Nom et Prénoms
            RemplirTexte(sb, encreR, encreG, encreB);
            var nomComplet = $"{l.Nom} {l.Prenoms}".Trim();
            if (nomComplet.Length > 44) nomComplet = nomComplet[..41] + "...";
            Texte(sb, "F1", 8f, col2 + 8, yLigne + 4.5f, nomComplet);

            // 4. Note INT
            DessinerNoteCellule(sb, l.Int, col3, yLigne, wInt, hLigne);

            // 5. Note DEV
            DessinerNoteCellule(sb, l.Dev, col4, yLigne, wDev, hLigne);

            // 6. Note SEQ
            DessinerNoteCellule(sb, l.Seq, col5, yLigne, wSeq, hLigne);
        }

        // Bordure inférieure du tableau
        Trait(sb, navyR, navyG, navyB, left, yLigne, right, yLigne, 0.8f);

        // --- BLOC DE SIGNATURES (SUR LA DERNIÈRE PAGE) ---
        if (dernierePage)
        {
            const float sigY = 54f;
            const float sigH = 50f;
            const float sigW = (width - 16f) / 2f;

            // Cadre Enseignant
            Remplir(sb, papierR, papierG, papierB, left, sigY, sigW, sigH);
            Cadre(sb, grisR, grisG, grisB, left, sigY, sigW, sigH, 0.6f);
            RemplirTexte(sb, navyR, navyG, navyB);
            Texte(sb, "F2", 8f, left + 10, sigY + sigH - 14, "Nom & Signature de l'Enseignant :");
            RemplirTexte(sb, muetR, muetG, muetB);
            Texte(sb, "F3", 7f, left + 10, sigY + 8, "Date : ____ / ____ / 202___");

            // Cadre Censeur / Direction
            const float sig2X = left + sigW + 16f;
            Remplir(sb, papierR, papierG, papierB, sig2X, sigY, sigW, sigH);
            Cadre(sb, grisR, grisG, grisB, sig2X, sigY, sigW, sigH, 0.6f);
            RemplirTexte(sb, navyR, navyG, navyB);
            Texte(sb, "F2", 8f, sig2X + 10, sigY + sigH - 14, "Visa & Cachet du Censeur / Direction :");
            RemplirTexte(sb, muetR, muetG, muetB);
            Texte(sb, "F3", 7f, sig2X + 10, sigY + 8, "Date : ____ / ____ / 202___");
        }

        // --- PIED DE PAGE OFFICIEL ---
        Trait(sb, grisR, grisG, grisB, left, 38, right, 38, 0.5f);
        RemplirTexte(sb, muetR, muetG, muetB);
        Texte(sb, "F1", 6.5f, left, 26, $"# SEQUENCE_ID={sequenceId}   # CLASSE_ID={classeId}   # MATIERE_ID={matiereId}");
        TexteCentre(sb, "F2", 7.5f, centre, 26, "NSANDA-GEST   ·   Système d'Information Éducative Bilingue");
        TexteDroite(sb, "F1", 6.5f, right, 26, $"Édité le {DateTime.Now:dd/MM/yyyy HH:mm}   ·   Page {pageIndex} / {totalPages}");

        var raw = WinAnsi.GetBytes(sb.ToString());
        output.Write(raw, 0, raw.Length);
    }

    private static void DessinerNoteCellule(StringBuilder sb, string valeur, float colX, float rowY, float colW, float rowH)
    {
        const float encreR = 0.118f, encreG = 0.161f, encreB = 0.231f;
        const float grisR = 0.88f, grisG = 0.89f, grisB = 0.93f;

        if (!string.IsNullOrWhiteSpace(valeur))
        {
            RemplirTexte(sb, encreR, encreG, encreB);
            TexteCentre(sb, "F2", 8f, colX + colW / 2f, rowY + 4.5f, valeur.Trim());
        }
        else
        {
            // Case vide prête pour la saisie manuelle au stylo par l'enseignant
            const float boxW = 32f;
            const float boxH = 11f;
            var boxX = colX + (colW - boxW) / 2f;
            var boxY = rowY + (rowH - boxH) / 2f;
            Cadre(sb, grisR, grisG, grisB, boxX, boxY, boxW, boxH, 0.5f);
        }
    }

    private static void Remplir(StringBuilder sb, float r, float g, float b, float x, float y, float w, float h)
    {
        sb.AppendLine($"{Inv(r)} {Inv(g)} {Inv(b)} rg");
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

    private static void TexteDroite(StringBuilder sb, string font, float size, float rx, float y, string text)
    {
        if (string.IsNullOrEmpty(text)) return;
        var k = text.Count(char.IsUpper) >= text.Length * 0.45 ? 0.60f : 0.50f;
        Texte(sb, font, size, rx - text.Length * size * k, y, text);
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
