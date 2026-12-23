using Microsoft.Data.Sqlite;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;

namespace NsandaGest.Data;

/// <summary>
/// Service de vie scolaire : appel / absences et sanctions disciplinaires (Lot 5).
/// Conforme aux invariants I1, I3, I5, I9, I10.
/// </summary>
public sealed class VieScolaireService : IVieScolaireService
{
    private readonly Database _db;

    public VieScolaireService(Database db)
    {
        _db = db;
    }

    private static void VerifierAutorisationGenerale(SessionUtilisateur auteur)
    {
        var role = auteur.Utilisateur.Role;
        if (role != Roles.Principal && role != Roles.Censeur && role != Roles.SurvGen)
        {
            throw new InvariantException("I9", "Action réservée au surveillant général, au censeur et au principal.");
        }
    }

    public void EnregistrerAppel(string classeId, string dateIso, IReadOnlyList<string> inscriptionIdsAbsents, SessionUtilisateur auteur)
    {
        VerifierAutorisationGenerale(auteur);

        if (string.IsNullOrWhiteSpace(classeId))
            throw new InvariantException("I9", "La classe est obligatoire pour faire l'appel.");

        if (string.IsNullOrWhiteSpace(dateIso) || !DateOnly.TryParse(dateIso, out _))
            throw new InvariantException("I9", "La date d'appel est invalide ou manquante.");

        using var c = _db.Ouvrir();

        // Vérifier existence de la classe
        using (var cmdChkClasse = c.CreateCommand())
        {
            cmdChkClasse.CommandText = "SELECT COUNT(*) FROM classe WHERE id = $classeId";
            cmdChkClasse.Parameters.AddWithValue("$classeId", classeId);
            var count = Convert.ToInt32(cmdChkClasse.ExecuteScalar());
            if (count == 0)
                throw new InvariantException("I9", "Classe introuvable.");
        }

        // I3 : Enregistrer l'appel d'un jour = une seule transaction
        using var tx = c.BeginTransaction();

        foreach (var inscriptionId in inscriptionIdsAbsents)
        {
            if (string.IsNullOrWhiteSpace(inscriptionId))
                continue;

            // Vérifier existence de l'inscription
            using var cmdChkIns = c.CreateCommand();
            cmdChkIns.Transaction = tx;
            cmdChkIns.CommandText = "SELECT COUNT(*) FROM inscription WHERE id = $insId AND classe_id = $classeId";
            cmdChkIns.Parameters.AddWithValue("$insId", inscriptionId);
            cmdChkIns.Parameters.AddWithValue("$classeId", classeId);
            var insExiste = Convert.ToInt32(cmdChkIns.ExecuteScalar()) > 0;
            if (!insExiste)
                throw new InvariantException("I5", $"Élève inscrit non trouvé dans la classe spécifiée ({inscriptionId}).");

            // Vérifier si une absence existe déjà pour ce jour
            using var cmdEx = c.CreateCommand();
            cmdEx.Transaction = tx;
            cmdEx.CommandText = "SELECT id, justifiee FROM absence WHERE inscription_id = $insId AND date_absence = $date LIMIT 1";
            cmdEx.Parameters.AddWithValue("$insId", inscriptionId);
            cmdEx.Parameters.AddWithValue("$date", dateIso);

            using var rEx = cmdEx.ExecuteReader();
            if (rEx.Read())
            {
                // La ligne existe déjà. Si déjà justifiée, ne pas l'écraser. Si non justifiée, pas de duplication.
                continue;
            }
            rEx.Close();

            // Insérer l'absence
            using var cmdIns = c.CreateCommand();
            cmdIns.Transaction = tx;
            cmdIns.CommandText = """
                INSERT INTO absence (id, inscription_id, date_absence, justifiee, motif)
                VALUES ($id, $insId, $date, 0, NULL)
                """;
            cmdIns.Parameters.AddWithValue("$id", Guid.NewGuid().ToString("N"));
            cmdIns.Parameters.AddWithValue("$insId", inscriptionId);
            cmdIns.Parameters.AddWithValue("$date", dateIso);
            cmdIns.ExecuteNonQuery();
        }

        tx.Commit();
    }

    public void JustifierAbsence(string absenceId, string motif, SessionUtilisateur auteur)
    {
        VerifierAutorisationGenerale(auteur);

        if (string.IsNullOrWhiteSpace(absenceId))
            throw new InvariantException("I9", "Identifiant d'absence manquant.");

        if (string.IsNullOrWhiteSpace(motif))
            throw new InvariantException("I9", "Le motif est obligatoire pour justifier une absence.");

        using var c = _db.Ouvrir();
        using var tx = c.BeginTransaction();

        // Vérifier existence
        using (var cmdChk = c.CreateCommand())
        {
            cmdChk.Transaction = tx;
            cmdChk.CommandText = "SELECT COUNT(*) FROM absence WHERE id = $id";
            cmdChk.Parameters.AddWithValue("$id", absenceId);
            var existe = Convert.ToInt32(cmdChk.ExecuteScalar()) > 0;
            if (!existe)
                throw new InvariantException("I9", "Absence introuvable.");
        }

        // Justifier sans supprimer (pas de DELETE métier)
        using (var cmdUpd = c.CreateCommand())
        {
            cmdUpd.Transaction = tx;
            cmdUpd.CommandText = """
                UPDATE absence
                SET justifiee = 1, motif = $motif
                WHERE id = $id
                """;
            cmdUpd.Parameters.AddWithValue("$motif", motif.Trim());
            cmdUpd.Parameters.AddWithValue("$id", absenceId);
            cmdUpd.ExecuteNonQuery();
        }

        tx.Commit();
    }

    public AbsenceInfo? ObtenirAbsence(string absenceId)
    {
        if (string.IsNullOrWhiteSpace(absenceId))
            return null;

        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT a.id, a.inscription_id, e.matricule, e.nom, e.prenoms, c.libelle AS classe_nom,
                   a.date_absence, a.justifiee, a.motif
            FROM absence a
            JOIN inscription i ON i.id = a.inscription_id
            JOIN eleve e ON e.id = i.eleve_id
            JOIN classe c ON c.id = i.classe_id
            WHERE a.id = $id
            LIMIT 1
            """;
        cmd.Parameters.AddWithValue("$id", absenceId);

        using var r = cmd.ExecuteReader();
        if (!r.Read())
            return null;

        var ordId = r.GetOrdinal("id");
        var ordInsId = r.GetOrdinal("inscription_id");
        var ordMat = r.GetOrdinal("matricule");
        var ordNom = r.GetOrdinal("nom");
        var ordPrenoms = r.GetOrdinal("prenoms");
        var ordClasse = r.GetOrdinal("classe_nom");
        var ordDate = r.GetOrdinal("date_absence");
        var ordJust = r.GetOrdinal("justifiee");
        var ordMotif = r.GetOrdinal("motif");

        var nom = r.GetString(ordNom);
        var prenoms = r.IsDBNull(ordPrenoms) ? "" : r.GetString(ordPrenoms);
        var nomComplet = string.IsNullOrWhiteSpace(prenoms) ? nom : $"{nom} {prenoms}";

        return new AbsenceInfo(
            r.GetString(ordId),
            r.GetString(ordInsId),
            r.GetString(ordMat),
            nomComplet,
            r.GetString(ordClasse),
            r.GetString(ordDate),
            r.GetInt32(ordJust) == 1,
            r.IsDBNull(ordMotif) ? null : r.GetString(ordMotif));
    }

    public IReadOnlyList<AbsenceInfo> ListerAbsences(string? classeId = null, string? dateDebutIso = null, string? dateFinIso = null)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();

        var sql = """
            SELECT a.id, a.inscription_id, e.matricule, e.nom, e.prenoms, c.libelle AS classe_nom,
                   a.date_absence, a.justifiee, a.motif
            FROM absence a
            JOIN inscription i ON i.id = a.inscription_id
            JOIN eleve e ON e.id = i.eleve_id
            JOIN classe c ON c.id = i.classe_id
            WHERE 1 = 1
            """;

        if (!string.IsNullOrWhiteSpace(classeId))
        {
            sql += " AND i.classe_id = $classeId";
            cmd.Parameters.AddWithValue("$classeId", classeId);
        }

        if (!string.IsNullOrWhiteSpace(dateDebutIso))
        {
            sql += " AND a.date_absence >= $dateDebut";
            cmd.Parameters.AddWithValue("$dateDebut", dateDebutIso);
        }

        if (!string.IsNullOrWhiteSpace(dateFinIso))
        {
            sql += " AND a.date_absence <= $dateFin";
            cmd.Parameters.AddWithValue("$dateFin", dateFinIso);
        }

        sql += " ORDER BY a.date_absence DESC, e.nom ASC, e.prenoms ASC";
        cmd.CommandText = sql;

        using var r = cmd.ExecuteReader();
        var ordId = r.GetOrdinal("id");
        var ordInsId = r.GetOrdinal("inscription_id");
        var ordMat = r.GetOrdinal("matricule");
        var ordNom = r.GetOrdinal("nom");
        var ordPrenoms = r.GetOrdinal("prenoms");
        var ordClasse = r.GetOrdinal("classe_nom");
        var ordDate = r.GetOrdinal("date_absence");
        var ordJust = r.GetOrdinal("justifiee");
        var ordMotif = r.GetOrdinal("motif");

        var liste = new List<AbsenceInfo>();
        while (r.Read())
        {
            var nom = r.GetString(ordNom);
            var prenoms = r.IsDBNull(ordPrenoms) ? "" : r.GetString(ordPrenoms);
            var nomComplet = string.IsNullOrWhiteSpace(prenoms) ? nom : $"{nom} {prenoms}";

            liste.Add(new AbsenceInfo(
                r.GetString(ordId),
                r.GetString(ordInsId),
                r.GetString(ordMat),
                nomComplet,
                r.GetString(ordClasse),
                r.GetString(ordDate),
                r.GetInt32(ordJust) == 1,
                r.IsDBNull(ordMotif) ? null : r.GetString(ordMotif)));
        }

        return liste;
    }

    public void EnregistrerSanction(string inscriptionId, string dateIso, string nature, string motif, SessionUtilisateur auteur)
    {
        if (string.IsNullOrWhiteSpace(nature))
            throw new InvariantException("I9", "La nature de la sanction est obligatoire.");

        var estLourde = NatureSanction.EstLourde(nature);
        if (estLourde)
        {
            if (auteur.Utilisateur.Role != Roles.Principal)
                throw new InvariantException("I9", "Seul le principal peut enregistrer une exclusion temporaire ou un conseil de discipline.");
        }
        else
        {
            VerifierAutorisationGenerale(auteur);
        }

        if (string.IsNullOrWhiteSpace(inscriptionId))
            throw new InvariantException("I5", "L'inscription de l'élève est obligatoire.");

        if (string.IsNullOrWhiteSpace(dateIso) || !DateOnly.TryParse(dateIso, out _))
            throw new InvariantException("I9", "La date de sanction est invalide ou manquante.");

        if (string.IsNullOrWhiteSpace(motif))
            throw new InvariantException("I9", "Le motif est obligatoire pour toute sanction.");

        using var c = _db.Ouvrir();

        // Vérifier existence de l'inscription
        using (var cmdChk = c.CreateCommand())
        {
            cmdChk.CommandText = "SELECT COUNT(*) FROM inscription WHERE id = $insId";
            cmdChk.Parameters.AddWithValue("$insId", inscriptionId);
            var existe = Convert.ToInt32(cmdChk.ExecuteScalar()) > 0;
            if (!existe)
                throw new InvariantException("I5", "Inscription d'élève introuvable.");
        }

        // I3 : Enregistrer une sanction = une transaction
        using var tx = c.BeginTransaction();
        using (var cmdIns = c.CreateCommand())
        {
            cmdIns.Transaction = tx;
            cmdIns.CommandText = """
                INSERT INTO sanction (id, inscription_id, date_sanction, nature, motif)
                VALUES ($id, $insId, $date, $nature, $motif)
                """;
            cmdIns.Parameters.AddWithValue("$id", Guid.NewGuid().ToString("N"));
            cmdIns.Parameters.AddWithValue("$insId", inscriptionId);
            cmdIns.Parameters.AddWithValue("$date", dateIso);
            cmdIns.Parameters.AddWithValue("$nature", nature);
            cmdIns.Parameters.AddWithValue("$motif", motif.Trim());
            cmdIns.ExecuteNonQuery();
        }

        tx.Commit();
    }

    public IReadOnlyList<SanctionInfo> ListerSanctions(string? classeId = null, string? dateDebutIso = null, string? dateFinIso = null)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();

        var sql = """
            SELECT s.id, s.inscription_id, e.matricule, e.nom, e.prenoms, c.libelle AS classe_nom,
                   s.date_sanction, s.nature, s.motif
            FROM sanction s
            JOIN inscription i ON i.id = s.inscription_id
            JOIN eleve e ON e.id = i.eleve_id
            JOIN classe c ON c.id = i.classe_id
            WHERE 1 = 1
            """;

        if (!string.IsNullOrWhiteSpace(classeId))
        {
            sql += " AND i.classe_id = $classeId";
            cmd.Parameters.AddWithValue("$classeId", classeId);
        }

        if (!string.IsNullOrWhiteSpace(dateDebutIso))
        {
            sql += " AND s.date_sanction >= $dateDebut";
            cmd.Parameters.AddWithValue("$dateDebut", dateDebutIso);
        }

        if (!string.IsNullOrWhiteSpace(dateFinIso))
        {
            sql += " AND s.date_sanction <= $dateFin";
            cmd.Parameters.AddWithValue("$dateFin", dateFinIso);
        }

        sql += " ORDER BY s.date_sanction DESC, e.nom ASC, e.prenoms ASC";
        cmd.CommandText = sql;

        using var r = cmd.ExecuteReader();
        var ordId = r.GetOrdinal("id");
        var ordInsId = r.GetOrdinal("inscription_id");
        var ordMat = r.GetOrdinal("matricule");
        var ordNom = r.GetOrdinal("nom");
        var ordPrenoms = r.GetOrdinal("prenoms");
        var ordClasse = r.GetOrdinal("classe_nom");
        var ordDate = r.GetOrdinal("date_sanction");
        var ordNature = r.GetOrdinal("nature");
        var ordMotif = r.GetOrdinal("motif");

        var liste = new List<SanctionInfo>();
        while (r.Read())
        {
            var nom = r.GetString(ordNom);
            var prenoms = r.IsDBNull(ordPrenoms) ? "" : r.GetString(ordPrenoms);
            var nomComplet = string.IsNullOrWhiteSpace(prenoms) ? nom : $"{nom} {prenoms}";
            var natureCode = r.GetString(ordNature);

            liste.Add(new SanctionInfo(
                r.GetString(ordId),
                r.GetString(ordInsId),
                r.GetString(ordMat),
                nomComplet,
                r.GetString(ordClasse),
                r.GetString(ordDate),
                natureCode,
                NatureSanction.ObtenirLibelle(natureCode),
                r.GetString(ordMotif)));
        }

        return liste;
    }
}
