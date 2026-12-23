using Microsoft.Data.Sqlite;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;

namespace NsandaGest.Data;

public sealed class TransportService : ITransportService
{
    private readonly Database _db;

    public TransportService(Database db) => _db = db;

    public IReadOnlyList<CircuitTransport> ListerCircuits()
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT id, code, libelle_fr, libelle_en, vehicule, chauffeur, telephone_chauffeur
            FROM transport_circuit
            ORDER BY code
            """;
        using var r = cmd.ExecuteReader();
        var liste = new List<CircuitTransport>();
        while (r.Read())
        {
            liste.Add(new CircuitTransport(
                r.GetString(0), r.GetString(1), r.GetString(2), r.GetString(3),
                r.IsDBNull(4) ? null : r.GetString(4),
                r.IsDBNull(5) ? null : r.GetString(5),
                r.IsDBNull(6) ? null : r.GetString(6)));
        }
        return liste;
    }

    public IReadOnlyList<ArretTransport> ListerArrets(string circuitId)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT id, circuit_id, ordre, libelle_fr, libelle_en, heure_aller, heure_retour
            FROM transport_arret
            WHERE circuit_id = $c
            ORDER BY ordre
            """;
        cmd.Parameters.AddWithValue("$c", circuitId);
        using var r = cmd.ExecuteReader();
        var liste = new List<ArretTransport>();
        while (r.Read())
        {
            liste.Add(new ArretTransport(
                r.GetString(0), r.GetString(1), r.GetInt32(2),
                r.GetString(3), r.GetString(4), r.GetString(5), r.GetString(6)));
        }
        return liste;
    }

    public IReadOnlyList<InscriptionTransportInfo> ListerInscrits(string? circuitId = null)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT ti.id, ti.inscription_id,
                   e.nom || ' ' || e.prenoms,
                   cl.libelle,
                   ti.circuit_id,
                   tc.libelle_fr,
                   ti.arret_id,
                   ta.libelle_fr,
                   ta.heure_aller, ta.heure_retour,
                   ti.actif,
                   COALESCE((
                       SELECT SUM(ech.montant_du) FROM echeancier ech
                       JOIN poste_frais pf ON pf.id = ech.poste_frais_id
                       WHERE ech.inscription_id = ti.inscription_id AND pf.code LIKE 'TRANSPORT%'), 0),
                   COALESCE((
                       SELECT SUM(ech.montant_regle) FROM echeancier ech
                       JOIN poste_frais pf ON pf.id = ech.poste_frais_id
                       WHERE ech.inscription_id = ti.inscription_id AND pf.code LIKE 'TRANSPORT%'), 0)
            FROM transport_inscription ti
            JOIN inscription i ON i.id = ti.inscription_id
            JOIN eleve e ON e.id = i.eleve_id
            JOIN classe cl ON cl.id = i.classe_id
            JOIN transport_circuit tc ON tc.id = ti.circuit_id
            JOIN transport_arret ta ON ta.id = ti.arret_id
            WHERE ti.actif = 1
              AND ($circuit IS NULL OR ti.circuit_id = $circuit)
            ORDER BY e.nom, e.prenoms
            """;
        cmd.Parameters.AddWithValue("$circuit", string.IsNullOrWhiteSpace(circuitId) ? DBNull.Value : circuitId);
        using var r = cmd.ExecuteReader();
        var liste = new List<InscriptionTransportInfo>();
        while (r.Read())
        {
            liste.Add(new InscriptionTransportInfo(
                r.GetString(0), r.GetString(1), r.GetString(2).Trim(), r.GetString(3),
                r.GetString(4), r.GetString(5), r.GetString(6), r.GetString(7),
                r.GetString(8), r.GetString(9), r.GetInt32(10) == 1,
                r.GetInt32(11), r.GetInt32(12)));
        }
        return liste;
    }

    public (int Mensuel, int Trimestre, int Annuel) ObtenirTarif()
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT COALESCE(SUM(montant), 0), COUNT(*)
            FROM poste_frais
            WHERE code LIKE 'TRANSPORT%'
            """;
        using var r = cmd.ExecuteReader();
        if (!r.Read())
            return (TarifsTransport.Mensuel, TarifsTransport.Trimestre, TarifsTransport.Annuel);
        var annuel = r.GetInt32(0);
        var n = r.GetInt32(1);
        if (annuel <= 0 || n <= 0)
            return (TarifsTransport.Mensuel, TarifsTransport.Trimestre, TarifsTransport.Annuel);
        var trimestre = annuel / n;
        return (trimestre / TarifsTransport.MoisParTrimestre, trimestre, annuel);
    }

    public void InscrireEleve(string inscriptionId, string circuitId, string arretId)
    {
        if (string.IsNullOrWhiteSpace(inscriptionId) || string.IsNullOrWhiteSpace(circuitId) || string.IsNullOrWhiteSpace(arretId))
            throw new InvariantException("I9", "Élève, circuit et arrêt sont obligatoires.");

        using var c = _db.Ouvrir();
        using var tx = c.BeginTransaction();

        using (var verif = c.CreateCommand())
        {
            verif.Transaction = tx;
            verif.CommandText = "SELECT COUNT(*) FROM inscription WHERE id = $id";
            verif.Parameters.AddWithValue("$id", inscriptionId);
            if (Convert.ToInt32(verif.ExecuteScalar()) == 0)
                throw new InvariantException("I9", "Inscription introuvable.");
        }

        using (var verif = c.CreateCommand())
        {
            verif.Transaction = tx;
            verif.CommandText = "SELECT COUNT(*) FROM transport_arret WHERE id = $a AND circuit_id = $c";
            verif.Parameters.AddWithValue("$a", arretId);
            verif.Parameters.AddWithValue("$c", circuitId);
            if (Convert.ToInt32(verif.ExecuteScalar()) == 0)
                throw new InvariantException("I9", "Cet arrêt n'appartient pas au circuit choisi.");
        }

        using (var existant = c.CreateCommand())
        {
            existant.Transaction = tx;
            existant.CommandText = "SELECT id FROM transport_inscription WHERE inscription_id = $i";
            existant.Parameters.AddWithValue("$i", inscriptionId);
            var idExistant = existant.ExecuteScalar()?.ToString();
            if (!string.IsNullOrWhiteSpace(idExistant))
            {
                using var maj = c.CreateCommand();
                maj.Transaction = tx;
                maj.CommandText = """
                    UPDATE transport_inscription
                    SET circuit_id = $c, arret_id = $a, actif = 1
                    WHERE id = $id
                    """;
                maj.Parameters.AddWithValue("$c", circuitId);
                maj.Parameters.AddWithValue("$a", arretId);
                maj.Parameters.AddWithValue("$id", idExistant);
                maj.ExecuteNonQuery();
                AssurerEcheancierTransport(c, tx, inscriptionId);
                tx.Commit();
                return;
            }
        }

        using (var ins = c.CreateCommand())
        {
            ins.Transaction = tx;
            ins.CommandText = """
                INSERT INTO transport_inscription (id, inscription_id, circuit_id, arret_id, actif)
                VALUES ($id, $insc, $c, $a, 1)
                """;
            ins.Parameters.AddWithValue("$id", Guid.NewGuid().ToString("N"));
            ins.Parameters.AddWithValue("$insc", inscriptionId);
            ins.Parameters.AddWithValue("$c", circuitId);
            ins.Parameters.AddWithValue("$a", arretId);
            ins.ExecuteNonQuery();
        }

        AssurerEcheancierTransport(c, tx, inscriptionId);
        tx.Commit();
    }

    public void RetirerEleve(string transportInscriptionId)
    {
        using var c = _db.Ouvrir();
        using var tx = c.BeginTransaction();
        string? inscriptionId = null;
        using (var lire = c.CreateCommand())
        {
            lire.Transaction = tx;
            lire.CommandText = "SELECT inscription_id FROM transport_inscription WHERE id = $id";
            lire.Parameters.AddWithValue("$id", transportInscriptionId);
            inscriptionId = lire.ExecuteScalar()?.ToString();
        }

        using (var cmd = c.CreateCommand())
        {
            cmd.Transaction = tx;
            cmd.CommandText = "UPDATE transport_inscription SET actif = 0 WHERE id = $id";
            cmd.Parameters.AddWithValue("$id", transportInscriptionId);
            cmd.ExecuteNonQuery();
        }

        if (!string.IsNullOrWhiteSpace(inscriptionId))
        {
            using var solde = c.CreateCommand();
            solde.Transaction = tx;
            solde.CommandText = """
                UPDATE echeancier
                SET montant_du = montant_regle
                WHERE inscription_id = $ins
                  AND poste_frais_id IN (SELECT id FROM poste_frais WHERE code LIKE 'TRANSPORT%')
                  AND montant_du > montant_regle
                """;
            solde.Parameters.AddWithValue("$ins", inscriptionId);
            solde.ExecuteNonQuery();
        }

        tx.Commit();
    }

    private static void AssurerEcheancierTransport(SqliteConnection c, SqliteTransaction tx, string inscriptionId)
    {
        using (var insert = c.CreateCommand())
        {
            insert.Transaction = tx;
            insert.CommandText = """
                INSERT INTO echeancier (id, inscription_id, poste_frais_id, montant_du, montant_regle)
                SELECT lower(hex(randomblob(16))), $ins, p.id, p.montant, 0
                FROM poste_frais p
                WHERE p.code LIKE 'TRANSPORT%'
                  AND NOT EXISTS (
                      SELECT 1 FROM echeancier e
                      WHERE e.inscription_id = $ins AND e.poste_frais_id = p.id)
                """;
            insert.Parameters.AddWithValue("$ins", inscriptionId);
            insert.ExecuteNonQuery();
        }

        using (var maj = c.CreateCommand())
        {
            maj.Transaction = tx;
            maj.CommandText = """
                UPDATE echeancier
                SET montant_du = MAX(montant_regle, (
                    SELECT p.montant FROM poste_frais p WHERE p.id = echeancier.poste_frais_id))
                WHERE inscription_id = $ins
                  AND poste_frais_id IN (SELECT id FROM poste_frais WHERE code LIKE 'TRANSPORT%')
                """;
            maj.Parameters.AddWithValue("$ins", inscriptionId);
            maj.ExecuteNonQuery();
        }
    }

    public PointageTransportInfo Pointer(
        string transportInscriptionId,
        string dateIso,
        string statut,
        SessionUtilisateur auteur,
        string? commentaire = null)
    {
        if (!StatutTransport.Tous.Contains(statut))
            throw new InvariantException("I9", "Statut de transport inconnu.");

        var date = string.IsNullOrWhiteSpace(dateIso) ? DateTime.Today.ToString("yyyy-MM-dd") : dateIso;
        var heure = DateTime.Now.ToString("HH:mm");

        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            INSERT INTO transport_pointage (id, transport_inscription_id, date_iso, statut, heure, commentaire, cree_par)
            VALUES ($id, $ti, $d, $s, $h, $com, $par)
            ON CONFLICT (transport_inscription_id, date_iso, statut) DO UPDATE SET
                heure = excluded.heure,
                commentaire = excluded.commentaire,
                cree_par = excluded.cree_par
            """;
        var id = Guid.NewGuid().ToString("N");
        cmd.Parameters.AddWithValue("$id", id);
        cmd.Parameters.AddWithValue("$ti", transportInscriptionId);
        cmd.Parameters.AddWithValue("$d", date);
        cmd.Parameters.AddWithValue("$s", statut);
        cmd.Parameters.AddWithValue("$h", heure);
        cmd.Parameters.AddWithValue("$com", string.IsNullOrWhiteSpace(commentaire) ? DBNull.Value : commentaire);
        cmd.Parameters.AddWithValue("$par", auteur.Utilisateur.NomComplet);
        cmd.ExecuteNonQuery();

        return new PointageTransportInfo(id, date, statut, heure, commentaire);
    }

    public SuiviTransportEnfant ObtenirSuivi(string inscriptionId, string? dateIso = null, string langue = "fr")
    {
        var date = string.IsNullOrWhiteSpace(dateIso) ? DateTime.Today.ToString("yyyy-MM-dd") : dateIso;
        using var c = _db.Ouvrir();

        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT ti.id, tc.libelle_fr, tc.libelle_en, ta.libelle_fr, ta.libelle_en,
                   ta.heure_aller, ta.heure_retour, tc.vehicule, tc.chauffeur, tc.telephone_chauffeur
            FROM transport_inscription ti
            JOIN transport_circuit tc ON tc.id = ti.circuit_id
            JOIN transport_arret ta ON ta.id = ti.arret_id
            WHERE ti.inscription_id = $i AND ti.actif = 1
            LIMIT 1
            """;
        cmd.Parameters.AddWithValue("$i", inscriptionId);
        using var r = cmd.ExecuteReader();
        if (!r.Read())
            return SuiviTransportEnfant.Vide;

        var transportId = r.GetString(0);
        var circuit = langue == "en" ? r.GetString(2) : r.GetString(1);
        var arret = langue == "en" ? r.GetString(4) : r.GetString(3);
        var aller = r.GetString(5);
        var retour = r.GetString(6);
        var vehicule = r.IsDBNull(7) ? null : r.GetString(7);
        var chauffeur = r.IsDBNull(8) ? null : r.GetString(8);
        var tel = r.IsDBNull(9) ? null : r.GetString(9);
        r.Close();

        var historique = ListerPointages(c, transportId);
        var duJour = historique.Where(p => p.DateIso == date).OrderByDescending(p => p.Heure).FirstOrDefault();

        return new SuiviTransportEnfant(
            true, circuit, arret, aller, retour, vehicule, chauffeur, tel,
            duJour?.Statut ?? string.Empty,
            duJour?.Heure,
            historique.Take(14).ToList());
    }

    public void AssurerInscriptionDemonstration()
    {
        using var c = _db.Ouvrir();
        using (var check = c.CreateCommand())
        {
            check.CommandText = "SELECT COUNT(*) FROM transport_inscription WHERE actif = 1";
            if (Convert.ToInt32(check.ExecuteScalar()) > 0)
                return;
        }

        string? inscriptionId = null;
        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = """
                SELECT i.id
                FROM inscription i
                JOIN lien_parent_eleve l ON l.eleve_id = i.eleve_id
                LIMIT 1
                """;
            inscriptionId = cmd.ExecuteScalar()?.ToString();
        }

        if (string.IsNullOrWhiteSpace(inscriptionId))
        {
            using var cmd = c.CreateCommand();
            cmd.CommandText = "SELECT id FROM inscription LIMIT 1";
            inscriptionId = cmd.ExecuteScalar()?.ToString();
        }

        if (string.IsNullOrWhiteSpace(inscriptionId))
            return;

        using (var ins = c.CreateCommand())
        {
            ins.CommandText = """
                INSERT OR IGNORE INTO transport_inscription (id, inscription_id, circuit_id, arret_id, actif)
                VALUES ($id, $insc, 'CIR-MAGBA', 'ARR-MARCHE', 1)
                """;
            ins.Parameters.AddWithValue("$id", "TINSD1");
            ins.Parameters.AddWithValue("$insc", inscriptionId);
            ins.ExecuteNonQuery();
        }

        using (var ech = c.CreateCommand())
        {
            ech.CommandText = """
                INSERT INTO echeancier (id, inscription_id, poste_frais_id, montant_du, montant_regle)
                SELECT lower(hex(randomblob(16))), $ins, p.id, p.montant, 0
                FROM poste_frais p
                WHERE p.code LIKE 'TRANSPORT%'
                  AND NOT EXISTS (
                      SELECT 1 FROM echeancier e
                      WHERE e.inscription_id = $ins AND e.poste_frais_id = p.id)
                """;
            ech.Parameters.AddWithValue("$ins", inscriptionId);
            ech.ExecuteNonQuery();
        }

        using (var pt = c.CreateCommand())
        {
            pt.CommandText = """
                INSERT OR IGNORE INTO transport_pointage
                    (id, transport_inscription_id, date_iso, statut, heure, commentaire, cree_par)
                VALUES ('TPTD1', 'TINSD1', $d, 'EMBARQUE', $h, NULL, 'Démonstration')
                """;
            pt.Parameters.AddWithValue("$d", DateTime.Today.ToString("yyyy-MM-dd"));
            pt.Parameters.AddWithValue("$h", DateTime.Now.ToString("HH:mm"));
            pt.ExecuteNonQuery();
        }
    }

    private static IReadOnlyList<PointageTransportInfo> ListerPointages(SqliteConnection c, string transportInscriptionId)
    {
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT id, date_iso, statut, heure, commentaire
            FROM transport_pointage
            WHERE transport_inscription_id = $id
            ORDER BY date_iso DESC, heure DESC
            LIMIT 20
            """;
        cmd.Parameters.AddWithValue("$id", transportInscriptionId);
        using var r = cmd.ExecuteReader();
        var liste = new List<PointageTransportInfo>();
        while (r.Read())
        {
            liste.Add(new PointageTransportInfo(
                r.GetString(0), r.GetString(1), r.GetString(2),
                r.IsDBNull(3) ? null : r.GetString(3),
                r.IsDBNull(4) ? null : r.GetString(4)));
        }
        return liste;
    }
}
