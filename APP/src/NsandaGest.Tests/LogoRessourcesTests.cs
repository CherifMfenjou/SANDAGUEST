using NsandaGest.Core.Domain;
using NsandaGest.Data;
using Xunit;

namespace NsandaGest.Tests;

public class LogoRessourcesTests
{
    [Fact]
    public void LogoEcole_Jpeg_est_disponible_et_valide()
    {
        var logo = RessourcesEcole.LogoJpeg();
        Assert.NotNull(logo);
        Assert.True(logo.Value.Largeur > 0);
        Assert.True(logo.Value.Hauteur > 0);
        Assert.True(logo.Value.Octets.Length > 100);
        // Header JPEG 0xFF 0xD8
        Assert.Equal(0xFF, logo.Value.Octets[0]);
        Assert.Equal(0xD8, logo.Value.Octets[1]);
    }

    [Fact]
    public void LogoEcole_Png_est_disponible_et_valide()
    {
        var png = RessourcesEcole.LogoPng();
        Assert.NotNull(png);
        Assert.True(png.Length > 100);
        // Header PNG 0x89 'P' 'N' 'G'
        Assert.Equal(0x89, png[0]);
        Assert.Equal(0x50, png[1]);
        Assert.Equal(0x4E, png[2]);
        Assert.Equal(0x47, png[3]);
    }

    [Fact]
    public void PdfRecuRenderer_genere_recu_avec_logo_valide()
    {
        var etb = new Etablissement(
            "E1",
            "COMPLEXE SCOLAIRE POLYVALENT BILINGUE NSANDAMOUN",
            "CSPBN",
            "Discipline - Créativité - Excellence",
            "698241395",
            "NJIKPARA / MAGBA",
            "Nsandamoun Souleymane",
            "M. Le Principal");

        var ecriture = new EcritureCaisse(
            "EC1",
            "REC-001",
            TypeEcriture.Encaissement,
            50000,
            "INS1",
            "ESPECES",
            "Parent Oumarou",
            "2026-10-24",
            "Paiement pension",
            "U1");

        var pdf = PdfRecuRenderer.Generer(ecriture, null, etb, "2026-2027");

        Assert.NotNull(pdf);
        Assert.True(pdf.Length > 500);
        var header = System.Text.Encoding.ASCII.GetString(pdf, 0, 8);
        Assert.StartsWith("%PDF-1.4", header);
    }

    [Fact]
    public void PdfRecuRenderer_genere_recu_anglophone_avec_termes_officiels_anglais()
    {
        var etb = new Etablissement(
            "E1",
            "COMPLEXE SCOLAIRE POLYVALENT BILINGUE NSANDAMOUN",
            "CSPBN",
            "Discipline - Créativité - Excellence",
            "698241395",
            "NJIKPARA / MAGBA",
            "Nsandamoun Souleymane",
            "M. Le Principal");

        var eleve = new EleveInscrit(
            "INS-ENG-1",
            "EL-1",
            "CPBN-26-1317",
            "ANAS",
            "CHERIF",
            "M",
            "2012-05-10",
            "M. MONGOU",
            "699000000",
            "C-FORM1",
            "Form 1 Tech",
            "NOUVEAU",
            "2026-09-01",
            48000,
            48000);

        var ecriture = new EcritureCaisse(
            "EC-ENG-1",
            "26-000007",
            TypeEcriture.Encaissement,
            48000,
            "INS-ENG-1",
            "ESPECES",
            "MONGOU AMADOU",
            "2026-10-24",
            "Paiement scolarité",
            "U1");

        var ventilation = new List<VentilationPoste>
        {
            new("INSCRIPTION", "Frais d'inscription", 10000),
            new("APEE", "Contribution APEE", 8000),
            new("PENSION", "Pension", 30000)
        };

        var detail = new RecuDetail(ecriture, eleve, ventilation, 0);

        var pdf = PdfRecuRenderer.Generer(ecriture, detail, etb, "2026-2027");
        Assert.NotNull(pdf);
        var contenu = System.Text.Encoding.GetEncoding("ISO-8859-1").GetString(pdf);

        // Termes officiels en anglais
        Assert.Contains("OFFICIAL CASH RECEIPT", contenu);
        Assert.Contains("COLLECTION", contenu);
        Assert.Contains("REPUBLIC OF CAMEROON", contenu);
        Assert.Contains("Peace - Work - Fatherland", contenu);
        Assert.Contains("AMOUNT RECEIVED", contenu);
        Assert.Contains("Payment breakdown", contenu);
        Assert.Contains("Total received", contenu);
        Assert.Contains("Remaining balance after payment", contenu);
        Assert.Contains("Registration fee", contenu);
        Assert.Contains("PTA contribution", contenu);
        Assert.Contains("Tuition fees", contenu);
        Assert.Contains("Cashier's signature", contenu);
        Assert.Contains("Payer's signature", contenu);
        Assert.Contains("Please keep this receipt", contenu);

        // Pas de termes français non traduits
        Assert.DoesNotContain("RECU DE CAISSE", contenu);
        Assert.DoesNotContain("ENCAISSEMENT", contenu);
        Assert.DoesNotContain("REPUBLIQUE DU CAMEROUN", contenu);
        Assert.DoesNotContain("Conservez ce recu", contenu);
    }
}
