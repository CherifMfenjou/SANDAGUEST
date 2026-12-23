using Microsoft.Data.Sqlite;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;

namespace NsandaGest.Data;

public sealed class AuthService : IAuthService
{
    private readonly Database _db;

    public AuthService(Database db)
    {
        _db = db;
    }

    public bool EstPremierDemarrageAdmin()
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT COUNT(*)
            FROM utilisateur
            WHERE identifiant = 'admin' AND doit_changer_mdp = 1 AND actif = 1
            """;
        return Convert.ToInt32(cmd.ExecuteScalar()) > 0;
    }

    public SessionUtilisateur Connecter(string identifiant, string motDePasse)
    {
        if (string.IsNullOrWhiteSpace(identifiant) || string.IsNullOrEmpty(motDePasse))
            throw new InvariantException("I9", "Veuillez renseigner votre identifiant et votre mot de passe.");

        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT id, identifiant, nom_complet, mot_de_passe_hache, role, actif, doit_changer_mdp
            FROM utilisateur
            WHERE identifiant = $login
            """;
        cmd.Parameters.AddWithValue("$login", identifiant.Trim());

        using var r = cmd.ExecuteReader();
        if (!r.Read())
            throw new InvariantException("I9", "Identifiant ou mot de passe incorrect.");

        var ordId = r.GetOrdinal("id");
        var ordLogin = r.GetOrdinal("identifiant");
        var ordNom = r.GetOrdinal("nom_complet");
        var ordHash = r.GetOrdinal("mot_de_passe_hache");
        var ordRole = r.GetOrdinal("role");
        var ordActif = r.GetOrdinal("actif");
        var ordDoit = r.GetOrdinal("doit_changer_mdp");

        var id = r.GetString(ordId);
        var login = r.GetString(ordLogin);
        var nomComplet = r.GetString(ordNom);
        var hash = r.GetString(ordHash);
        var role = r.GetString(ordRole);
        var actif = r.GetInt32(ordActif) == 1;
        var doitChangerMdp = r.GetInt32(ordDoit) == 1;

        if (!actif)
            throw new InvariantException("I9", "Ce compte est désactivé. Veuillez contacter le principal.");

        if (!PasswordHasher.Verifier(motDePasse, hash))
            throw new InvariantException("I9", "Identifiant ou mot de passe incorrect.");

        var user = new Utilisateur(id, login, nomComplet, role, actif, doitChangerMdp);
        return new SessionUtilisateur(user);
    }

    public SessionUtilisateur ChangerMotDePasse(string utilisateurId, string ancienMotDePasse, string nouveauMotDePasse)
    {
        if (string.IsNullOrWhiteSpace(nouveauMotDePasse) || nouveauMotDePasse.Length < 6)
            throw new InvariantException("I9", "Le nouveau mot de passe doit comporter au moins 6 caractères.");

        if (ancienMotDePasse == nouveauMotDePasse)
            throw new InvariantException("I9", "Le nouveau mot de passe doit être différent de l'ancien mot de passe.");

        using var c = _db.Ouvrir();
        using var tx = c.BeginTransaction();

        string login;
        string nomComplet;
        string role;
        bool actif;

        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = """
                SELECT id, identifiant, nom_complet, mot_de_passe_hache, role, actif
                FROM utilisateur
                WHERE id = $id
                """;
            cmd.Parameters.AddWithValue("$id", utilisateurId);

            using var r = cmd.ExecuteReader();
            if (!r.Read())
                throw new InvariantException("I9", "Utilisateur introuvable.");

            var ordLogin = r.GetOrdinal("identifiant");
            var ordNom = r.GetOrdinal("nom_complet");
            var ordHash = r.GetOrdinal("mot_de_passe_hache");
            var ordRole = r.GetOrdinal("role");
            var ordActif = r.GetOrdinal("actif");

            login = r.GetString(ordLogin);
            nomComplet = r.GetString(ordNom);
            var hashActuel = r.GetString(ordHash);
            role = r.GetString(ordRole);
            actif = r.GetInt32(ordActif) == 1;

            if (!PasswordHasher.Verifier(ancienMotDePasse, hashActuel))
                throw new InvariantException("I9", "L'ancien mot de passe est incorrect.");
        }

        var nouveauHash = PasswordHasher.Hacher(nouveauMotDePasse);

        using (var up = c.CreateCommand())
        {
            up.CommandText = """
                UPDATE utilisateur
                SET mot_de_passe_hache = $hash, doit_changer_mdp = 0
                WHERE id = $id
                """;
            up.Parameters.AddWithValue("$hash", nouveauHash);
            up.Parameters.AddWithValue("$id", utilisateurId);
            up.ExecuteNonQuery();
        }

        tx.Commit();

        var userMisAJour = new Utilisateur(utilisateurId, login, nomComplet, role, actif, DoitChangerMdp: false);
        return new SessionUtilisateur(userMisAJour);
    }

    public Utilisateur CreerUtilisateur(string identifiant, string nomComplet, string motDePasse, string role, bool doitChangerMdp = false)
    {
        Invariants.RoleConnu(role);

        if (string.IsNullOrWhiteSpace(identifiant))
            throw new InvariantException("I9", "L'identifiant est obligatoire.");
        if (string.IsNullOrWhiteSpace(nomComplet))
            throw new InvariantException("I9", "Le nom complet est obligatoire.");
        if (string.IsNullOrWhiteSpace(motDePasse) || motDePasse.Length < 6)
            throw new InvariantException("I9", "Le mot de passe doit comporter au moins 6 caractères.");

        var id = Guid.NewGuid().ToString("N");
        var hash = PasswordHasher.Hacher(motDePasse);

        using var c = _db.Ouvrir();
        using var tx = c.BeginTransaction();

        using (var check = c.CreateCommand())
        {
            check.CommandText = "SELECT COUNT(*) FROM utilisateur WHERE identifiant = $login";
            check.Parameters.AddWithValue("$login", identifiant.Trim());
            if (Convert.ToInt32(check.ExecuteScalar()) > 0)
                throw new InvariantException("I9", $"L'identifiant '{identifiant.Trim()}' est déjà utilisé.");
        }

        using (var ins = c.CreateCommand())
        {
            ins.CommandText = """
                INSERT INTO utilisateur (id, identifiant, nom_complet, mot_de_passe_hache, role, actif, doit_changer_mdp)
                VALUES ($id, $login, $nom, $hash, $role, 1, $doitChanger)
                """;
            ins.Parameters.AddWithValue("$id", id);
            ins.Parameters.AddWithValue("$login", identifiant.Trim());
            ins.Parameters.AddWithValue("$nom", nomComplet.Trim());
            ins.Parameters.AddWithValue("$hash", hash);
            ins.Parameters.AddWithValue("$role", role);
            ins.Parameters.AddWithValue("$doitChanger", doitChangerMdp ? 1 : 0);
            ins.ExecuteNonQuery();
        }

        tx.Commit();

        return new Utilisateur(id, identifiant.Trim(), nomComplet.Trim(), role, true, doitChangerMdp);
    }

    public int CreerComptesDemonstrationSiAbsents()
    {
        var comptes = new (string Identifiant, string Nom, string MotDePasse, string Role)[]
        {
            ("enseignant", "M. TCHINDA Paul", "Enseignant123", Roles.Enseignant),
            ("censeur", "M. KAMDEM Censeur", "Censeur123", Roles.Censeur),
            ("econome", "M. NJOYA Économe", "Econome123", Roles.Econome),
            ("survgen", "M. MBAH Surveillant", "SurvGen123", Roles.SurvGen),
            ("promoteur", "M. NSANDAMOUN Souleymane", "Promoteur123", Roles.Promoteur),
            ("parent", "M. NKOUAM Père", "Parent123", Roles.Parent),
            ("dirprim", "Mme FOTSO Directrice", "DirPrim123", Roles.DirecteurPrimaire),
            ("dirmater", "Mme NANA Direction maternelle", "DirMater123", Roles.DirecteurMaternelle),
            ("respmater", "Mme KAMGA Responsable maternelle", "RespMater123", Roles.ResponsableMaternelle)
        };

        var crees = 0;
        foreach (var c in comptes)
        {
            try
            {
                CreerUtilisateur(c.Identifiant, c.Nom, c.MotDePasse, c.Role, doitChangerMdp: false);
                crees++;
            }
            catch (InvariantException)
            {
                // Déjà présent
            }
        }

        RattacherEnfantsAuParentDemonstration();
        RattacherComptesEnseignants();
        DesactiverComptesSecretaire();
        return crees;
    }

    private void DesactiverComptesSecretaire()
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = "UPDATE utilisateur SET actif = 0 WHERE role = $role";
        cmd.Parameters.AddWithValue("$role", Roles.Secretaire);
        cmd.ExecuteNonQuery();
    }

    private void RattacherComptesEnseignants()
    {
        using var c = _db.Ouvrir();

        var enseignants = new List<(string Id, string NomComplet)>();
        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = "SELECT id, nom_complet FROM utilisateur WHERE role = $role";
            cmd.Parameters.AddWithValue("$role", Roles.Enseignant);
            using var r = cmd.ExecuteReader();
            while (r.Read())
                enseignants.Add((r.GetString(0), r.GetString(1)));
        }

        var agents = new List<(string Id, string Nom, string Prenoms, string? UtilisateurId)>();
        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = "SELECT id, nom, prenoms, utilisateur_id FROM agent";
            using var r = cmd.ExecuteReader();
            while (r.Read())
            {
                agents.Add((
                    r.GetString(0),
                    r.GetString(1),
                    r.GetString(2),
                    r.IsDBNull(3) ? null : r.GetString(3)));
            }
        }

        foreach (var ens in enseignants)
        {
            if (agents.Any(a => a.UtilisateurId == ens.Id))
                continue;

            var agent = agents.FirstOrDefault(a =>
                string.IsNullOrEmpty(a.UtilisateurId)
                && IdentiteEnseignant.Correspond(ens.NomComplet, a.Nom, a.Prenoms));
            if (string.IsNullOrEmpty(agent.Id))
                continue;

            using var maj = c.CreateCommand();
            maj.CommandText = "UPDATE agent SET utilisateur_id = $user WHERE id = $id AND utilisateur_id IS NULL";
            maj.Parameters.AddWithValue("$user", ens.Id);
            maj.Parameters.AddWithValue("$id", agent.Id);
            maj.ExecuteNonQuery();
        }
    }

    private void RattacherEnfantsAuParentDemonstration()
    {
        using var c = _db.Ouvrir();

        string? parentId;
        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = "SELECT id FROM utilisateur WHERE identifiant = 'parent' AND role = $role LIMIT 1";
            cmd.Parameters.AddWithValue("$role", Roles.Parent);
            parentId = cmd.ExecuteScalar() as string;
        }

        if (string.IsNullOrWhiteSpace(parentId))
            return;

        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = "SELECT COUNT(*) FROM lien_parent_eleve WHERE utilisateur_id = $id";
            cmd.Parameters.AddWithValue("$id", parentId);
            if (Convert.ToInt32(cmd.ExecuteScalar()) > 0)
                return;
        }

        var eleveIds = new List<string>();
        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = """
                SELECT e.id
                FROM eleve e
                JOIN inscription i ON i.eleve_id = e.id
                JOIN annee_scolaire a ON a.id = i.annee_id AND a.en_cours = 1
                ORDER BY e.nom, e.prenoms
                LIMIT 3
                """;
            using var r = cmd.ExecuteReader();
            while (r.Read())
                eleveIds.Add(r.GetString(0));
        }

        if (eleveIds.Count == 0)
        {
            using var cmd = c.CreateCommand();
            cmd.CommandText = "SELECT id FROM eleve ORDER BY nom, prenoms LIMIT 3";
            using var r = cmd.ExecuteReader();
            while (r.Read())
                eleveIds.Add(r.GetString(0));
        }

        foreach (var eleveId in eleveIds)
            LierParentEleve(parentId, eleveId);
    }

    public IReadOnlyList<Utilisateur> ListerUtilisateurs()
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT id, identifiant, nom_complet, role, actif, doit_changer_mdp
            FROM utilisateur
            ORDER BY nom_complet ASC
            """;

        using var r = cmd.ExecuteReader();
        var liste = new List<Utilisateur>();

        var ordId = r.GetOrdinal("id");
        var ordLogin = r.GetOrdinal("identifiant");
        var ordNom = r.GetOrdinal("nom_complet");
        var ordRole = r.GetOrdinal("role");
        var ordActif = r.GetOrdinal("actif");
        var ordDoit = r.GetOrdinal("doit_changer_mdp");

        while (r.Read())
        {
            liste.Add(new Utilisateur(
                r.GetString(ordId),
                r.GetString(ordLogin),
                r.GetString(ordNom),
                r.GetString(ordRole),
                r.GetInt32(ordActif) == 1,
                r.GetInt32(ordDoit) == 1));
        }

        return liste;
    }

    public void LierParentEleve(string utilisateurId, string eleveId)
    {
        if (string.IsNullOrWhiteSpace(utilisateurId))
            throw new InvariantException("I9", "Identifiant du parent requis.");
        if (string.IsNullOrWhiteSpace(eleveId))
            throw new InvariantException("I9", "Identifiant de l'élève requis.");

        using var c = _db.Ouvrir();

        // Vérifier que l'utilisateur existe et est un parent
        using (var cmdUser = c.CreateCommand())
        {
            cmdUser.CommandText = "SELECT role FROM utilisateur WHERE id = $id";
            cmdUser.Parameters.AddWithValue("$id", utilisateurId);
            var role = cmdUser.ExecuteScalar() as string;
            if (role == null)
                throw new InvariantException("I9", "Compte parent introuvable.");
            if (role != Roles.Parent)
                throw new InvariantException("I9", "Seul un compte de rôle Parent d'élève peut être lié à un élève.");
        }

        // Vérifier que l'élève existe
        using (var cmdEl = c.CreateCommand())
        {
            cmdEl.CommandText = "SELECT COUNT(*) FROM eleve WHERE id = $id";
            cmdEl.Parameters.AddWithValue("$id", eleveId);
            if (Convert.ToInt32(cmdEl.ExecuteScalar()) == 0)
                throw new InvariantException("I9", "Élève introuvable.");
        }

        using (var cmdIns = c.CreateCommand())
        {
            cmdIns.CommandText = """
                INSERT OR IGNORE INTO lien_parent_eleve (utilisateur_id, eleve_id)
                VALUES ($userId, $elId);
                """;
            cmdIns.Parameters.AddWithValue("$userId", utilisateurId);
            cmdIns.Parameters.AddWithValue("$elId", eleveId);
            cmdIns.ExecuteNonQuery();
        }
    }

    public void DelierParentEleve(string utilisateurId, string eleveId)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = "DELETE FROM lien_parent_eleve WHERE utilisateur_id = $userId AND eleve_id = $elId";
        cmd.Parameters.AddWithValue("$userId", utilisateurId);
        cmd.Parameters.AddWithValue("$elId", eleveId);
        cmd.ExecuteNonQuery();
    }

    public IReadOnlyList<string> ObtenirEleveIdsParParent(string utilisateurId)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = "SELECT eleve_id FROM lien_parent_eleve WHERE utilisateur_id = $userId";
        cmd.Parameters.AddWithValue("$userId", utilisateurId);

        using var r = cmd.ExecuteReader();
        var liste = new List<string>();
        while (r.Read())
        {
            liste.Add(r.GetString(0));
        }
        return liste;
    }

    public IReadOnlyList<string> ObtenirParentUtilisateurIdsParEleve(string eleveId)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = "SELECT utilisateur_id FROM lien_parent_eleve WHERE eleve_id = $elId";
        cmd.Parameters.AddWithValue("$elId", eleveId);

        using var r = cmd.ExecuteReader();
        var liste = new List<string>();
        while (r.Read())
        {
            liste.Add(r.GetString(0));
        }
        return liste;
    }
}

