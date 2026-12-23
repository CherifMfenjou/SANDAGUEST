using System.Globalization;
using Microsoft.Data.Sqlite;
using NsandaGest.Core.Calculs;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;

namespace NsandaGest.Data;

public sealed class CaisseService : ICaisseService
{
    private readonly Database _db;
    private readonly IImpressionService _impression;

    public CaisseService(Database db, IImpressionService impression)
    {
        _db = db;
        _impression = impression;
    }

    public EcritureCaisse Encaisser(
        string inscriptionId,
        int montant,
        string mode,
        string? nomPayeur,
        SessionUtilisateur caissier)
    {
        if (!AccesMetier.Finances(caissier.Utilisateur.Role))
            throw new InvariantException("I8", "Seuls le promoteur, le principal, le directeur et l'économe peuvent encaisser.");

        if (string.IsNullOrWhiteSpace(inscriptionId))
            throw new InvariantException("I9", "Veuillez sélectionner un élève.");

        var modeNormalise = NormaliserMode(mode);

        using var c = _db.Ouvrir();
        using var tx = c.BeginTransaction();

        // 1. Année scolaire de l'inscription
        string anneeCode;
        string dateDebut;
        using (var cmdAnnee = c.CreateCommand())
        {
            cmdAnnee.Transaction = tx;
            cmdAnnee.CommandText = """
                SELECT a.code, a.date_debut
                FROM inscription i
                JOIN annee_scolaire a ON a.id = i.annee_id
                WHERE i.id = $insId
                LIMIT 1
                """;
            cmdAnnee.Parameters.AddWithValue("$insId", inscriptionId);
            using var rAnnee = cmdAnnee.ExecuteReader();
            if (!rAnnee.Read())
                throw new InvariantException("I9", "Inscription introuvable.");
            anneeCode = rAnnee.GetString(0);
            dateDebut = rAnnee.GetString(1);
        }

        var anneeCourte = ExtraireAnneeCourte(anneeCode, dateDebut);

        // 2. Échéancier dans l'ordre INSCRIPTION -> APEE -> PENSION
        var lignes = LireEcheancier(c, tx, inscriptionId);
        var soldeRestant = lignes.Sum(l => Math.Max(0, l.Solde));
        Invariants.VersementDansLeSolde(montant, soldeRestant);
        var imputations = Finance.Imputer(montant, lignes);
        if (imputations.Sum(i => i.Montant) != montant)
            throw new InvariantException("I2", "Le versement ne peut pas dépasser le reste à payer.");

        // 3. Numéro de pièce séquentiel sans trou pour l'année courante
        var ordre = ProchainOrdre(c, tx, anneeCourte);
        var numeroPiece = Finance.NumeroRecu(anneeCourte, ordre);

        var id = Guid.NewGuid().ToString("N");
        var dateOperation = DateTime.Now.ToString("yyyy-MM-dd");

        using (var ins = c.CreateCommand())
        {
            ins.Transaction = tx;
            ins.CommandText = """
                INSERT INTO ecriture_caisse
                    (id, numero_piece, type_ecriture, montant, inscription_id, mode_reglement, nom_payeur, date_operation, motif, cree_par)
                VALUES ($id, $num, 'ENCAISSEMENT', $mt, $ins, $mode, $payeur, $date, NULL, $auteur)
                """;
            ins.Parameters.AddWithValue("$id", id);
            ins.Parameters.AddWithValue("$num", numeroPiece);
            ins.Parameters.AddWithValue("$mt", montant);
            ins.Parameters.AddWithValue("$ins", inscriptionId);
            ins.Parameters.AddWithValue("$mode", modeNormalise);
            ins.Parameters.AddWithValue("$payeur", (object?)nomPayeur?.Trim() ?? DBNull.Value);
            ins.Parameters.AddWithValue("$date", dateOperation);
            ins.Parameters.AddWithValue("$auteur", caissier.Utilisateur.Id);
            ins.ExecuteNonQuery();
        }

        foreach (var imp in imputations)
        {
            using var up = c.CreateCommand();
            up.Transaction = tx;
            up.CommandText = "UPDATE echeancier SET montant_regle = montant_regle + $m WHERE id = $id";
            up.Parameters.AddWithValue("$m", imp.Montant);
            up.Parameters.AddWithValue("$id", imp.EcheancierId);
            up.ExecuteNonQuery();
        }

        tx.Commit();

        var recu = new EcritureCaisse(
            id,
            numeroPiece,
            TypeEcriture.Encaissement,
            montant,
            inscriptionId,
            modeNormalise,
            nomPayeur?.Trim(),
            dateOperation,
            null,
            caissier.Utilisateur.Id);

        // Impression après commit — n'annule jamais l'écriture en cas d'imprimante hors ligne
        _impression.ImprimerRecu(recu);

        return recu;
    }

    public EcritureCaisse ContrePasser(
        string ecritureId,
        string motif,
        SessionUtilisateur auteurContrePassation)
    {
        if (string.IsNullOrWhiteSpace(motif))
            throw new InvariantException("I2", "Une contre-passation exige un motif obligatoire.");

        using var c = _db.Ouvrir();
        using var tx = c.BeginTransaction();

        // 1. Lire la pièce d'origine
        string pieceId;
        string numeroPieceOrigine;
        string typeEcriture;
        int montantOrigine;
        string? inscriptionId;
        string modeReglement;
        string? nomPayeur;
        string creeParOrigine;

        using (var cmdOrigine = c.CreateCommand())
        {
            cmdOrigine.Transaction = tx;
            cmdOrigine.CommandText = """
                SELECT id, numero_piece, type_ecriture, montant, inscription_id, mode_reglement, nom_payeur, cree_par
                FROM ecriture_caisse
                WHERE id = $id
                LIMIT 1
                """;
            cmdOrigine.Parameters.AddWithValue("$id", ecritureId);
            using var r = cmdOrigine.ExecuteReader();
            if (!r.Read())
                throw new InvariantException("I9", "La pièce à contre-passer est introuvable.");

            pieceId = r.GetString(0);
            numeroPieceOrigine = r.GetString(1);
            typeEcriture = r.GetString(2);
            montantOrigine = r.GetInt32(3);
            inscriptionId = r.IsDBNull(4) ? null : r.GetString(4);
            modeReglement = r.GetString(5);
            nomPayeur = r.IsDBNull(6) ? null : r.GetString(6);
            creeParOrigine = r.GetString(7);
        }

        if (typeEcriture != TypeEcriture.Encaissement)
            throw new InvariantException("I2", "Seul un encaissement peut faire l'objet d'une contre-passation.");

        // 2. Vérifier si elle est déjà contre-passée
        var prefixeRef = $"[Réf: {pieceId}]";
        using (var cmdVerifDeja = c.CreateCommand())
        {
            cmdVerifDeja.Transaction = tx;
            cmdVerifDeja.CommandText = """
                SELECT COUNT(*) FROM ecriture_caisse
                WHERE type_ecriture = 'CONTRE_PASSATION' AND motif LIKE $motifRef
                """;
            cmdVerifDeja.Parameters.AddWithValue("$motifRef", prefixeRef + "%");
            if (Convert.ToInt32(cmdVerifDeja.ExecuteScalar()) > 0)
                throw new InvariantException("I2", "Cette pièce a déjà été contre-passée.");
        }

        // 3. Invariant I8 : celui qui a encaissé ne contre-passe pas seul
        Invariants.ContrePassation(TypeEcriture.ContrePassation, motif, auteurContrePassation.Utilisateur.Id, creeParOrigine);

        // 4. Numéro de pièce de contre-passation
        var anneeCourte = DateTime.Now.Year % 100;
        var ordre = ProchainOrdre(c, tx, anneeCourte);
        var numeroPieceCp = Finance.NumeroRecu(anneeCourte, ordre);

        var idCp = Guid.NewGuid().ToString("N");
        var dateOperation = DateTime.Now.ToString("yyyy-MM-dd");
        var motifFinal = $"{prefixeRef} Annulation reçu {numeroPieceOrigine} : {motif.Trim()}";

        // 5. INSERT CONTRE_PASSATION (montant positif, I2)
        using (var ins = c.CreateCommand())
        {
            ins.Transaction = tx;
            ins.CommandText = """
                INSERT INTO ecriture_caisse
                    (id, numero_piece, type_ecriture, montant, inscription_id, mode_reglement, nom_payeur, date_operation, motif, cree_par)
                VALUES ($id, $num, 'CONTRE_PASSATION', $mt, $ins, $mode, $payeur, $date, $motif, $auteur)
                """;
            ins.Parameters.AddWithValue("$id", idCp);
            ins.Parameters.AddWithValue("$num", numeroPieceCp);
            ins.Parameters.AddWithValue("$mt", montantOrigine);
            ins.Parameters.AddWithValue("$ins", (object?)inscriptionId ?? DBNull.Value);
            ins.Parameters.AddWithValue("$mode", modeReglement);
            ins.Parameters.AddWithValue("$payeur", (object?)nomPayeur ?? DBNull.Value);
            ins.Parameters.AddWithValue("$date", dateOperation);
            ins.Parameters.AddWithValue("$motif", motifFinal);
            ins.Parameters.AddWithValue("$auteur", auteurContrePassation.Utilisateur.Id);
            ins.ExecuteNonQuery();
        }

        // 6. Recalculer l'échéancier si lié à une inscription
        if (!string.IsNullOrWhiteSpace(inscriptionId))
        {
            RecalculerEcheancierInscription(c, tx, inscriptionId);
        }

        tx.Commit();

        return new EcritureCaisse(
            idCp,
            numeroPieceCp,
            TypeEcriture.ContrePassation,
            montantOrigine,
            inscriptionId,
            modeReglement,
            nomPayeur,
            dateOperation,
            motifFinal,
            auteurContrePassation.Utilisateur.Id);
    }

    public IReadOnlyList<EleveInscrit> Impayes(string? classeId = null)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();

        var sql = """
            SELECT
                i.id AS inscription_id,
                e.id AS eleve_id,
                e.matricule,
                e.nom,
                e.prenoms,
                e.sexe,
                e.date_naissance,
                e.tuteur_nom,
                e.tuteur_telephone,
                c.id AS classe_id,
                c.libelle AS classe_libelle,
                i.type_inscription,
                i.date_inscription,
                COALESCE(SUM(ech.montant_du), 0) AS total_du,
                COALESCE(SUM(ech.montant_regle), 0) AS total_regle
            FROM inscription i
            JOIN eleve e ON e.id = i.eleve_id
            JOIN classe c ON c.id = i.classe_id
            JOIN annee_scolaire a ON a.id = i.annee_id
            LEFT JOIN echeancier ech ON ech.inscription_id = i.id
            WHERE a.en_cours = 1
            """;

        if (!string.IsNullOrWhiteSpace(classeId))
        {
            sql += "\n  AND i.classe_id = $classeId";
            cmd.Parameters.AddWithValue("$classeId", classeId.Trim());
        }

        sql += """

            GROUP BY i.id, e.id, e.matricule, e.nom, e.prenoms, e.sexe, e.date_naissance,
                     e.tuteur_nom, e.tuteur_telephone, c.id, c.libelle, i.type_inscription, i.date_inscription
            HAVING (COALESCE(SUM(ech.montant_du), 0) - COALESCE(SUM(ech.montant_regle), 0)) > 0
            ORDER BY c.libelle, e.nom, e.prenoms
            """;

        cmd.CommandText = sql;

        var resultats = new List<EleveInscrit>();
        using var r = cmd.ExecuteReader();

        var ordInsId = r.GetOrdinal("inscription_id");
        var ordEleveId = r.GetOrdinal("eleve_id");
        var ordMat = r.GetOrdinal("matricule");
        var ordNom = r.GetOrdinal("nom");
        var ordPrenoms = r.GetOrdinal("prenoms");
        var ordSexe = r.GetOrdinal("sexe");
        var ordDob = r.GetOrdinal("date_naissance");
        var ordTutNom = r.GetOrdinal("tuteur_nom");
        var ordTutTel = r.GetOrdinal("tuteur_telephone");
        var ordClsId = r.GetOrdinal("classe_id");
        var ordClsLib = r.GetOrdinal("classe_libelle");
        var ordTypeIns = r.GetOrdinal("type_inscription");
        var ordDateIns = r.GetOrdinal("date_inscription");
        var ordTotalDu = r.GetOrdinal("total_du");
        var ordTotalRegle = r.GetOrdinal("total_regle");

        while (r.Read())
        {
            resultats.Add(new EleveInscrit(
                r.GetString(ordInsId),
                r.GetString(ordEleveId),
                r.GetString(ordMat),
                r.GetString(ordNom),
                r.GetString(ordPrenoms),
                r.GetString(ordSexe),
                r.IsDBNull(ordDob) ? null : r.GetString(ordDob),
                r.GetString(ordTutNom),
                r.GetString(ordTutTel),
                r.GetString(ordClsId),
                r.GetString(ordClsLib),
                r.GetString(ordTypeIns),
                r.GetString(ordDateIns),
                r.GetInt32(ordTotalDu),
                r.GetInt32(ordTotalRegle)));
        }

        return resultats;
    }

    public EtatJourCaisse ObtenirEtatDuJour(string? dateIso = null)
    {
        var date = dateIso ?? DateTime.Now.ToString("yyyy-MM-dd");

        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT id, numero_piece, type_ecriture, montant, inscription_id, mode_reglement, nom_payeur, date_operation, motif, cree_par
            FROM ecriture_caisse
            WHERE date_operation = $date
            ORDER BY numero_piece DESC
            """;
        cmd.Parameters.AddWithValue("$date", date);

        var ecritures = new List<EcritureCaisse>();
        var totalEspeces = 0;
        var totalMobile = 0;
        var totalCheque = 0;

        using var r = cmd.ExecuteReader();
        var ordId = r.GetOrdinal("id");
        var ordNum = r.GetOrdinal("numero_piece");
        var ordType = r.GetOrdinal("type_ecriture");
        var ordMt = r.GetOrdinal("montant");
        var ordIns = r.GetOrdinal("inscription_id");
        var ordMode = r.GetOrdinal("mode_reglement");
        var ordPayeur = r.GetOrdinal("nom_payeur");
        var ordDate = r.GetOrdinal("date_operation");
        var ordMotif = r.GetOrdinal("motif");
        var ordAuteur = r.GetOrdinal("cree_par");

        while (r.Read())
        {
            var id = r.GetString(ordId);
            var num = r.GetString(ordNum);
            var type = r.GetString(ordType);
            var mt = r.GetInt32(ordMt);
            var insId = r.IsDBNull(ordIns) ? null : r.GetString(ordIns);
            var mode = r.GetString(ordMode);
            var payeur = r.IsDBNull(ordPayeur) ? null : r.GetString(ordPayeur);
            var dateOp = r.GetString(ordDate);
            var motif = r.IsDBNull(ordMotif) ? null : r.GetString(ordMotif);
            var auteur = r.GetString(ordAuteur);

            var ecr = new EcritureCaisse(id, num, type, mt, insId, mode, payeur, dateOp, motif, auteur);
            ecritures.Add(ecr);

            var coeff = type == TypeEcriture.Encaissement ? 1 : -1;
            var net = mt * coeff;

            switch (mode.ToUpperInvariant())
            {
                case "ESPECES":
                    totalEspeces += net;
                    break;
                case "MOBILE_MONEY":
                    totalMobile += net;
                    break;
                case "CHEQUE":
                    totalCheque += net;
                    break;
            }
        }

        var totalGeneral = totalEspeces + totalMobile + totalCheque;

        return new EtatJourCaisse(
            date,
            totalEspeces,
            totalMobile,
            totalCheque,
            totalGeneral,
            ecritures);
    }

    public RecuDetail? ObtenirRecuDetail(string ecritureId)
    {
        if (string.IsNullOrWhiteSpace(ecritureId)) return null;

        using var c = _db.Ouvrir();

        EcritureCaisse? ecr = null;
        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = """
                SELECT id, numero_piece, type_ecriture, montant, inscription_id, mode_reglement, nom_payeur, date_operation, motif, cree_par
                FROM ecriture_caisse
                WHERE id = $id
                LIMIT 1
                """;
            cmd.Parameters.AddWithValue("$id", ecritureId);
            using var r = cmd.ExecuteReader();
            if (r.Read())
            {
                ecr = new EcritureCaisse(
                    r.GetString(0),
                    r.GetString(1),
                    r.GetString(2),
                    r.GetInt32(3),
                    r.IsDBNull(4) ? null : r.GetString(4),
                    r.GetString(5),
                    r.IsDBNull(6) ? null : r.GetString(6),
                    r.GetString(7),
                    r.IsDBNull(8) ? null : r.GetString(8),
                    r.GetString(9));
            }
        }

        if (ecr == null) return null;

        EleveInscrit? eleve = null;
        var ventilations = new List<VentilationPoste>();
        var soldeRestant = 0;

        if (!string.IsNullOrWhiteSpace(ecr.InscriptionId))
        {
            using (var cmdEleve = c.CreateCommand())
            {
                cmdEleve.CommandText = """
                    SELECT
                        i.id AS inscription_id,
                        e.id AS eleve_id,
                        e.matricule,
                        e.nom,
                        e.prenoms,
                        e.sexe,
                        e.date_naissance,
                        e.tuteur_nom,
                        e.tuteur_telephone,
                        c.id AS classe_id,
                        c.libelle AS classe_libelle,
                        i.type_inscription,
                        i.date_inscription,
                        COALESCE(SUM(ech.montant_du), 0) AS total_du,
                        COALESCE(SUM(ech.montant_regle), 0) AS total_regle
                    FROM inscription i
                    JOIN eleve e ON e.id = i.eleve_id
                    JOIN classe c ON c.id = i.classe_id
                    LEFT JOIN echeancier ech ON ech.inscription_id = i.id
                    WHERE i.id = $id
                    GROUP BY i.id, e.id, e.matricule, e.nom, e.prenoms, e.sexe, e.date_naissance,
                             e.tuteur_nom, e.tuteur_telephone, c.id, c.libelle, i.type_inscription, i.date_inscription
                    LIMIT 1
                    """;
                cmdEleve.Parameters.AddWithValue("$id", ecr.InscriptionId);
                using var rE = cmdEleve.ExecuteReader();
                if (rE.Read())
                {
                    eleve = new EleveInscrit(
                        rE.GetString(0),
                        rE.GetString(1),
                        rE.GetString(2),
                        rE.GetString(3),
                        rE.GetString(4),
                        rE.GetString(5),
                        rE.IsDBNull(6) ? null : rE.GetString(6),
                        rE.GetString(7),
                        rE.GetString(8),
                        rE.GetString(9),
                        rE.GetString(10),
                        rE.GetString(11),
                        rE.GetString(12),
                        rE.GetInt32(13),
                        rE.GetInt32(14));
                    soldeRestant = eleve.Solde;
                }
            }

            // Ventilation par poste
            var lignes = ObtenirEcheancier(ecr.InscriptionId);
            var reste = ecr.Montant;
            foreach (var ligne in lignes)
            {
                if (reste <= 0) break;
                var pris = Math.Min(reste, ligne.MontantDu);
                if (pris > 0)
                {
                    ventilations.Add(new VentilationPoste(ligne.PosteCode, ligne.PosteLibelle, pris));
                    reste -= pris;
                }
            }
        }

        return new RecuDetail(ecr, eleve, ventilations, soldeRestant);
    }

    public IReadOnlyList<EcritureCaisse> ListerEcritures(string? inscriptionId = null, string? dateIso = null)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();

        var sql = """
            SELECT id, numero_piece, type_ecriture, montant, inscription_id, mode_reglement, nom_payeur, date_operation, motif, cree_par
            FROM ecriture_caisse
            WHERE 1=1
            """;

        if (!string.IsNullOrWhiteSpace(inscriptionId))
        {
            sql += " AND inscription_id = $insId";
            cmd.Parameters.AddWithValue("$insId", inscriptionId);
        }

        if (!string.IsNullOrWhiteSpace(dateIso))
        {
            sql += " AND date_operation = $date";
            cmd.Parameters.AddWithValue("$date", dateIso);
        }

        sql += " ORDER BY numero_piece DESC";
        cmd.CommandText = sql;

        var list = new List<EcritureCaisse>();
        using var r = cmd.ExecuteReader();
        while (r.Read())
        {
            list.Add(new EcritureCaisse(
                r.GetString(0),
                r.GetString(1),
                r.GetString(2),
                r.GetInt32(3),
                r.IsDBNull(4) ? null : r.GetString(4),
                r.GetString(5),
                r.IsDBNull(6) ? null : r.GetString(6),
                r.GetString(7),
                r.IsDBNull(8) ? null : r.GetString(8),
                r.GetString(9)));
        }

        return list;
    }

    public IReadOnlyList<LigneEcheancierInfo> ObtenirEcheancier(string inscriptionId)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT p.code, p.libelle, e.montant_du, e.montant_regle
            FROM echeancier e
            JOIN poste_frais p ON p.id = e.poste_frais_id
            WHERE e.inscription_id = $id
            ORDER BY CASE p.code
                WHEN 'INSCRIPTION' THEN 1 WHEN 'APEE' THEN 2 WHEN 'PENSION' THEN 3
                WHEN 'TRANSPORT_T1' THEN 4 WHEN 'TRANSPORT_T2' THEN 5 WHEN 'TRANSPORT_T3' THEN 6
                ELSE 7 END
            """;
        cmd.Parameters.AddWithValue("$id", inscriptionId);

        var list = new List<LigneEcheancierInfo>();
        using var r = cmd.ExecuteReader();
        while (r.Read())
        {
            var code = r.GetString(0);
            var lib = r.GetString(1);
            var du = r.GetInt32(2);
            var regle = r.GetInt32(3);
            list.Add(new LigneEcheancierInfo(code, lib, du, regle, du - regle));
        }

        return list;
    }

    private static void RecalculerEcheancierInscription(SqliteConnection c, SqliteTransaction tx, string inscriptionId)
    {
        // 1. Remettre montant_regle à 0
        using (var cmdReset = c.CreateCommand())
        {
            cmdReset.Transaction = tx;
            cmdReset.CommandText = "UPDATE echeancier SET montant_regle = 0 WHERE inscription_id = $insId";
            cmdReset.Parameters.AddWithValue("$insId", inscriptionId);
            cmdReset.ExecuteNonQuery();
        }

        // 2. Lire toutes les écritures de cette inscription dans l'ordre chronologique
        var ecritures = new List<(string Id, string Type, int Montant, string? Motif)>();
        using (var cmdEcr = c.CreateCommand())
        {
            cmdEcr.Transaction = tx;
            cmdEcr.CommandText = """
                SELECT id, type_ecriture, montant, motif
                FROM ecriture_caisse
                WHERE inscription_id = $insId
                ORDER BY date_operation ASC, numero_piece ASC
                """;
            cmdEcr.Parameters.AddWithValue("$insId", inscriptionId);
            using var rE = cmdEcr.ExecuteReader();
            while (rE.Read())
            {
                ecritures.Add((
                    rE.GetString(0),
                    rE.GetString(1),
                    rE.GetInt32(2),
                    rE.IsDBNull(3) ? null : rE.GetString(3)));
            }
        }

        // Repérer les encaissements annulés par contre-passation
        var idsAnnules = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach (var e in ecritures)
        {
            if (e.Type == TypeEcriture.ContrePassation && !string.IsNullOrEmpty(e.Motif))
            {
                var refIdx = e.Motif.IndexOf("[Réf: ", StringComparison.OrdinalIgnoreCase);
                if (refIdx >= 0)
                {
                    var finRef = e.Motif.IndexOf(']', refIdx);
                    if (finRef > refIdx)
                    {
                        var origId = e.Motif.Substring(refIdx + 6, finRef - refIdx - 6).Trim();
                        idsAnnules.Add(origId);
                    }
                }
            }
        }

        // 3. Rejouer les encaissements valides
        foreach (var e in ecritures)
        {
            if (e.Type == TypeEcriture.Encaissement && !idsAnnules.Contains(e.Id))
            {
                var lignesEch = LireEcheancier(c, tx, inscriptionId);
                var imputations = Finance.Imputer(e.Montant, lignesEch);

                foreach (var imp in imputations)
                {
                    using var up = c.CreateCommand();
                    up.Transaction = tx;
                    up.CommandText = "UPDATE echeancier SET montant_regle = montant_regle + $m WHERE id = $id";
                    up.Parameters.AddWithValue("$m", imp.Montant);
                    up.Parameters.AddWithValue("$id", imp.EcheancierId);
                    up.ExecuteNonQuery();
                }
            }
        }
    }

    private static int ProchainOrdre(SqliteConnection c, SqliteTransaction tx, int anneeCourte)
    {
        var prefix = $"{anneeCourte:00}-";
        using var cmd = c.CreateCommand();
        cmd.Transaction = tx;
        cmd.CommandText = "SELECT numero_piece FROM ecriture_caisse WHERE numero_piece LIKE $prefix";
        cmd.Parameters.AddWithValue("$prefix", prefix + "%");

        var max = 0;
        using var r = cmd.ExecuteReader();
        while (r.Read())
        {
            var p = r.GetString(0);
            var tiretIdx = p.LastIndexOf('-');
            if (tiretIdx >= 0 && int.TryParse(p.AsSpan(tiretIdx + 1), out var ordre) && ordre > max)
            {
                max = ordre;
            }
        }

        return max + 1;
    }

    private static List<EcheancierLigne> LireEcheancier(SqliteConnection c, SqliteTransaction tx, string inscriptionId)
    {
        using var cmd = c.CreateCommand();
        cmd.Transaction = tx;
        cmd.CommandText = """
            SELECT e.id, e.inscription_id, e.poste_frais_id, e.montant_du, e.montant_regle
            FROM echeancier e
            JOIN poste_frais p ON p.id = e.poste_frais_id
            WHERE e.inscription_id = $id
            ORDER BY CASE p.code
                WHEN 'INSCRIPTION' THEN 1 WHEN 'APEE' THEN 2 WHEN 'PENSION' THEN 3
                WHEN 'TRANSPORT_T1' THEN 4 WHEN 'TRANSPORT_T2' THEN 5 WHEN 'TRANSPORT_T3' THEN 6
                ELSE 7 END
            """;
        cmd.Parameters.AddWithValue("$id", inscriptionId);
        using var r = cmd.ExecuteReader();
        var list = new List<EcheancierLigne>();
        while (r.Read())
        {
            list.Add(new EcheancierLigne(r.GetString(0), r.GetString(1), r.GetString(2), r.GetInt32(3), r.GetInt32(4)));
        }
        return list;
    }

    private static string NormaliserMode(string mode)
    {
        var m = mode.Trim().ToUpperInvariant();
        return m switch
        {
            "MOBILE_MONEY" or "MOBILE MONEY" => "MOBILE_MONEY",
            _ => "ESPECES"
        };
    }

    private static int ExtraireAnneeCourte(string anneeCode, string dateDebut)
    {
        if (!string.IsNullOrWhiteSpace(anneeCode))
        {
            var segments = anneeCode.Split('-');
            if (segments.Length > 0 && int.TryParse(segments[0], out var anneePleine))
            {
                return anneePleine % 100;
            }
        }

        if (DateTime.TryParse(dateDebut, out var d))
        {
            return d.Year % 100;
        }

        return DateTime.Today.Year % 100;
    }
}
