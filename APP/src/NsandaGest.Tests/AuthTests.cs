using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Data;

namespace NsandaGest.Tests;

public class AuthTests : IDisposable
{
    private readonly string _tempDbPath;
    private readonly Database _db;

    public AuthTests()
    {
        _tempDbPath = Path.Combine(Path.GetTempPath(), $"nsanda_test_{Guid.NewGuid():N}.db");
        _db = new Database(_tempDbPath);

        var racine = TrouverRacine();
        var schema = Path.Combine(racine, "sql", "schema.sql");
        var seed = Path.Combine(racine, "sql", "seed_parametrage.sql");
        _db.InitialiserSiVide(schema, seed, "Admin123456!");
    }

    [Fact]
    public void PasswordHasher_hache_et_verifie_correctement()
    {
        var mdp = "Admin123456!";
        var hash = PasswordHasher.Hacher(mdp);

        Assert.NotNull(hash);
        Assert.StartsWith("PBKDF2$SHA256$100000$", hash);
        Assert.True(PasswordHasher.Verifier(mdp, hash));
        Assert.False(PasswordHasher.Verifier("MauvaisMdp", hash));
    }

    [Fact]
    public void Connexion_admin_initiale_reussie_et_force_changement_mdp()
    {
        var authService = new AuthService(_db);
        Assert.True(authService.EstPremierDemarrageAdmin());

        var session = authService.Connecter("admin", "Admin123456!");

        Assert.NotNull(session);
        Assert.Equal("admin", session.Utilisateur.Identifiant);
        Assert.Equal(Roles.Principal, session.Utilisateur.Role);
        Assert.True(session.Utilisateur.DoitChangerMdp);
    }

    [Fact]
    public void Connexion_avec_mauvais_mot_de_passe_echoue()
    {
        var authService = new AuthService(_db);
        var ex = Assert.Throws<InvariantException>(() => authService.Connecter("admin", "MauvaisMdp"));
        Assert.Equal("I9", ex.Code);
    }

    [Fact]
    public void Changer_mot_de_passe_renvoie_session_a_jour_et_desactive_premier_demarrage()
    {
        var authService = new AuthService(_db);
        var sessionInit = authService.Connecter("admin", "Admin123456!");
        Assert.True(sessionInit.Utilisateur.DoitChangerMdp);

        // Refus si identique
        var exIdentique = Assert.Throws<InvariantException>(() =>
            authService.ChangerMotDePasse(sessionInit.Utilisateur.Id, "Admin123456!", "Admin123456!"));
        Assert.Equal("I9", exIdentique.Code);

        // Changement réussi retournant la session à jour
        var sessionNouvelle = authService.ChangerMotDePasse(sessionInit.Utilisateur.Id, "Admin123456!", "NouveauSecret2026!");
        Assert.False(sessionNouvelle.Utilisateur.DoitChangerMdp);
        Assert.False(authService.EstPremierDemarrageAdmin());

        // L'ancien ne marche plus
        Assert.Throws<InvariantException>(() => authService.Connecter("admin", "Admin123456!"));

        // Le nouveau marche
        var sessionApres = authService.Connecter("admin", "NouveauSecret2026!");
        Assert.False(sessionApres.Utilisateur.DoitChangerMdp);
    }

    [Fact]
    public void Creer_utilisateur_valide_role_et_permet_connexion()
    {
        var authService = new AuthService(_db);
        var eco = authService.CreerUtilisateur("econome1", "M. Kamga", "Econome2026!", Roles.Econome, doitChangerMdp: false);

        Assert.Equal("econome1", eco.Identifiant);
        Assert.Equal(Roles.Econome, eco.Role);

        var session = authService.Connecter("econome1", "Econome2026!");
        Assert.Equal(Roles.Econome, session.Utilisateur.Role);

        // Rôle invalide rejeté
        Assert.Throws<InvariantException>(() => authService.CreerUtilisateur("hacker", "Hacker", "123456", "SUPERADMIN"));
    }

    [Fact]
    public void Comptes_demonstration_crees_une_seule_fois_et_enseignant_peut_se_connecter()
    {
        var auth = new AuthService(_db);
        Assert.Equal(9, auth.CreerComptesDemonstrationSiAbsents());
        Assert.Equal(0, auth.CreerComptesDemonstrationSiAbsents());

        var session = auth.Connecter("enseignant", "Enseignant123");
        Assert.Equal(Roles.Enseignant, session.Utilisateur.Role);
    }

    [Fact]
    public void EtablissementService_lit_donnees_reelles_sans_erreur()
    {
        var svg = new SauvegardeService(_db);
        var etbService = new EtablissementService(_db, svg);

        var etb = etbService.ObtenirEtablissement();
        Assert.Equal("COLLEGE POLYVALENT BILINGUE NSANDAMOUN", etb.Denomination);
        Assert.Equal("CPB NSANDAMOUN", etb.Sigle);

        var annee = etbService.ObtenirAnneeEnCours();
        Assert.Equal("2026-2027", annee.Code);
        Assert.True(annee.EnCours);

        var stats = etbService.ObtenirStatistiquesAccueil();
        Assert.True(stats.TotalUtilisateurs >= 1);
    }

    public void Dispose()
    {
        _db.Dispose();
        try
        {
            if (File.Exists(_tempDbPath)) File.Delete(_tempDbPath);
            var wal = _tempDbPath + "-wal";
            if (File.Exists(wal)) File.Delete(wal);
            var shm = _tempDbPath + "-shm";
            if (File.Exists(shm)) File.Delete(shm);
        }
        catch { }
    }

    private static string TrouverRacine()
    {
        var d = new DirectoryInfo(AppContext.BaseDirectory);
        while (d is not null)
        {
            if (File.Exists(Path.Combine(d.FullName, "sql", "schema.sql"))) return d.FullName;
            d = d.Parent;
        }
        throw new InvalidOperationException("Racine introuvable.");
    }
}
