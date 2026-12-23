using NsandaGest.Core.Domain;
using NsandaGest.Portail;

namespace NsandaGest.Tests;

public class PortailParentTests
{
    [Fact]
    public void Accueil_n_affiche_qu_un_enfant_et_propose_le_suivant()
    {
        var espace = Espace(2);
        var html = PortailParent.Accueil(espace);

        Assert.Contains("Bienvenue", html);
        Assert.Contains("FOTSO Amina", html);
        Assert.DoesNotContain("MBARGA Paul", html);
        Assert.Contains("Voir le suivant", html);
        Assert.Contains("Ouvrir le dossier", html);
        Assert.Contains("<header class=\"haut\">", html);
        Assert.Contains("<footer class=\"pied\">", html);
        Assert.Contains("Navigation principale", html);
        Assert.True(Compter(html, "FOTSO Amina") >= 1);
    }

    [Fact]
    public void Accueil_sans_bouton_suivant_s_il_n_y_a_qu_un_enfant()
    {
        var html = PortailParent.Accueil(Espace(1));
        Assert.Contains("FOTSO Amina", html);
        Assert.DoesNotContain("Voir le suivant", html);
    }

    [Fact]
    public void Dossier_expose_les_sous_menus_sans_lister_les_autres_enfants()
    {
        var espace = Espace(2);
        var html = PortailParent.Dossier(espace, "INS1");

        Assert.Contains("/parent/enfant/INS1/notes", html);
        Assert.Contains("/parent/enfant/INS1/scolarite", html);
        Assert.Contains("/parent/enfant/INS1/edt", html);
        Assert.Contains("/parent/enfant/INS1/vie", html);
        Assert.Contains("/parent/enfant/INS1/transport", html);
        Assert.Contains("sous-nav", html);
        Assert.Contains("Pied de page", html);
        Assert.DoesNotContain("MBARGA Paul", html);
        Assert.Contains("Voir le suivant", html);
    }

    [Fact]
    public void Sous_pages_notes_scolarite_edt_vie_sont_distinctes()
    {
        var espace = Espace(2);
        var notes = PortailParent.Notes(espace, "INS1");
        var scolarite = PortailParent.Scolarite(espace, "INS1");
        var edt = PortailParent.EmploiDuTemps(espace, "INS1");
        var vie = PortailParent.VieScolaire(espace, "INS1");

        Assert.Contains("Accueil / Dossier / Notes", notes);
        Assert.Contains("Accueil / Dossier / Scolarité", scolarite);
        Assert.Contains("Accueil / Dossier / Emploi du temps", edt);
        Assert.Contains("Accueil / Dossier / Vie scolaire", vie);
        Assert.Contains("Échéancier", scolarite);
        Assert.Contains("Absences", vie);
        Assert.Contains("Sanctions", vie);
        Assert.All(new[] { notes, scolarite, edt, vie }, page =>
        {
            Assert.Contains("<header class=\"haut\">", page);
            Assert.Contains("<footer class=\"pied\">", page);
            Assert.Contains("sous-nav", page);
            Assert.DoesNotContain("MBARGA Paul", page);
        });
    }

    [Fact]
    public void Voir_le_suivant_circule_entre_les_enfants()
    {
        var enfants = Espace(2).Enfants;
        var deux = PortailParent.EnfantSuivant(enfants, "INS1");
        var un = PortailParent.EnfantSuivant(enfants, "INS2");
        Assert.Equal("INS2", deux!.InscriptionId);
        Assert.Equal("INS1", un!.InscriptionId);
    }

    [Fact]
    public void Enfant_inconnu_retombe_sur_l_accueil()
    {
        var html = PortailParent.Dossier(Espace(2), "INCONNU");
        Assert.Contains("Bienvenue", html);
        Assert.Contains("Ouvrir le dossier", html);
    }

    [Fact]
    public void Menus_principaux_et_sous_menus_sont_complets()
    {
        Assert.Equal(6, PortailParent.SousMenus.Count);
        Assert.Contains(PortailParent.SousMenus, m => m.Cle == PortailParent.PageNotes);
        Assert.Contains(PortailParent.SousMenus, m => m.Cle == PortailParent.PageScolarite);
        Assert.Contains(PortailParent.SousMenus, m => m.Cle == PortailParent.PageEdt);
        Assert.Contains(PortailParent.SousMenus, m => m.Cle == PortailParent.PageVie);
        Assert.Contains(PortailParent.SousMenus, m => m.Cle == PortailParent.PageTransport);
    }

    [Fact]
    public void Transport_affiche_le_statut_du_bus()
    {
        var espace = Espace(1) with
        {
            Transports = new Dictionary<string, SuiviTransportEnfant>
            {
                ["INS1"] = new(
                    true, "Magba Centre", "Marché central", "06:30", "15:45",
                    "Bus 1", "M. FOPA Jean", "677111222",
                    StatutTransport.Embarque, "06:32",
                    new[] { new PointageTransportInfo("P1", "2026-10-14", StatutTransport.Embarque, "06:32", null) })
            }
        };
        var html = PortailParent.Transport(espace, "INS1");
        Assert.Contains("Magba Centre", html);
        Assert.Contains("central", html);
        Assert.Contains("Embarqu", html);
        Assert.Contains("06:30", html);
        Assert.Contains("sous-nav", html);
        Assert.DoesNotContain("Pas encore inscrit au bus", html);
    }

    [Fact]
    public void Accueil_en_anglais_bascule_les_libelles()
    {
        var html = PortailParent.Accueil(Espace(2) with { Langue = "en" });
        Assert.Contains("Welcome", html);
        Assert.Contains("See next child", html);
        Assert.Contains("Open the file", html);
        Assert.DoesNotContain("Bienvenue", html);
    }

    private static EspaceParent Espace(int nbEnfants)
    {
        var user = new Utilisateur("U1", "parent", "M. NKOUAM Père", Roles.Parent, true);
        var etb = new Etablissement("E1", "COLLÈGE POLYVALENT BILINGUE NSANDAMOUN", "CPB NSANDAMOUN",
            "Excellence", "677000000", "Magba, Noun", null, null);
        var annee = new AnneeScolaire("A1", "2026-2027", "2026-09-01", "2027-06-30", true);
        var enfants = new List<EleveInscrit>
        {
            new("INS1", "EL1", "26A001", "FOTSO", "Amina", "F", null, "NKOUAM", "677", "C1", "6ème A", "NOUVEAU", "2026-09-01", 100000, 20000)
        };
        if (nbEnfants > 1)
            enfants.Add(new("INS2", "EL2", "26A002", "MBARGA", "Paul", "M", null, "NKOUAM", "677", "C1", "6ème A", "NOUVEAU", "2026-09-01", 100000, 0));

        return new EspaceParent(
            user, etb, annee, enfants,
            new Dictionary<string, IReadOnlyList<LigneEcheancierInfo>>
            {
                ["INS1"] = new[] { new LigneEcheancierInfo("PENSION", "Pension", 80000, 20000, 60000) }
            },
            Array.Empty<SequenceInfo>(),
            new Dictionary<string, IReadOnlyList<AbsenceInfo>>(),
            new Dictionary<string, IReadOnlyList<SanctionInfo>>(),
            new Dictionary<string, IReadOnlyList<BulletinSynthese>>(),
            new Dictionary<string, GrilleEdt>());
    }

    private static int Compter(string html, string fragment)
    {
        var n = 0;
        for (var i = 0; (i = html.IndexOf(fragment, i, StringComparison.Ordinal)) >= 0; i += fragment.Length)
            n++;
        return n;
    }
}
