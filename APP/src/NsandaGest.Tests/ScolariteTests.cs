using Microsoft.Data.Sqlite;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Data;

namespace NsandaGest.Tests;

public class ScolariteTests : IDisposable
{
    private readonly string _tempDbPath;
    private readonly Database _db;

    public ScolariteTests()
    {
        _tempDbPath = Path.Combine(Path.GetTempPath(), $"nsanda_test_scol_{Guid.NewGuid():N}.db");
        _db = new Database(_tempDbPath);

        var racine = TrouverRacine();
        var schema = Path.Combine(racine, "sql", "schema.sql");
        var seed = Path.Combine(racine, "sql", "seed_parametrage.sql");
        _db.InitialiserSiVide(schema, seed, "Admin123456!");
    }

    public void Dispose()
    {
        _db.Dispose();
        try
        {
            if (File.Exists(_tempDbPath))
                File.Delete(_tempDbPath);
        }
        catch { }
    }

    [Fact]
    public void Inscrire_premier_eleve_attribue_CPBN_26_0001_et_echeancier_complet()
    {
        var service = new ScolariteService(_db);
        var eleve = new Eleve(
            string.Empty,
            string.Empty,
            "NJIKAM",
            "Oumarou",
            "M",
            "14/03/2012",
            "NJIKAM Souleymanou",
            "677889900");

        var inscrit = service.Inscrire(eleve, "CLS6A", "NOUVEAU", 0);

        Assert.Equal("CPBN-26-0001", inscrit.Matricule);
        Assert.False(string.IsNullOrWhiteSpace(inscrit.Id));

        var fiche = service.Rechercher("NJIKAM").FirstOrDefault();
        Assert.NotNull(fiche);
        Assert.Equal("CPBN-26-0001", fiche.Matricule);
        Assert.Equal("6eme A", fiche.ClasseLibelle);
        Assert.Equal(108000, fiche.TotalDu); // 10000 + 8000 + 90000
        Assert.Equal(0, fiche.TotalRegle);
        Assert.Equal(108000, fiche.Solde);

        // Vérifier 3 lignes d'échéancier
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = "SELECT COUNT(*) FROM echeancier WHERE inscription_id = $insId";
        cmd.Parameters.AddWithValue("$insId", fiche.InscriptionId);
        Assert.Equal(3, Convert.ToInt32(cmd.ExecuteScalar()));
    }

    [Fact]
    public void Deuxieme_eleve_recoit_CPBN_26_0002_sans_trou()
    {
        var service = new ScolariteService(_db);

        var eleve1 = new Eleve(string.Empty, string.Empty, "KAMGA", "Paul", "M", "10/01/2012", "KAMGA Jean", "670000001");
        var eleve2 = new Eleve(string.Empty, string.Empty, "FOTSO", "Eric", "M", "15/02/2012", "FOTSO Pierre", "670000002");

        var ins1 = service.Inscrire(eleve1, "CLS6A", "NOUVEAU", 0);
        var ins2 = service.Inscrire(eleve2, "CLS6A", "NOUVEAU", 0);

        Assert.Equal("CPBN-26-0001", ins1.Matricule);
        Assert.Equal("CPBN-26-0002", ins2.Matricule);
    }

    [Fact]
    public void Meme_eleve_meme_annee_declenche_InvariantException_I5()
    {
        var service = new ScolariteService(_db);
        var eleve = new Eleve(string.Empty, string.Empty, "TCHOUPO", "Ange", "F", "02/09/2013", "TCHOUPO B.", "699001122");

        var inscrit = service.Inscrire(eleve, "CLS4A", "NOUVEAU", 0);
        Assert.NotNull(inscrit);

        // Tentative de réinscription avec le même ID
        var ex = Assert.Throws<InvariantException>(() =>
            service.Inscrire(inscrit, "CLS4A", "REINSCRIPTION", 0));

        Assert.Equal("I5", ex.Code);
        Assert.Contains("déjà inscrit pour l’année en cours", ex.Message);
    }

    [Fact]
    public void MuterClasse_change_la_classe_garde_matricule_et_echeancier()
    {
        var service = new ScolariteService(_db);
        var eleve = new Eleve(string.Empty, string.Empty, "BELLO", "Ahmadou", "M", "05/05/2011", "BELLO O.", "677112233");

        var inscrit = service.Inscrire(eleve, "CLS6A", "NOUVEAU", 0);
        var ficheAvant = service.Rechercher(inscrit.Matricule).Single();
        Assert.Equal("6eme A", ficheAvant.ClasseLibelle);

        service.MuterClasse(ficheAvant.InscriptionId, "CLS6B");

        var ficheApres = service.Rechercher(inscrit.Matricule).Single();
        Assert.Equal("6eme B", ficheApres.ClasseLibelle);
        Assert.Equal(inscrit.Matricule, ficheApres.Matricule);
        Assert.Equal(ficheAvant.TotalDu, ficheApres.TotalDu);
        Assert.Equal(ficheAvant.TotalRegle, ficheApres.TotalRegle);
    }

    [Fact]
    public void Apres_mutation_une_note_sur_eleve_est_toujours_la()
    {
        var service = new ScolariteService(_db);
        var eleve = new Eleve(string.Empty, string.Empty, "FADIMATOU", "Alhadji", "F", "12/12/2012", "ALHADJI", "699443322");

        var inscrit = service.Inscrire(eleve, "CLS6A", "NOUVEAU", 0);
        var fiche = service.Rechercher(inscrit.Matricule).Single();

        // Insérer une note de test directement dans la table note
        using (var c = _db.Ouvrir())
        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = """
                INSERT INTO note (id, sequence_id, matiere_id, eleve_id, type_eval, valeur, saisi_par)
                VALUES ($id, 'SEQ1', 'MMA', $eleveId, 'SEQ', 16.5, 'TEST');
                """;
            cmd.Parameters.AddWithValue("$id", Guid.NewGuid().ToString("N"));
            cmd.Parameters.AddWithValue("$eleveId", inscrit.Id);
            cmd.ExecuteNonQuery();
        }

        // Mutation de classe
        service.MuterClasse(fiche.InscriptionId, "CLS6B");

        // Vérification que la note existe toujours intacte
        using (var c = _db.Ouvrir())
        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = "SELECT valeur FROM note WHERE eleve_id = $eleveId";
            cmd.Parameters.AddWithValue("$eleveId", inscrit.Id);
            var noteVal = Convert.ToDecimal(cmd.ExecuteScalar());
            Assert.Equal(16.5m, noteVal);
        }
    }

    [Fact]
    public void I7_80_inscriptions_dans_meme_classe_reussissent_sans_blocage()
    {
        var service = new ScolariteService(_db);

        for (int i = 1; i <= 80; i++)
        {
            var e = new Eleve(
                string.Empty,
                string.Empty,
                $"ELEVE_{i:000}",
                $"Prenom_{i:000}",
                i % 2 == 0 ? "M" : "F",
                "01/01/2013",
                $"Parent_{i:000}",
                $"67000{i:0000}");

            var ins = service.Inscrire(e, "CLS6A", "NOUVEAU", 0);
            Assert.NotNull(ins);
        }

        var liste = service.Rechercher(classeId: "CLS6A");
        Assert.Equal(80, liste.Count);
    }

    [Fact]
    public void Import_des_4_lignes_modele_conserve_matricule_historique_et_ignore_dotation()
    {
        var service = new ScolariteService(_db);

        var csv = """
            MATRICULE;NOM;PRENOMS;SEXE;DATE_NAISSANCE;LIEU_NAISSANCE;NIVEAU;SECTION;CLASSE;STATUT;ETABLISSEMENT_ORIGINE;NOM_TUTEUR1;LIEN_TUTEUR1;TELEPHONE_TUTEUR1;PROFESSION_TUTEUR1;NOM_TUTEUR2;TELEPHONE_TUTEUR2;QUARTIER;MONTANT_DEJA_VERSE;DOTATION_UNIFORME;OBSERVATION
            ;NJIKAM;Oumarou;M;14/03/2012;Foumban;3EME;GENERAL;3eme A;ANCIEN;CPB NSANDAMOUN;NJIKAM Souleymanou;Pere;677889900;Commercant;MAMA Habiba;695112233;Njikpara;45000;OUI;Reinscription reglee le 05/09
            ;TCHOUPO;Ange Michelle;F;02/09/2013;Magba;4EME;BILINGUE;4eme A;NOUVEAU;EP MAGBA GROUPE II;TCHOUPO Bernard;Pere;699001122;Enseignant;;;Magba centre;25000;OUI;
            CPBN-24-0058;DJOUMESSI;Serge Landry;M;27/11/2011;Bafoussam;3EME;GENERAL;3eme A;REDOUBLANT;CPB NSANDAMOUN;KENFACK Marie;Mere;678223344;Cultivatrice;;;Nsandamoun;0;NON;Matricule historique a conserver
            ;MBOUOMBOUO;Fadimatou;F;19/06/2014;Nsandamoun;6EME;BILINGUE;6eme A;NOUVEAU;EP NSANDAMOUN;MBOUOMBOUO Aliou;Pere;691445566;Eleveur;NANA Salamatou;676998877;Nsandamoun;30000;OUI;Fratrie : voir CPBN-25-0117
            """;

        var (importes, erreurs) = service.ImporterElevesCsv(csv);

        Assert.Empty(erreurs);
        Assert.Equal(4, importes);

        var tous = service.Rechercher();
        Assert.Equal(4, tous.Count);

        // Matricule historique conservé
        var djoumessi = tous.FirstOrDefault(e => e.Nom == "DJOUMESSI");
        Assert.NotNull(djoumessi);
        Assert.Equal("CPBN-24-0058", djoumessi.Matricule);
        Assert.Equal("REDOUBLANT", djoumessi.TypeInscription);

        // Les 3 autres générés en 2026
        var njikam = tous.FirstOrDefault(e => e.Nom == "NJIKAM");
        Assert.NotNull(njikam);
        Assert.Equal("CPBN-26-0001", njikam.Matricule);
        Assert.Equal("REINSCRIPTION", njikam.TypeInscription);

        var tchoupo = tous.FirstOrDefault(e => e.Nom == "TCHOUPO");
        Assert.NotNull(tchoupo);
        Assert.Equal("CPBN-26-0002", tchoupo.Matricule);

        var mbouombouo = tous.FirstOrDefault(e => e.Nom == "MBOUOMBOUO");
        Assert.NotNull(mbouombouo);
        Assert.Equal("CPBN-26-0003", mbouombouo.Matricule);

        // Vérifier qu'aucune écriture de caisse n'a été insérée
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = "SELECT COUNT(*) FROM ecriture_caisse";
        Assert.Equal(0, Convert.ToInt32(cmd.ExecuteScalar()));
    }

    [Fact]
    public void Import_avec_sexe_invalide_annule_la_transaction_et_importe_zero()
    {
        var service = new ScolariteService(_db);

        var csv = """
            MATRICULE;NOM;PRENOMS;SEXE;DATE_NAISSANCE;NIVEAU;CLASSE;STATUT;NOM_TUTEUR1;TELEPHONE_TUTEUR1
            ;KAMTO;Valery;M;10/01/2012;6EME;6eme A;NOUVEAU;KAMTO P;677001122
            ;TALLA;Invalide;X;11/02/2012;6EME;6eme A;NOUVEAU;TALLA P;677001133
            """;

        var (importes, erreurs) = service.ImporterElevesCsv(csv);

        Assert.Equal(0, importes);
        Assert.NotEmpty(erreurs);
        Assert.Contains(erreurs, err => err.Contains("sexe doit être M ou F"));

        // Vérifier qu'aucun élève n'a été inséré
        var inscrits = service.Rechercher();
        Assert.Empty(inscrits);
    }

    [Fact]
    public void Modifier_dossier_met_a_jour_identite_sans_changer_le_matricule()
    {
        var service = new ScolariteService(_db);
        var inscrit = service.Inscrire(
            new Eleve("", "", "NITCHEU", "hermann", "M", "10/02/2018", "Nitcheu Pierre", "657097369"),
            "CLSF1", "NOUVEAU", 0);
        var fiche = service.Rechercher(inscrit.Matricule).Single();
        Assert.Equal("CPBN-26-0001", fiche.Matricule);

        service.ModifierDossier(fiche.InscriptionId, new Eleve(
            fiche.EleveId,
            fiche.Matricule,
            "NITCHEU",
            "Hermann Paul",
            "M",
            "10/02/2018",
            "Nitcheu Pierre",
            "677111222",
            "MIN-001",
            null), "REINSCRIPTION");

        var maj = service.ObtenirFiche(fiche.InscriptionId);
        Assert.NotNull(maj);
        Assert.Equal("CPBN-26-0001", maj.Matricule);
        Assert.Equal("Hermann Paul", maj.Prenoms);
        Assert.Equal("677111222", maj.TuteurTelephone);
        Assert.Equal("MIN-001", maj.MatriculeMinistere);
        Assert.Equal("REINSCRIPTION", maj.TypeInscription);
    }

    private static string TrouverRacine()
    {
        var d = new DirectoryInfo(AppContext.BaseDirectory);
        while (d is not null)
        {
            if (File.Exists(Path.Combine(d.FullName, "sql", "schema.sql"))) return d.FullName;
            d = d.Parent;
        }
        throw new InvalidOperationException("Racine du dépôt introuvable (sql/schema.sql).");
    }
}
