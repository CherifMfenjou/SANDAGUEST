using System.Globalization;
using System.Text;
using NsandaGest.Core.Calculs;
using NsandaGest.Core.Domain;

namespace NsandaGest.Data;

public sealed record PagePdfDef(
    byte[] Contenu,
    float Largeur = 595.28f,
    float Hauteur = 841.89f,
    IReadOnlyList<(string Nom, JpegInfo Info)>? Images = null);

public static class PdfBulletinRenderer
{
    private static readonly Encoding WinAnsi = Encoding.GetEncoding("ISO-8859-1");

    public static byte[] GenererBulletin(
        BulletinSynthese bulletin,
        Etablissement etablissement,
        string anneeCode)
        => GenererBulletins(new[] { bulletin }, etablissement, anneeCode, carnetComplet: false);

    public static byte[] GenererCarnetComplet(
        BulletinSynthese bulletin,
        Etablissement etablissement,
        string anneeCode)
        => GenererBulletins(new[] { bulletin }, etablissement, anneeCode, carnetComplet: true);

    public static byte[] GenererBulletins(
        IReadOnlyList<BulletinSynthese> bulletins,
        Etablissement etablissement,
        string anneeCode,
        bool carnetComplet = false)
    {
        if (bulletins.Count == 0)
            throw new ArgumentException("Aucun bulletin à éditer.", nameof(bulletins));

        var pagesDef = new List<PagePdfDef>();

        for (var i = 0; i < bulletins.Count; i++)
        {
            var b = bulletins[i];
            var photoEleve = PdfJpeg.Lire(b.PhotoChemin);

            if (b.Cycle == CycleScolaire.Maternelle)
            {
                // Livret officiel de l'école maternelle (Curriculum 2018 MINEDUB)
                AjouterPagesCarnetMaternelle(pagesDef, b, etablissement, anneeCode, photoEleve);
            }
            else if (b.Cycle == CycleScolaire.College)
            {
                // Collège / Lycée Secondaire (MINESEC)
                if (carnetComplet)
                {
                    // Carnet de notes officiel complet du secondaire (Planches A3 pliables / 2 volets)
                    AjouterPagesCarnetSecondaire(pagesDef, b, etablissement, anneeCode, photoEleve);
                }

                // Page intérieure : Relevé officiel des notes et moyennes de la période
                AjouterPageBulletinNotes(pagesDef, b, etablissement, anneeCode, photoEleve);
            }
            else
            {
                // Primaire (MINEDUB) : Couverture + Notes + Carte du Cameroun
                AjouterPagesPrimaire(pagesDef, b, etablissement, anneeCode, photoEleve);
            }
        }

        return AssemblerDocumentPdf(pagesDef);
    }

    #region Maternelle - Livret officiel 2018 MINEDUB (6 planches A4 paysage)

    private static void AjouterPagesCarnetMaternelle(
        List<PagePdfDef> pagesDef,
        BulletinSynthese b,
        Etablissement etb,
        string annee,
        JpegInfo? photoEleve)
    {
        float pageW = 841.89f, pageH = 595.28f;
        float voletW = pageW / 2f;

        var maitresseImg = RessourcesEcole.MaternelleMaitresseElevesJpeg();
        var armoiriesImg = RessourcesEcole.ArmoiriesCamerounJpeg();
        var logoImg = RessourcesEcole.LogoCspbnJpeg();
        var alphabetImg = RessourcesEcole.MaternelleAlphabetChiffresJpeg();
        var obsImg = RessourcesEcole.MaternelleObservationsJpeg();
        var grille4Img = RessourcesEcole.MaternelleGrilleP4Jpeg();
        var grille5GImg = RessourcesEcole.MaternelleGrilleP5GaucheJpeg();
        var grille5DImg = RessourcesEcole.MaternelleGrilleP5DroiteJpeg();
        var smileyA = RessourcesEcole.SmileyAVertJpeg();
        var smileyEca = RessourcesEcole.SmileyEcaOrangeJpeg();
        var smileyNa = RessourcesEcole.SmileyNaRougeJpeg();

        // -------------------------------------------------------------------------
        // PLANCHE 1 : Volet Gauche = Illustration Maîtresse | Volet Droit = Couverture MINEDUB
        // -------------------------------------------------------------------------
        {
            var sb = new StringBuilder();
            var imgs = new List<(string, JpegInfo)>();

            Remplir(sb, 1, 1, 1, 0, 0, pageW, pageH);

            // Volet Gauche : Illustration maîtresse et enfants
            if (maitresseImg is not null)
            {
                imgs.Add(("Maitresse", maitresseImg.Value));
                float imgW = 360f, imgH = 370f;
                float imgX = (voletW - imgW) / 2f;
                float imgY = (pageH - imgH) / 2f + 10f;
                DessinerImage(sb, "Maitresse", imgX, imgY, imgW, imgH);
            }

            // Volet Droit : Couverture officielle Maternelle & Primaire
            float dx = voletW;
            BordureFleurie(sb, dx + 12, 12, voletW - 24, pageH - 24, 0.08f, 0.42f, 0.74f);

            // En-tête bilingue
            float margeInt = dx + 24f;
            float droiteInt = pageW - 24f;
            float centreVolet = dx + voletW / 2f;

            AppendColorFill(sb, 0.08f, 0.12f, 0.22f);
            AppendText(sb, "F2", 6.8f, margeInt, pageH - 32, "REPUBLIC OF CAMEROON");
            AppendText(sb, "F1", 5.8f, margeInt, pageH - 40, "Peace - Work - Fatherland");
            AppendText(sb, "F1", 5.8f, margeInt, pageH - 47, "********");
            AppendText(sb, "F2", 6.2f, margeInt, pageH - 55, "MINISTERE OF BASIC EDUCATION");
            AppendText(sb, "F1", 5.8f, margeInt, pageH - 62, "********");
            AppendText(sb, "F2", 5.8f, margeInt, pageH - 70, "INSPECTORATE GENERAL OF");
            AppendText(sb, "F2", 5.8f, margeInt, pageH - 77, "EDUCATION");
            AppendText(sb, "F1", 5.8f, margeInt, pageH - 84, "********");

            AppendTextRightApprox(sb, "F2", 6.8f, droiteInt, pageH - 32, "REPUBLIQUE DU CAMEROUN");
            AppendTextRightApprox(sb, "F1", 5.8f, droiteInt, pageH - 40, "Paix - Travail - Patrie");
            AppendTextRightApprox(sb, "F1", 5.8f, droiteInt, pageH - 47, "********");
            AppendTextRightApprox(sb, "F2", 6.2f, droiteInt, pageH - 55, "MINISTERE DE L'EDUCATION DE BASE");
            AppendTextRightApprox(sb, "F1", 5.8f, droiteInt, pageH - 62, "********");
            AppendTextRightApprox(sb, "F2", 5.8f, droiteInt, pageH - 70, "INSPECTION GENERALE DES");
            AppendTextRightApprox(sb, "F2", 5.8f, droiteInt, pageH - 77, "ENSEIGNEMENTS");
            AppendTextRightApprox(sb, "F1", 5.8f, droiteInt, pageH - 84, "********");

            // Armoiries de la République du Cameroun en haut au centre
            if (armoiriesImg is not null)
            {
                imgs.Add(("Armoiries", armoiriesImg.Value));
                DessinerImage(sb, "Armoiries", centreVolet - 18, pageH - 68, 36, 42);
            }
            else
            {
                DessinerArmoiries(sb, centreVolet, pageH - 52);
            }

            // Logo officiel CSPBN centré directement sous les armoiries
            if (logoImg is not null)
            {
                imgs.Add(("LogoCSPBN", logoImg.Value));
                DessinerImage(sb, "LogoCSPBN", centreVolet - 30, pageH - 128, 60, 56);
            }
            else
            {
                DessinerLogoEcole(sb, centreVolet, pageH - 100, 26, 0.08f, 0.42f, 0.74f);
            }

            // Cadre PHOTO en haut à droite
            float phW = 68f, phH = 74f;
            float phX = droiteInt - phW - 8f;
            float phY = pageH - 134f;
            Cadre(sb, 0.15f, 0.15f, 0.20f, phX, phY, phW, phH, 1f);
            if (photoEleve is not null)
            {
                imgs.Add(("PhotoEleve", photoEleve.Value));
                DessinerImage(sb, "PhotoEleve", phX + 2, phY + 2, phW - 4, phH - 4);
            }
            else
            {
                AppendColorFill(sb, 0.45f, 0.47f, 0.52f);
                AppendTextCenter(sb, "F2", 8.5f, phX + phW / 2f, phY + phH / 2f - 4, "PHOTO");
            }

            // Titres officiels de l'établissement
            AppendColorFill(sb, 0.07f, 0.38f, 0.18f);
            AppendTextCenter(sb, "F2", 13.5f, centreVolet, pageH - 146, "COMPLEXE SCOLAIRE POLYVALENT");
            AppendTextCenter(sb, "F2", 13.5f, centreVolet, pageH - 162, "BILINGUE NSANDAMOUN");

            AppendColorFill(sb, 0.12f, 0.16f, 0.24f);
            AppendTextCenter(sb, "F1", 6.8f, centreVolet, pageH - 175, "Situe a Njigba-koup (100m de la gare routiere de Magba venant de Foumban)");
            AppendTextCenter(sb, "F1", 6.8f, centreVolet, pageH - 185, "BP: 72 Magba - Tel.: 698 24 13 95 - 622 08 03 73 - 671 21 72 36");
            AppendTextCenter(sb, "F3", 6.8f, centreVolet, pageH - 195, "www.ismag.com");

            AppendColorFill(sb, 0.90f, 0.35f, 0.12f);
            AppendTextCenter(sb, "F2", 13.5f, centreVolet, pageH - 214, "NURSERY & PRIMARY SCHOOL");
            AppendColorFill(sb, 0.05f, 0.38f, 0.40f);
            AppendTextCenter(sb, "F2", 13.5f, centreVolet, pageH - 230, "ECOLE MATERNELLE & PRIMAIRE");

            // Cartouche REPORT BOOKLET / CARNET DE NOTES
            float cartW = voletW - 70f;
            float cartH = 22f;
            float cartX = dx + 35f;
            float cartY = pageH - 258f;
            Remplir(sb, 0.90f, 0.35f, 0.12f, cartX, cartY, cartW, cartH);
            Cadre(sb, 0.70f, 0.25f, 0.08f, cartX, cartY, cartW, cartH, 0.8f);
            AppendColorFill(sb, 1, 1, 1);
            AppendTextCenter(sb, "F2", 10.5f, centreVolet, cartY + 6.5f, "REPORT BOOKLET / CARNET DE NOTES");

            AppendColorFill(sb, 0.12f, 0.16f, 0.24f);
            AppendTextCenter(sb, "F2", 7.5f, centreVolet, cartY - 13, "CONFORME AU CURRICULUM 2018 DU MINEDUB");
            AppendTextCenter(sb, "F1", 8.5f, centreVolet, cartY - 26, $"School Year / Annee scolaire : {annee}");

            // Fiche d'identification élève
            float ficheX = dx + 20f;
            float ficheY = 20f;
            float ficheW = voletW - 40f;
            float ficheH = cartY - 34f - ficheY;
            DessinerFicheIdentiteMaternelle(sb, ficheX, ficheY, ficheW, ficheH, b);

            pagesDef.Add(new PagePdfDef(WinAnsi.GetBytes(sb.ToString()), pageW, pageH, imgs));
        }

        // -------------------------------------------------------------------------
        // PLANCHE 2 : Volet Gauche = Verso | Volet Droit = Alphabet et Chiffres 1-10
        // -------------------------------------------------------------------------
        {
            var sb = new StringBuilder();
            var imgs = new List<(string, JpegInfo)>();

            Remplir(sb, 1, 1, 1, 0, 0, pageW, pageH);

            if (alphabetImg is not null)
            {
                imgs.Add(("Alphabet", alphabetImg.Value));
                float imgW = voletW - 48f;
                float imgH = pageH - 48f;
                float imgX = voletW + 24f;
                float imgY = 24f;
                DessinerImage(sb, "Alphabet", imgX, imgY, imgW, imgH);
            }

            pagesDef.Add(new PagePdfDef(WinAnsi.GetBytes(sb.ToString()), pageW, pageH, imgs));
        }

        // -------------------------------------------------------------------------
        // PLANCHE 3 : Volet Gauche = Observations Générales | Volet Droit = Note aux Parents
        // -------------------------------------------------------------------------
        {
            var sb = new StringBuilder();
            var imgs = new List<(string, JpegInfo)>();

            Remplir(sb, 1, 1, 1, 0, 0, pageW, pageH);

            // Volet Gauche : Observations générales
            DessinerTableauObservationsMaternelle(sb, 24, 24, voletW - 48, pageH - 48);

            // Volet Droit : Note aux parents
            if (smileyA is not null) imgs.Add(("SmileyA", smileyA.Value));
            if (smileyEca is not null) imgs.Add(("SmileyECA", smileyEca.Value));
            if (smileyNa is not null) imgs.Add(("SmileyNA", smileyNa.Value));

            DessinerNoteAuxParentsMaternelle(sb, voletW + 24, 24, voletW - 48, pageH - 48,
                smileyA is not null, smileyEca is not null, smileyNa is not null);

            pagesDef.Add(new PagePdfDef(WinAnsi.GetBytes(sb.ToString()), pageW, pageH, imgs));
        }

        // -------------------------------------------------------------------------
        // PLANCHE 4 : Volet Gauche = Note Explicative | Volet Droit = Début Grille
        // -------------------------------------------------------------------------
        {
            var sb = new StringBuilder();
            var imgs = new List<(string, JpegInfo)>();

            Remplir(sb, 1, 1, 1, 0, 0, pageW, pageH);

            // Volet Gauche : Note explicative sur les évaluations des initiations
            DessinerNoteExplicativeMaternelle(sb, 24, 24, voletW - 48, pageH - 48);

            // Volet Droit : Grille partie droite
            if (grille4Img is not null)
            {
                imgs.Add(("Grille4", grille4Img.Value));
                DessinerImage(sb, "Grille4", voletW + 20, 24, voletW - 40, pageH - 48);
            }

            pagesDef.Add(new PagePdfDef(WinAnsi.GetBytes(sb.ToString()), pageW, pageH, imgs));
        }

        // -------------------------------------------------------------------------
        // PLANCHE 5 : Grille d'évaluation Maternelle (Volet Gauche & Droit)
        // -------------------------------------------------------------------------
        {
            var sb = new StringBuilder();
            var imgs = new List<(string, JpegInfo)>();

            Remplir(sb, 1, 1, 1, 0, 0, pageW, pageH);

            if (grille5GImg is not null)
            {
                imgs.Add(("Grille5G", grille5GImg.Value));
                DessinerImage(sb, "Grille5G", 18, 20, voletW - 36, pageH - 40);
            }
            if (grille5DImg is not null)
            {
                imgs.Add(("Grille5D", grille5DImg.Value));
                DessinerImage(sb, "Grille5D", voletW + 18, 20, voletW - 36, pageH - 40);
            }

            pagesDef.Add(new PagePdfDef(WinAnsi.GetBytes(sb.ToString()), pageW, pageH, imgs));
        }

        // -------------------------------------------------------------------------
        // PLANCHE 6 : Grille d'évaluation suite & Observations finales
        // -------------------------------------------------------------------------
        {
            var sb = new StringBuilder();
            var imgs = new List<(string, JpegInfo)>();

            Remplir(sb, 1, 1, 1, 0, 0, pageW, pageH);

            if (grille4Img is not null)
            {
                imgs.Add(("GrilleSuite", grille4Img.Value));
                DessinerImage(sb, "GrilleSuite", 20, 24, voletW - 40, pageH - 48);
            }

            if (obsImg is not null)
            {
                imgs.Add(("ObsFin", obsImg.Value));
                DessinerImage(sb, "ObsFin", voletW + 20, 24, voletW - 40, pageH - 48);
            }
            else
            {
                DessinerTableauObservationsMaternelle(sb, voletW + 24, 24, voletW - 48, pageH - 48);
            }

            pagesDef.Add(new PagePdfDef(WinAnsi.GetBytes(sb.ToString()), pageW, pageH, imgs));
        }
    }

    private static void DessinerFicheIdentiteMaternelle(
        StringBuilder sb, float x, float y, float w, float h, BulletinSynthese b)
    {
        Cadre(sb, 0.08f, 0.08f, 0.12f, x, y, w, h, 1.1f);
        float hLigne = h / 4f;

        float y1 = y + 3 * hLigne;
        float y2 = y + 2 * hLigne;
        float y3 = y + hLigne;

        Trait(sb, 0.20f, 0.20f, 0.25f, x, y1, x + w, y1, 0.7f);
        Trait(sb, 0.20f, 0.20f, 0.25f, x, y2, x + w, y2, 0.7f);
        Trait(sb, 0.20f, 0.20f, 0.25f, x, y3, x + w, y3, 0.7f);

        // Ligne 1 : Nom et prénoms
        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 7.5f, x + 8, y1 + hLigne - 12, "Pupil's first and last names");
        AppendText(sb, "F1", 7.5f, x + 8, y1 + hLigne - 22, "Nom et prenoms de l'eleve");
        AppendColorFill(sb, 0.05f, 0.08f, 0.15f);
        AppendText(sb, "F2", 11.5f, x + 8, y1 + 7, b.NomComplet);

        // Ligne 2 : Né(e) le ... à ...
        float colNe = w * 0.58f;
        Trait(sb, 0.20f, 0.20f, 0.25f, x + colNe, y2, x + colNe, y1, 0.7f);
        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 7.5f, x + 8, y2 + hLigne - 12, "Born on / Ne(e) le");
        AppendText(sb, "F2", 7.5f, x + colNe + 8, y2 + hLigne - 12, "at / a");
        AppendColorFill(sb, 0.05f, 0.08f, 0.15f);
        AppendText(sb, "F1", 9.5f, x + colNe + 8, y2 + 8, "Magba");

        // Ligne 3 : Matricule | Classe | Effectif
        float c1 = w * 0.36f, c2 = w * 0.34f;
        Trait(sb, 0.20f, 0.20f, 0.25f, x + c1, y3, x + c1, y2, 0.7f);
        Trait(sb, 0.20f, 0.20f, 0.25f, x + c1 + c2, y3, x + c1 + c2, y2, 0.7f);

        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 7.5f, x + 8, y3 + hLigne - 12, "Matricule");
        AppendColorFill(sb, 0.05f, 0.08f, 0.15f);
        AppendText(sb, "F2", 10f, x + 8, y3 + 8, b.Matricule);

        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 7.5f, x + c1 + 8, y3 + hLigne - 12, "Class / Classe");
        AppendColorFill(sb, 0.05f, 0.08f, 0.15f);
        AppendText(sb, "F2", 10f, x + c1 + 8, y3 + 8, b.ClasseLibelle);

        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 7.5f, x + c1 + c2 + 8, y3 + hLigne - 12, "Enrolment / Effectif");
        AppendColorFill(sb, 0.05f, 0.08f, 0.15f);
        AppendText(sb, "F2", 10f, x + c1 + c2 + 8, y3 + 8, b.EffectifClasse.ToString());

        // Ligne 4 : Parent's address
        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 7.5f, x + 8, y + hLigne - 14, "Parent's address : _____________________________________");
        AppendColorFill(sb, 0.05f, 0.08f, 0.15f);
        AppendText(sb, "F1", 9.5f, x + 110, y + 10, LocaliteEcole.Affichee);
    }

    private static void DessinerTableauObservationsMaternelle(
        StringBuilder sb, float x, float y, float w, float h)
    {
        AppendColorFill(sb, 0.10f, 0.12f, 0.18f);
        AppendTextCenter(sb, "F2", 10f, x + w / 2f, y + h - 14, "OBSERVATIONS GENERALES");

        float tblY = y + 70f;
        float tblH = h - 90f;
        Cadre(sb, 0.15f, 0.15f, 0.20f, x, tblY, w, tblH, 1f);

        float enteteH = 22f;
        Remplir(sb, 0.94f, 0.95f, 0.97f, x, tblY + tblH - enteteH, w, enteteH);
        Trait(sb, 0.15f, 0.15f, 0.20f, x, tblY + tblH - enteteH, x + w, tblY + tblH - enteteH, 0.7f);

        float colTrim = w * 0.22f;
        float colReste = (w - colTrim) / 3f;

        Trait(sb, 0.15f, 0.15f, 0.20f, x + colTrim, tblY, x + colTrim, tblY + tblH, 0.7f);
        Trait(sb, 0.15f, 0.15f, 0.20f, x + colTrim + colReste, tblY, x + colTrim + colReste, tblY + tblH, 0.7f);
        Trait(sb, 0.15f, 0.15f, 0.20f, x + colTrim + 2 * colReste, tblY, x + colTrim + 2 * colReste, tblY + tblH, 0.7f);

        AppendColorFill(sb, 0.10f, 0.12f, 0.18f);
        AppendTextCenter(sb, "F2", 7.5f, x + colTrim / 2f, tblY + tblH - 15, "TRIMESTRE");
        AppendTextCenter(sb, "F2", 7.5f, x + colTrim + colReste / 2f, tblY + tblH - 15, "ENSEIGNANT (E)");
        AppendTextCenter(sb, "F2", 7.5f, x + colTrim + 1.5f * colReste, tblY + tblH - 15, "DIRECTRICE (EUR)");
        AppendTextCenter(sb, "F2", 7.5f, x + colTrim + 2.5f * colReste, tblY + tblH - 15, "PARENT");

        float rowH = (tblH - enteteH) / 3f;
        string[] trims = { "PREMIER", "DEUXIEME", "TROISIEME" };
        for (int i = 0; i < 3; i++)
        {
            float ry = tblY + tblH - enteteH - (i + 1) * rowH;
            if (i > 0)
                Trait(sb, 0.20f, 0.20f, 0.25f, x, ry + rowH, x + w, ry + rowH, 0.6f);
            AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
            AppendTextCenter(sb, "F2", 8f, x + colTrim / 2f, ry + rowH / 2f - 3, trims[i]);
        }

        // Remarques et signatures au bas
        Cadre(sb, 0.15f, 0.15f, 0.20f, x, y, w, 62f, 0.9f);
        AppendText(sb, "F2", 7.5f, x + 6, y + 50, "REMARQUES :");
        float sigW = w / 3f;
        Trait(sb, 0.20f, 0.20f, 0.25f, x + sigW, y, x + sigW, y + 42, 0.6f);
        Trait(sb, 0.20f, 0.20f, 0.25f, x + 2 * sigW, y, x + 2 * sigW, y + 42, 0.6f);
        AppendText(sb, "F2", 7.5f, x + 8, y + 30, "ENSEIGNANT (E)");
        AppendText(sb, "F2", 7.5f, x + sigW + 8, y + 30, "DIRECTRICE (EUR)");
        AppendText(sb, "F2", 7.5f, x + 2 * sigW + 8, y + 30, "Parent");
    }

    private static void DessinerNoteAuxParentsMaternelle(
        StringBuilder sb, float x, float y, float w, float h,
        bool aSmileyA, bool aSmileyEca, bool aSmileyNa)
    {
        AppendColorFill(sb, 0.10f, 0.12f, 0.18f);
        AppendTextCenter(sb, "F2", 11.5f, x + w / 2f, y + h - 14, "NOTE AUX PARENTS");

        float curY = y + h - 38f;
        float lineH = 12f;

        void Para(string texte, float taille = 7.8f)
        {
            var lignes = DecomposerLignes(texte, 68);
            foreach (var l in lignes)
            {
                AppendColorFill(sb, 0.15f, 0.18f, 0.24f);
                AppendText(sb, "F1", taille, x, curY, l);
                curY -= lineH;
            }
            curY -= 6f;
        }

        Para("Le present carnet suivi de l'enfant constitue un outil de base visant a rendre compte des acquisitions de celui-ci en lien avec les competences du socle national de competences.");
        Para("Sa presentation et son fonctionnement sont conformes au curriculum officiel de l'ecole maternelle camerounaise et s'inscrit dans une demarche de progressivite dans le processus de socialisation et de l'initiation aux apprentissages.");
        Para("Ce carnet scolaire qui est destine a suivre l'enfant a l'ecole maternelle, traduit les exigences du curriculum. Son usage, alimente par des evaluations et des observations regulieres des progres et des acquis de l'enfant, devrait d'une part, faciliter le travail de l'enseignant(e) en proposant des bilans periodiques construits en coherence avec l'installation progressive des competences pour ce niveau, et d'autre part, simplifier la communication des resultats aux parents qui comprendront a quel niveau se situent les acquis et les lacunes eventuelles de leurs enfants.");
        Para("Les principes et les pratiques correspondantes sur lesquels repose ce carnet de suivi font reference au niveau de developpement des competences par l'enfant en prenant en compte les criteres de performances prealablement definis par l'enseignante.");
        Para("A la fin de chaque trimestre, l'enseignante renseigne le carnet et le met a la disposition des parents. Ceux-ci prennent connaissance des cotes qui renvoient au degre de developpement des competences de leurs enfants et des observations faites par l'enseignante. Ils y apposent leur visa et rendent a l'enseignante. Par cette navette, ce carnet devient un outil de communication entre l'equipe pedagogique et la famille et un outil de suivi-pedagogique de l'enseignant.");

        AppendColorFill(sb, 0.10f, 0.12f, 0.18f);
        AppendText(sb, "F2", 8f, x, curY, "Les cotes qui renseignent sur le degre de developpement des competences");
        curY -= lineH;
        AppendText(sb, "F2", 8f, x, curY, "par l'eleve sont representees par les couleurs et les emoticones ci-dessous:");
        curY -= (lineH + 4f);

        // Smileys & Explications
        void LigneCote(string refIm, string titre, string desc, float r, float g, float b)
        {
            if (refIm == "SmileyA" && aSmileyA) DessinerImage(sb, "SmileyA", x + 4, curY - 3, 16, 16);
            else if (refIm == "SmileyECA" && aSmileyEca) DessinerImage(sb, "SmileyECA", x + 4, curY - 3, 16, 16);
            else if (refIm == "SmileyNA" && aSmileyNa) DessinerImage(sb, "SmileyNA", x + 4, curY - 3, 16, 16);
            else
            {
                AppendColorFill(sb, r, g, b);
                PathCercleSimple(sb, x + 12, curY + 5, 7);
                sb.AppendLine("f");
            }

            AppendColorFill(sb, r, g, b);
            AppendText(sb, "F2", 8f, x + 26, curY, titre);
            curY -= 11f;
            AppendColorFill(sb, 0.18f, 0.20f, 0.26f);
            var descLignes = DecomposerLignes(desc, 60);
            foreach (var dl in descLignes)
            {
                AppendText(sb, "F1", 7.5f, x + 26, curY, dl);
                curY -= 10f;
            }
            curY -= 4f;
        }

        LigneCote("SmileyA", "A, couleur verte : la competence est acquise ;",
            "L'enfant maitrise l'activite de maniere autonome.", 0.05f, 0.50f, 0.20f);
        LigneCote("SmileyECA", "ECA, couleur jaune / orange : la competence est en cours d'acquisition ;",
            "L'enfant a besoin d'etre accompagne pour progresser.", 0.85f, 0.50f, 0.05f);
        LigneCote("SmileyNA", "NA, couleur rouge : la competence n'est pas acquise ;",
            "L'enfant a besoin d'etre aide au quotidien pour bien realiser ses activites.", 0.80f, 0.15f, 0.15f);

        Para("En debut d'annee scolaire, le fonctionnement de ce carnet de suivi est explique aux parents lors des reunions de rentree de l'association des parents d'eleves et enseignants (APEE).", 7.2f);
    }

    private static void DessinerNoteExplicativeMaternelle(
        StringBuilder sb, float x, float y, float w, float h)
    {
        AppendColorFill(sb, 0.10f, 0.12f, 0.18f);
        AppendTextCenter(sb, "F2", 10.5f, x + w / 2f, y + h - 14, "NOTE EXPLICATIVE SUR LES EVALUATIONS DES");
        AppendTextCenter(sb, "F2", 10.5f, x + w / 2f, y + h - 27, "INITIATIONS A LA MATERNELLE");

        float curY = y + h - 52f;
        float lineH = 12f;

        void Para(string texte, float taille = 8f)
        {
            var lignes = DecomposerLignes(texte, 65);
            foreach (var l in lignes)
            {
                AppendColorFill(sb, 0.15f, 0.18f, 0.24f);
                AppendText(sb, "F1", taille, x, curY, l);
                curY -= lineH;
            }
            curY -= 6f;
        }

        AppendColorFill(sb, 0.10f, 0.12f, 0.18f);
        AppendText(sb, "F2", 8.2f, x, curY, "Les competences que visent les initiations a l'ecole maternelle sont");
        curY -= lineH;
        AppendText(sb, "F2", 8.2f, x, curY, "les suivantes :");
        curY -= (lineH + 4f);

        string[] competences =
        {
            "1- Communiquer dans les deux langues officielles (anglais et francais) et utiliser au moins une langue nationale ;",
            "2- Utiliser les notions de base en mathematiques, science et technologie ;",
            "3- Pratiquer les valeurs sociales et citoyennes ;",
            "4- Demontrer l'esprit d'autonomie, l'esprit d'initiative, de creativite et d'entrepreneuriat ;",
            "5- Utiliser les concepts de base et les outils des Technologies de l'Information et de la Communication ;",
            "6- Pratiquer les activites artistiques, physiques et sportives."
        };

        foreach (var c in competences)
        {
            var lignes = DecomposerLignes(c, 62);
            for (int li = 0; li < lignes.Count; li++)
            {
                AppendColorFill(sb, 0.08f, 0.12f, 0.20f);
                AppendText(sb, li == 0 ? "F2" : "F1", 8f, x + 6, curY, lignes[li]);
                curY -= 11.5f;
            }
            curY -= 3f;
        }

        curY -= 4f;
        Para("Ces competences se developpent a travers differentes activites et projets d'apprentissage realises a l'ecole. Les activites que l'enfant accomplit individuellement ou en cooperation avec ses pairs permettent a l'enseignant(e) d'evaluer son evolution vers le developpement des competences retenues pour son niveau.");
        Para("Il est necessaire que le travail d'initiation aux apprentissages se prolonge dans la vie familiale. Cependant il est important que parents et enseignantes retiennent que l'enfant n'est pas un eleve de l'ecole primaire. Les activites de l'enfant de la maternelle tournent autour du jeu.");
        Para("Les evaluations a l'ecole maternelle se limitent aux activites realisees a travers les themes de vie inscrits dans le curriculum de ce niveau.");
    }

    #endregion

    #region Secondaire - Carnet officiel MINESEC (Planches A3 pliables en 2 volets)

    private static void AjouterPagesCarnetSecondaire(
        List<PagePdfDef> pagesDef,
        BulletinSynthese b,
        Etablissement etb,
        string annee,
        JpegInfo? photoEleve)
    {
        float pageW = 1190.55f, pageH = 841.89f; // Planche A3 paysage = 2 x A4 portrait
        float voletW = pageW / 2f;

        var campusImg = RessourcesEcole.CampusSecondaireJpeg();
        var logoImg = RessourcesEcole.LogoCspbnJpeg();
        var armoiriesImg = RessourcesEcole.ArmoiriesCamerounJpeg();

        // -------------------------------------------------------------------------
        // PLANCHE 1 : Volet Gauche = EXTRAIT DU REGLEMENT INTERIEUR (FR) | Volet Droit = COUVERTURE OFFICIELLE
        // -------------------------------------------------------------------------
        {
            var sb = new StringBuilder();
            var imgs = new List<(string, JpegInfo)>();

            Remplir(sb, 1, 1, 1, 0, 0, pageW, pageH);

            // Volet Gauche : Extrait du règlement intérieur (FR)
            DessinerExtraitReglementInterieurFr(sb, 40f, 36f, voletW - 80f, pageH - 72f);

            // Filet séparateur vertical au pli de la planche
            Trait(sb, 0.82f, 0.84f, 0.88f, voletW, 20f, voletW, pageH - 20f, 0.5f);

            // Volet Droit : Couverture officielle du Secondaire avec photo du campus
            if (campusImg is not null) imgs.Add(("CampusLycee", campusImg.Value));
            if (logoImg is not null) imgs.Add(("LogoCSPBN", logoImg.Value));
            if (armoiriesImg is not null) imgs.Add(("Armoiries", armoiriesImg.Value));
            if (photoEleve is not null) imgs.Add(("PhotoEleve", photoEleve.Value));

            DessinerCouvertureOfficielleSecondaire(sb, voletW + 40f, 36f, voletW - 80f, pageH - 72f,
                b, etb, annee, campusImg is not null, logoImg is not null, armoiriesImg is not null, photoEleve is not null);

            pagesDef.Add(new PagePdfDef(WinAnsi.GetBytes(sb.ToString()), pageW, pageH, imgs));
        }

        // -------------------------------------------------------------------------
        // PLANCHE 2 : Volet Gauche = FICHE DE RENSEIGNEMENTS | Volet Droit = EXTRACT FROM REGULATIONS (EN)
        // -------------------------------------------------------------------------
        {
            var sb = new StringBuilder();
            var imgs = new List<(string, JpegInfo)>();

            Remplir(sb, 1, 1, 1, 0, 0, pageW, pageH);

            if (photoEleve is not null) imgs.Add(("PhotoEleve", photoEleve.Value));

            // Volet Gauche : Fiche de renseignements officielle
            DessinerFicheRenseignementsSecondaire(sb, 40f, 36f, voletW - 80f, pageH - 72f, b, annee, photoEleve is not null);

            // Filet séparateur vertical au pli de la planche
            Trait(sb, 0.82f, 0.84f, 0.88f, voletW, 20f, voletW, pageH - 20f, 0.5f);

            // Volet Droit : Extract from the Internal Regulations (EN)
            DessinerExtractInternalRegulationsEn(sb, voletW + 40f, 36f, voletW - 80f, pageH - 72f);

            pagesDef.Add(new PagePdfDef(WinAnsi.GetBytes(sb.ToString()), pageW, pageH, imgs));
        }
    }

    private static void DessinerExtraitReglementInterieurFr(
        StringBuilder sb, float x, float y, float w, float h)
    {
        // Bandeau supérieur vert forêt
        float bandeauH = 34f;
        float bandeauY = y + h - bandeauH;
        Remplir(sb, 0.08f, 0.35f, 0.18f, x, bandeauY, w, bandeauH);
        AppendColorFill(sb, 1, 1, 1);
        AppendTextCenter(sb, "F2", 13.5f, x + w / 2f, bandeauY + 10f, "EXTRAIT DU REGLEMENT INTERIEUR");

        float curY = bandeauY - 26f;

        // Section HORAIRE DE CLASSE
        AppendColorFill(sb, 0.08f, 0.45f, 0.22f);
        AppendText(sb, "F2", 11.5f, x, curY, "HORAIRE DE CLASSE");
        curY -= 17f;

        void LigneHoraire(string t)
        {
            AppendColorFill(sb, 0.12f, 0.15f, 0.22f);
            AppendText(sb, "F1", 9f, x, curY, t);
            curY -= 14f;
        }

        LigneHoraire("Heure d'ouverture (portail): 07h00; heure de fermeture: 15h45");
        LigneHoraire("Ceremonie de levee de couleurs: tous les lundis a 07h15");
        LigneHoraire("Classe du matin : de 07h30 a 11h30 tous les jours de Lundi a Vendredi sauf les Mercredis");
        LigneHoraire("de 07h30 a 12h30");
        LigneHoraire("Classe de l'apres midi: de 12h30 a 15h30, sauf les Mercredis libres");

        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 8.8f, x, curY, "NB: une grande exactitude est exigee. Tout retard non justifie sera sanctionne.");
        curY -= 26f;

        // Section DISCIPLINE
        AppendColorFill(sb, 0.08f, 0.45f, 0.22f);
        AppendText(sb, "F2", 11.5f, x, curY, "DISCIPLINE");
        curY -= 17f;

        void LigneDisc(string t, bool gras = false)
        {
            AppendColorFill(sb, 0.12f, 0.15f, 0.22f);
            AppendText(sb, gras ? "F2" : "F1", 8.8f, x, curY, t);
            curY -= 13.5f;
        }

        LigneDisc("- Tout motif d'absence ou de retard repete doit etre signale au surveillant general par les parents ou");
        LigneDisc("tuteur de l'enfant.");
        LigneDisc("- Un certificat medical doit etre fourni en cas de dispense au sport ou apres une maladie.");
        LigneDisc("- Toute absence sera severement sanctionnee.");
        curY -= 10f;

        // Grille des sanctions
        float grpX = x + 18f;
        string[] sanctions =
        {
            "De 06 a 09 heures d'absences ou de consignes = 1 Avertissement",
            "De 10 a 14 heures d'absences ou de consignes = 1 blame conduite",
            "De 15 a 18 heures d'absences ou de consignes = 3 jours d'exclusion",
            "De 19 a 25 heures d'absences ou de consignes = 5 jours d'exclusion",
            "De 26 a 29 heures d'absences ou de consignes = 8 jours d'exclusion"
        };
        foreach (var s in sanctions)
        {
            AppendColorFill(sb, 0.10f, 0.12f, 0.18f);
            AppendText(sb, "F1", 9f, grpX, curY, s);
            curY -= 15f;
        }
        curY -= 6f;

        AppendColorFill(sb, 0.12f, 0.15f, 0.22f);
        AppendText(sb, "F1", 9f, x, curY, "A partir de 30 heures d'absences ou de consignes = conseil de discipline et risque d'exclusion");
        curY -= 13.5f;
        AppendText(sb, "F1", 9f, x, curY, "definitive.");
        curY -= 18f;

        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 8.8f, x, curY, "NB: Toute justification des absences doit se faire a la reprise des cours aupres du");
        curY -= 13.5f;
        AppendText(sb, "F2", 8.8f, x, curY, "surveillant general. Aucune justification tardive ne sera prise en consideration.");
        curY -= 20f;

        LigneDisc("Le port de l'uniforme est obligatoire");
        LigneDisc("Tout document ou instrument susceptible de creer du desordre sera immediatement confisque");
        LigneDisc("Il est interdit aux eleves de se rendre au petit marche aux heures de cours");
        LigneDisc("Aucune personne etrangere au service du lycee n'est autorisee a se rendre dans les classes");
        LigneDisc("pour toute question concernant un eleve s'adresser a la surveillance generale");

        // Bandeau inférieur noir
        float bndBasH = 26f;
        Remplir(sb, 0.08f, 0.10f, 0.14f, x, y, w, bndBasH);
        AppendColorFill(sb, 1, 1, 1);
        AppendTextCenter(sb, "F2", 9.5f, x + w / 2f, y + 8f, "Seule la Moyenne Annuelle Superieure ou egale a 10/20 donne droit a une promotion");
    }

    private static void DessinerCouvertureOfficielleSecondaire(
        StringBuilder sb, float x, float y, float w, float h,
        BulletinSynthese b, Etablissement etb, string annee,
        bool aCampus, bool aLogo, bool aArmoiries, bool aPhoto)
    {
        // Bordure bicolore (vert / orange safran)
        Cadre(sb, 0.90f, 0.35f, 0.12f, x, y, w, h, 2.2f);
        Cadre(sb, 0.08f, 0.45f, 0.20f, x + 6f, y + 6f, w - 12f, h - 12f, 1.2f);

        float centre = x + w / 2f;
        float left = x + 24f;
        float right = x + w - 24f;

        // En-tête officiel
        AppendColorFill(sb, 0.12f, 0.15f, 0.22f);
        AppendText(sb, "F2", 7.8f, left, y + h - 28, "REPUBLIQUE DU CAMEROUN");
        AppendText(sb, "F1", 7f, left, y + h - 39, "Paix - Travail - Patrie");
        AppendText(sb, "F2", 7f, left, y + h - 50, "MINISTERE DES ENSEIGNEMENTS");
        AppendText(sb, "F2", 7f, left, y + h - 60, "SECONDAIRES");

        AppendTextRightApprox(sb, "F2", 7.8f, right, y + h - 28, "REPUBLIC OF CAMEROON");
        AppendTextRightApprox(sb, "F1", 7f, right, y + h - 39, "Peace - Work - Fatherland");
        AppendTextRightApprox(sb, "F2", 7f, right, y + h - 50, "MINISTRY OF SECONDARY");
        AppendTextRightApprox(sb, "F2", 7f, right, y + h - 60, "EDUCATION");

        if (armoiriesImgCheck(aArmoiries))
            DessinerImage(sb, "Armoiries", centre - 42, y + h - 64, 40, 44);
        if (logoImgCheck(aLogo))
            DessinerImage(sb, "LogoCSPBN", centre + 2, y + h - 64, 42, 42);

        // Titres officiels de l'établissement
        AppendColorFill(sb, 0.06f, 0.35f, 0.18f);
        AppendTextCenter(sb, "F2", 16f, centre, y + h - 90, "COMPLEXE SCOLAIRE POLYVALENT");
        AppendTextCenter(sb, "F2", 16f, centre, y + h - 110, "BILINGUE NSANDAMOUN");

        AppendColorFill(sb, 0.90f, 0.30f, 0.10f);
        AppendTextCenter(sb, "F2", 14f, centre, y + h - 130, "NSANDAMOU POLYVALANT B.S.C.");

        AppendColorFill(sb, 0.10f, 0.12f, 0.18f);
        AppendTextCenter(sb, "F2", 8.8f, centre, y + h - 146,
            "Discipline - Creativite - Excellence / Discipline - Creativity - Excellence");

        // Photo haute résolution du campus du lycée
        float photoLyceeW = w - 60f;
        float photoLyceeH = 220f;
        float photoLyceeX = x + 30f;
        float photoLyceeY = y + h - 380f;

        Cadre(sb, 0.15f, 0.18f, 0.25f, photoLyceeX, photoLyceeY, photoLyceeW, photoLyceeH, 1f);
        if (aCampus)
            DessinerImage(sb, "CampusLycee", photoLyceeX + 2, photoLyceeY + 2, photoLyceeW - 4, photoLyceeH - 4);
        else
            Remplir(sb, 0.92f, 0.94f, 0.96f, photoLyceeX + 2, photoLyceeY + 2, photoLyceeW - 4, photoLyceeH - 4);

        // Cartouche orange CARNET DE NOTES / REPORT BOOKLET
        float cartW = w - 120f;
        float cartH = 28f;
        float cartX = x + 60f;
        float cartY = photoLyceeY - 40f;
        Remplir(sb, 0.90f, 0.35f, 0.12f, cartX, cartY, cartW, cartH);
        Cadre(sb, 0.70f, 0.25f, 0.08f, cartX, cartY, cartW, cartH, 1f);
        AppendColorFill(sb, 1, 1, 1);
        AppendTextCenter(sb, "F2", 13.5f, centre, cartY + 8f, "CARNET DE NOTES / REPORT BOOKLET");

        AppendColorFill(sb, 0.10f, 0.12f, 0.18f);
        AppendTextCenter(sb, "F2", 10.5f, centre, cartY - 18f, $"Annee Scolaire /School Year : {annee}");

        // Fiche de l'élève
        float tblW = w - 48f;
        float tblH = 100f;
        float tblX = x + 24f;
        float tblY = cartY - 128f;
        DessinerFicheIdentiteSecondaireCouverture(sb, tblX, tblY, tblW, tblH, b);

        // Encadré NOTICE bilingue
        float noticeH = 110f;
        float noticeY = y + 18f;
        float noticeW = w - 48f;
        float noticeX = x + 24f;
        Remplir(sb, 0.94f, 0.98f, 0.94f, noticeX, noticeY, noticeW, noticeH);
        Cadre(sb, 0.15f, 0.50f, 0.22f, noticeX, noticeY, noticeW, noticeH, 0.9f);

        float colNotice = noticeW / 2f - 10f;

        // NOTICE Française
        AppendColorFill(sb, 0.06f, 0.40f, 0.18f);
        AppendText(sb, "F2", 8f, noticeX + 8f, noticeY + noticeH - 12f, "NOTICE");
        float nyFr = noticeY + noticeH - 22f;
        string noticeFr = "A la fin de chaque sequence, ce carnet est confie a l'eleve qui le remet a ses parents; ceux-ci prennent connaissance des notes et observations qu'il renferme, y appose leur visa et le rendent a l'eleve qui doit imperativement le remettre a son professeur principal lors de son prochain cours; l'eleve qui ne remettra pas son carnet est considere comme demissionnaire et exclu. Pour toute contestation, l'interesse(e) ou le parent devra s'adresser au Surveillant General muni des pieces justificatives. L'eleve absent lors de la tenue d'un devoir surveille devra presenter au professeur de la discipline concernee, une justification visee par le surveillant general de son secteur faute de vous attribue la note de 00/20. N.B: Toute revendication d'une note de devoir ou autre presentee apres la tenue des conseils de classe est nulle.";
        foreach (var l in DecomposerLignes(noticeFr, 58))
        {
            if (nyFr < noticeY + 4f) break;
            AppendColorFill(sb, 0.12f, 0.15f, 0.20f);
            AppendText(sb, "F1", 5.6f, noticeX + 8f, nyFr, l);
            nyFr -= 7.2f;
        }

        // NOTICE Anglaise
        float nyEn = noticeY + noticeH - 12f;
        string noticeEn = "At the end of each sequency or term, this booklet is sent to the parents throught students. The parents are requested to study the report with their children and make observations in the space provided. The booklet should then be signed and returned to the discipline master's office with in 48 hours. NB: All claims should be forwarded to the provisor with justification.";
        foreach (var l in DecomposerLignes(noticeEn, 58))
        {
            if (nyEn < noticeY + 4f) break;
            AppendColorFill(sb, 0.12f, 0.15f, 0.20f);
            AppendText(sb, "F1", 5.8f, noticeX + colNotice + 16f, nyEn, l);
            nyEn -= 7.6f;
        }
    }

    private static bool armoiriesImgCheck(bool val) => val;
    private static bool logoImgCheck(bool val) => val;

    private static void DessinerFicheIdentiteSecondaireCouverture(
        StringBuilder sb, float x, float y, float w, float h, BulletinSynthese b)
    {
        Cadre(sb, 0.15f, 0.18f, 0.25f, x, y, w, h, 1f);
        float hLigne = h / 4f;

        float y1 = y + 3 * hLigne;
        float y2 = y + 2 * hLigne;
        float y3 = y + hLigne;

        Trait(sb, 0.20f, 0.20f, 0.25f, x, y1, x + w, y1, 0.6f);
        Trait(sb, 0.20f, 0.20f, 0.25f, x, y2, x + w, y2, 0.6f);
        Trait(sb, 0.20f, 0.20f, 0.25f, x, y3, x + w, y3, 0.6f);

        // Ligne 1
        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 8f, x + 8, y1 + hLigne - 11, "Noms et Prenoms de l'eleve");
        AppendText(sb, "F3", 7.5f, x + 8, y1 + hLigne - 20, "Student's first and last names");
        AppendColorFill(sb, 0.05f, 0.08f, 0.15f);
        AppendText(sb, "F2", 11.5f, x + 160, y1 + 7, b.NomComplet);

        // Ligne 2 : Né(e) le ... à ...
        float cMid = w * 0.60f;
        Trait(sb, 0.20f, 0.20f, 0.25f, x + cMid, y2, x + cMid, y1, 0.6f);
        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 8f, x + 8, y2 + hLigne - 11, "Ne(e) le / Born on");
        AppendText(sb, "F2", 8f, x + cMid + 8, y2 + hLigne - 11, "a / At");
        AppendColorFill(sb, 0.05f, 0.08f, 0.15f);
        AppendText(sb, "F1", 10f, x + cMid + 8, y2 + 7, "Magba");

        // Ligne 3 : Matricule | Classe | Effectif
        float c1 = w * 0.35f, c2 = w * 0.35f;
        Trait(sb, 0.20f, 0.20f, 0.25f, x + c1, y3, x + c1, y2, 0.6f);
        Trait(sb, 0.20f, 0.20f, 0.25f, x + c1 + c2, y3, x + c1 + c2, y2, 0.6f);

        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 8f, x + 8, y3 + hLigne - 11, "Matricule");
        AppendColorFill(sb, 0.05f, 0.08f, 0.15f);
        AppendText(sb, "F2", 10f, x + 8, y3 + 7, b.Matricule);

        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 8f, x + c1 + 8, y3 + hLigne - 11, "Classe / Class");
        AppendColorFill(sb, 0.05f, 0.08f, 0.15f);
        AppendText(sb, "F2", 10f, x + c1 + 8, y3 + 7, b.ClasseLibelle);

        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 8f, x + c1 + c2 + 8, y3 + hLigne - 11, "Effectif / Enrolment");
        AppendColorFill(sb, 0.05f, 0.08f, 0.15f);
        AppendText(sb, "F2", 10f, x + c1 + c2 + 8, y3 + 7, b.EffectifClasse.ToString());

        // Ligne 4 : Adresse des parents
        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 8f, x + 8, y + hLigne - 12, "Adresse des parents : Parent's address : ____________________________________________");
        AppendColorFill(sb, 0.05f, 0.08f, 0.15f);
        AppendText(sb, "F1", 10f, x + 240, y + 8, LocaliteEcole.Affichee);
    }

    private static void DessinerFicheRenseignementsSecondaire(
        StringBuilder sb, float x, float y, float w, float h,
        BulletinSynthese b, string annee, bool aPhoto)
    {
        // Bandeau supérieur noir
        float bndH = 34f;
        float bndY = y + h - bndH;
        Remplir(sb, 0.08f, 0.10f, 0.14f, x, bndY, w, bndH);
        AppendColorFill(sb, 1, 1, 1);
        AppendTextCenter(sb, "F2", 13.5f, x + w / 2f, bndY + 10f, "FICHE DE RENSEIGNEMENTS");

        // Titres établissement
        float curY = bndY - 24f;
        AppendColorFill(sb, 0.08f, 0.10f, 0.14f);
        AppendText(sb, "F2", 13f, x, curY, "COMPLEXE SCOLAIRE POLYVALENT");
        curY -= 17f;
        AppendText(sb, "F2", 13f, x, curY, "BILINGUE NSANDAMOUN");
        curY -= 17f;
        AppendText(sb, "F2", 11.5f, x, curY, "NSANDAMOU POLYVALANT B.S.C.");
        curY -= 17f;
        AppendText(sb, "F1", 10.5f, x, curY, $"Annee Scolaire / School Year : {annee}");

        // Cadre photo en haut à droite
        float phW = 92f, phH = 105f;
        float phX = x + w - phW;
        float phY = bndY - 115f;
        Cadre(sb, 0.15f, 0.18f, 0.25f, phX, phY, phW, phH, 1.2f);
        if (aPhoto)
            DessinerImage(sb, "PhotoEleve", phX + 2, phY + 2, phW - 4, phH - 4);
        else
        {
            AppendColorFill(sb, 0.45f, 0.48f, 0.52f);
            AppendTextCenter(sb, "F2", 9f, phX + phW / 2f, phY + phH / 2f - 4, "PHOTO");
        }

        curY -= 36f;

        // Champs du formulaire
        void ChampLigne(string lblFr, string lblEn, string valeur)
        {
            Cadre(sb, 0.15f, 0.18f, 0.25f, x, curY - 28f, w, 32f, 0.8f);
            AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
            AppendText(sb, "F2", 8.5f, x + 8, curY - 12f, $"{lblFr} :");
            AppendText(sb, "F3", 7.5f, x + 8, curY - 22f, lblEn);
            AppendColorFill(sb, 0.05f, 0.08f, 0.15f);
            AppendText(sb, "F2", 11f, x + 90, curY - 17f, valeur);
            curY -= 38f;
        }

        ChampLigne("Nom", "Name", b.Nom);
        ChampLigne("Prenom", "Surname", b.Prenoms);

        // Né(e) le ... à ...
        Cadre(sb, 0.15f, 0.18f, 0.25f, x, curY - 28f, w, 32f, 0.8f);
        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 8.5f, x + 8, curY - 12f, "Ne(e) le / Born on :");
        AppendText(sb, "F2", 8.5f, x + w * 0.55f, curY - 12f, "a / At :");
        AppendColorFill(sb, 0.05f, 0.08f, 0.15f);
        AppendText(sb, "F1", 10.5f, x + w * 0.55f + 40f, curY - 12f, "Magba");
        curY -= 38f;

        // Redoublant(e)
        Cadre(sb, 0.15f, 0.18f, 0.25f, x, curY - 28f, w, 32f, 0.8f);
        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 8.5f, x + 8, curY - 12f, "Redoublant(e) / Repeater :");
        Cadre(sb, 0.15f, 0.18f, 0.25f, x + 150, curY - 22f, 12, 12, 0.8f);
        AppendText(sb, "F1", 8.5f, x + 168, curY - 18f, "Non / No");
        Cadre(sb, 0.15f, 0.18f, 0.25f, x + 230, curY - 22f, 12, 12, 0.8f);
        AppendText(sb, "F1", 8.5f, x + 248, curY - 18f, "Oui / Yes");
        AppendText(sb, "F1", 8.5f, x + 310, curY - 18f, "Classe redoublee / Repeated class : _______");
        curY -= 38f;

        // Classe & Matricule
        float wDemi = (w - 12f) / 2f;
        Cadre(sb, 0.15f, 0.18f, 0.25f, x, curY - 28f, wDemi, 32f, 0.8f);
        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 8.5f, x + 8, curY - 12f, "Classe / Class :");
        AppendColorFill(sb, 0.05f, 0.08f, 0.15f);
        AppendText(sb, "F2", 11f, x + 100, curY - 12f, b.ClasseLibelle);

        Cadre(sb, 0.15f, 0.18f, 0.25f, x + wDemi + 12f, curY - 28f, wDemi, 32f, 0.8f);
        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 8.5f, x + wDemi + 20f, curY - 12f, "Matricule N° :");
        AppendColorFill(sb, 0.05f, 0.08f, 0.15f);
        AppendText(sb, "F2", 11f, x + wDemi + 100f, curY - 12f, b.Matricule);
        curY -= 38f;

        // Professeur principal
        Cadre(sb, 0.15f, 0.18f, 0.25f, x, curY - 28f, w, 32f, 0.8f);
        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 8.5f, x + 8, curY - 12f, "Professeur Principal / Master class :");
        curY -= 38f;

        // Interne
        Cadre(sb, 0.15f, 0.18f, 0.25f, x, curY - 28f, w, 32f, 0.8f);
        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 8.5f, x + 8, curY - 12f, "Interne :");
        Cadre(sb, 0.15f, 0.18f, 0.25f, x + 150, curY - 22f, 12, 12, 0.8f);
        AppendText(sb, "F1", 8.5f, x + 168, curY - 18f, "Non / No");
        Cadre(sb, 0.15f, 0.18f, 0.25f, x + 230, curY - 22f, 12, 12, 0.8f);
        AppendText(sb, "F1", 8.5f, x + 248, curY - 18f, "Oui / Yes");
        curY -= 48f;

        // Tableau coordonnées parents et signature
        float tblParentsW = w * 0.62f;
        float tblParentsH = 96f;
        Cadre(sb, 0.15f, 0.18f, 0.25f, x, curY - tblParentsH + 12f, tblParentsW, tblParentsH, 0.9f);

        float lH = tblParentsH / 3f;
        string[] parentsLbl = { "Nom du pere / Father's name", "Nom de la mere / Mother's name", "Nom du Tuteur / Tutor's name" };
        for (int i = 0; i < 3; i++)
        {
            float ly = curY - (i + 1) * lH + 12f;
            if (i > 0)
                Trait(sb, 0.20f, 0.20f, 0.25f, x, ly + lH, x + tblParentsW, ly + lH, 0.5f);
            AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
            AppendText(sb, "F2", 7.5f, x + 6, ly + lH - 12, parentsLbl[i]);
            AppendText(sb, "F1", 7f, x + tblParentsW * 0.48f, ly + lH - 12, "Tel.: Bur: ________");
            AppendText(sb, "F1", 7f, x + tblParentsW * 0.48f, ly + 6, "Dom.: ________");
        }

        // Cadre Signature autorisée
        float sigW = w - tblParentsW - 14f;
        float sigX = x + tblParentsW + 14f;
        Cadre(sb, 0.15f, 0.18f, 0.25f, sigX, curY - tblParentsH + 12f, sigW, tblParentsH, 0.9f);
        Remplir(sb, 0.94f, 0.95f, 0.97f, sigX, curY - 24f, sigW, 36f);
        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendTextCenter(sb, "F2", 7.5f, sigX + sigW / 2f, curY - 4f, "Signature autorisee du");
        AppendTextCenter(sb, "F2", 7.5f, sigX + sigW / 2f, curY - 14f, "parent ou du Tuteur legal");
        AppendTextCenter(sb, "F3", 7f, sigX + sigW / 2f, curY - 23f, "Parent's Signature");
    }

    private static void DessinerExtractInternalRegulationsEn(
        StringBuilder sb, float x, float y, float w, float h)
    {
        // Bandeau supérieur noir
        float bandeauH = 34f;
        float bandeauY = y + h - bandeauH;
        Remplir(sb, 0.08f, 0.10f, 0.14f, x, bandeauY, w, bandeauH);
        AppendColorFill(sb, 1, 1, 1);
        AppendTextCenter(sb, "F2", 13.5f, x + w / 2f, bandeauY + 10f, "EXTRACT FROM THE INTERNAL REGULATIONS");

        float curY = bandeauY - 26f;

        // Section CLASS TIMES
        AppendColorFill(sb, 0.08f, 0.10f, 0.14f);
        AppendText(sb, "F2", 11.5f, x, curY, "CLASS TIMES");
        curY -= 17f;

        void LigneHoraire(string t)
        {
            AppendColorFill(sb, 0.12f, 0.15f, 0.22f);
            AppendText(sb, "F1", 9f, x, curY, t);
            curY -= 14f;
        }

        LigneHoraire("Opening time (gate) : 7:00 a.m.; closing time 3:45 p.m.");
        LigneHoraire("Color raising ceremony : every monday at 7:15 a.m.");
        LigneHoraire("Morning class : from 7:30 a.m. to 11:30 a.m. every day from Monday to Friday except Wednesdays");
        LigneHoraire("from 7:30 a.m to 12:30 p.m.");
        LigneHoraire("Afternoon class : from 12:30 p.m. to 3:30 p.m., except Wednesdays free");

        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 8.8f, x, curY, "NB: great accuracy is required. Any unjustified delay will be penalized");
        curY -= 26f;

        // Section DISCIPLINE
        AppendColorFill(sb, 0.08f, 0.10f, 0.14f);
        AppendText(sb, "F2", 11.5f, x, curY, "DISCIPLINE");
        curY -= 17f;

        void LigneDisc(string t, bool gras = false)
        {
            AppendColorFill(sb, 0.12f, 0.15f, 0.22f);
            AppendText(sb, gras ? "F2" : "F1", 8.8f, x, curY, t);
            curY -= 13.5f;
        }

        LigneDisc("- Any reason for repeated absence or lateness must be reported to the general supervisor by the");
        LigneDisc("child's parents or guardian");
        LigneDisc("- A medical certificate must be provided in the event of exemption from sport or after an illness");
        LigneDisc("- Any absence will be severely punished");
        curY -= 10f;

        // Grille des sanctions en anglais
        float grpX = x + 18f;
        string[] sanctions =
        {
            "From 06 to 09 hours of absences or instruction = 1 warning",
            "From 10 to 14 hours of absences or instruction = 1 conduct blame",
            "From 15 to 18 hours of absences or instruction = 3 exclusion day",
            "From 19 to 25 hours of absences or instruction = 5 exclusion day",
            "From 26 to 29 hours of absences or instruction = 8 exclusion day"
        };
        foreach (var s in sanctions)
        {
            AppendColorFill(sb, 0.10f, 0.12f, 0.18f);
            AppendText(sb, "F1", 9f, grpX, curY, s);
            curY -= 15f;
        }
        curY -= 6f;

        AppendColorFill(sb, 0.12f, 0.15f, 0.22f);
        AppendText(sb, "F1", 9f, x, curY, "From 30 hours of absences or instruction = disciplinary council and risk of permanent exclusion");
        curY -= 18f;

        AppendColorFill(sb, 0.15f, 0.18f, 0.25f);
        AppendText(sb, "F2", 8.8f, x, curY, "NB: Any justification for absences must be made upon the resumption of classes to the general");
        curY -= 13.5f;
        AppendText(sb, "F2", 8.8f, x, curY, "supervisor. No late justification will be taken into consideration.");
        curY -= 20f;

        LigneDisc("Wearing a uniform is obligatory");
        LigneDisc("Any document or instruments likely to create disorder will be immediately confiscated");
        LigneDisc("Students are prohibited from going to the small market during class hours.");
        LigneDisc("No person outside the high school service is authorized to enter the classes.");
        LigneDisc("For any questions concerning a student, contact the general supervision.");

        // Bandeau inférieur noir
        float bndBasH = 26f;
        Remplir(sb, 0.08f, 0.10f, 0.14f, x, y, w, bndBasH);
        AppendColorFill(sb, 1, 1, 1);
        AppendTextCenter(sb, "F2", 9.5f, x + w / 2f, y + 8f, "Only the annual average greater than or equal to 10/20 entitles you to promotion");
    }

    #endregion

    #region Primaire (MINEDUB) & Bulletin de notes périodique

    private static void AjouterPagesPrimaire(
        List<PagePdfDef> pagesDef,
        BulletinSynthese b,
        Etablissement etb,
        string annee,
        JpegInfo? photoEleve)
    {
        float pageW = 595.28f, pageH = 841.89f;

        // Page 1 : Couverture Primaire
        {
            var sb = new StringBuilder();
            var imgs = new List<(string, JpegInfo)>();
            if (photoEleve is not null) imgs.Add(("Photo", photoEleve.Value));
            EcrireCouverturePrimaire(sb, b, etb, annee, photoEleve is not null, 1);
            pagesDef.Add(new PagePdfDef(WinAnsi.GetBytes(sb.ToString()), pageW, pageH, imgs));
        }

        // Page 2 : Notes
        AjouterPageBulletinNotes(pagesDef, b, etb, annee, photoEleve);

        // Page 3 : Carte du Cameroun au verso
        {
            var sb = new StringBuilder();
            var imgs = new List<(string, JpegInfo)>();
            var carte = CarteCameroun();
            if (carte is not null) imgs.Add(("Carte", carte.Value));
            EcrireVersoPrimaire(sb, carte is not null, 1);
            pagesDef.Add(new PagePdfDef(WinAnsi.GetBytes(sb.ToString()), pageW, pageH, imgs));
        }
    }

    private static void AjouterPageBulletinNotes(
        List<PagePdfDef> pagesDef,
        BulletinSynthese b,
        Etablissement etb,
        string annee,
        JpegInfo? photoEleve)
    {
        float pageW = 595.28f, pageH = 841.89f;
        var sb = new StringBuilder();
        var imgs = new List<(string, JpegInfo)>();
        if (photoEleve is not null) imgs.Add(("Photo", photoEleve.Value));

        using (var ms = new MemoryStream())
        {
            EcrireContenuPdf(ms, b, etb, annee, photoEleve is not null, 1);
            pagesDef.Add(new PagePdfDef(ms.ToArray(), pageW, pageH, imgs));
        }
    }

    #endregion

    #region Moteur Assemblage PDF Universel

    private static byte[] AssemblerDocumentPdf(IReadOnlyList<PagePdfDef> pagesDef)
    {
        var globalLogo = RessourcesEcole.LogoJpeg();

        // Recensement et déduplication de toutes les images utilisées
        var toutesImages = new List<JpegInfo>();
        var imageIds = new Dictionary<JpegInfo, int>();

        void EnregistrerImage(JpegInfo img)
        {
            if (!imageIds.ContainsKey(img))
            {
                toutesImages.Add(img);
                imageIds[img] = 0; // attribué plus bas
            }
        }

        if (globalLogo is not null)
            EnregistrerImage(globalLogo.Value);

        foreach (var p in pagesDef)
        {
            if (p.Images is null) continue;
            foreach (var (_, info) in p.Images)
            {
                EnregistrerImage(info);
            }
        }

        int nextId = 6;
        for (int i = 0; i < toutesImages.Count; i++)
            imageIds[toutesImages[i]] = nextId++;

        int[] pageObjIds = new int[pagesDef.Count];
        int[] contentObjIds = new int[pagesDef.Count];
        for (int p = 0; p < pagesDef.Count; p++)
        {
            pageObjIds[p] = nextId++;
            contentObjIds[p] = nextId++;
        }

        long[] offsets = new long[nextId];
        using var ms = new MemoryStream();
        var writer = new StreamWriter(ms, Encoding.ASCII, leaveOpen: true);
        writer.Write("%PDF-1.4\n%\xE2\xE3\xCF\xD3\n");
        writer.Flush();

        void DebutObj(int id) => offsets[id] = ms.Position;

        // 1. Catalog
        DebutObj(1);
        writer.Write("1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n");
        writer.Flush();

        // 2. Pages
        var kids = string.Join(" ", pageObjIds.Select(id => $"{id} 0 R"));
        DebutObj(2);
        writer.Write($"2 0 obj\n<< /Type /Pages /Kids [{kids}] /Count {pagesDef.Count} >>\nendobj\n");
        writer.Flush();

        // 3, 4, 5. Polices standard
        DebutObj(3);
        writer.Write("3 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>\nendobj\n");
        writer.Flush();
        DebutObj(4);
        writer.Write("4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>\nendobj\n");
        writer.Flush();
        DebutObj(5);
        writer.Write("5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Oblique /Encoding /WinAnsiEncoding >>\nendobj\n");
        writer.Flush();

        // Objets Images (XObject)
        foreach (var img in toutesImages)
        {
            int imgObjId = imageIds[img];
            DebutObj(imgObjId);
            writer.Write($"{imgObjId} 0 obj\n<< /Type /XObject /Subtype /Image /Width {img.Largeur} /Height {img.Hauteur} " +
                         $"/ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length {img.Octets.Length} >>\nstream\n");
            writer.Flush();
            ms.Write(img.Octets, 0, img.Octets.Length);
            writer.Write("\nendstream\nendobj\n");
            writer.Flush();
        }

        // Pages et Streams de contenu
        for (int p = 0; p < pagesDef.Count; p++)
        {
            var pDef = pagesDef[p];
            var dictXObject = new StringBuilder();

            if (globalLogo is not null && imageIds.TryGetValue(globalLogo.Value, out var gLogoId))
                dictXObject.Append($"/Logo {gLogoId} 0 R ");

            if (pDef.Images is not null)
            {
                foreach (var (nomImg, infoImg) in pDef.Images)
                {
                    if (imageIds.TryGetValue(infoImg, out var objId))
                    {
                        dictXObject.Append($"/{nomImg} {objId} 0 R ");
                        dictXObject.Append($"/Im{p + 1} {objId} 0 R "); // Rétrocompatibilité Im{p+1}
                    }
                }
            }

            var xobjStr = dictXObject.Length > 0 ? $"/XObject << {dictXObject}>>" : "";
            var mediaBoxStr = $"[0 0 {pDef.Largeur.ToString("0.##", CultureInfo.InvariantCulture)} {pDef.Hauteur.ToString("0.##", CultureInfo.InvariantCulture)}]";

            DebutObj(pageObjIds[p]);
            writer.Write($"{pageObjIds[p]} 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox {mediaBoxStr} " +
                         $"/Resources << /Font << /F1 3 0 R /F2 4 0 R /F3 5 0 R >> {xobjStr} >> /Contents {contentObjIds[p]} 0 R >>\nendobj\n");
            writer.Flush();

            DebutObj(contentObjIds[p]);
            writer.Write($"{contentObjIds[p]} 0 obj\n<< /Length {pDef.Contenu.Length} >>\nstream\n");
            writer.Flush();
            ms.Write(pDef.Contenu, 0, pDef.Contenu.Length);
            writer.Write("\nendstream\nendobj\n");
            writer.Flush();
        }

        var startXref = ms.Position;
        writer.Write($"xref\n0 {nextId}\n");
        writer.Write("0000000000 65535 f \n");
        for (var i = 1; i < nextId; i++)
            writer.Write($"{offsets[i]:D10} 00000 n \n");
        writer.Write($"trailer\n<< /Size {nextId} /Root 1 0 R >>\n");
        writer.Write($"startxref\n{startXref}\n%%EOF\n");
        writer.Flush();
        return ms.ToArray();
    }

    #endregion

    #region Rendu Vectoriel & Helpers existants

    private static JpegInfo? _carteCameroun;
    private static JpegInfo? CarteCameroun()
    {
        if (_carteCameroun is not null) return _carteCameroun;
        foreach (var chemin in new[]
                 {
                     Path.Combine(AppContext.BaseDirectory, "ressources", "carte-cameroun.jpg"),
                     Path.Combine(AppContext.BaseDirectory, "carte-cameroun.jpg")
                 })
        {
            var jpeg = PdfJpeg.Lire(chemin);
            if (jpeg is not null)
            {
                _carteCameroun = jpeg;
                return jpeg;
            }
        }

        using var flux = typeof(PdfBulletinRenderer).Assembly
            .GetManifestResourceStream("NsandaGest.Data.ressources.carte-cameroun.jpg");
        if (flux is null) return null;
        using var mem = new MemoryStream();
        flux.CopyTo(mem);
        var octets = mem.ToArray();
        if (octets.Length < 10 || octets[0] != 0xFF || octets[1] != 0xD8) return null;
        var lu = PdfJpeg.LireOctets(octets);
        if (lu is JpegInfo info)
            _carteCameroun = info;
        return _carteCameroun;
    }

    private static void EcrireCouverturePrimaire(
        StringBuilder sb, BulletinSynthese b, Etablissement etb, string annee,
        bool avecPhoto, int imageIndex)
    {
        float pageW = 595.28f, pageH = 841.89f;
        float vertR = 0.00f, vertG = 0.42f, vertB = 0.18f;
        float orangeR = 0.902f, orangeG = 0.353f, orangeB = 0.122f; // #E65A1F
        float bleuR = 0.055f, bleuG = 0.090f, bleuB = 0.149f; // #0E1726 Navy
        float encreR = 0.118f, encreG = 0.161f, encreB = 0.231f; // #1E293B
        float centre = pageW / 2f;
        float left = 34f, right = pageW - 34f;

        Remplir(sb, 0.99f, 0.99f, 0.97f, 0, 0, pageW, pageH);
        BordureFleurie(sb, 16, 16, pageW - 32, pageH - 32, bleuR, bleuG, bleuB);

        AppendColorFill(sb, encreR, encreG, encreB);
        AppendText(sb, "F2", 8, left + 6, pageH - 48, "REPUBLIC OF CAMEROON");
        AppendText(sb, "F1", 7, left + 6, pageH - 60, "Peace - Work - Fatherland");
        AppendText(sb, "F1", 7, left + 6, pageH - 72, "**********");
        AppendText(sb, "F2", 7.5f, left + 6, pageH - 86, "MINISTRY OF BASIC EDUCATION");
        AppendText(sb, "F1", 7, left + 6, pageH - 98, "**********");
        AppendText(sb, "F2", 7, left + 6, pageH - 112, "INSPECTORATE GENERAL OF");
        AppendText(sb, "F2", 7, left + 6, pageH - 124, "EDUCATION");
        AppendText(sb, "F1", 7, left + 6, pageH - 136, "**********");

        AppendTextRightApprox(sb, "F2", 8, right - 6, pageH - 48, "REPUBLIQUE DU CAMEROUN");
        AppendTextRightApprox(sb, "F1", 7, right - 6, pageH - 60, "Paix - Travail - Patrie");
        AppendTextRightApprox(sb, "F1", 7, right - 6, pageH - 72, "**********");
        AppendTextRightApprox(sb, "F2", 7.5f, right - 6, pageH - 86, "MINISTERE DE L'EDUCATION DE BASE");
        AppendTextRightApprox(sb, "F1", 7, right - 6, pageH - 98, "**********");
        AppendTextRightApprox(sb, "F2", 7, right - 6, pageH - 112, "INSPECTION GENERALE DES");
        AppendTextRightApprox(sb, "F2", 7, right - 6, pageH - 124, "ENSEIGNEMENTS");
        AppendTextRightApprox(sb, "F1", 7, right - 6, pageH - 136, "**********");

        DessinerArmoiries(sb, centre, pageH - 88);

        var logo = RessourcesEcole.LogoJpeg();
        if (logo is not null)
        {
            float logoW = 96f, logoH = 96f;
            float logoX = 86f - logoW / 2f;
            float logoY = pageH - 210f - logoH / 2f;
            sb.AppendLine("q");
            sb.AppendLine($"{Inv(logoW)} 0 0 {Inv(logoH)} {Inv(logoX)} {Inv(logoY)} cm /Logo Do");
            sb.AppendLine("Q");
        }
        else
        {
            DessinerLogoEcole(sb, 86, pageH - 210, 48, vertR, vertG, vertB);
        }
        float photoW = 96f, photoH = 116f;
        float photoX = right - photoW - 8;
        float photoY = pageH - 272;
        Cadre(sb, 0.10f, 0.10f, 0.12f, photoX, photoY, photoW, photoH, 1.4f);
        if (avecPhoto)
        {
            sb.AppendLine("q");
            sb.AppendLine($"{Inv(photoW - 4)} 0 0 {Inv(photoH - 4)} {Inv(photoX + 2)} {Inv(photoY + 2)} cm /Im{imageIndex} Do");
            sb.AppendLine("Q");
        }
        else
        {
            AppendColorFill(sb, 0.45f, 0.47f, 0.52f);
            AppendTextCenter(sb, "F2", 10, photoX + photoW / 2f, photoY + photoH / 2f - 6, "PHOTO");
        }

        AppendColorFill(sb, vertR, vertG, vertB);
        AppendTextCenter(sb, "F2", 17, centre, 612, "COMPLEXE SCOLAIRE POLYVALENT");
        AppendTextCenter(sb, "F2", 17, centre, 590, "BILINGUE NSANDAMOUN");
        AppendColorFill(sb, encreR, encreG, encreB);
        AppendTextCenter(sb, "F3", 8, centre, 568, "Situe a Njigba-koup (100m de la gare routiere de Magba venant de Foumban)");
        AppendTextCenter(sb, "F1", 8, centre, 552, "BP: 72 Magba  -  Tel: 698 24 13 95 - 622 08 03 73 - 671 21 72 36");
        AppendTextCenter(sb, "F3", 8, centre, 536, "www.ismag.com");

        AppendColorFill(sb, orangeR, orangeG, orangeB);
        AppendTextCenter(sb, "F2", 16, centre, 508, "NURSERY & PRIMARY SCHOOL");
        AppendColorFill(sb, vertR, vertG, vertB);
        AppendTextCenter(sb, "F2", 16, centre, 486, "ECOLE MATERNELLE & PRIMAIRE");

        Remplir(sb, orangeR, orangeG, orangeB, 72, 450, pageW - 144, 28);
        Cadre(sb, 0.75f, 0.28f, 0.02f, 72, 450, pageW - 144, 28, 0.9f);
        AppendColorFill(sb, 1, 1, 1);
        AppendTextCenter(sb, "F2", 13, centre, 458, "REPORT BOOKLET / CARNET DE NOTES");

        AppendColorFill(sb, encreR, encreG, encreB);
        AppendTextCenter(sb, "F2", 8, centre, 430, "CONFORME AU CURRICULUM 2018 DU MINEDUB");
        AppendTextCenter(sb, "F1", 11, centre, 412, $"School Year / Annee scolaire : {annee}");

        DessinerFicheIdentitePrimaire(sb, 40, 42, pageW - 80, 348, b, encreR, encreG, encreB);
    }

    private static void EcrireVersoPrimaire(StringBuilder sb, bool avecCarte, int imageIndex)
    {
        float pageW = 595.28f, pageH = 841.89f;
        float bleuR = 0.12f, bleuG = 0.32f, bleuB = 0.72f;
        Remplir(sb, 1, 1, 1, 0, 0, pageW, pageH);
        BordureFleurie(sb, 16, 16, pageW - 32, pageH - 32, bleuR, bleuG, bleuB);
        if (avecCarte)
        {
            var jpeg = CarteCameroun();
            if (jpeg is JpegInfo img)
            {
                float innerX = 28f, innerY = 28f, innerW = pageW - 56f, innerH = pageH - 56f;
                var scale = Math.Min(innerW / img.Largeur, innerH / img.Hauteur);
                var dw = img.Largeur * scale;
                var dh = img.Hauteur * scale;
                var tx = innerX + (innerW - dw) / 2f;
                var ty = innerY + (innerH - dh) / 2f;
                sb.AppendLine("q");
                sb.AppendLine($"{Inv(dw)} 0 0 {Inv(dh)} {Inv(tx)} {Inv(ty)} cm /Carte Do");
                sb.AppendLine("Q");
            }
        }
        else
        {
            AppendColorFill(sb, 0.12f, 0.32f, 0.72f);
            AppendTextCenter(sb, "F2", 16, pageW / 2f, pageH / 2f, "REPUBLIQUE DU CAMEROUN");
            AppendTextCenter(sb, "F1", 11, pageW / 2f, pageH / 2f - 22, "Carte du Cameroun");
        }
    }

    private static void DessinerFicheIdentitePrimaire(
        StringBuilder sb, float x, float y, float w, float h, BulletinSynthese b,
        float encreR, float encreG, float encreB)
    {
        Cadre(sb, 0.08f, 0.08f, 0.10f, x, y, w, h, 1.1f);
        float row1 = 88f, row2 = 72f, row3 = 72f;
        float row4 = h - row1 - row2 - row3;
        float y4 = y;
        float y3 = y4 + row4;
        float y2 = y3 + row3;
        float y1 = y2 + row2;

        Trait(sb, 0.15f, 0.15f, 0.18f, x, y1, x + w, y1, 0.8f);
        Trait(sb, 0.15f, 0.15f, 0.18f, x, y2, x + w, y2, 0.8f);
        Trait(sb, 0.15f, 0.15f, 0.18f, x, y3, x + w, y3, 0.8f);

        AppendColorFill(sb, encreR, encreG, encreB);
        AppendText(sb, "F2", 8, x + 8, y1 + row1 - 14, "Pupil's first and last names");
        AppendText(sb, "F3", 8, x + 8, y1 + row1 - 26, "Nom et prenoms de l'eleve");
        AppendText(sb, "F2", 13, x + 8, y1 + 10, b.NomComplet);

        float colNe = w * 0.58f;
        Trait(sb, 0.15f, 0.15f, 0.18f, x + colNe, y2, x + colNe, y1, 0.8f);
        AppendText(sb, "F2", 8, x + 8, y2 + row2 - 14, "Born on / Ne(e) le");
        AppendText(sb, "F2", 8, x + colNe + 8, y2 + row2 - 14, "at / a");
        AppendText(sb, "F1", 11, x + colNe + 8, y2 + 12, "Magba");

        float c1 = w * 0.38f, c2 = w * 0.32f;
        Trait(sb, 0.15f, 0.15f, 0.18f, x + c1, y3, x + c1, y2, 0.8f);
        Trait(sb, 0.15f, 0.15f, 0.18f, x + c1 + c2, y3, x + c1 + c2, y2, 0.8f);
        AppendText(sb, "F2", 8, x + 8, y3 + row3 - 14, "Matricule");
        AppendText(sb, "F2", 11, x + 8, y3 + 10, b.Matricule);
        AppendText(sb, "F2", 8, x + c1 + 8, y3 + row3 - 14, "Class / Classe");
        AppendText(sb, "F2", 11, x + c1 + 8, y3 + 10, b.ClasseLibelle);
        AppendText(sb, "F2", 8, x + c1 + c2 + 8, y3 + row3 - 14, "Enrolment / Effectif");
        AppendText(sb, "F2", 11, x + c1 + c2 + 8, y3 + 10, b.EffectifClasse.ToString());

        AppendText(sb, "F2", 8, x + 8, y4 + row4 - 14, "Parent's address / Adresse des parents");
        AppendText(sb, "F1", 11, x + 8, y4 + 16, LocaliteEcole.Affichee);
    }

    private static void DessinerArmoiries(StringBuilder sb, float cx, float cy)
    {
        Remplir(sb, 0.00f, 0.42f, 0.22f, cx - 22, cy - 20, 15, 40);
        Remplir(sb, 0.86f, 0.12f, 0.14f, cx - 7, cy - 20, 14, 40);
        Remplir(sb, 0.98f, 0.82f, 0.08f, cx + 7, cy - 20, 15, 40);
        Cadre(sb, 0.08f, 0.08f, 0.10f, cx - 22, cy - 20, 44, 40, 0.9f);
        AppendColorFill(sb, 0.05f, 0.05f, 0.08f);
        AppendTextCenter(sb, "F2", 11, cx, cy - 4, "*");
    }

    private static void DessinerLogoEcole(StringBuilder sb, float cx, float cy, float r, float vertR, float vertG, float vertB)
    {
        AppendColorFill(sb, vertR, vertG, vertB);
        PathCercleSimple(sb, cx, cy, r);
        sb.AppendLine("f");
        AppendColorFill(sb, 1, 1, 1);
        PathCercleSimple(sb, cx, cy, r - 5);
        sb.AppendLine("f");
        AppendColorStroke(sb, vertR, vertG, vertB);
        sb.AppendLine("1.6 w");
        PathCercleSimple(sb, cx, cy, r - 9);
        sb.AppendLine("S");
        AppendColorFill(sb, vertR, vertG, vertB);
        AppendTextCenter(sb, "F2", 9, cx, cy + 8, "CSPBN");
        AppendTextCenter(sb, "F1", 6, cx, cy - 6, "NSANDAMOUN");
        AppendTextCenter(sb, "F1", 5, cx, cy - 16, "MAGBA");
    }

    private static void PathCercleSimple(StringBuilder sb, float cx, float cy, float r)
    {
        var k = 0.5522847f * r;
        sb.AppendLine($"{Inv(cx - r)} {Inv(cy)} m");
        sb.AppendLine($"{Inv(cx - r)} {Inv(cy + k)} {Inv(cx - k)} {Inv(cy + r)} {Inv(cx)} {Inv(cy + r)} c");
        sb.AppendLine($"{Inv(cx + k)} {Inv(cy + r)} {Inv(cx + r)} {Inv(cy + k)} {Inv(cx + r)} {Inv(cy)} c");
        sb.AppendLine($"{Inv(cx + r)} {Inv(cy - k)} {Inv(cx + k)} {Inv(cy - r)} {Inv(cx)} {Inv(cy - r)} c");
        sb.AppendLine($"{Inv(cx - k)} {Inv(cy - r)} {Inv(cx - r)} {Inv(cy - k)} {Inv(cx - r)} {Inv(cy)} c");
        sb.AppendLine("h");
    }

    private static void BordureFleurie(StringBuilder sb, float x, float y, float w, float h, float r, float g, float b)
    {
        Cadre(sb, r, g, b, x, y, w, h, 1.8f);
        Cadre(sb, r, g, b, x + 9, y + 9, w - 18, h - 18, 0.8f);
        AppendColorFill(sb, r, g, b);
        const float pas = 14f;
        for (var px = x + 12; px < x + w - 10; px += pas)
        {
            Rosette(sb, px, y + 4.5f, 3.2f);
            Rosette(sb, px, y + h - 4.5f, 3.2f);
        }
        for (var py = y + 12; py < y + h - 10; py += pas)
        {
            Rosette(sb, x + 4.5f, py, 3.2f);
            Rosette(sb, x + w - 4.5f, py, 3.2f);
        }
    }

    private static void Rosette(StringBuilder sb, float cx, float cy, float r)
    {
        float dist = r * 0.72f;
        float rPetal = r * 0.44f;
        float c1 = dist * 0.7071f;
        float[] dxs = { dist, c1, 0, -c1, -dist, -c1, 0, c1 };
        float[] dys = { 0, c1, dist, c1, 0, -c1, -dist, -c1 };
        for (int i = 0; i < 8; i++)
        {
            PathCercleSimple(sb, cx + dxs[i], cy + dys[i], rPetal);
        }
        PathCercleSimple(sb, cx, cy, rPetal * 0.95f);
        sb.AppendLine("f");
    }

    private static void AppendTextRightApprox(StringBuilder sb, string font, float size, float rightX, float y, string text)
    {
        if (string.IsNullOrEmpty(text)) return;
        var k = text.Count(char.IsUpper) >= text.Length * 0.45 ? 0.68f : 0.52f;
        AppendText(sb, font, size, rightX - text.Length * size * k, y, text);
    }

    private static void EcrireContenuPdf(
        Stream output,
        BulletinSynthese b,
        Etablissement etb,
        string annee,
        bool avecPhoto,
        int imageIndex)
    {
        var sb = new StringBuilder();

        float left = 40f;
        float right = 555f;
        float width = right - left;
        float centre = 297.64f;

        float navyR = 0.055f, navyG = 0.090f, navyB = 0.149f; // #0E1726
        float orangeR = 0.902f, orangeG = 0.353f, orangeB = 0.122f; // #E65A1F
        float encreR = 0.118f, encreG = 0.161f, encreB = 0.231f; // #1E293B
        float grisR = 0.86f, grisG = 0.88f, grisB = 0.92f;
        float papierR = 0.97f, papierG = 0.98f, papierB = 0.99f;
        float bleuR = navyR, bleuG = navyG, bleuB = navyB;

        var primaire = b.EstPrimaireOuMaternelle;
        var anglo = b.EstAnglophone;
        var ministereFr = primaire
            ? "MINISTERE DE L'EDUCATION DE BASE"
            : "MINISTERE DES ENSEIGNEMENTS SECONDAIRES";
        var ministereEn = primaire
            ? "MINISTRY OF BASIC EDUCATION"
            : "MINISTRY OF SECONDARY EDUCATION";
        string bandeau;
        string sousBandeau;
        if (anglo)
        {
            bandeau = primaire
                ? $"PROGRESS REPORT  -  {b.SequenceLibelle.ToUpperInvariant()}"
                : $"REPORT CARD  -  {b.SequenceLibelle.ToUpperInvariant()}";
            sousBandeau = primaire
                ? "NURSERY & PRIMARY  ·  Anglophone subsystem  ·  MINEDUB"
                : $"{FiliereScolaire.Libelle(b.Filiere, "en").ToUpperInvariant()} EDUCATION  ·  ANGLOPHONE SUBSYSTEM";
        }
        else
        {
            bandeau = primaire
                ? $"CARNET DE NOTES  -  {b.SequenceLibelle.ToUpperInvariant()}"
                : $"BULLETIN DE NOTES  -  {b.SequenceLibelle.ToUpperInvariant()}";
            sousBandeau = primaire
                ? "ECOLE MATERNELLE & PRIMAIRE  ·  Curriculum MINEDUB"
                : $"COLLEGE  ·  ENSEIGNEMENT SECONDAIRE {FiliereScolaire.Libelle(b.Filiere).ToUpperInvariant()}  ·  SOUS-SYSTEME FRANCOPHONE";
        }

        // Liseré supérieur
        Remplir(sb, orangeR, orangeG, orangeB, 0, 835, 595.28f, 7);
        Trait(sb, navyR, navyG, navyB, left, 826, right, 826, 0.8f);

        // 1. Colonne gauche
        AppendColorFill(sb, navyR, navyG, navyB);
        AppendText(sb, "F2", 7.5f, left, 814, "REPUBLIQUE DU CAMEROUN");
        AppendColorFill(sb, encreR, encreG, encreB);
        AppendText(sb, "F1", 6.5f, left, 804, "Paix - Travail - Patrie");
        Trait(sb, orangeR, orangeG, orangeB, left, 799, left + 40, 799, 1.1f);
        AppendText(sb, "F1", 6.5f, left, 790, ministereFr);
        AppendText(sb, "F3", 6f, left, 781, "DELEGATION REGIONALE DE L'OUEST");
        AppendText(sb, "F3", 6f, left, 772, "DELEGATION DEPARTEMENTALE DU NOUN");

        // 2. Colonne droite
        AppendColorFill(sb, navyR, navyG, navyB);
        AppendTextRightApprox(sb, "F2", 7.5f, right, 814, "REPUBLIC OF CAMEROON");
        AppendColorFill(sb, encreR, encreG, encreB);
        AppendTextRightApprox(sb, "F1", 6.5f, right, 804, "Peace - Work - Fatherland");
        Trait(sb, orangeR, orangeG, orangeB, right - 40, 799, right, 799, 1.1f);
        AppendTextRightApprox(sb, "F1", 6.5f, right, 790, ministereEn);
        AppendTextRightApprox(sb, "F3", 6f, right, 781, "REGIONAL DELEGATION FOR THE WEST");
        AppendTextRightApprox(sb, "F3", 6f, right, 772, "DIVISIONAL DELEGATION FOR NOUN");

        // 3. Logo
        var logoContenu = RessourcesEcole.LogoJpeg();
        if (logoContenu is not null)
        {
            float lDim = 52f;
            float lX = centre - lDim / 2f;
            float lY = 770f;
            sb.AppendLine("q");
            sb.AppendLine($"{Inv(lDim)} 0 0 {Inv(lDim)} {Inv(lX)} {Inv(lY)} cm /Logo Do");
            sb.AppendLine("Q");
        }

        Trait(sb, grisR, grisG, grisB, left, 764, right, 764, 0.5f);

        var nomEtablissement = primaire
            ? "COMPLEXE SCOLAIRE POLYVALENT BILINGUE NSANDAMOUN"
            : (etb.Denomination ?? "COLLEGE POLYVALENT BILINGUE NSANDAMOUN");
        AppendColorFill(sb, navyR, navyG, navyB);
        AppendTextCenter(sb, "F2", 11.5f, centre, 750, nomEtablissement);
        AppendColorFill(sb, orangeR, orangeG, orangeB);
        var sigleDevise = $"{etb.Sigle}  ·  {etb.Devise.Replace('–', '-').Replace('—', '-')}";
        AppendTextCenter(sb, "F3", 7.5f, centre, 738, sigleDevise);
        AppendColorFill(sb, encreR, encreG, encreB);
        AppendTextCenter(sb, "F1", 7.5f, centre, 726, $"Annee scolaire {annee}  ·  Njikpara / Magba");

        Remplir(sb, papierR, papierB, papierR, left, 692, width, 24);
        Trait(sb, orangeR, orangeG, orangeB, left, 716, right, 716, 1.4f);
        Trait(sb, navyR, navyG, navyB, left, 692, right, 692, 0.8f);
        AppendColorFill(sb, navyR, navyG, navyB);
        AppendTextCenter(sb, "F2", 11, centre, 701, bandeau);
        AppendColorFill(sb, encreR, encreG, encreB);
        AppendTextCenter(sb, "F1", 7, centre, 681, sousBandeau);

        float photoW = 62f;
        float photoH = 58f;
        float photoX = right - photoW;
        float identY = 612f;
        float identH = 58f;
        float identW = width - photoW - 8f;
        Remplir(sb, papierR, papierG, papierB, left, identY, identW, identH);
        Cadre(sb, grisR, grisG, grisB, left, identY, identW, identH, 0.6f);
        Cadre(sb, grisR, grisG, grisB, photoX, identY, photoW, photoH, 0.7f);
        if (avecPhoto)
        {
            sb.AppendLine("q");
            sb.AppendLine($"{Inv(photoW - 2)} 0 0 {Inv(photoH - 2)} {Inv(photoX + 1)} {Inv(identY + 1)} cm /Im{imageIndex} Do");
            sb.AppendLine("Q");
        }
        else
        {
            AppendColorFill(sb, 0.55f, 0.58f, 0.62f);
            AppendTextCenter(sb, "F1", 7, photoX + photoW / 2f, identY + photoH / 2f - 3, "PHOTO");
        }

        float[] identCols = { 118f, 168f, 86f, 70f };
        float ix = left;
        string[] identLabels = anglo
            ? new[] { "School no.", "Name", "Class", "Enrolment" }
            : new[] { "Mat. ecole", "Nom et prenoms", "Classe", "Effectif" };
        string[] identValeurs =
        {
            b.Matricule,
            b.NomComplet,
            b.ClasseLibelle,
            anglo ? $"{b.EffectifClasse} pupils" : $"{b.EffectifClasse} eleves"
        };
        for (int i = 0; i < identCols.Length; i++)
        {
            if (i > 0)
                Trait(sb, grisR, grisG, grisB, ix, identY, ix, identY + identH, 0.4f);
            AppendColorFill(sb, 0.42f, 0.45f, 0.50f);
            AppendText(sb, "F1", 7.5f, ix + 8, identY + 38, identLabels[i].ToUpperInvariant());
            AppendColorFill(sb, encreR, encreG, encreB);
            AppendText(sb, "F2", 10, ix + 8, identY + 20, identValeurs[i]);
            ix += identCols[i];
        }

        AppendColorFill(sb, 0.42f, 0.45f, 0.50f);
        var matMin = string.IsNullOrWhiteSpace(b.MatriculeMinistere) ? "-" : b.MatriculeMinistere;
        AppendText(sb, "F1", 7.5f, left + 8, identY + 6,
            primaire ? $"Mat. MINEDUB : {matMin}" : $"Mat. MINESEC : {matMin}");

        float[] colW = anglo
            ? new[] { 176f, 36f, 50f, 50f, 52f, 42f, 42f, 67f }
            : new[] { 188f, 38f, 46f, 46f, 46f, 52f, 40f, 59f };
        string[] colT = anglo
            ? new[] { "Subject", "Coef", "CA", "Exam", "Total", "Grade", "Rank", "Remark" }
            : new[] { "Discipline", "Coef", "INT", "DEV", "SEQ", "Moy", "Rang", "Apprec." };
        float headH = 20f;
        float rowH = 19f;
        float tableTop = 602f;
        float tableBottom = tableTop - headH - (b.LignesMatieres.Count * rowH);

        Remplir(sb, bleuR, bleuG, bleuB, left, tableTop - headH, width, headH);
        AppendColorFill(sb, 1f, 1f, 1f);
        float hx = left;
        for (int i = 0; i < colT.Length; i++)
        {
            if (i == 0)
                AppendText(sb, "F2", 8, hx + 7, tableTop - 13, colT[i]);
            else
                AppendTextCenter(sb, "F2", 8, hx + colW[i] / 2f, tableTop - 13, colT[i]);
            hx += colW[i];
        }

        float y = tableTop - headH;
        int totalCoefficients = 0;
        for (int rowIdx = 0; rowIdx < b.LignesMatieres.Count; rowIdx++)
        {
            var l = b.LignesMatieres[rowIdx];
            y -= rowH;
            if (l.Evaluee)
                totalCoefficients += l.Coefficient;

            if (rowIdx % 2 == 1)
                Remplir(sb, 0.97f, 0.98f, 0.99f, left, y, width, rowH);

            AppendColorFill(sb, encreR, encreG, encreB);
            float cx = left;
            AppendText(sb, "F2", 8, cx + 7, y + 6, l.MatiereLibelle);
            cx += colW[0];
            AppendTextCenter(sb, "F1", 8, cx + colW[1] / 2f, y + 6, l.Coefficient.ToString());
            cx += colW[1];
            AppendTextCenter(sb, "F1", 8, cx + colW[2] / 2f, y + 6, NoteOuTiret(l.NoteInt, l.Evaluee));
            cx += colW[2];
            AppendTextCenter(sb, "F1", 8, cx + colW[3] / 2f, y + 6,
                anglo ? NoteOuTiret(l.NoteSeq, l.Evaluee) : NoteOuTiret(l.NoteDev, l.Evaluee));
            cx += colW[3];
            AppendTextCenter(sb, "F1", 8, cx + colW[4] / 2f, y + 6,
                anglo
                    ? (l.Moyenne.HasValue ? l.Moyenne.Value.ToString("0.00", CultureInfo.InvariantCulture) : "-")
                    : NoteOuTiret(l.NoteSeq, l.Evaluee));
            cx += colW[4];
            if (anglo)
            {
                AppendTextCenter(sb, "F2", 8.5f, cx + colW[5] / 2f, y + 6, string.IsNullOrWhiteSpace(l.Grade) ? "-" : l.Grade);
                cx += colW[5];
                AppendTextCenter(sb, "F1", 8, cx + colW[6] / 2f, y + 6,
                    l.RangMatiere.HasValue ? Pedagogie.Ordinal(l.RangMatiere.Value, b.SousSysteme) : "-");
                cx += colW[6];
                AppendTextCenter(sb, "F3", 7.5f, cx + colW[7] / 2f, y + 6, l.Appreciation ?? "");
            }
            else
            {
                AppendTextCenter(sb, "F2", 8.5f, cx + colW[5] / 2f, y + 6,
                    l.Moyenne.HasValue ? l.Moyenne.Value.ToString("0.00", CultureInfo.InvariantCulture) : "-");
                cx += colW[5];
                AppendTextCenter(sb, "F1", 8, cx + colW[6] / 2f, y + 6,
                    l.RangMatiere.HasValue ? Pedagogie.Ordinal(l.RangMatiere.Value, b.SousSysteme) : "-");
                cx += colW[6];
                AppendTextCenter(sb, "F3", 8, cx + colW[7] / 2f, y + 6, l.Appreciation ?? "");
            }
        }

        Cadre(sb, bleuR, bleuG, bleuB, left, tableBottom, width, tableTop - tableBottom, 0.8f);
        float vx = left;
        for (int i = 0; i < colW.Length - 1; i++)
        {
            vx += colW[i];
            Trait(sb, 0.88f, 0.90f, 0.92f, vx, tableBottom, vx, tableTop - headH, 0.35f);
            Trait(sb, 1f, 1f, 1f, vx, tableTop - headH, vx, tableTop, 0.4f);
        }

        float boxTop = tableBottom - 16f;
        float boxH = 92f;
        float wGauche = 318f;
        float wDroite = width - wGauche - 12f;
        float xDroite = left + wGauche + 12f;

        Cadre(sb, bleuR, bleuG, bleuB, left, boxTop - boxH, wGauche, boxH, 0.8f);
        Remplir(sb, papierR, papierG, papierB, left, boxTop - 18, wGauche, 18);
        Trait(sb, bleuR, bleuG, bleuB, left, boxTop - 18, left + wGauche, boxTop - 18, 0.5f);
        AppendColorFill(sb, bleuR, bleuG, bleuB);
        AppendText(sb, "F2", 8, left + 10, boxTop - 13, anglo ? "RESULTS" : "RESULTATS");

        string moyGenStr = b.MoyenneGenerale.HasValue
            ? $"{b.MoyenneGenerale.Value.ToString("0.00", CultureInfo.InvariantCulture)} / 20"
            : (anglo ? "UNRANKED" : "NON CLASSE");
        string rangStr;
        if (b.NonClasse)
            rangStr = anglo ? "Unranked" : "Non classe";
        else if (anglo)
            rangStr = $"{Pedagogie.Ordinal(b.Rang ?? 0, b.SousSysteme)} / {b.EffectifClasse}{(b.ExAequo ? " (tied)" : "")}";
        else
            rangStr = $"{Pedagogie.Ordinal(b.Rang ?? 0, b.SousSysteme)} / {b.EffectifClasse}{(b.ExAequo ? " (ex aequo)" : "")}";

        LigneResultat(sb, left, boxTop - 36, wGauche, anglo ? "Coefficients assessed" : "Coefficients evalues", totalCoefficients.ToString(), false);
        LigneResultat(sb, left, boxTop - 54, wGauche, anglo ? "Average" : "Moyenne generale", moyGenStr, true);
        LigneResultat(sb, left, boxTop - 72, wGauche, anglo ? "Position" : "Rang de classe", rangStr, false);
        var mentionAffichee = string.IsNullOrWhiteSpace(b.Mention) ? "-" : b.Mention;
        if (anglo && b.MoyenneGenerale is not null)
            mentionAffichee = $"{b.Mention}  {Pedagogie.Appreciation(b.MoyenneGenerale.Value, b.SousSysteme)}";
        LigneResultat(sb, left, boxTop - 88, wGauche, anglo ? "Grade" : "Mention", mentionAffichee, true);

        Cadre(sb, grisR, grisG, grisB, xDroite, boxTop - boxH, wDroite, boxH, 0.7f);
        Remplir(sb, papierR, papierG, papierB, xDroite, boxTop - 18, wDroite, 18);
        Trait(sb, grisR, grisG, grisB, xDroite, boxTop - 18, xDroite + wDroite, boxTop - 18, 0.5f);
        AppendColorFill(sb, encreR, encreG, encreB);
        AppendText(sb, "F2", 8, xDroite + 10, boxTop - 13, "DISCIPLINE");
        LigneResultat(sb, xDroite, boxTop - 44, wDroite, "Absences",
            anglo ? $"{b.TotalAbsences} day(s)" : $"{b.TotalAbsences} jour(s)", false);
        LigneResultat(sb, xDroite, boxTop - 66, wDroite, "Sanctions", b.TotalSanctions.ToString(), false);
        LigneResultat(sb, xDroite, boxTop - 88, wDroite, anglo ? "Attendance" : "Assiduite",
            b.TotalAbsences == 0
                ? (anglo ? "Regular" : "Reguliere")
                : (anglo ? "Irregular" : "A surveiller"), false);

        float sigTop = boxTop - boxH - 22f;
        if (anglo)
        {
            float sigW2 = (width - 12f) / 2f;
            DessinerVisa(sb, left, sigTop, sigW2, primaire ? "Class teacher" : "Form master", null, grisR, grisG, grisB, encreR, encreG, encreB);
            DessinerVisa(sb, left + sigW2 + 12f, sigTop, sigW2, primaire ? "Head teacher" : "The Principal", etb.NomPrincipal, grisR, grisG, grisB, encreR, encreG, encreB);
        }
        else if (primaire)
        {
            float sigW2 = (width - 12f) / 2f;
            DessinerVisa(sb, left, sigTop, sigW2, "Le maitre", null, grisR, grisG, grisB, encreR, encreG, encreB);
            DessinerVisa(sb, left + sigW2 + 12f, sigTop, sigW2, "Le directeur", etb.NomPrincipal, grisR, grisG, grisB, encreR, encreG, encreB);
        }
        else
        {
            float sigW = (width - 24f) / 3f;
            DessinerVisa(sb, left, sigTop, sigW, "Le professeur principal", null, grisR, grisG, grisB, encreR, encreG, encreB);
            DessinerVisa(sb, left + sigW + 12f, sigTop, sigW, "Le censeur", null, grisR, grisG, grisB, encreR, encreG, encreB);
            DessinerVisa(sb, left + 2 * (sigW + 12f), sigTop, sigW, "Le principal", etb.NomPrincipal, grisR, grisG, grisB, encreR, encreG, encreB);
        }

        Trait(sb, bleuR, bleuG, bleuB, left, 36, right, 36, 0.7f);
        AppendColorFill(sb, bleuR, bleuG, bleuB);
        AppendTextCenter(sb, "F2", 8, centre, 22, "NSANDA-GEST");

        byte[] rawBytes = WinAnsi.GetBytes(sb.ToString());
        output.Write(rawBytes, 0, rawBytes.Length);
    }

    private static string NoteOuTiret(decimal? note, bool evaluee) =>
        note.HasValue
            ? note.Value.ToString("0.00", CultureInfo.InvariantCulture)
            : (evaluee ? "-" : "");

    private static void LigneResultat(
        StringBuilder sb, float x, float y, float w, string label, string valeur, bool enValeur)
    {
        AppendColorFill(sb, 0.42f, 0.45f, 0.50f);
        AppendText(sb, "F1", 8, x + 10, y, label);
        AppendColorFill(sb, 0.07f, 0.09f, 0.15f);
        AppendText(sb, enValeur ? "F2" : "F1", enValeur ? 10 : 8.5f, x + w - 12 - (valeur.Length * (enValeur ? 5.2f : 4.4f)), y, valeur);
    }

    private static void DessinerVisa(
        StringBuilder sb, float x, float y, float w, string titre, string? nom,
        float grisR, float grisG, float grisB,
        float encreR, float encreG, float encreB)
    {
        Trait(sb, grisR, grisG, grisB, x + 8, y - 38, x + w - 8, y - 38, 0.5f);
        AppendColorFill(sb, encreR, encreG, encreB);
        AppendTextCenter(sb, "F2", 8, x + w / 2f, y - 52, titre);
        if (!string.IsNullOrWhiteSpace(nom))
        {
            AppendColorFill(sb, 0.42f, 0.45f, 0.50f);
            AppendTextCenter(sb, "F1", 8, x + w / 2f, y - 64, nom);
        }
    }

    private static void DessinerImage(StringBuilder sb, string refNom, float x, float y, float w, float h)
    {
        sb.AppendLine("q");
        sb.AppendLine($"{Inv(w)} 0 0 {Inv(h)} {Inv(x)} {Inv(y)} cm /{refNom} Do");
        sb.AppendLine("Q");
    }

    private static void Remplir(StringBuilder sb, float r, float g, float b, float x, float y, float w, float h)
    {
        AppendColorFill(sb, r, g, b);
        sb.AppendLine($"{Inv(x)} {Inv(y)} {Inv(w)} {Inv(h)} re f");
    }

    private static void Cadre(StringBuilder sb, float r, float g, float b, float x, float y, float w, float h, float ep)
    {
        AppendColorStroke(sb, r, g, b);
        sb.AppendLine($"{Inv(ep)} w");
        sb.AppendLine($"{Inv(x)} {Inv(y)} {Inv(w)} {Inv(h)} re S");
    }

    private static void Trait(StringBuilder sb, float r, float g, float b, float x1, float y1, float x2, float y2, float ep)
    {
        AppendColorStroke(sb, r, g, b);
        sb.AppendLine($"{Inv(ep)} w");
        sb.AppendLine($"{Inv(x1)} {Inv(y1)} m {Inv(x2)} {Inv(y2)} l S");
    }

    private static void AppendColorStroke(StringBuilder sb, float r, float g, float b)
    {
        sb.AppendLine($"{r.ToString("0.##", CultureInfo.InvariantCulture)} {g.ToString("0.##", CultureInfo.InvariantCulture)} {b.ToString("0.##", CultureInfo.InvariantCulture)} RG");
    }

    private static void AppendColorFill(StringBuilder sb, float r, float g, float b)
    {
        sb.AppendLine($"{r.ToString("0.##", CultureInfo.InvariantCulture)} {g.ToString("0.##", CultureInfo.InvariantCulture)} {b.ToString("0.##", CultureInfo.InvariantCulture)} rg");
    }

    private static void AppendText(StringBuilder sb, string font, float size, float x, float y, string text)
    {
        var escaped = NettoyerEtEchapper(text);
        sb.AppendLine($"BT /{font} {size.ToString("0.#", CultureInfo.InvariantCulture)} Tf {x.ToString("0.##", CultureInfo.InvariantCulture)} {y.ToString("0.##", CultureInfo.InvariantCulture)} Td ({escaped}) Tj ET");
    }

    private static void AppendTextCenter(StringBuilder sb, string font, float size, float centerX, float y, string text)
    {
        if (string.IsNullOrEmpty(text)) return;
        AppendText(sb, font, size, centerX - text.Length * size * 0.25f, y, text);
    }

    private static string Inv(float v, int decimals = 2)
        => v.ToString(decimals == 1 ? "0.#" : "0.##", CultureInfo.InvariantCulture);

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
            else sb.Append(c);
        }
        return sb.ToString();
    }

    private static List<string> DecomposerLignes(string texte, int maxCar)
    {
        var res = new List<string>();
        if (string.IsNullOrWhiteSpace(texte)) return res;

        var mots = texte.Split(' ', StringSplitOptions.RemoveEmptyEntries);
        var ligneCourante = new StringBuilder();

        foreach (var mot in mots)
        {
            if (ligneCourante.Length + mot.Length + 1 > maxCar && ligneCourante.Length > 0)
            {
                res.Add(ligneCourante.ToString());
                ligneCourante.Clear();
            }

            if (ligneCourante.Length > 0) ligneCourante.Append(' ');
            ligneCourante.Append(mot);
        }

        if (ligneCourante.Length > 0)
            res.Add(ligneCourante.ToString());

        return res;
    }

    #endregion
}
