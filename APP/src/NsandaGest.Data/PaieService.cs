using System.Globalization;
using Microsoft.Data.Sqlite;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;

namespace NsandaGest.Data;

/// <summary>
/// Service de gestion du personnel enseignant, des affectations,
/// du cahier de textes (séances et visas) et de la paie mensuelle (Lot 4).
/// </summary>
public sealed class PaieService : IPaieService
{
    private readonly Database _db;

    public PaieService(Database db)
    {
        _db = db;
    }

    public IReadOnlyList<AgentInfo> ListerAgents()
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT id, nom, prenoms, telephone, type_contrat, salaire_mensuel, taux_horaire, utilisateur_id
            FROM agent
            ORDER BY nom, prenoms
            """;

        using var r = cmd.ExecuteReader();
        var ordId = r.GetOrdinal("id");
        var ordNom = r.GetOrdinal("nom");
        var ordPrenoms = r.GetOrdinal("prenoms");
        var ordTel = r.GetOrdinal("telephone");
        var ordType = r.GetOrdinal("type_contrat");
        var ordSal = r.GetOrdinal("salaire_mensuel");
        var ordTaux = r.GetOrdinal("taux_horaire");
        var ordUser = r.GetOrdinal("utilisateur_id");

        var liste = new List<AgentInfo>();
        while (r.Read())
        {
            liste.Add(new AgentInfo(
                r.GetString(ordId),
                r.GetString(ordNom),
                r.GetString(ordPrenoms),
                r.IsDBNull(ordTel) ? null : r.GetString(ordTel),
                r.GetString(ordType),
                r.GetInt32(ordSal),
                r.GetInt32(ordTaux),
                r.IsDBNull(ordUser) ? null : r.GetString(ordUser)));
        }

        return liste;
    }

    public AgentInfo EnregistrerAgent(AgentInfo agent)
    {
        if (string.IsNullOrWhiteSpace(agent.Nom))
            throw new InvariantException("I9", "Le nom de l'agent est obligatoire.");

        var type = agent.TypeContrat.Trim().ToUpperInvariant();
        if (type != "TITULAIRE" && type != "VACATAIRE")
            throw new InvariantException("I9", "Le type de contrat doit être TITULAIRE ou VACATAIRE.");

        int salaire = agent.SalaireMensuel;
        int taux = agent.TauxHoraire;

        if (type == "TITULAIRE")
        {
            if (salaire <= 0)
                throw new InvariantException("I9", "Un enseignant titulaire doit avoir un salaire mensuel strictement positif.");
            taux = 0;
        }
        else
        {
            if (taux <= 0)
                throw new InvariantException("I9", "Un enseignant vacataire doit avoir un taux horaire strictement positif.");
            salaire = 0;
        }

        using var c = _db.Ouvrir();
        using var tx = c.BeginTransaction();

        string agentId = agent.Id;
        bool isInsert = string.IsNullOrWhiteSpace(agentId);

        if (isInsert)
        {
            agentId = Guid.NewGuid().ToString("N");
            using var cmd = c.CreateCommand();
            cmd.Transaction = tx;
            cmd.CommandText = """
                INSERT INTO agent (id, nom, prenoms, telephone, type_contrat, salaire_mensuel, taux_horaire, utilisateur_id)
                VALUES ($id, $nom, $prenoms, $tel, $type, $sal, $taux, $user);
                """;
            cmd.Parameters.AddWithValue("$id", agentId);
            cmd.Parameters.AddWithValue("$nom", agent.Nom.Trim().ToUpperInvariant());
            cmd.Parameters.AddWithValue("$prenoms", agent.Prenoms.Trim());
            cmd.Parameters.AddWithValue("$tel", (object?)agent.Telephone?.Trim() ?? DBNull.Value);
            cmd.Parameters.AddWithValue("$type", type);
            cmd.Parameters.AddWithValue("$sal", salaire);
            cmd.Parameters.AddWithValue("$taux", taux);
            cmd.Parameters.AddWithValue("$user", (object?)agent.UtilisateurId ?? DBNull.Value);
            cmd.ExecuteNonQuery();
        }
        else
        {
            using var cmd = c.CreateCommand();
            cmd.Transaction = tx;
            cmd.CommandText = """
                UPDATE agent
                SET nom = $nom,
                    prenoms = $prenoms,
                    telephone = $tel,
                    type_contrat = $type,
                    salaire_mensuel = $sal,
                    taux_horaire = $taux,
                    utilisateur_id = $user
                WHERE id = $id;
                """;
            cmd.Parameters.AddWithValue("$id", agentId);
            cmd.Parameters.AddWithValue("$nom", agent.Nom.Trim().ToUpperInvariant());
            cmd.Parameters.AddWithValue("$prenoms", agent.Prenoms.Trim());
            cmd.Parameters.AddWithValue("$tel", (object?)agent.Telephone?.Trim() ?? DBNull.Value);
            cmd.Parameters.AddWithValue("$type", type);
            cmd.Parameters.AddWithValue("$sal", salaire);
            cmd.Parameters.AddWithValue("$taux", taux);
            cmd.Parameters.AddWithValue("$user", (object?)agent.UtilisateurId ?? DBNull.Value);
            cmd.ExecuteNonQuery();
        }

        tx.Commit();

        return new AgentInfo(
            agentId,
            agent.Nom.Trim().ToUpperInvariant(),
            agent.Prenoms.Trim(),
            agent.Telephone?.Trim(),
            type,
            salaire,
            taux,
            agent.UtilisateurId);
    }

    public AgentInfo? TrouverAgentDuCompte(string utilisateurId, string? nomComplet = null)
    {
        var agents = ListerAgents();
        var parLien = agents.FirstOrDefault(a => a.UtilisateurId == utilisateurId);
        if (parLien is not null)
            return parLien;

        if (string.IsNullOrWhiteSpace(nomComplet))
            return null;

        return agents.FirstOrDefault(a => IdentiteEnseignant.Correspond(nomComplet, a.Nom, a.Prenoms));
    }

    public IReadOnlyList<AffectationInfo> ListerAffectationsEnseignant(string utilisateurId, string? nomComplet = null)
    {
        var agent = TrouverAgentDuCompte(utilisateurId, nomComplet);
        if (agent is null)
            return Array.Empty<AffectationInfo>();

        return ListerAffectations().Where(a => a.AgentId == agent.Id).ToList();
    }

    public IReadOnlyList<AffectationInfo> ListerAffectations(string? anneeId = null)
    {
        using var c = _db.Ouvrir();
        string anneeEffective = anneeId ?? ObtenirAnneeEnCoursId(c);

        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT af.id, af.annee_id, af.agent_id, ag.nom, ag.prenoms,
                   af.matiere_id, m.libelle AS matiere_libelle,
                   af.classe_id, cl.libelle AS classe_libelle
            FROM affectation af
            JOIN agent ag ON ag.id = af.agent_id
            JOIN matiere m ON m.id = af.matiere_id
            JOIN classe cl ON cl.id = af.classe_id
            WHERE af.annee_id = $anneeId
            ORDER BY cl.niveau, cl.libelle, m.libelle, ag.nom
            """;
        cmd.Parameters.AddWithValue("$anneeId", anneeEffective);

        using var r = cmd.ExecuteReader();
        var ordId = r.GetOrdinal("id");
        var ordAnnee = r.GetOrdinal("annee_id");
        var ordAgentId = r.GetOrdinal("agent_id");
        var ordNom = r.GetOrdinal("nom");
        var ordPrenoms = r.GetOrdinal("prenoms");
        var ordMatId = r.GetOrdinal("matiere_id");
        var ordMatLib = r.GetOrdinal("matiere_libelle");
        var ordClasseId = r.GetOrdinal("classe_id");
        var ordClasseLib = r.GetOrdinal("classe_libelle");

        var liste = new List<AffectationInfo>();
        while (r.Read())
        {
            var nom = r.GetString(ordNom);
            var prenoms = r.GetString(ordPrenoms);
            var nomComplet = string.IsNullOrWhiteSpace(prenoms) ? nom : $"{nom} {prenoms}";

            liste.Add(new AffectationInfo(
                r.GetString(ordId),
                r.GetString(ordAnnee),
                r.GetString(ordAgentId),
                nomComplet,
                r.GetString(ordMatId),
                r.GetString(ordMatLib),
                r.GetString(ordClasseId),
                r.GetString(ordClasseLib)));
        }

        return liste;
    }

    public AffectationInfo Affecter(string agentId, string matiereId, string classeId, string? anneeId = null)
    {
        if (string.IsNullOrWhiteSpace(agentId))
            throw new InvariantException("I9", "Veuillez sélectionner un enseignant.");
        if (string.IsNullOrWhiteSpace(matiereId))
            throw new InvariantException("I9", "Veuillez sélectionner une matière.");
        if (string.IsNullOrWhiteSpace(classeId))
            throw new InvariantException("I9", "Veuillez sélectionner une classe.");

        using var c = _db.Ouvrir();
        string anneeEffective = anneeId ?? ObtenirAnneeEnCoursId(c);

        // Vérification de doublon
        using (var cmdCheck = c.CreateCommand())
        {
            cmdCheck.CommandText = """
                SELECT COUNT(*) FROM affectation
                WHERE annee_id = $annee AND agent_id = $agent AND matiere_id = $mat AND classe_id = $cls
                """;
            cmdCheck.Parameters.AddWithValue("$annee", anneeEffective);
            cmdCheck.Parameters.AddWithValue("$agent", agentId);
            cmdCheck.Parameters.AddWithValue("$mat", matiereId);
            cmdCheck.Parameters.AddWithValue("$cls", classeId);
            var count = Convert.ToInt32(cmdCheck.ExecuteScalar());
            if (count > 0)
                throw new InvariantException("I9", "Cet enseignant est déjà affecté à cette matière dans cette classe pour l'année scolaire.");
        }

        var affectationId = Guid.NewGuid().ToString("N");
        using (var tx = c.BeginTransaction())
        {
            using var cmdIns = c.CreateCommand();
            cmdIns.Transaction = tx;
            cmdIns.CommandText = """
                INSERT INTO affectation (id, annee_id, agent_id, matiere_id, classe_id)
                VALUES ($id, $annee, $agent, $mat, $cls);
                """;
            cmdIns.Parameters.AddWithValue("$id", affectationId);
            cmdIns.Parameters.AddWithValue("$annee", anneeEffective);
            cmdIns.Parameters.AddWithValue("$agent", agentId);
            cmdIns.Parameters.AddWithValue("$mat", matiereId);
            cmdIns.Parameters.AddWithValue("$cls", classeId);
            cmdIns.ExecuteNonQuery();

            tx.Commit();
        }

        // Récupérer les libellés pour renvoyer un AffectationInfo complet
        using (var cmdInfo = c.CreateCommand())
        {
            cmdInfo.CommandText = """
                SELECT ag.nom, ag.prenoms, m.libelle AS matiere_libelle, cl.libelle AS classe_libelle
                FROM affectation af
                JOIN agent ag ON ag.id = af.agent_id
                JOIN matiere m ON m.id = af.matiere_id
                JOIN classe cl ON cl.id = af.classe_id
                WHERE af.id = $id
                """;
            cmdInfo.Parameters.AddWithValue("$id", affectationId);
            using var r = cmdInfo.ExecuteReader();
            if (r.Read())
            {
                var nom = r.GetString(0);
                var prenoms = r.GetString(1);
                var nomComplet = string.IsNullOrWhiteSpace(prenoms) ? nom : $"{nom} {prenoms}";
                return new AffectationInfo(
                    affectationId,
                    anneeEffective,
                    agentId,
                    nomComplet,
                    matiereId,
                    r.GetString(2),
                    classeId,
                    r.GetString(3));
            }
        }

        return new AffectationInfo(affectationId, anneeEffective, agentId, string.Empty, matiereId, string.Empty, classeId, string.Empty);
    }

    public void RetirerAffectation(string affectationId)
    {
        if (string.IsNullOrWhiteSpace(affectationId)) return;

        using var c = _db.Ouvrir();

        // Vérifier si des séances sont rattachées
        using (var check = c.CreateCommand())
        {
            check.CommandText = "SELECT COUNT(*) FROM seance WHERE affectation_id = $id";
            check.Parameters.AddWithValue("$id", affectationId);
            var seancesCount = Convert.ToInt32(check.ExecuteScalar());
            if (seancesCount > 0)
                throw new InvariantException("I9", "Impossible de retirer cette affectation : des séances y sont déjà enregistrées.");
        }

        using var tx = c.BeginTransaction();
        using (var cmd = c.CreateCommand())
        {
            cmd.Transaction = tx;
            cmd.CommandText = "DELETE FROM affectation WHERE id = $id;";
            cmd.Parameters.AddWithValue("$id", affectationId);
            cmd.ExecuteNonQuery();
        }
        tx.Commit();
    }

    public void EnregistrerSeance(
        string affectationId,
        string dateIso,
        decimal heures,
        bool faite,
        string? contenu,
        SessionUtilisateur auteur)
    {
        if (string.IsNullOrWhiteSpace(affectationId))
            throw new InvariantException("I9", "Veuillez sélectionner un cours.");

        if (heures <= 0)
            throw new InvariantException("I9", "La durée en heures doit être strictement positive.");

        if (string.IsNullOrWhiteSpace(dateIso))
            throw new InvariantException("I9", "La date de la séance est obligatoire.");

        if (faite && string.IsNullOrWhiteSpace(contenu))
            throw new InvariantException("I9", "Indiquez le contenu de la leçon pour une séance faite.");

        using var c = _db.Ouvrir();
        using var tx = c.BeginTransaction();

        var seanceId = Guid.NewGuid().ToString("N");
        using var cmd = c.CreateCommand();
        cmd.Transaction = tx;
        cmd.CommandText = """
            INSERT INTO seance (id, affectation_id, date_seance, duree_heures, faite, visee, contenu_lecon)
            VALUES ($id, $affId, $date, $heures, $faite, 0, $contenu);
            """;
        cmd.Parameters.AddWithValue("$id", seanceId);
        cmd.Parameters.AddWithValue("$affId", affectationId);
        cmd.Parameters.AddWithValue("$date", dateIso.Trim());
        cmd.Parameters.AddWithValue("$heures", (double)heures);
        cmd.Parameters.AddWithValue("$faite", faite ? 1 : 0);
        cmd.Parameters.AddWithValue("$contenu", (object?)contenu?.Trim() ?? DBNull.Value);
        cmd.ExecuteNonQuery();

        tx.Commit();
    }

    public void ViserSeance(string seanceId, SessionUtilisateur viseur)
    {
        if (viseur.Utilisateur.Role is not Roles.Censeur and not Roles.Principal)
            throw new InvariantException("I8", "Seul le Censeur ou le Principal peut viser une séance.");

        using var c = _db.Ouvrir();

        int faite;
        int visee;
        using (var cmdCheck = c.CreateCommand())
        {
            cmdCheck.CommandText = "SELECT faite, visee FROM seance WHERE id = $id";
            cmdCheck.Parameters.AddWithValue("$id", seanceId);
            using var r = cmdCheck.ExecuteReader();
            if (!r.Read())
                throw new InvariantException("I9", "Séance introuvable.");
            faite = r.GetInt32(0);
            visee = r.GetInt32(1);
        }

        if (faite == 0)
            throw new InvariantException("I9", "On ne vise que les séances effectivement tenues.");

        using var tx = c.BeginTransaction();
        using var cmd = c.CreateCommand();
        cmd.Transaction = tx;
        cmd.CommandText = "UPDATE seance SET visee = 1 WHERE id = $id;";
        cmd.Parameters.AddWithValue("$id", seanceId);
        cmd.ExecuteNonQuery();
        tx.Commit();
    }

    public IReadOnlyList<SeanceInfo> ListerSeances(string? agentId = null, string? classeId = null, string? periodeMois = null)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();

        string sql = """
            SELECT s.id, s.affectation_id, ag.nom, ag.prenoms,
                   m.libelle AS matiere_libelle, cl.libelle AS classe_libelle,
                   s.date_seance, s.duree_heures, s.faite, s.visee, s.contenu_lecon
            FROM seance s
            JOIN affectation af ON af.id = s.affectation_id
            JOIN agent ag ON ag.id = af.agent_id
            JOIN matiere m ON m.id = af.matiere_id
            JOIN classe cl ON cl.id = af.classe_id
            WHERE 1=1
            """;

        if (!string.IsNullOrWhiteSpace(agentId))
        {
            sql += " AND af.agent_id = $agentId";
            cmd.Parameters.AddWithValue("$agentId", agentId);
        }
        if (!string.IsNullOrWhiteSpace(classeId))
        {
            sql += " AND af.classe_id = $classeId";
            cmd.Parameters.AddWithValue("$classeId", classeId);
        }
        if (!string.IsNullOrWhiteSpace(periodeMois))
        {
            sql += " AND s.date_seance LIKE $pattern";
            cmd.Parameters.AddWithValue("$pattern", $"{periodeMois.Trim()}%");
        }

        sql += " ORDER BY s.date_seance DESC, cl.libelle, m.libelle";
        cmd.CommandText = sql;

        using var r = cmd.ExecuteReader();
        var ordId = r.GetOrdinal("id");
        var ordAffId = r.GetOrdinal("affectation_id");
        var ordNom = r.GetOrdinal("nom");
        var ordPrenoms = r.GetOrdinal("prenoms");
        var ordMat = r.GetOrdinal("matiere_libelle");
        var ordCls = r.GetOrdinal("classe_libelle");
        var ordDate = r.GetOrdinal("date_seance");
        var ordDuree = r.GetOrdinal("duree_heures");
        var ordFaite = r.GetOrdinal("faite");
        var ordVisee = r.GetOrdinal("visee");
        var ordContenu = r.GetOrdinal("contenu_lecon");

        var liste = new List<SeanceInfo>();
        while (r.Read())
        {
            var nom = r.GetString(ordNom);
            var prenoms = r.GetString(ordPrenoms);
            var nomComplet = string.IsNullOrWhiteSpace(prenoms) ? nom : $"{nom} {prenoms}";

            liste.Add(new SeanceInfo(
                r.GetString(ordId),
                r.GetString(ordAffId),
                nomComplet,
                r.GetString(ordMat),
                r.GetString(ordCls),
                r.GetString(ordDate),
                Convert.ToDecimal(r.GetDouble(ordDuree)),
                r.GetInt32(ordFaite) == 1,
                r.GetInt32(ordVisee) == 1,
                r.IsDBNull(ordContenu) ? null : r.GetString(ordContenu)));
        }

        return liste;
    }

    public void CalculerPaie(string periode, int retenuesFixes, SessionUtilisateur calculateur)
    {
        if (calculateur.Utilisateur.Role is not Roles.Econome and not Roles.Principal)
            throw new InvariantException("I8", "Seul l'Économe ou le Principal peut calculer la paie.");

        if (string.IsNullOrWhiteSpace(periode) || periode.Length != 7 || periode[4] != '-')
            throw new InvariantException("I9", "La période doit être au format AAAA-MM (ex. 2026-11).");

        if (retenuesFixes < 0)
            throw new InvariantException("I9", "Le montant des retenues ne peut pas être négatif.");

        var periodeNormalisee = periode.Trim();

        using var c = _db.Ouvrir();

        // 1. Vérifier si un bulletin de la période est déjà validé ou déjà payé
        using (var cmdValideCheck = c.CreateCommand())
        {
            cmdValideCheck.CommandText = """
                SELECT COUNT(*) FROM bulletin_paie
                WHERE periode = $periode AND valide_par IS NOT NULL
                """;
            cmdValideCheck.Parameters.AddWithValue("$periode", periodeNormalisee);
            var dejaValide = Convert.ToInt32(cmdValideCheck.ExecuteScalar()) > 0;
            if (dejaValide)
                throw new InvariantException("I8", "La paie de cette période a déjà été validée. Recalcul interdit.");
        }

        using (var cmdPayeCheck = c.CreateCommand())
        {
            cmdPayeCheck.CommandText = """
                SELECT COUNT(*) FROM bulletin_paie
                WHERE periode = $periode
                  AND (COALESCE(montant_verse, 0) > 0 OR paye_par IS NOT NULL)
                """;
            cmdPayeCheck.Parameters.AddWithValue("$periode", periodeNormalisee);
            var dejaPaye = Convert.ToInt32(cmdPayeCheck.ExecuteScalar()) > 0;
            if (dejaPaye)
                throw new InvariantException("I8", "Un versement a déjà été enregistré pour cette période. Recalcul interdit.");
        }

        // 2. Calculer pour chaque agent dans une seule transaction (I3)
        var agents = ListerAgents();

        using var tx = c.BeginTransaction();

        foreach (var agent in agents)
        {
            decimal heuresVisées = 0;
            int brut = 0;

            if (agent.EstVacataire)
            {
                // Somme des heures des séances faites et visées du mois pour cet agent
                using var cmdHeures = c.CreateCommand();
                cmdHeures.Transaction = tx;
                cmdHeures.CommandText = """
                    SELECT COALESCE(SUM(s.duree_heures), 0)
                    FROM seance s
                    JOIN affectation af ON af.id = s.affectation_id
                    WHERE af.agent_id = $agentId
                      AND s.date_seance LIKE $pattern
                      AND s.faite = 1
                      AND s.visee = 1
                    """;
                cmdHeures.Parameters.AddWithValue("$agentId", agent.Id);
                cmdHeures.Parameters.AddWithValue("$pattern", $"{periodeNormalisee}%");
                var sumVal = cmdHeures.ExecuteScalar();
                heuresVisées = sumVal != null && sumVal != DBNull.Value ? Convert.ToDecimal(sumVal) : 0;

                brut = (int)Math.Round(heuresVisées * agent.TauxHoraire, MidpointRounding.AwayFromZero);
            }
            else // TITULAIRE
            {
                heuresVisées = 0;
                brut = agent.SalaireMensuel;
            }

            int retenues = retenuesFixes;
            int net = Math.Max(0, brut - retenues);

            var bulletinId = Guid.NewGuid().ToString("N");

            using var cmdUpsert = c.CreateCommand();
            cmdUpsert.Transaction = tx;
            cmdUpsert.CommandText = """
                INSERT INTO bulletin_paie (id, agent_id, periode, heures, brut, retenues, net, calcule_par, valide_par)
                VALUES ($id, $agentId, $periode, $heures, $brut, $retenues, $net, $calculePar, NULL)
                ON CONFLICT (agent_id, periode) DO UPDATE SET
                    heures = excluded.heures,
                    brut = excluded.brut,
                    retenues = excluded.retenues,
                    net = excluded.net,
                    calcule_par = excluded.calcule_par,
                    valide_par = NULL;
                """;
            cmdUpsert.Parameters.AddWithValue("$id", bulletinId);
            cmdUpsert.Parameters.AddWithValue("$agentId", agent.Id);
            cmdUpsert.Parameters.AddWithValue("$periode", periodeNormalisee);
            cmdUpsert.Parameters.AddWithValue("$heures", (double)heuresVisées);
            cmdUpsert.Parameters.AddWithValue("$brut", brut);
            cmdUpsert.Parameters.AddWithValue("$retenues", retenues);
            cmdUpsert.Parameters.AddWithValue("$net", net);
            cmdUpsert.Parameters.AddWithValue("$calculePar", calculateur.Utilisateur.Identifiant);
            cmdUpsert.ExecuteNonQuery();
        }

        tx.Commit();
    }

    public void ValiderPaie(string periode, SessionUtilisateur valideur)
    {
        if (valideur.Utilisateur.Role is not Roles.Promoteur and not Roles.Principal)
            throw new InvariantException("I8", "Seul le Promoteur ou le Principal peut valider la paie.");

        if (string.IsNullOrWhiteSpace(periode))
            throw new InvariantException("I9", "Période obligatoire.");

        var periodeNormalisee = periode.Trim();

        using var c = _db.Ouvrir();

        // Récupérer les bulletins existants pour vérifier I8
        var bulletins = new List<(string Id, string? CalculePar, string? ValidePar)>();
        using (var cmdRead = c.CreateCommand())
        {
            cmdRead.CommandText = "SELECT id, calcule_par, valide_par FROM bulletin_paie WHERE periode = $periode";
            cmdRead.Parameters.AddWithValue("$periode", periodeNormalisee);
            using var r = cmdRead.ExecuteReader();
            while (r.Read())
            {
                bulletins.Add((
                    r.GetString(0),
                    r.IsDBNull(1) ? null : r.GetString(1),
                    r.IsDBNull(2) ? null : r.GetString(2)));
            }
        }

        if (bulletins.Count == 0)
            throw new InvariantException("I9", "Aucun bulletin de paie à valider pour cette période. Calculez d'abord la paie.");

        // I8 : Vérifier que le valideur n'est pas le calculateur
        foreach (var b in bulletins)
        {
            Invariants.PaiePasAutoValidee(b.CalculePar, valideur.Utilisateur.Identifiant);
        }

        using var tx = c.BeginTransaction();
        using var cmdUpdate = c.CreateCommand();
        cmdUpdate.Transaction = tx;
        cmdUpdate.CommandText = """
            UPDATE bulletin_paie
            SET valide_par = $valideur
            WHERE periode = $periode;
            """;
        cmdUpdate.Parameters.AddWithValue("$valideur", valideur.Utilisateur.Identifiant);
        cmdUpdate.Parameters.AddWithValue("$periode", periodeNormalisee);
        cmdUpdate.ExecuteNonQuery();
        tx.Commit();
    }

    public void VerserPaie(string bulletinId, int montant, SessionUtilisateur payeur)
    {
        if (payeur.Utilisateur.Role is not Roles.Econome and not Roles.Principal and not Roles.Promoteur)
            throw new InvariantException("I8", "Seul l'Économe, le Principal ou le Promoteur peut enregistrer un versement de paie.");

        if (string.IsNullOrWhiteSpace(bulletinId))
            throw new InvariantException("I9", "Fiche de paie obligatoire.");

        if (montant <= 0)
            throw new InvariantException("I9", "Le montant versé doit être un entier FCFA strictement positif.");

        using var c = _db.Ouvrir();
        using var cmdRead = c.CreateCommand();
        cmdRead.CommandText = "SELECT net, COALESCE(montant_verse, 0) FROM bulletin_paie WHERE id = $id";
        cmdRead.Parameters.AddWithValue("$id", bulletinId.Trim());
        using var reader = cmdRead.ExecuteReader();
        if (!reader.Read())
            throw new InvariantException("I9", "Fiche de paie introuvable.");

        var net = reader.GetInt32(0);
        var dejaVerse = reader.GetInt32(1);
        reader.Close();

        var reste = Math.Max(0, net - dejaVerse);
        if (reste <= 0)
            throw new InvariantException("I9", "Le salaire de cet enseignant est déjà soldé pour ce mois.");
        if (montant > reste)
            throw new InvariantException("I9", $"Le versement dépasse le reste à payer ({reste} FCFA).");

        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            UPDATE bulletin_paie
            SET montant_verse = COALESCE(montant_verse, 0) + $montant,
                paye_par = $payeur,
                date_paiement = $date
            WHERE id = $id
            """;
        cmd.Parameters.AddWithValue("$montant", montant);
        cmd.Parameters.AddWithValue("$payeur", payeur.Utilisateur.Identifiant);
        cmd.Parameters.AddWithValue("$date", DateTime.Today.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture));
        cmd.Parameters.AddWithValue("$id", bulletinId.Trim());
        cmd.ExecuteNonQuery();
    }

    public IReadOnlyList<BulletinPaieInfo> ListerBulletinsPaie(string periode)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT b.id, b.agent_id, ag.nom, ag.prenoms, ag.type_contrat,
                   CASE WHEN ag.type_contrat = 'TITULAIRE' THEN ag.salaire_mensuel ELSE ag.taux_horaire END AS salaire_taux,
                   b.periode, b.heures, b.brut, b.retenues, b.net, b.calcule_par, b.valide_par,
                   b.paye_par, b.date_paiement, COALESCE(b.montant_verse, 0) AS montant_verse
            FROM bulletin_paie b
            JOIN agent ag ON ag.id = b.agent_id
            WHERE b.periode = $periode
            ORDER BY ag.nom, ag.prenoms
            """;
        cmd.Parameters.AddWithValue("$periode", periode.Trim());

        using var r = cmd.ExecuteReader();
        var ordId = r.GetOrdinal("id");
        var ordAgentId = r.GetOrdinal("agent_id");
        var ordNom = r.GetOrdinal("nom");
        var ordPrenoms = r.GetOrdinal("prenoms");
        var ordType = r.GetOrdinal("type_contrat");
        var ordSalTaux = r.GetOrdinal("salaire_taux");
        var ordPeriode = r.GetOrdinal("periode");
        var ordHeures = r.GetOrdinal("heures");
        var ordBrut = r.GetOrdinal("brut");
        var ordRetenues = r.GetOrdinal("retenues");
        var ordNet = r.GetOrdinal("net");
        var ordCalc = r.GetOrdinal("calcule_par");
        var ordVal = r.GetOrdinal("valide_par");
        var ordPaye = r.GetOrdinal("paye_par");
        var ordDatePaye = r.GetOrdinal("date_paiement");
        var ordVerse = r.GetOrdinal("montant_verse");

        var liste = new List<BulletinPaieInfo>();
        while (r.Read())
        {
            var nom = r.GetString(ordNom);
            var prenoms = r.GetString(ordPrenoms);
            var nomComplet = string.IsNullOrWhiteSpace(prenoms) ? nom : $"{nom} {prenoms}";

            liste.Add(new BulletinPaieInfo(
                r.GetString(ordId),
                r.GetString(ordAgentId),
                nomComplet,
                r.GetString(ordType),
                r.GetInt32(ordSalTaux),
                r.GetString(ordPeriode),
                Convert.ToDecimal(r.GetDouble(ordHeures)),
                r.GetInt32(ordBrut),
                r.GetInt32(ordRetenues),
                r.GetInt32(ordNet),
                r.IsDBNull(ordCalc) ? null : r.GetString(ordCalc),
                r.IsDBNull(ordVal) ? null : r.GetString(ordVal),
                r.IsDBNull(ordPaye) ? null : r.GetString(ordPaye),
                r.IsDBNull(ordDatePaye) ? null : r.GetString(ordDatePaye),
                r.IsDBNull(ordVerse) ? 0 : r.GetInt32(ordVerse)));
        }

        return liste;
    }

    public (int Importes, IReadOnlyList<string> Erreurs) ImporterPersonnelCsv(string contenuCsv)
    {
        var erreurs = new List<string>();
        var lignes = LignesCsv(contenuCsv);
        if (lignes.Count == 0)
            return (0, new[] { "Le fichier personnel est vide." });

        int importes = 0;
        foreach (var (num, cols) in lignes)
        {
            if (EstEntete(cols, "NOM"))
                continue;

            var nom = Col(cols, 0);
            var prenoms = Col(cols, 1);
            var tel = Col(cols, 2);
            var contrat = Col(cols, 3).ToUpperInvariant();
            var montantTxt = Col(cols, 4);

            if (string.IsNullOrWhiteSpace(nom))
            {
                erreurs.Add($"Ligne {num} : nom obligatoire.");
                continue;
            }

            if (contrat is not ("TITULAIRE" or "VACATAIRE"))
            {
                erreurs.Add($"Ligne {num} : contrat TITULAIRE ou VACATAIRE attendu.");
                continue;
            }

            if (!int.TryParse(montantTxt.Replace(" ", ""), NumberStyles.Integer, CultureInfo.InvariantCulture, out var montant) || montant <= 0)
            {
                erreurs.Add($"Ligne {num} : montant invalide.");
                continue;
            }

            if (TrouverAgentId(nom, prenoms) is not null)
                continue;

            try
            {
                EnregistrerAgent(new AgentInfo(
                    string.Empty,
                    nom,
                    prenoms,
                    string.IsNullOrWhiteSpace(tel) ? null : tel,
                    contrat,
                    contrat == "TITULAIRE" ? montant : 0,
                    contrat == "VACATAIRE" ? montant : 0));
                importes++;
            }
            catch (Exception ex)
            {
                erreurs.Add($"Ligne {num} : {ex.Message}");
            }
        }

        return (importes, erreurs);
    }

    public (int Importes, IReadOnlyList<string> Erreurs) ImporterAffectationsCsv(string contenuCsv)
    {
        var erreurs = new List<string>();
        var lignes = LignesCsv(contenuCsv);
        if (lignes.Count == 0)
            return (0, new[] { "Le fichier des affectations est vide." });

        int importes = 0;
        foreach (var (num, cols) in lignes)
        {
            if (EstEntete(cols, "NOM"))
                continue;

            var nom = Col(cols, 0);
            var prenoms = Col(cols, 1);
            var matiereCle = Col(cols, 2);
            var classeCle = Col(cols, 3);

            var agentId = TrouverAgentId(nom, prenoms);
            if (agentId is null)
            {
                erreurs.Add($"Ligne {num} : enseignant {nom} {prenoms} introuvable. Importez d'abord le personnel.");
                continue;
            }

            var matiereId = ResoudreMatiere(matiereCle);
            if (matiereId is null)
            {
                erreurs.Add($"Ligne {num} : matière « {matiereCle} » inconnue (ex. MMA, MATH, Francais).");
                continue;
            }

            var classeId = ResoudreClasse(classeCle);
            if (classeId is null)
            {
                erreurs.Add($"Ligne {num} : classe « {classeCle} » inconnue (ex. CLS6A, 6eme A).");
                continue;
            }

            try
            {
                Affecter(agentId, matiereId, classeId);
                importes++;
            }
            catch (InvariantException ex) when (ex.Message.Contains("déjà affecté"))
            {
                // déjà en place
            }
            catch (Exception ex)
            {
                erreurs.Add($"Ligne {num} : {ex.Message}");
            }
        }

        return (importes, erreurs);
    }

    public (int Importes, IReadOnlyList<string> Erreurs) ImporterSeancesCsv(string contenuCsv, SessionUtilisateur auteur)
    {
        var erreurs = new List<string>();
        var lignes = LignesCsv(contenuCsv);
        if (lignes.Count == 0)
            return (0, new[] { "Le fichier des séances est vide." });

        int importes = 0;
        foreach (var (num, cols) in lignes)
        {
            if (EstEntete(cols, "NOM"))
                continue;

            var nom = Col(cols, 0);
            var prenoms = Col(cols, 1);
            var matiereCle = Col(cols, 2);
            var classeCle = Col(cols, 3);
            var dateTxt = Col(cols, 4);
            var heuresTxt = Col(cols, 5);
            var faiteTxt = Col(cols, 6);
            var contenu = Col(cols, 7);

            var agentId = TrouverAgentId(nom, prenoms);
            var matiereId = ResoudreMatiere(matiereCle);
            var classeId = ResoudreClasse(classeCle);
            if (agentId is null || matiereId is null || classeId is null)
            {
                erreurs.Add($"Ligne {num} : enseignant, matière ou classe introuvable.");
                continue;
            }

            var affectationId = TrouverAffectationId(agentId, matiereId, classeId);
            if (affectationId is null)
            {
                erreurs.Add($"Ligne {num} : pas d'affectation pour {nom} / {matiereCle} / {classeCle}.");
                continue;
            }

            if (!EssayerDateIso(dateTxt, out var dateIso))
            {
                erreurs.Add($"Ligne {num} : date invalide ({dateTxt}). Format JJ/MM/AAAA.");
                continue;
            }

            if (!decimal.TryParse(heuresTxt.Replace(',', '.'), NumberStyles.Any, CultureInfo.InvariantCulture, out var heures) || heures <= 0)
            {
                erreurs.Add($"Ligne {num} : durée invalide.");
                continue;
            }

            bool faite = faiteTxt.Equals("OUI", StringComparison.OrdinalIgnoreCase)
                         || faiteTxt == "1"
                         || faiteTxt.Equals("TRUE", StringComparison.OrdinalIgnoreCase);

            if (SeanceExiste(affectationId, dateIso))
                continue;

            try
            {
                EnregistrerSeance(affectationId, dateIso, heures, faite, contenu, auteur);
                importes++;
            }
            catch (Exception ex)
            {
                erreurs.Add($"Ligne {num} : {ex.Message}");
            }
        }

        return (importes, erreurs);
    }

    private static List<(int Numero, string[] Colonnes)> LignesCsv(string contenu)
    {
        var resultat = new List<(int, string[])>();
        if (string.IsNullOrWhiteSpace(contenu))
            return resultat;

        var lignes = contenu.Split(new[] { "\r\n", "\r", "\n" }, StringSplitOptions.None);
        for (var i = 0; i < lignes.Length; i++)
        {
            var l = lignes[i].Trim();
            if (string.IsNullOrWhiteSpace(l) || l.StartsWith('#'))
                continue;
            resultat.Add((i + 1, l.Split(';')));
        }

        return resultat;
    }

    private static bool EstEntete(string[] cols, string premiereColonne)
        => Col(cols, 0).Equals(premiereColonne, StringComparison.OrdinalIgnoreCase);

    private static string Col(string[] cols, int i)
        => i >= 0 && i < cols.Length ? cols[i].Trim() : string.Empty;

    private string? TrouverAgentId(string nom, string prenoms)
    {
        var nomN = nom.Trim().ToUpperInvariant();
        var prenomsN = prenoms.Trim();
        return ListerAgents().FirstOrDefault(a =>
            a.Nom.Equals(nomN, StringComparison.OrdinalIgnoreCase)
            && a.Prenoms.Equals(prenomsN, StringComparison.OrdinalIgnoreCase))?.Id;
    }

    private string? ResoudreMatiere(string cle)
    {
        if (string.IsNullOrWhiteSpace(cle)) return null;
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT id FROM matiere
            WHERE id = $cle OR lower(code) = lower($cle) OR lower(libelle) = lower($cle)
            LIMIT 1
            """;
        cmd.Parameters.AddWithValue("$cle", cle.Trim());
        return cmd.ExecuteScalar() as string;
    }

    private string? ResoudreClasse(string cle)
    {
        if (string.IsNullOrWhiteSpace(cle)) return null;
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT id FROM classe
            WHERE id = $cle OR lower(libelle) = lower($cle)
            LIMIT 1
            """;
        cmd.Parameters.AddWithValue("$cle", cle.Trim());
        return cmd.ExecuteScalar() as string;
    }

    private string? TrouverAffectationId(string agentId, string matiereId, string classeId)
    {
        using var c = _db.Ouvrir();
        var annee = ObtenirAnneeEnCoursId(c);
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT id FROM affectation
            WHERE annee_id = $annee AND agent_id = $agent AND matiere_id = $mat AND classe_id = $cls
            LIMIT 1
            """;
        cmd.Parameters.AddWithValue("$annee", annee);
        cmd.Parameters.AddWithValue("$agent", agentId);
        cmd.Parameters.AddWithValue("$mat", matiereId);
        cmd.Parameters.AddWithValue("$cls", classeId);
        return cmd.ExecuteScalar() as string;
    }

    private bool SeanceExiste(string affectationId, string dateIso)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = "SELECT COUNT(*) FROM seance WHERE affectation_id = $a AND date_seance = $d";
        cmd.Parameters.AddWithValue("$a", affectationId);
        cmd.Parameters.AddWithValue("$d", dateIso);
        return Convert.ToInt32(cmd.ExecuteScalar()) > 0;
    }

    private static bool EssayerDateIso(string texte, out string iso)
    {
        iso = string.Empty;
        if (DateTime.TryParseExact(texte.Trim(), new[] { "dd/MM/yyyy", "yyyy-MM-dd" },
                CultureInfo.InvariantCulture, DateTimeStyles.None, out var d))
        {
            iso = d.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture);
            return true;
        }

        return false;
    }

    private static string ObtenirAnneeEnCoursId(SqliteConnection c)
    {
        using var cmd = c.CreateCommand();
        cmd.CommandText = "SELECT id FROM annee_scolaire WHERE en_cours = 1 LIMIT 1";
        var res = cmd.ExecuteScalar();
        if (res == null || res == DBNull.Value)
            throw new InvariantException("I9", "Aucune année scolaire active configurée.");
        return (string)res;
    }
}
