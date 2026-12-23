using Microsoft.Data.Sqlite;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;

namespace NsandaGest.Data;

public sealed class ParametrageService : IParametrageService
{
    private readonly Database _db;

    public ParametrageService(Database db) => _db = db;

    public IReadOnlyList<PosteFraisInfo> ListerPostes()
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT id, code, libelle, montant, echeance
            FROM poste_frais
            ORDER BY CASE code WHEN 'INSCRIPTION' THEN 1 WHEN 'APEE' THEN 2 WHEN 'PENSION' THEN 3 ELSE 4 END, libelle
            """;
        using var r = cmd.ExecuteReader();
        var liste = new List<PosteFraisInfo>();
        while (r.Read())
        {
            liste.Add(new PosteFraisInfo(
                r.GetString(0), r.GetString(1), r.GetString(2), r.GetInt32(3), r.GetString(4)));
        }
        return liste;
    }

    public PosteFraisInfo EnregistrerPoste(PosteFraisInfo poste)
    {
        Invariants.TarifPositif(poste.Montant);
        if (string.IsNullOrWhiteSpace(poste.Libelle))
            throw new InvariantException("I9", "Le libellé du poste de frais est obligatoire.");
        var code = (poste.Code ?? string.Empty).Trim().ToUpperInvariant().Replace(' ', '_');
        if (string.IsNullOrWhiteSpace(code))
            throw new InvariantException("I9", "Le code du poste de frais est obligatoire (ex. PENSION, TENUE).");
        var echeance = string.IsNullOrWhiteSpace(poste.Echeance)
            ? DateTime.Today.ToString("yyyy-MM-dd")
            : poste.Echeance.Trim();
        var libelle = poste.Libelle.Trim();
        var id = string.IsNullOrWhiteSpace(poste.Id) ? "PF" + Guid.NewGuid().ToString("N")[..10] : poste.Id;

        using var c = _db.Ouvrir();
        using var tx = c.BeginTransaction();

        using (var cmd = c.CreateCommand())
        {
            cmd.Transaction = tx;
            cmd.CommandText = """
                INSERT INTO poste_frais (id, code, libelle, montant, echeance)
                VALUES ($id, $code, $lib, $mt, $ech)
                ON CONFLICT(id) DO UPDATE SET
                    libelle = excluded.libelle,
                    montant = excluded.montant,
                    echeance = excluded.echeance
                """;
            cmd.Parameters.AddWithValue("$id", id);
            cmd.Parameters.AddWithValue("$code", code);
            cmd.Parameters.AddWithValue("$lib", libelle);
            cmd.Parameters.AddWithValue("$mt", poste.Montant);
            cmd.Parameters.AddWithValue("$ech", echeance);
            try
            {
                cmd.ExecuteNonQuery();
            }
            catch (SqliteException ex) when (ex.SqliteErrorCode == 19)
            {
                throw new InvariantException("I9", $"Un poste de frais porte déjà le code {code}.");
            }
        }

        AjouterEcheancierManquant(c, tx, id);
        tx.Commit();
        return new PosteFraisInfo(id, code, libelle, poste.Montant, echeance);
    }

    public IReadOnlyList<TarifClasseInfo> ListerTarifs(string? classeId = null)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT cl.id, cl.libelle, p.id, p.code, p.libelle, COALESCE(t.montant, p.montant)
            FROM classe cl
            CROSS JOIN poste_frais p
            LEFT JOIN tarif_classe t ON t.classe_id = cl.id AND t.poste_frais_id = p.id
            WHERE p.code NOT LIKE 'TRANSPORT%'
              AND ($classe IS NULL OR cl.id = $classe)
            ORDER BY cl.ordre_affichage, cl.libelle,
                     CASE p.code WHEN 'INSCRIPTION' THEN 1 WHEN 'APEE' THEN 2 WHEN 'PENSION' THEN 3 ELSE 4 END
            """;
        cmd.Parameters.AddWithValue("$classe", (object?)classeId ?? DBNull.Value);
        using var r = cmd.ExecuteReader();
        var liste = new List<TarifClasseInfo>();
        while (r.Read())
        {
            liste.Add(new TarifClasseInfo(
                r.GetString(0), r.GetString(1), r.GetString(2),
                r.GetString(3), r.GetString(4), r.GetInt32(5)));
        }
        return liste;
    }

    public void EnregistrerTarif(string classeId, string posteId, int montant)
    {
        if (string.IsNullOrWhiteSpace(classeId) || string.IsNullOrWhiteSpace(posteId))
            throw new InvariantException("I9", "Classe et poste de frais sont obligatoires.");
        Invariants.TarifPositif(montant);

        using var c = _db.Ouvrir();
        using var tx = c.BeginTransaction();
        using (var cmd = c.CreateCommand())
        {
            cmd.Transaction = tx;
            cmd.CommandText = """
                INSERT INTO tarif_classe (classe_id, poste_frais_id, montant)
                VALUES ($cl, $pf, $mt)
                ON CONFLICT(classe_id, poste_frais_id) DO UPDATE SET montant = excluded.montant
                """;
            cmd.Parameters.AddWithValue("$cl", classeId);
            cmd.Parameters.AddWithValue("$pf", posteId);
            cmd.Parameters.AddWithValue("$mt", montant);
            cmd.ExecuteNonQuery();
        }

        using (var maj = c.CreateCommand())
        {
            maj.Transaction = tx;
            maj.CommandText = """
                UPDATE echeancier
                SET montant_du = CASE WHEN montant_regle > $mt THEN montant_regle ELSE $mt END
                WHERE poste_frais_id = $pf
                  AND inscription_id IN (SELECT id FROM inscription WHERE classe_id = $cl)
                """;
            maj.Parameters.AddWithValue("$mt", montant);
            maj.Parameters.AddWithValue("$pf", posteId);
            maj.Parameters.AddWithValue("$cl", classeId);
            maj.ExecuteNonQuery();
        }

        AjouterEcheancierManquant(c, tx, posteId, classeId);
        tx.Commit();
    }

    public ClasseInfo CreerClasse(string niveau, string libelle, string cycle, string sousSysteme, string filiere)
    {
        if (string.IsNullOrWhiteSpace(libelle))
            throw new InvariantException("I9", "Le libellé de la classe est obligatoire.");
        if (string.IsNullOrWhiteSpace(niveau))
            throw new InvariantException("I9", "Le niveau de la classe est obligatoire (ex. 6EME, CE1, FORM1).");
        cycle = string.IsNullOrWhiteSpace(cycle) ? CycleScolaire.College : cycle.Trim().ToUpperInvariant();
        sousSysteme = string.IsNullOrWhiteSpace(sousSysteme) ? SousSystemeScolaire.Francophone : sousSysteme.Trim().ToUpperInvariant();
        filiere = string.IsNullOrWhiteSpace(filiere) ? FiliereScolaire.Generale : filiere.Trim().ToUpperInvariant();
        if (!CycleScolaire.Tous.Contains(cycle))
            throw new InvariantException("I9", "Cycle inconnu. Choisir maternelle, primaire ou collège.");
        if (!SousSystemeScolaire.Tous.Contains(sousSysteme))
            throw new InvariantException("I9", "Sous-système inconnu. Choisir francophone ou anglophone.");
        if (filiere is not (FiliereScolaire.Generale or FiliereScolaire.Technique))
            throw new InvariantException("I9", "Filière inconnue. Choisir général ou technique.");

        using var c = _db.Ouvrir();
        using var tx = c.BeginTransaction();
        var anneeId = LireAnneeEnCours(c, tx);
        using (var doublon = c.CreateCommand())
        {
            doublon.Transaction = tx;
            doublon.CommandText = """
                SELECT COUNT(*) FROM classe
                WHERE annee_id = $annee AND UPPER(TRIM(libelle)) = UPPER(TRIM($lib))
                """;
            doublon.Parameters.AddWithValue("$annee", anneeId);
            doublon.Parameters.AddWithValue("$lib", libelle.Trim());
            if (Convert.ToInt32(doublon.ExecuteScalar()) > 0)
                throw new InvariantException("I9", $"La classe « {libelle.Trim()} » existe déjà pour cette année.");
        }

        var ordre = 0;
        using (var cmdOrdre = c.CreateCommand())
        {
            cmdOrdre.Transaction = tx;
            cmdOrdre.CommandText = "SELECT COALESCE(MAX(ordre_affichage), 0) + 1 FROM classe WHERE annee_id = $annee";
            cmdOrdre.Parameters.AddWithValue("$annee", anneeId);
            ordre = Convert.ToInt32(cmdOrdre.ExecuteScalar());
        }

        var id = "CLS" + Guid.NewGuid().ToString("N")[..10].ToUpperInvariant();
        using (var ins = c.CreateCommand())
        {
            ins.Transaction = tx;
            ins.CommandText = """
                INSERT INTO classe (id, annee_id, niveau, libelle, cycle, sous_systeme, ordre_affichage, filiere)
                VALUES ($id, $annee, $niv, $lib, $cycle, $ss, $ordre, $fil)
                """;
            ins.Parameters.AddWithValue("$id", id);
            ins.Parameters.AddWithValue("$annee", anneeId);
            ins.Parameters.AddWithValue("$niv", niveau.Trim().ToUpperInvariant());
            ins.Parameters.AddWithValue("$lib", libelle.Trim());
            ins.Parameters.AddWithValue("$cycle", cycle);
            ins.Parameters.AddWithValue("$ss", sousSysteme);
            ins.Parameters.AddWithValue("$ordre", ordre);
            ins.Parameters.AddWithValue("$fil", filiere);
            ins.ExecuteNonQuery();
        }

        tx.Commit();
        return new ClasseInfo(id, niveau.Trim().ToUpperInvariant(), libelle.Trim(), cycle, sousSysteme, ordre, filiere);
    }

    public IReadOnlyList<MatiereInfo> ListerMatieres()
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT id, code, libelle, domaine, coefficient,
                   COALESCE(libelle_en, ''), COALESCE(filiere, 'COMMUN'), COALESCE(cycle, 'COLLEGE')
            FROM matiere
            ORDER BY cycle, filiere, libelle
            """;
        using var r = cmd.ExecuteReader();
        var liste = new List<MatiereInfo>();
        while (r.Read())
        {
            liste.Add(new MatiereInfo(
                r.GetString(0), r.GetString(1), r.GetString(2), r.GetString(3), r.GetInt32(4),
                r.GetString(5), r.GetString(6), r.GetString(7)));
        }
        return liste;
    }

    public MatiereInfo EnregistrerMatiere(MatiereInfo matiere)
    {
        if (string.IsNullOrWhiteSpace(matiere.Libelle))
            throw new InvariantException("I9", "Le nom de la matière est obligatoire.");
        var code = (matiere.Code ?? string.Empty).Trim().ToUpperInvariant().Replace(' ', '_');
        if (string.IsNullOrWhiteSpace(code))
            throw new InvariantException("I9", "Le code de la matière est obligatoire (ex. MATH, TECH).");
        var cycle = string.IsNullOrWhiteSpace(matiere.Cycle) ? CycleScolaire.Commun : matiere.Cycle.Trim().ToUpperInvariant();
        var filiere = string.IsNullOrWhiteSpace(matiere.Filiere) ? FiliereScolaire.Commun : matiere.Filiere.Trim().ToUpperInvariant();
        if (cycle is not (CycleScolaire.Maternelle or CycleScolaire.Primaire or CycleScolaire.College or CycleScolaire.Commun))
            throw new InvariantException("I9", "Cycle de matière inconnu.");
        if (filiere is not (FiliereScolaire.Generale or FiliereScolaire.Technique or FiliereScolaire.Commun))
            throw new InvariantException("I9", "Filière de matière inconnue.");
        var coeff = matiere.Coefficient <= 0 ? 1 : matiere.Coefficient;
        var id = string.IsNullOrWhiteSpace(matiere.Id) ? "M" + Guid.NewGuid().ToString("N")[..10].ToUpperInvariant() : matiere.Id;
        var domaine = string.IsNullOrWhiteSpace(matiere.Domaine) ? "General" : matiere.Domaine.Trim();
        var libelleEn = string.IsNullOrWhiteSpace(matiere.LibelleEn) ? matiere.Libelle.Trim() : matiere.LibelleEn.Trim();

        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            INSERT INTO matiere (id, code, libelle, domaine, coefficient, libelle_en, filiere, cycle)
            VALUES ($id, $code, $lib, $dom, $coef, $en, $fil, $cycle)
            ON CONFLICT(id) DO UPDATE SET
                libelle = excluded.libelle,
                libelle_en = excluded.libelle_en,
                domaine = excluded.domaine,
                coefficient = excluded.coefficient,
                filiere = excluded.filiere,
                cycle = excluded.cycle
            """;
        cmd.Parameters.AddWithValue("$id", id);
        cmd.Parameters.AddWithValue("$code", code);
        cmd.Parameters.AddWithValue("$lib", matiere.Libelle.Trim());
        cmd.Parameters.AddWithValue("$dom", domaine);
        cmd.Parameters.AddWithValue("$coef", coeff);
        cmd.Parameters.AddWithValue("$en", libelleEn);
        cmd.Parameters.AddWithValue("$fil", filiere);
        cmd.Parameters.AddWithValue("$cycle", cycle);
        try
        {
            cmd.ExecuteNonQuery();
        }
        catch (SqliteException ex) when (ex.SqliteErrorCode == 19)
        {
            throw new InvariantException("I9", $"Une matière porte déjà le code {code}.");
        }

        return new MatiereInfo(id, code, matiere.Libelle.Trim(), domaine, coeff, libelleEn, filiere, cycle);
    }

    private static void AjouterEcheancierManquant(
        SqliteConnection c, SqliteTransaction tx, string posteId, string? classeId = null)
    {
        using var cmd = c.CreateCommand();
        cmd.Transaction = tx;
        cmd.CommandText = """
            INSERT INTO echeancier (id, inscription_id, poste_frais_id, montant_du, montant_regle)
            SELECT lower(hex(randomblob(16))), i.id, $poste,
                   COALESCE(t.montant, p.montant), 0
            FROM inscription i
            JOIN poste_frais p ON p.id = $poste
            LEFT JOIN tarif_classe t ON t.classe_id = i.classe_id AND t.poste_frais_id = p.id
            WHERE ($classe IS NULL OR i.classe_id = $classe)
              AND p.code NOT LIKE 'TRANSPORT%'
              AND NOT EXISTS (
                  SELECT 1 FROM echeancier e
                  WHERE e.inscription_id = i.id AND e.poste_frais_id = $poste)
            """;
        cmd.Parameters.AddWithValue("$poste", posteId);
        cmd.Parameters.AddWithValue("$classe", (object?)classeId ?? DBNull.Value);
        cmd.ExecuteNonQuery();
    }

    private static string LireAnneeEnCours(SqliteConnection c, SqliteTransaction tx)
    {
        using var cmd = c.CreateCommand();
        cmd.Transaction = tx;
        cmd.CommandText = "SELECT id FROM annee_scolaire WHERE en_cours = 1 LIMIT 1";
        return cmd.ExecuteScalar()?.ToString()
            ?? throw new InvariantException("I9", "Aucune année scolaire en cours.");
    }
}
