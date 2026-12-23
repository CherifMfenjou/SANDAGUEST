using Microsoft.Data.Sqlite;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;

namespace NsandaGest.Data;

/// <summary>
/// Emploi du temps manuel (RG-411) : créneaux, placement par affectation, conflit enseignant.
/// </summary>
public sealed class EmploiDuTempsService : IEmploiDuTempsService
{
    private static readonly (int Ordre, string Debut, string Fin, string Libelle, bool Pause)[] CreneauxDefaut =
    {
        (1, "07:30", "08:20", "1re heure", false),
        (2, "08:20", "09:10", "2e heure", false),
        (3, "09:10", "10:00", "3e heure", false),
        (4, "10:00", "10:20", "Recréation", true),
        (5, "10:20", "11:10", "4e heure", false),
        (6, "11:10", "12:00", "5e heure", false),
        (7, "12:00", "13:00", "Pause de midi", true),
        (8, "13:00", "13:50", "6e heure", false),
        (9, "13:50", "14:40", "7e heure", false),
        (10, "14:40", "15:30", "8e heure", false)
    };

    private readonly Database _db;

    public EmploiDuTempsService(Database db)
    {
        _db = db;
    }

    public IReadOnlyList<CreneauHoraire> ListerCreneaux(string? anneeId = null)
    {
        AssurerCreneauxParDefaut(anneeId);
        using var c = _db.Ouvrir();
        var annee = anneeId ?? ObtenirAnneeEnCoursId(c);
        return LireCreneaux(c, annee);
    }

    public void AssurerCreneauxParDefaut(string? anneeId = null)
    {
        using var c = _db.Ouvrir();
        var annee = anneeId ?? ObtenirAnneeEnCoursId(c);

        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = "SELECT COUNT(*) FROM creneau_horaire WHERE annee_id = $annee";
            cmd.Parameters.AddWithValue("$annee", annee);
            if (Convert.ToInt32(cmd.ExecuteScalar()) > 0)
                return;
        }

        using var tx = c.BeginTransaction();
        foreach (var creneau in CreneauxDefaut)
        {
            using var ins = c.CreateCommand();
            ins.Transaction = tx;
            ins.CommandText = """
                INSERT INTO creneau_horaire (id, annee_id, ordre, heure_debut, heure_fin, libelle, pause)
                VALUES ($id, $annee, $ordre, $debut, $fin, $libelle, $pause)
                """;
            ins.Parameters.AddWithValue("$id", $"CRN-{annee}-{creneau.Ordre:00}");
            ins.Parameters.AddWithValue("$annee", annee);
            ins.Parameters.AddWithValue("$ordre", creneau.Ordre);
            ins.Parameters.AddWithValue("$debut", creneau.Debut);
            ins.Parameters.AddWithValue("$fin", creneau.Fin);
            ins.Parameters.AddWithValue("$libelle", creneau.Libelle);
            ins.Parameters.AddWithValue("$pause", creneau.Pause ? 1 : 0);
            ins.ExecuteNonQuery();
        }
        tx.Commit();
    }

    public GrilleEdt ObtenirGrille(string classeId, string? anneeId = null)
    {
        if (string.IsNullOrWhiteSpace(classeId))
            throw new InvariantException("I9", "La classe est obligatoire pour afficher l'emploi du temps.");

        AssurerCreneauxParDefaut(anneeId);
        using var c = _db.Ouvrir();
        var annee = anneeId ?? ObtenirAnneeEnCoursId(c);

        string? classeLibelle;
        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = "SELECT libelle FROM classe WHERE id = $id";
            cmd.Parameters.AddWithValue("$id", classeId);
            classeLibelle = cmd.ExecuteScalar() as string;
        }

        if (string.IsNullOrWhiteSpace(classeLibelle))
            throw new InvariantException("I9", "Classe introuvable.");

        var creneaux = LireCreneaux(c, annee);
        var seances = new List<SeanceEdtInfo>();

        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = """
                SELECT s.id, s.annee_id, s.classe_id, cl.libelle AS classe_libelle,
                       s.jour, s.creneau_id, s.affectation_id, s.salle,
                       af.agent_id, ag.nom, ag.prenoms,
                       af.matiere_id, m.libelle AS matiere_libelle,
                       COALESCE(m.libelle_en, '') AS matiere_libelle_en
                FROM seance_edt s
                JOIN classe cl ON cl.id = s.classe_id
                JOIN affectation af ON af.id = s.affectation_id
                JOIN agent ag ON ag.id = af.agent_id
                JOIN matiere m ON m.id = af.matiere_id
                WHERE s.classe_id = $classe AND s.annee_id = $annee
                ORDER BY s.jour, s.creneau_id
                """;
            cmd.Parameters.AddWithValue("$classe", classeId);
            cmd.Parameters.AddWithValue("$annee", annee);

            using var r = cmd.ExecuteReader();
            while (r.Read())
                seances.Add(LireSeance(r));
        }

        return new GrilleEdt(classeId, classeLibelle, creneaux, seances);
    }

    public IReadOnlyList<AffectationInfo> ListerAffectationsClasse(string classeId, string? anneeId = null)
    {
        if (string.IsNullOrWhiteSpace(classeId))
            return Array.Empty<AffectationInfo>();

        using var c = _db.Ouvrir();
        var annee = anneeId ?? ObtenirAnneeEnCoursId(c);

        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT af.id, af.annee_id, af.agent_id, ag.nom, ag.prenoms,
                   af.matiere_id, m.libelle AS matiere_libelle,
                   COALESCE(m.libelle_en, '') AS matiere_libelle_en,
                   af.classe_id, cl.libelle AS classe_libelle
            FROM affectation af
            JOIN agent ag ON ag.id = af.agent_id
            JOIN matiere m ON m.id = af.matiere_id
            JOIN classe cl ON cl.id = af.classe_id
            WHERE af.annee_id = $annee AND af.classe_id = $classe
            ORDER BY m.libelle, ag.nom
            """;
        cmd.Parameters.AddWithValue("$annee", annee);
        cmd.Parameters.AddWithValue("$classe", classeId);

        using var r = cmd.ExecuteReader();
        var liste = new List<AffectationInfo>();
        while (r.Read())
        {
            var nom = r.GetString(r.GetOrdinal("nom"));
            var prenoms = r.GetString(r.GetOrdinal("prenoms"));
            liste.Add(new AffectationInfo(
                r.GetString(r.GetOrdinal("id")),
                r.GetString(r.GetOrdinal("annee_id")),
                r.GetString(r.GetOrdinal("agent_id")),
                string.IsNullOrWhiteSpace(prenoms) ? nom : $"{nom} {prenoms}",
                r.GetString(r.GetOrdinal("matiere_id")),
                LibelleMatiereLu(r),
                r.GetString(r.GetOrdinal("classe_id")),
                r.GetString(r.GetOrdinal("classe_libelle"))));
        }
        return liste;
    }

    public SeanceEdtInfo PlacerSeance(
        string classeId, int jour, string creneauId, string affectationId, string? salle, SessionUtilisateur auteur)
    {
        VerifierEdition(auteur);

        if (string.IsNullOrWhiteSpace(classeId))
            throw new InvariantException("I9", "La classe est obligatoire.");
        if (jour is < 1 or > 5)
            throw new InvariantException("I9", "Le jour doit être un jour ouvré (lundi à vendredi).");
        if (string.IsNullOrWhiteSpace(creneauId))
            throw new InvariantException("I9", "Le créneau est obligatoire.");
        if (string.IsNullOrWhiteSpace(affectationId))
            throw new InvariantException("I9", "Choisissez un cours à placer.");

        using var c = _db.Ouvrir();
        var annee = ObtenirAnneeEnCoursId(c);

        using (var cmdPause = c.CreateCommand())
        {
            cmdPause.CommandText = "SELECT pause FROM creneau_horaire WHERE id = $id AND annee_id = $annee";
            cmdPause.Parameters.AddWithValue("$id", creneauId);
            cmdPause.Parameters.AddWithValue("$annee", annee);
            var pause = cmdPause.ExecuteScalar();
            if (pause is null || pause == DBNull.Value)
                throw new InvariantException("I9", "Créneau introuvable.");
            if (Convert.ToInt32(pause) == 1)
                throw new InvariantException("I9", "On ne place pas de cours sur une pause.");
        }

        string agentId;
        using (var cmdAf = c.CreateCommand())
        {
            cmdAf.CommandText = """
                SELECT agent_id FROM affectation
                WHERE id = $id AND classe_id = $classe AND annee_id = $annee
                """;
            cmdAf.Parameters.AddWithValue("$id", affectationId);
            cmdAf.Parameters.AddWithValue("$classe", classeId);
            cmdAf.Parameters.AddWithValue("$annee", annee);
            var res = cmdAf.ExecuteScalar() as string;
            if (string.IsNullOrWhiteSpace(res))
                throw new InvariantException("I9", "Ce cours n'est pas affecté à la classe choisie.");
            agentId = res;
        }

        using (var cmdConflit = c.CreateCommand())
        {
            cmdConflit.CommandText = """
                SELECT cl.libelle
                FROM seance_edt s
                JOIN affectation af ON af.id = s.affectation_id
                JOIN classe cl ON cl.id = s.classe_id
                WHERE s.annee_id = $annee
                  AND s.jour = $jour
                  AND s.creneau_id = $creneau
                  AND af.agent_id = $agent
                  AND s.classe_id <> $classe
                LIMIT 1
                """;
            cmdConflit.Parameters.AddWithValue("$annee", annee);
            cmdConflit.Parameters.AddWithValue("$jour", jour);
            cmdConflit.Parameters.AddWithValue("$creneau", creneauId);
            cmdConflit.Parameters.AddWithValue("$agent", agentId);
            cmdConflit.Parameters.AddWithValue("$classe", classeId);
            var autreClasse = cmdConflit.ExecuteScalar() as string;
            if (!string.IsNullOrWhiteSpace(autreClasse))
                throw new InvariantException("I9", $"Cet enseignant a déjà un cours à cette heure en {autreClasse}.");
        }

        string? existantId;
        using (var cmdEx = c.CreateCommand())
        {
            cmdEx.CommandText = """
                SELECT id FROM seance_edt
                WHERE classe_id = $classe AND jour = $jour AND creneau_id = $creneau
                """;
            cmdEx.Parameters.AddWithValue("$classe", classeId);
            cmdEx.Parameters.AddWithValue("$jour", jour);
            cmdEx.Parameters.AddWithValue("$creneau", creneauId);
            existantId = cmdEx.ExecuteScalar() as string;
        }

        var sallePropre = string.IsNullOrWhiteSpace(salle) ? null : salle.Trim();
        var id = existantId ?? Guid.NewGuid().ToString("N");

        if (existantId is null)
        {
            using var ins = c.CreateCommand();
            ins.CommandText = """
                INSERT INTO seance_edt (id, annee_id, classe_id, jour, creneau_id, affectation_id, salle)
                VALUES ($id, $annee, $classe, $jour, $creneau, $aff, $salle)
                """;
            ins.Parameters.AddWithValue("$id", id);
            ins.Parameters.AddWithValue("$annee", annee);
            ins.Parameters.AddWithValue("$classe", classeId);
            ins.Parameters.AddWithValue("$jour", jour);
            ins.Parameters.AddWithValue("$creneau", creneauId);
            ins.Parameters.AddWithValue("$aff", affectationId);
            ins.Parameters.AddWithValue("$salle", (object?)sallePropre ?? DBNull.Value);
            ins.ExecuteNonQuery();
        }
        else
        {
            using var upd = c.CreateCommand();
            upd.CommandText = """
                UPDATE seance_edt
                SET affectation_id = $aff, salle = $salle
                WHERE id = $id
                """;
            upd.Parameters.AddWithValue("$aff", affectationId);
            upd.Parameters.AddWithValue("$salle", (object?)sallePropre ?? DBNull.Value);
            upd.Parameters.AddWithValue("$id", id);
            upd.ExecuteNonQuery();
        }

        return LireSeanceParId(c, id);
    }

    public void RetirerSeance(string seanceId, SessionUtilisateur auteur)
    {
        VerifierEdition(auteur);
        if (string.IsNullOrWhiteSpace(seanceId))
            throw new InvariantException("I9", "Séance introuvable.");

        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = "DELETE FROM seance_edt WHERE id = $id";
        cmd.Parameters.AddWithValue("$id", seanceId);
        if (cmd.ExecuteNonQuery() == 0)
            throw new InvariantException("I9", "Séance introuvable.");
    }

    private static void VerifierEdition(SessionUtilisateur auteur)
    {
        if (auteur.Utilisateur.Role is not (Roles.Principal or Roles.Censeur))
            throw new InvariantException("I9", "Seul le principal ou le censeur peut concevoir l'emploi du temps.");
    }

    private static List<CreneauHoraire> LireCreneaux(SqliteConnection c, string annee)
    {
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT id, annee_id, ordre, heure_debut, heure_fin, libelle, pause
            FROM creneau_horaire
            WHERE annee_id = $annee
            ORDER BY ordre
            """;
        cmd.Parameters.AddWithValue("$annee", annee);

        using var r = cmd.ExecuteReader();
        var liste = new List<CreneauHoraire>();
        while (r.Read())
        {
            liste.Add(new CreneauHoraire(
                r.GetString(0),
                r.GetString(1),
                r.GetInt32(2),
                r.GetString(3),
                r.GetString(4),
                r.GetString(5),
                r.GetInt32(6) == 1));
        }
        return liste;
    }

    private static SeanceEdtInfo LireSeanceParId(SqliteConnection c, string id)
    {
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT s.id, s.annee_id, s.classe_id, cl.libelle AS classe_libelle,
                   s.jour, s.creneau_id, s.affectation_id, s.salle,
                   af.agent_id, ag.nom, ag.prenoms,
                   af.matiere_id, m.libelle AS matiere_libelle,
                   COALESCE(m.libelle_en, '') AS matiere_libelle_en
            FROM seance_edt s
            JOIN classe cl ON cl.id = s.classe_id
            JOIN affectation af ON af.id = s.affectation_id
            JOIN agent ag ON ag.id = af.agent_id
            JOIN matiere m ON m.id = af.matiere_id
            WHERE s.id = $id
            """;
        cmd.Parameters.AddWithValue("$id", id);
        using var r = cmd.ExecuteReader();
        if (!r.Read())
            throw new InvariantException("I9", "Séance introuvable après enregistrement.");
        return LireSeance(r);
    }

    private static SeanceEdtInfo LireSeance(SqliteDataReader r)
    {
        var nom = r.GetString(r.GetOrdinal("nom"));
        var prenoms = r.GetString(r.GetOrdinal("prenoms"));
        var salleOrd = r.GetOrdinal("salle");
        return new SeanceEdtInfo(
            r.GetString(r.GetOrdinal("id")),
            r.GetString(r.GetOrdinal("annee_id")),
            r.GetString(r.GetOrdinal("classe_id")),
            r.GetString(r.GetOrdinal("classe_libelle")),
            r.GetInt32(r.GetOrdinal("jour")),
            r.GetString(r.GetOrdinal("creneau_id")),
            r.GetString(r.GetOrdinal("affectation_id")),
            r.GetString(r.GetOrdinal("agent_id")),
            string.IsNullOrWhiteSpace(prenoms) ? nom : $"{nom} {prenoms}",
            r.GetString(r.GetOrdinal("matiere_id")),
            LibelleMatiereLu(r),
            r.IsDBNull(salleOrd) ? null : r.GetString(salleOrd));
    }

    private static string LibelleMatiereLu(SqliteDataReader r)
    {
        var fr = r.GetString(r.GetOrdinal("matiere_libelle"));
        try
        {
            var i = r.GetOrdinal("matiere_libelle_en");
            var en = r.IsDBNull(i) ? "" : r.GetString(i);
            if (ContexteSession.Courant?.SousSysteme == SousSystemeScolaire.Anglophone
                && !string.IsNullOrWhiteSpace(en))
                return en;
        }
        catch (ArgumentOutOfRangeException)
        {
            // Colonne absente sur un ancien lecteur.
        }
        return fr;
    }

    private static string ObtenirAnneeEnCoursId(SqliteConnection c)
    {
        using var cmd = c.CreateCommand();
        cmd.CommandText = "SELECT id FROM annee_scolaire WHERE en_cours = 1 LIMIT 1";
        var res = cmd.ExecuteScalar();
        if (res is null || res == DBNull.Value)
            throw new InvariantException("I9", "Aucune année scolaire active configurée.");
        return (string)res;
    }
}
