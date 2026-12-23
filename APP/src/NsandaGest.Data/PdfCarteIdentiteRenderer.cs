using System.Globalization;
using System.Text;
using NsandaGest.Core.Domain;

namespace NsandaGest.Data;

public static class PdfCarteIdentiteRenderer
{
    private static readonly Encoding WinAnsi = Encoding.GetEncoding("ISO-8859-1");
    private const float PageW = 595.28f;
    private const float PageH = 841.89f;
    private const int ParPage = 1;
    private const float CarteW = 539f;
    private const float CarteH = 378f;
    private const float MargeY = 32f;
    private const float GouttiereY = 22f;

    private const float NavyR = 0.055f, NavyG = 0.090f, NavyB = 0.149f;
    private const float OrangeR = 0.902f, OrangeG = 0.353f, OrangeB = 0.122f;
    private const float EncreR = 0.118f, EncreG = 0.161f, EncreB = 0.231f;
    private const float PapierR = 0.973f, PapierG = 0.980f, PapierB = 0.988f;
    private const float Coin = 14f;

    public static byte[] Generer(
        IReadOnlyList<EleveInscrit> eleves,
        Etablissement etb,
        string annee,
        string ministere)
    {
        var pages = new List<byte[]>();
        var jpegParEleve = new List<JpegInfo?>();
        foreach (var e in eleves)
            jpegParEleve.Add(PdfJpeg.Lire(e.PhotoChemin));

        for (var debut = 0; debut < Math.Max(eleves.Count, 1); debut += ParPage)
        {
            var sb = new StringBuilder();
            var fin = Math.Min(debut + ParPage, eleves.Count);
            DessinerPage(sb, eleves, jpegParEleve, debut, fin, etb, annee, ministere);
            pages.Add(WinAnsi.GetBytes(sb.ToString()));
        }

        return Assembler(pages, jpegParEleve, eleves);
    }

    private static void DessinerPage(
        StringBuilder sb,
        IReadOnlyList<EleveInscrit> eleves,
        IReadOnlyList<JpegInfo?> jpegs,
        int debut,
        int fin,
        Etablissement etb,
        string annee,
        string ministere)
    {
        var x = (PageW - CarteW) / 2f;
        var primaire = ContexteSession.Courant?.EstPrimaire == true;
        var anglo = ContexteSession.Courant?.SousSysteme == SousSystemeScolaire.Anglophone;

        for (var i = debut; i < fin; i++)
        {
            var e = eleves[i];
            var yRecto = PageH - MargeY - CarteH;
            var yVerso = yRecto - GouttiereY - CarteH;
            DessinerRecto(sb, x, yRecto, CarteW, CarteH, e, jpegs[i], i + 1, etb, annee, ministere, anglo, primaire);
            DessinerVerso(sb, x, yVerso, CarteW, CarteH, etb, annee, anglo, primaire);
        }
    }

    private static void DessinerRecto(
        StringBuilder sb, float x, float y, float w, float h,
        EleveInscrit e, JpegInfo? jpeg, int imageIndex,
        Etablissement etb, string annee, string ministere, bool anglo, bool primaire)
    {
        const float headerH = 108f;
        const float titreH = 26f;
        const float piedH = 34f;

        sb.AppendLine("q");
        PathArrondi(sb, x, y, w, h, Coin);
        sb.AppendLine("W n");

        Remplir(sb, 1, 1, 1, x, y, w, h);
        Remplir(sb, NavyR, NavyG, NavyB, x, y + h - 5, w, 5);
        DessinerEnteteOfficielle(sb, x, y + h - 5 - headerH, w, headerH, etb, annee, primaire);
        Remplir(sb, OrangeR, OrangeG, OrangeB, x, y + h - 5 - headerH - 3, w, 3);

        var titreY = y + h - 5 - headerH - 3 - titreH;
        Remplir(sb, NavyR, NavyG, NavyB, x, titreY, w, titreH);
        AppendColorFill(sb, 1, 1, 1);
        TexteCentre(sb, "F2", 11.5f, x + w / 2f, titreY + 12,
            anglo ? "SCHOOL IDENTITY CARD" : "CARTE D'IDENTIFICATION", w - 24);
        AppendColorFill(sb, 0.82f, 0.86f, 0.94f);
        TexteCentre(sb, "F1", 7.5f, x + w / 2f, titreY + 4,
            anglo ? "Pupil of the establishment" : "Eleve de l'etablissement", w - 24);

        var corpsBas = y + piedH;
        var corpsHaut = titreY;
        var corpsH = corpsHaut - corpsBas;
        Remplir(sb, PapierR, PapierG, PapierB, x, corpsBas, w, corpsH);

        var r = 56f;
        var photoCx = x + 26 + r;
        var photoCy = corpsBas + corpsH / 2f + 4;
        DessinerPhotoRonde(sb, photoCx, photoCy, r, jpeg, imageIndex);

        var panneauX = photoCx + r + 18;
        var panneauW = x + w - 18 - panneauX;
        var panneauH = 188f;
        var panneauY = photoCy - panneauH / 2f;
        PanneauArrondi(sb, panneauX, panneauY, panneauW, panneauH, 10f, 1, 1, 1);
        Trait(sb, OrangeR, OrangeG, OrangeB, panneauX, panneauY + panneauH, panneauX + 72, panneauY + panneauH, 2.4f);

        var nom = Nettoyer(e.Nom ?? "");
        var prenoms = Nettoyer(e.Prenoms ?? "");
        var matMin = string.IsNullOrWhiteSpace(e.MatriculeMinistere) ? "-" : e.MatriculeMinistere;
        AppendColorFill(sb, NavyR, NavyG, NavyB);
        Texte(sb, "F2", 15, panneauX + 14, panneauY + panneauH - 22, nom, panneauW - 28);
        AppendColorFill(sb, EncreR, EncreG, EncreB);
        Texte(sb, "F1", 11, panneauX + 14, panneauY + panneauH - 38, prenoms, panneauW - 28);
        Trait(sb, 0.85f, 0.87f, 0.90f, panneauX + 14, panneauY + panneauH - 46, panneauX + panneauW - 14, panneauY + panneauH - 46, 0.6f);

        var sexeLib = e.Sexe == "F"
            ? (anglo ? "Girl" : "Fille")
            : (anglo ? "Boy" : "Garcon");
        LigneFiche(sb, panneauX + 14, panneauY + panneauH - 66, panneauW - 28,
            anglo ? "Sex" : "Sexe", sexeLib);
        LigneFiche(sb, panneauX + 14, panneauY + panneauH - 86, panneauW - 28,
            anglo ? "Class" : "Classe", e.ClasseLibelle);
        LigneFiche(sb, panneauX + 14, panneauY + panneauH - 106, panneauW - 28,
            anglo ? "School no." : "Mat. ecole", e.Matricule);
        LigneFiche(sb, panneauX + 14, panneauY + panneauH - 126, panneauW - 28,
            $"Mat. {ministere}", matMin);
        LigneFiche(sb, panneauX + 14, panneauY + panneauH - 146, panneauW - 28,
            anglo ? "Born" : "Ne(e) le", FormaterDate(e.DateNaissance));
        LigneFiche(sb, panneauX + 14, panneauY + panneauH - 166, panneauW - 28,
            anglo ? "Guardian" : "Tuteur", e.TuteurNom);
        LigneFiche(sb, panneauX + 14, panneauY + panneauH - 186, panneauW - 28,
            anglo ? "Phone" : "Telephone", e.TuteurTelephone);

        Remplir(sb, NavyR, NavyG, NavyB, x, y, w, piedH);
        Remplir(sb, OrangeR, OrangeG, OrangeB, x, y + piedH, w, 3);
        AppendColorFill(sb, 1, 1, 1);
        TexteCentre(sb, "F2", 9, x + w / 2f, y + 16, $"{annee}   ·   {Nettoyer(etb.Devise)}", w - 28);
        AppendColorFill(sb, 0.75f, 0.80f, 0.95f);
        TexteCentre(sb, "F1", 7, x + w / 2f, y + 6, LocaliteAffichee(etb), w - 28);

        sb.AppendLine("Q");
        sb.AppendLine($"{Inv(NavyR)} {Inv(NavyG)} {Inv(NavyB)} RG");
        sb.AppendLine("1.6 w");
        PathArrondi(sb, x, y, w, h, Coin);
        sb.AppendLine("S");
    }

    private static void DessinerVerso(
        StringBuilder sb, float x, float y, float w, float h,
        Etablissement etb, string annee, bool anglo, bool primaire)
    {
        const float headerH = 44f;
        const float piedH = 36f;

        sb.AppendLine("q");
        PathArrondi(sb, x, y, w, h, Coin);
        sb.AppendLine("W n");

        Remplir(sb, 1, 1, 1, x, y, w, h);
        Remplir(sb, NavyR, NavyG, NavyB, x, y + h - headerH, w, headerH);
        Remplir(sb, OrangeR, OrangeG, OrangeB, x, y + h - headerH - 4, w, 4);
        AppendColorFill(sb, 1, 1, 1);
        TexteCentre(sb, "F2", 13, x + w / 2f, y + h - 28,
            anglo ? "Reverse  ·  School card" : "Verso  ·  Carte scolaire", w - 24);

        var corpsBas = y + piedH;
        var corpsHaut = y + h - headerH - 4;
        Remplir(sb, PapierR, PapierG, PapierB, x, corpsBas, w, corpsHaut - corpsBas);

        var panneauX = x + 20;
        var panneauW = w - 40;
        var panneauH = 132f;
        var panneauY = corpsHaut - 18 - panneauH;
        PanneauArrondi(sb, panneauX, panneauY, panneauW, panneauH, 10f, 1, 1, 1);
        Trait(sb, OrangeR, OrangeG, OrangeB, panneauX, panneauY + panneauH, panneauX + 72, panneauY + panneauH, 2.4f);

        AppendColorFill(sb, NavyR, NavyG, NavyB);
        Texte(sb, "F2", 12, panneauX + 16, panneauY + panneauH - 26,
            Nettoyer(etb.Denomination), panneauW - 32);
        AppendColorFill(sb, EncreR, EncreG, EncreB);
        Texte(sb, "F1", 10, panneauX + 16, panneauY + panneauH - 44,
            Nettoyer(etb.Sigle), panneauW - 32);
        Trait(sb, 0.85f, 0.87f, 0.90f, panneauX + 16, panneauY + panneauH - 54,
            panneauX + panneauW - 16, panneauY + panneauH - 54, 0.6f);

        LigneFiche(sb, panneauX + 16, panneauY + panneauH - 76, panneauW - 32,
            anglo ? "Year" : "Annee", annee);
        LigneFiche(sb, panneauX + 16, panneauY + panneauH - 100, panneauW - 32,
            anglo ? "Town" : "Localite", LocaliteAffichee(etb));
        LigneFiche(sb, panneauX + 16, panneauY + panneauH - 124, panneauW - 32,
            anglo ? "Motto" : "Devise", Nettoyer(etb.Devise));

        var sigH = 96f;
        var sigY = corpsBas + 12;
        var sigW = w - 40;
        var sigX = x + 20;
        PanneauArrondi(sb, sigX, sigY, sigW, sigH, 10f, 1, 1, 1);

        var fonction = primaire
            ? (anglo ? "The Head teacher" : "Le directeur")
            : (anglo ? "The Principal" : "Le principal");
        var signataire = etb.NomPrincipal;

        AppendColorFill(sb, 0.45f, 0.48f, 0.55f);
        Texte(sb, "F1", 8, sigX + 16, sigY + sigH - 18, "Signature");
        Trait(sb, NavyR, NavyG, NavyB, sigX + 16, sigY + 28, sigX + sigW * 0.55f, sigY + 28, 0.8f);
        if (!string.IsNullOrWhiteSpace(signataire))
        {
            AppendColorFill(sb, NavyR, NavyG, NavyB);
            Texte(sb, "F2", 10, sigX + 16, sigY + 12, Nettoyer(signataire), sigW * 0.55f - 20);
        }
        AppendColorFill(sb, NavyR, NavyG, NavyB);
        TexteDroite(sb, "F3", 10, sigX + sigW - 16, sigY + 36, fonction);
        AppendColorFill(sb, 0.45f, 0.48f, 0.55f);
        TexteDroite(sb, "F1", 8, sigX + sigW - 16, sigY + 18, Nettoyer(etb.Sigle));

        Remplir(sb, NavyR, NavyG, NavyB, x, y, w, piedH);
        Remplir(sb, OrangeR, OrangeG, OrangeB, x, y + piedH, w, 3);
        AppendColorFill(sb, 1, 1, 1);
        TexteCentre(sb, "F2", 10, x + w / 2f, y + 14, "NSANDA-GEST", w - 28);

        sb.AppendLine("Q");
        sb.AppendLine($"{Inv(NavyR)} {Inv(NavyG)} {Inv(NavyB)} RG");
        sb.AppendLine("1.6 w");
        PathArrondi(sb, x, y, w, h, Coin);
        sb.AppendLine("S");
    }

    private static void DessinerEnteteOfficielle(
        StringBuilder sb, float x, float y, float w, float h,
        Etablissement etb, string annee, bool primaire)
    {
        Remplir(sb, 1, 1, 1, x, y, w, h);
        var pad = 12f;
        var left = x + pad;
        var right = x + w - pad;
        var top = y + h;
        var colW = 150f;

        string minFr1, minFr2, minEn1, minEn2;
        if (primaire)
        {
            minFr1 = "MINISTERE DE L'EDUCATION";
            minFr2 = "DE BASE";
            minEn1 = "MINISTRY OF BASIC";
            minEn2 = "EDUCATION";
        }
        else
        {
            minFr1 = "MINISTERE DES ENSEIGNEMENTS";
            minFr2 = "SECONDAIRES";
            minEn1 = "MINISTRY OF SECONDARY";
            minEn2 = "EDUCATION";
        }

        // Colonne gauche : REPUBLIQUE DU CAMEROUN
        AppendColorFill(sb, NavyR, NavyG, NavyB);
        Texte(sb, "F2", 7.5f, left, top - 12, "REPUBLIQUE DU CAMEROUN", colW);
        AppendColorFill(sb, EncreR, EncreG, EncreB);
        Texte(sb, "F1", 6.5f, left, top - 22, "Paix - Travail - Patrie", colW);
        Trait(sb, OrangeR, OrangeG, OrangeB, left, top - 27, left + 45, top - 27, 1.2f);
        Texte(sb, "F1", 6.5f, left, top - 37, minFr1, colW);
        AppendColorFill(sb, NavyR, NavyG, NavyB);
        Texte(sb, "F2", 7f, left, top - 47, minFr2, colW);
        AppendColorFill(sb, EncreR, EncreG, EncreB);
        Texte(sb, "F3", 6f, left, top - 57, "Delegation Dep. du Noun", colW);

        // Colonne droite : REPUBLIC OF CAMEROON
        AppendColorFill(sb, NavyR, NavyG, NavyB);
        TexteDroite(sb, "F2", 7.5f, right, top - 12, "REPUBLIC OF CAMEROON", colW);
        AppendColorFill(sb, EncreR, EncreG, EncreB);
        TexteDroite(sb, "F1", 6.5f, right, top - 22, "Peace - Work - Fatherland", colW);
        Trait(sb, OrangeR, OrangeG, OrangeB, right - 45, top - 27, right, top - 27, 1.2f);
        TexteDroite(sb, "F1", 6.5f, right, top - 37, minEn1, colW);
        AppendColorFill(sb, NavyR, NavyG, NavyB);
        TexteDroite(sb, "F2", 7f, right, top - 47, minEn2, colW);
        AppendColorFill(sb, EncreR, EncreG, EncreB);
        TexteDroite(sb, "F3", 6f, right, top - 57, "Divisional Delegation for Noun", colW);

        // Filets de délimitation latéraux (qui ne traversent PAS le centre)
        Trait(sb, 0.88f, 0.90f, 0.93f, left, top - 64, left + 130, top - 64, 0.5f);
        Trait(sb, 0.88f, 0.90f, 0.93f, right - 130, top - 64, right, top - 64, 0.5f);

        // Colonne centrale : Logo officiel agrandi et bien visible + Etablissement
        var cx = x + w / 2f;
        var logo = RessourcesEcole.LogoJpeg();
        if (logo is not null)
        {
            float logoDim = 58f; // Logo agrandi et parfaitement mis en valeur
            float logoX = cx - logoDim / 2f;
            float logoY = top - logoDim - 2f;
            sb.AppendLine("q");
            sb.AppendLine($"{Inv(logoDim)} 0 0 {Inv(logoDim)} {Inv(logoX)} {Inv(logoY)} cm /Logo Do");
            sb.AppendLine("Q");
        }

        var nomEtab = Nettoyer(etb.Denomination ?? "");
        AppendColorFill(sb, NavyR, NavyG, NavyB);
        TexteCentre(sb, "F2", 8.5f, cx, top - 68, nomEtab, 215f);
        AppendColorFill(sb, OrangeR, OrangeG, OrangeB);
        TexteCentre(sb, "F3", 7f, cx, top - 79,
            $"{Nettoyer(etb.Sigle)}   ·   {Nettoyer(etb.Devise)}", 215f);
        AppendColorFill(sb, EncreR, EncreG, EncreB);
        TexteCentre(sb, "F1", 7f, cx, top - 89,
            $"Annee scolaire {annee}   ·   {LocaliteAffichee(etb)}", 215f);
    }

    private static void LigneFiche(
        StringBuilder sb, float x, float y, float w, string label, string? valeur)
    {
        AppendColorFill(sb, NavyR, NavyG, NavyB);
        Texte(sb, "F1", 8, x, y, label, w * 0.38f);
        AppendColorFill(sb, EncreR, EncreG, EncreB);
        Texte(sb, "F2", 10, x + w * 0.40f, y, Nettoyer(valeur ?? "-"), w * 0.60f);
    }

    private static void DessinerPhotoRonde(
        StringBuilder sb, float cx, float cy, float r, JpegInfo? jpeg, int imageIndex)
    {
        sb.AppendLine("1 1 1 rg");
        PathCercle(sb, cx, cy, r + 5);
        sb.AppendLine("f");
        sb.AppendLine($"{Inv(OrangeR)} {Inv(OrangeG)} {Inv(OrangeB)} rg");
        PathCercle(sb, cx, cy, r + 3.4f);
        sb.AppendLine("f");
        sb.AppendLine($"{Inv(NavyR)} {Inv(NavyG)} {Inv(NavyB)} rg");
        PathCercle(sb, cx, cy, r + 1.6f);
        sb.AppendLine("f");

        if (jpeg is JpegInfo info)
        {
            var d = r * 2f;
            var scale = Math.Max(d / info.Largeur, d / info.Hauteur);
            var dw = info.Largeur * scale;
            var dh = info.Hauteur * scale;
            var tx = cx - dw / 2f;
            var ty = cy - dh / 2f;
            sb.AppendLine("q");
            PathCercle(sb, cx, cy, r);
            sb.AppendLine("W n");
            sb.AppendLine($"{Inv(dw)} 0 0 {Inv(dh)} {Inv(tx)} {Inv(ty)} cm /Im{imageIndex} Do");
            sb.AppendLine("Q");
        }
        else
        {
            sb.AppendLine("0.90 0.91 0.94 rg");
            PathCercle(sb, cx, cy, r);
            sb.AppendLine("f");
            AppendColorFill(sb, 0.45f, 0.48f, 0.55f);
            TexteCentre(sb, "F1", 9, cx, cy - 3, "PHOTO");
        }
    }

    private static void PathCercle(StringBuilder sb, float cx, float cy, float r)
    {
        var k = 0.5522847f * r;
        sb.AppendLine($"{Inv(cx - r)} {Inv(cy)} m");
        sb.AppendLine($"{Inv(cx - r)} {Inv(cy + k)} {Inv(cx - k)} {Inv(cy + r)} {Inv(cx)} {Inv(cy + r)} c");
        sb.AppendLine($"{Inv(cx + k)} {Inv(cy + r)} {Inv(cx + r)} {Inv(cy + k)} {Inv(cx + r)} {Inv(cy)} c");
        sb.AppendLine($"{Inv(cx + r)} {Inv(cy - k)} {Inv(cx + k)} {Inv(cy - r)} {Inv(cx)} {Inv(cy - r)} c");
        sb.AppendLine($"{Inv(cx - k)} {Inv(cy - r)} {Inv(cx - r)} {Inv(cy - k)} {Inv(cx - r)} {Inv(cy)} c");
        sb.AppendLine("h");
    }

    private static void PathArrondi(StringBuilder sb, float x, float y, float w, float h, float r)
    {
        var k = 0.5522847f * r;
        sb.AppendLine($"{Inv(x + r)} {Inv(y)} m");
        sb.AppendLine($"{Inv(x + w - r)} {Inv(y)} l");
        sb.AppendLine($"{Inv(x + w - r + k)} {Inv(y)} {Inv(x + w)} {Inv(y + r - k)} {Inv(x + w)} {Inv(y + r)} c");
        sb.AppendLine($"{Inv(x + w)} {Inv(y + h - r)} l");
        sb.AppendLine($"{Inv(x + w)} {Inv(y + h - r + k)} {Inv(x + w - r + k)} {Inv(y + h)} {Inv(x + w - r)} {Inv(y + h)} c");
        sb.AppendLine($"{Inv(x + r)} {Inv(y + h)} l");
        sb.AppendLine($"{Inv(x + r - k)} {Inv(y + h)} {Inv(x)} {Inv(y + h - r + k)} {Inv(x)} {Inv(y + h - r)} c");
        sb.AppendLine($"{Inv(x)} {Inv(y + r)} l");
        sb.AppendLine($"{Inv(x)} {Inv(y + r - k)} {Inv(x + r - k)} {Inv(y)} {Inv(x + r)} {Inv(y)} c");
        sb.AppendLine("h");
    }

    private static void PanneauArrondi(
        StringBuilder sb, float x, float y, float w, float h, float r,
        float cr, float cg, float cb)
    {
        sb.AppendLine($"{Inv(cr)} {Inv(cg)} {Inv(cb)} rg");
        PathArrondi(sb, x, y, w, h, r);
        sb.AppendLine("f");
        sb.AppendLine("0.88 0.90 0.93 RG");
        sb.AppendLine("0.6 w");
        PathArrondi(sb, x, y, w, h, r);
        sb.AppendLine("S");
    }

    private static string LocaliteAffichee(Etablissement etb) =>
        string.IsNullOrWhiteSpace(etb.Localite) ? LocaliteEcole.Affichee : Nettoyer(etb.Localite);

    private static string FormaterDate(string? iso)
    {
        if (string.IsNullOrWhiteSpace(iso)) return "-";
        if (DateTime.TryParse(iso, CultureInfo.InvariantCulture, DateTimeStyles.None, out var d)
            || DateTime.TryParse(iso, out d))
            return d.ToString("dd/MM/yyyy", CultureInfo.InvariantCulture);
        return iso;
    }

    private static byte[] Assembler(
        IReadOnlyList<byte[]> pages,
        IReadOnlyList<JpegInfo?> jpegs,
        IReadOnlyList<EleveInscrit> eleves)
    {
        var logo = RessourcesEcole.LogoJpeg();
        var next = 6;
        var logoObjId = 0;
        if (logo is not null)
            logoObjId = next++;

        var imageObj = new int[jpegs.Count];
        for (var i = 0; i < jpegs.Count; i++)
        {
            if (jpegs[i] is not null)
                imageObj[i] = next++;
        }

        var pageObj = new int[pages.Count];
        var contentObj = new int[pages.Count];
        for (var p = 0; p < pages.Count; p++)
        {
            pageObj[p] = next++;
            contentObj[p] = next++;
        }

        var offsets = new long[next];
        using var ms = new MemoryStream();
        var writer = new StreamWriter(ms, Encoding.ASCII, leaveOpen: true);
        writer.Write("%PDF-1.4\n%\xE2\xE3\xCF\xD3\n");
        writer.Flush();

        void DebutObj(int id) => offsets[id] = ms.Position;

        DebutObj(1);
        writer.Write("1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n");
        writer.Flush();

        var kids = string.Join(" ", pageObj.Select(id => $"{id} 0 R"));
        DebutObj(2);
        writer.Write($"2 0 obj\n<< /Type /Pages /Kids [{kids}] /Count {pages.Count} >>\nendobj\n");
        writer.Flush();

        DebutObj(3);
        writer.Write("3 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>\nendobj\n");
        writer.Flush();
        DebutObj(4);
        writer.Write("4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>\nendobj\n");
        writer.Flush();
        DebutObj(5);
        writer.Write("5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Oblique /Encoding /WinAnsiEncoding >>\nendobj\n");
        writer.Flush();

        if (logo is JpegInfo lg && logoObjId > 0)
        {
            DebutObj(logoObjId);
            writer.Write($"{logoObjId} 0 obj\n<< /Type /XObject /Subtype /Image /Width {lg.Largeur} /Height {lg.Hauteur} " +
                         $"/ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length {lg.Octets.Length} >>\nstream\n");
            writer.Flush();
            ms.Write(lg.Octets, 0, lg.Octets.Length);
            writer.Write("\nendstream\nendobj\n");
            writer.Flush();
        }

        for (var i = 0; i < jpegs.Count; i++)
        {
            if (jpegs[i] is not JpegInfo jpeg)
                continue;
            DebutObj(imageObj[i]);
            writer.Write($"{imageObj[i]} 0 obj\n<< /Type /XObject /Subtype /Image /Width {jpeg.Largeur} /Height {jpeg.Hauteur} " +
                         $"/ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length {jpeg.Octets.Length} >>\nstream\n");
            writer.Flush();
            ms.Write(jpeg.Octets, 0, jpeg.Octets.Length);
            writer.Write("\nendstream\nendobj\n");
            writer.Flush();
        }

        for (var p = 0; p < pages.Count; p++)
        {
            var xobjs = new StringBuilder();
            if (logoObjId > 0)
                xobjs.Append($"/Logo {logoObjId} 0 R ");

            var debut = p * ParPage;
            var fin = Math.Min(debut + ParPage, eleves.Count);
            for (var i = debut; i < fin; i++)
            {
                if (imageObj[i] != 0)
                    xobjs.Append($"/Im{i + 1} {imageObj[i]} 0 R ");
            }

            var xobjRes = xobjs.Length > 0 ? $"/XObject << {xobjs} >>" : "";
            DebutObj(pageObj[p]);
            writer.Write($"{pageObj[p]} 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {Inv(PageW)} {Inv(PageH)}] " +
                         $"/Resources << /Font << /F1 3 0 R /F2 4 0 R /F3 5 0 R >> {xobjRes} >> /Contents {contentObj[p]} 0 R >>\nendobj\n");
            writer.Flush();

            var contenu = pages[p];
            DebutObj(contentObj[p]);
            writer.Write($"{contentObj[p]} 0 obj\n<< /Length {contenu.Length} >>\nstream\n");
            writer.Flush();
            ms.Write(contenu, 0, contenu.Length);
            writer.Write("\nendstream\nendobj\n");
            writer.Flush();
        }

        var startXref = ms.Position;
        writer.Write($"xref\n0 {next}\n");
        writer.Write("0000000000 65535 f \n");
        for (var i = 1; i < next; i++)
            writer.Write($"{offsets[i]:D10} 00000 n \n");
        writer.Write($"trailer\n<< /Size {next} /Root 1 0 R >>\n");
        writer.Write($"startxref\n{startXref}\n%%EOF\n");
        writer.Flush();
        return ms.ToArray();
    }

    private static void Remplir(StringBuilder sb, float r, float g, float b, float x, float y, float w, float h)
    {
        sb.AppendLine($"{Inv(r)} {Inv(g)} {Inv(b)} rg");
        sb.AppendLine($"{Inv(x)} {Inv(y)} {Inv(w)} {Inv(h)} re f");
    }

    private static void Trait(StringBuilder sb, float r, float g, float b, float x1, float y1, float x2, float y2, float ep)
    {
        sb.AppendLine($"{Inv(r)} {Inv(g)} {Inv(b)} RG");
        sb.AppendLine($"{Inv(ep)} w");
        sb.AppendLine($"{Inv(x1)} {Inv(y1)} m {Inv(x2)} {Inv(y2)} l S");
    }

    private static void AppendColorFill(StringBuilder sb, float r, float g, float b)
        => sb.AppendLine($"{Inv(r)} {Inv(g)} {Inv(b)} rg");

    private static float Largeur(string text, float size, string font)
    {
        if (string.IsNullOrEmpty(text)) return 0;
        var majuscules = 0;
        foreach (var c in text)
            if (char.IsUpper(c) || c is 'M' or 'W') majuscules++;
        var surtoutCaps = majuscules >= text.Length * 0.45f;
        var k = font == "F2"
            ? (surtoutCaps ? 0.74f : 0.60f)
            : (surtoutCaps ? 0.68f : 0.52f);
        return text.Length * size * k;
    }

    private static void AppendText(StringBuilder sb, string font, float size, float x, float y, string text)
        => sb.AppendLine($"BT /{font} {Inv(size, 1)} Tf {Inv(x)} {Inv(y)} Td ({Echapper(text)}) Tj ET");

    private static void Texte(StringBuilder sb, string font, float size, float x, float y, string text, float maxW = 0)
    {
        if (string.IsNullOrEmpty(text)) return;
        var s = size;
        if (maxW > 0)
        {
            while (s > 5.5f && Largeur(text, s, font) > maxW)
                s -= 0.3f;
            if (Largeur(text, s, font) > maxW)
                text = TronquerPour(text, s, font, maxW);
        }
        AppendText(sb, font, s, x, y, text);
    }

    private static void TexteCentre(StringBuilder sb, string font, float size, float centerX, float y, string text, float maxW = 0)
    {
        if (string.IsNullOrEmpty(text)) return;
        var s = size;
        if (maxW > 0)
        {
            while (s > 5.5f && Largeur(text, s, font) > maxW)
                s -= 0.3f;
            if (Largeur(text, s, font) > maxW)
                text = TronquerPour(text, s, font, maxW);
        }
        AppendText(sb, font, s, centerX - Largeur(text, s, font) / 2f, y, text);
    }

    private static void TexteDroite(StringBuilder sb, string font, float size, float rightX, float y, string text, float maxW = 0)
    {
        if (string.IsNullOrEmpty(text)) return;
        var s = size;
        if (maxW > 0)
        {
            while (s > 5.5f && Largeur(text, s, font) > maxW)
                s -= 0.3f;
            if (Largeur(text, s, font) > maxW)
                text = TronquerPour(text, s, font, maxW);
        }
        AppendText(sb, font, s, rightX - Largeur(text, s, font), y, text);
    }

    private static string TronquerPour(string text, float size, string font, float maxW)
    {
        var t = text;
        while (t.Length > 4 && Largeur(t, size, font) > maxW)
            t = t[..^1];
        return t.Length < text.Length ? t[..Math.Max(1, t.Length - 1)] + "." : t;
    }

    private static string Inv(float v, int decimals = 2)
        => v.ToString(decimals == 1 ? "0.#" : "0.##", CultureInfo.InvariantCulture);

    private static string Echapper(string text)
    {
        var sb = new StringBuilder();
        foreach (var c in Nettoyer(text))
        {
            if (c is '\\' or '(' or ')') sb.Append('\\');
            sb.Append(c == '\n' || c == '\r' ? ' ' : c);
        }
        return sb.ToString();
    }

    private static string Nettoyer(string text)
        => (text ?? string.Empty).Replace('–', '-').Replace('—', '-').Replace('’', '\'');
}
