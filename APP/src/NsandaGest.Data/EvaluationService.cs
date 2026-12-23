using System.Globalization;
using System.Text;
using Microsoft.Data.Sqlite;
using NsandaGest.Core.Calculs;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Langue;
using NsandaGest.Core.Services;

namespace NsandaGest.Data;

public sealed class EvaluationService : IEvaluationService
{
    private readonly Database _db;
    private readonly IImpressionService? _impression;

    public EvaluationService(Database db, IImpressionService? impression = null)
    {
        _db = db;
        _impression = impression;
    }

    public IReadOnlyList<SequenceInfo> ListerSequences(string? anneeId = null)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();

        if (string.IsNullOrWhiteSpace(anneeId))
        {
            cmd.CommandText = """
                SELECT s.id, s.annee_id, s.numero, s.trimestre, s.libelle, s.date_debut, s.date_fin, s.verrouillee
                FROM sequence_eval s
                JOIN annee_scolaire a ON a.id = s.annee_id
                WHERE a.en_cours = 1
                ORDER BY s.numero ASC
                """;
        }
        else
        {
            cmd.CommandText = """
                SELECT id, annee_id, numero, trimestre, libelle, date_debut, date_fin, verrouillee
                FROM sequence_eval
                WHERE annee_id = $anneeId
                ORDER BY numero ASC
                """;
            cmd.Parameters.AddWithValue("$anneeId", anneeId);
        }

        var res = new List<SequenceInfo>();
        using var r = cmd.ExecuteReader();
        while (r.Read())
        {
            res.Add(new SequenceInfo(
                r.GetString(0),
                r.GetString(1),
                r.GetInt32(2),
                r.GetInt32(3),
                r.GetString(4),
                r.GetString(5),
                r.GetString(6),
                false
            ));
        }

        for (var i = 0; i < res.Count; i++)
        {
            var seq = res[i];
            res[i] = seq with { Verrouillee = SequenceVerrouilleePourListe(c, seq.Id) };
        }

        return res;
    }

    public IReadOnlyList<MatiereInfo> ListerMatieres()
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT id, code, libelle, domaine, coefficient,
                   COALESCE(libelle_en, ''), COALESCE(filiere, 'COMMUN'), COALESCE(cycle, 'COLLEGE')
            FROM matiere
            ORDER BY coefficient DESC, libelle ASC
            """;

        var res = new List<MatiereInfo>();
        using var r = cmd.ExecuteReader();
        while (r.Read())
            res.Add(LireMatiere(r));

        return res;
    }

    public void SaisirNote(NoteSaisie note, SessionUtilisateur auteur)
    {
        Invariants.NoteBornee(note.Valeur);

        using var c = _db.Ouvrir();
        var classeId = ClasseCouranteDeLeleve(c, note.EleveId);
        ExigerPorteeEnseignant(c, auteur, classeId, note.MatiereId);
        using var tx = c.BeginTransaction();

        bool verrouillee = EstSequenceVerrouillee(c, tx, note.SequenceId, classeId);
        Invariants.SequenceOuverte(verrouillee);

        var id = Guid.NewGuid().ToString("N");
        using (var cmd = c.CreateCommand())
        {
            cmd.Transaction = tx;
            cmd.CommandText = """
                INSERT INTO note (id, sequence_id, matiere_id, eleve_id, type_eval, valeur, saisi_par)
                VALUES ($id, $seqId, $matId, $eleveId, $typeEval, $valeur, $saisiPar)
                ON CONFLICT (sequence_id, matiere_id, type_eval, eleve_id)
                DO UPDATE SET valeur = excluded.valeur, saisi_par = excluded.saisi_par
                """;
            cmd.Parameters.AddWithValue("$id", id);
            cmd.Parameters.AddWithValue("$seqId", note.SequenceId);
            cmd.Parameters.AddWithValue("$matId", note.MatiereId);
            cmd.Parameters.AddWithValue("$eleveId", note.EleveId);
            cmd.Parameters.AddWithValue("$typeEval", note.TypeEval);
            cmd.Parameters.AddWithValue("$valeur", (object?)note.Valeur ?? DBNull.Value);
            cmd.Parameters.AddWithValue("$saisiPar", auteur.Utilisateur.Id);
            cmd.ExecuteNonQuery();
        }

        EcrireAudit(c, tx, auteur, "SAISIE", note.SequenceId, null, note.MatiereId, note.EleveId, note.TypeEval,
            note.Valeur.HasValue ? $"Note {note.TypeEval} = {note.Valeur.Value}" : $"Note {note.TypeEval} absente");

        tx.Commit();
    }

    public void EnregistrerGrille(
        string sequenceId,
        string matiereId,
        string classeId,
        IReadOnlyList<(string EleveId, string TypeEval, decimal? Note)> notes,
        SessionUtilisateur auteur)
    {
        using var c = _db.Ouvrir();
        ExigerPorteeEnseignant(c, auteur, classeId, matiereId);
        using var tx = c.BeginTransaction();

        bool verrouillee = EstSequenceVerrouillee(c, tx, sequenceId, classeId);
        Invariants.SequenceOuverte(verrouillee);

        foreach (var item in notes)
        {
            Invariants.NoteBornee(item.Note);

            var id = Guid.NewGuid().ToString("N");
            using var cmd = c.CreateCommand();
            cmd.Transaction = tx;
            cmd.CommandText = """
                INSERT INTO note (id, sequence_id, matiere_id, eleve_id, type_eval, valeur, saisi_par)
                VALUES ($id, $seqId, $matId, $eleveId, $typeEval, $valeur, $saisiPar)
                ON CONFLICT (sequence_id, matiere_id, type_eval, eleve_id)
                DO UPDATE SET valeur = excluded.valeur, saisi_par = excluded.saisi_par
                """;
            cmd.Parameters.AddWithValue("$id", id);
            cmd.Parameters.AddWithValue("$seqId", sequenceId);
            cmd.Parameters.AddWithValue("$matId", matiereId);
            cmd.Parameters.AddWithValue("$eleveId", item.EleveId);
            cmd.Parameters.AddWithValue("$typeEval", item.TypeEval);
            cmd.Parameters.AddWithValue("$valeur", (object?)item.Note ?? DBNull.Value);
            cmd.Parameters.AddWithValue("$saisiPar", auteur.Utilisateur.Id);
            cmd.ExecuteNonQuery();
        }

        EcrireAudit(c, tx, auteur, "GRILLE", sequenceId, classeId, matiereId, null, null,
            $"{notes.Count} note(s) enregistrée(s)");

        tx.Commit();
    }

    public void VerrouillerSequence(string sequenceId, SessionUtilisateur auteur)
    {
        if (auteur.Utilisateur.Role is not (Roles.Censeur or Roles.Principal or Roles.Promoteur))
            throw new InvariantException("I9", "Seul le Censeur ou le Principal peut verrouiller une séquence.");

        var portee = ContexteScolaire.PorteeEffective();
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            INSERT OR IGNORE INTO sequence_verrou (sequence_id, portee)
            VALUES ($seqId, $portee)
            """;
        cmd.Parameters.AddWithValue("$seqId", sequenceId);
        cmd.Parameters.AddWithValue("$portee", portee);
        cmd.ExecuteNonQuery();
    }

    public void DeverrouillerSequence(string sequenceId, SessionUtilisateur auteur)
    {
        if (auteur.Utilisateur.Role is not (Roles.Principal or Roles.Promoteur))
            throw new InvariantException("I9", "Seul le Principal peut déverrouiller une séquence.");

        using var c = _db.Ouvrir();
        var portee = ContexteScolaire.PorteeEffective();

        // Règle I8 : Celui qui a saisi les notes (dans cette portée) ne peut pas déverrouiller.
        using (var cmdAuteur = c.CreateCommand())
        {
            if (portee == ContexteScolaire.PorteeGlobale)
            {
                cmdAuteur.CommandText = """
                    SELECT 1 FROM note
                    WHERE sequence_id = $seqId AND saisi_par = $auteurId
                    LIMIT 1
                    """;
            }
            else
            {
                cmdAuteur.CommandText = """
                    SELECT 1 FROM note n
                    JOIN inscription i ON i.eleve_id = n.eleve_id
                    JOIN annee_scolaire a ON a.id = i.annee_id AND a.en_cours = 1
                    JOIN classe cl ON cl.id = i.classe_id
                    WHERE n.sequence_id = $seqId AND n.saisi_par = $auteurId
                      AND (
                        CASE WHEN cl.cycle IN ('MATERNELLE', 'PRIMAIRE')
                          THEN 'PRIMAIRE|' || cl.sous_systeme || '|'
                          ELSE 'SECONDAIRE|' || cl.sous_systeme || '|' || COALESCE(cl.filiere, 'GENERALE')
                        END
                      ) = $portee
                    LIMIT 1
                    """;
                cmdAuteur.Parameters.AddWithValue("$portee", portee);
            }
            cmdAuteur.Parameters.AddWithValue("$seqId", sequenceId);
            cmdAuteur.Parameters.AddWithValue("$auteurId", auteur.Utilisateur.Id);
            if (cmdAuteur.ExecuteScalar() is not null)
                throw new InvariantException("I8", "Celui qui a saisi les notes ne peut pas déverrouiller la séquence.");
        }

        using (var cmd = c.CreateCommand())
        {
            if (portee == ContexteScolaire.PorteeGlobale)
            {
                cmd.CommandText = "DELETE FROM sequence_verrou WHERE sequence_id = $seqId";
            }
            else
            {
                cmd.CommandText = "DELETE FROM sequence_verrou WHERE sequence_id = $seqId AND portee = $portee";
                cmd.Parameters.AddWithValue("$portee", portee);
            }
            cmd.Parameters.AddWithValue("$seqId", sequenceId);
            cmd.ExecuteNonQuery();
        }
    }

    public IReadOnlyList<NoteSaisie> ObtenirNotesClasseMatiere(string sequenceId, string classeId, string matiereId)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT n.sequence_id, n.matiere_id, n.eleve_id, n.type_eval, n.valeur
            FROM note n
            JOIN inscription i ON i.eleve_id = n.eleve_id
            WHERE n.sequence_id = $seqId
              AND n.matiere_id = $matId
              AND i.classe_id = $classeId
            """;
        cmd.Parameters.AddWithValue("$seqId", sequenceId);
        cmd.Parameters.AddWithValue("$matId", matiereId);
        cmd.Parameters.AddWithValue("$classeId", classeId);

        var res = new List<NoteSaisie>();
        using var r = cmd.ExecuteReader();
        while (r.Read())
        {
            var seqId = r.GetString(0);
            var matId = r.GetString(1);
            var eleveId = r.GetString(2);
            var typeEval = r.GetString(3);
            decimal? val = r.IsDBNull(4) ? null : Convert.ToDecimal(r.GetDouble(4));

            res.Add(new NoteSaisie(seqId, matId, eleveId, typeEval, val));
        }

        return res;
    }

    public BulletinSynthese CalculerBulletin(string inscriptionId, string sequenceId)
    {
        string classeId;
        using (var c = _db.Ouvrir())
        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = "SELECT classe_id FROM inscription WHERE id = $insId LIMIT 1";
            cmd.Parameters.AddWithValue("$insId", inscriptionId);
            var obj = cmd.ExecuteScalar();
            if (obj is null)
                throw new InvariantException("I9", "Inscription introuvable.");
            classeId = (string)obj;
        }

        var bulletinsClasse = CalculerBulletinsClasse(classeId, sequenceId);
        var bulletin = bulletinsClasse.FirstOrDefault(b => b.InscriptionId == inscriptionId);
        if (bulletin is null)
            throw new InvariantException("I9", "Élève introuvable dans cette classe.");

        return bulletin;
    }

    public IReadOnlyList<BulletinSynthese> CalculerBulletinsClasse(string classeId, string sequenceId)
    {
        using var c = _db.Ouvrir();

        // 1. Informations de la séquence
        string sequenceLibelle;
        string seqDateDebut;
        string seqDateFin;
        int seqNumero = 1;
        int seqTrimestre = 1;
        string seqAnneeId = string.Empty;
        using (var cmdSeq = c.CreateCommand())
        {
            cmdSeq.CommandText = "SELECT libelle, date_debut, date_fin, numero, trimestre, annee_id FROM sequence_eval WHERE id = $seqId LIMIT 1";
            cmdSeq.Parameters.AddWithValue("$seqId", sequenceId);
            using var rSeq = cmdSeq.ExecuteReader();
            if (!rSeq.Read())
                throw new InvariantException("I9", "Séquence introuvable.");
            sequenceLibelle = rSeq.GetString(0);
            seqDateDebut = rSeq.GetString(1);
            seqDateFin = rSeq.GetString(2);
            seqNumero = rSeq.GetInt32(3);
            seqTrimestre = rSeq.GetInt32(4);
            seqAnneeId = rSeq.GetString(5);
        }

        ClasseInfo? classeInfo = null;
        using (var cmdCl = c.CreateCommand())
        {
            cmdCl.CommandText = """
                SELECT id, niveau, libelle, cycle, sous_systeme, ordre_affichage, filiere
                FROM classe WHERE id = $id LIMIT 1
                """;
            cmdCl.Parameters.AddWithValue("$id", classeId);
            using var rCl = cmdCl.ExecuteReader();
            if (rCl.Read())
            {
                classeInfo = new ClasseInfo(
                    rCl.GetString(0),
                    rCl.GetString(1),
                    rCl.GetString(2),
                    rCl.IsDBNull(3) ? CycleScolaire.College : rCl.GetString(3),
                    rCl.IsDBNull(4) ? SousSystemeScolaire.Francophone : rCl.GetString(4),
                    rCl.IsDBNull(5) ? 0 : rCl.GetInt32(5),
                    rCl.IsDBNull(6) ? FiliereScolaire.Generale : rCl.GetString(6));
            }
        }

        if (classeInfo is not null)
        {
            sequenceLibelle = new SequenceInfo(sequenceId, seqAnneeId, seqNumero, seqTrimestre, sequenceLibelle, seqDateDebut, seqDateFin, false)
                .LibellePour(classeInfo.SousSysteme);
            if (Pedagogie.EstAnglophone(classeInfo.SousSysteme) && !string.IsNullOrWhiteSpace(seqAnneeId))
            {
                using var cmdPeriode = c.CreateCommand();
                cmdPeriode.CommandText = """
                    SELECT MIN(date_debut), MAX(date_fin)
                    FROM sequence_eval
                    WHERE annee_id = $annee AND trimestre = $trim
                    """;
                cmdPeriode.Parameters.AddWithValue("$annee", seqAnneeId);
                cmdPeriode.Parameters.AddWithValue("$trim", seqTrimestre > 0 ? seqTrimestre : Math.Max(1, (seqNumero + 1) / 2));
                using var rPer = cmdPeriode.ExecuteReader();
                if (rPer.Read() && !rPer.IsDBNull(0) && !rPer.IsDBNull(1))
                {
                    seqDateDebut = rPer.GetString(0);
                    seqDateFin = rPer.GetString(1);
                }
            }
        }

        // 2. Matières du cycle et de la filière de la classe
        var matieres = new List<MatiereInfo>();
        using (var cmdMat = c.CreateCommand())
        {
            cmdMat.CommandText = """
                SELECT id, code, libelle, domaine, coefficient,
                       COALESCE(libelle_en, ''), COALESCE(filiere, 'COMMUN'), COALESCE(cycle, 'COLLEGE')
                FROM matiere
                ORDER BY coefficient DESC, libelle ASC
                """;
            using var rMat = cmdMat.ExecuteReader();
            while (rMat.Read())
            {
                var m = LireMatiere(rMat);
                if (classeInfo is null || m.AdmisePour(classeInfo))
                    matieres.Add(m);
            }
        }

        var eleves = new List<EleveRaw>();
        using (var cmdEleves = c.CreateCommand())
        {
            cmdEleves.CommandText = """
                SELECT i.id, e.id, e.matricule, e.nom, e.prenoms, cl.libelle,
                       cl.cycle, cl.filiere, e.matricule_ministere, e.photo_chemin
                FROM inscription i
                JOIN eleve e ON e.id = i.eleve_id
                JOIN classe cl ON cl.id = i.classe_id
                WHERE i.classe_id = $classeId
                ORDER BY e.nom ASC, e.prenoms ASC
                """;
            cmdEleves.Parameters.AddWithValue("$classeId", classeId);
            using var rEleve = cmdEleves.ExecuteReader();
            while (rEleve.Read())
            {
                eleves.Add(new EleveRaw(
                    rEleve.GetString(0),
                    rEleve.GetString(1),
                    rEleve.GetString(2),
                    rEleve.GetString(3),
                    rEleve.GetString(4),
                    rEleve.GetString(5),
                    rEleve.IsDBNull(6) ? CycleScolaire.College : rEleve.GetString(6),
                    rEleve.IsDBNull(7) ? FiliereScolaire.Generale : rEleve.GetString(7),
                    rEleve.IsDBNull(8) ? null : rEleve.GetString(8),
                    rEleve.IsDBNull(9) ? null : rEleve.GetString(9)));
            }
        }

        if (eleves.Count == 0)
            return Array.Empty<BulletinSynthese>();

        string classeLibelle = eleves[0].ClasseLibelle;

        // 4. Notes de tous les élèves de la classe pour la séquence
        var notesDict = new Dictionary<(string EleveId, string MatiereId, string TypeEval), decimal?>();
        using (var cmdNotes = c.CreateCommand())
        {
            cmdNotes.CommandText = """
                SELECT n.eleve_id, n.matiere_id, n.type_eval, n.valeur
                FROM note n
                JOIN inscription i ON i.eleve_id = n.eleve_id
                WHERE n.sequence_id = $seqId AND i.classe_id = $classeId
                """;
            cmdNotes.Parameters.AddWithValue("$seqId", sequenceId);
            cmdNotes.Parameters.AddWithValue("$classeId", classeId);
            using var rNote = cmdNotes.ExecuteReader();
            while (rNote.Read())
            {
                var elId = rNote.GetString(0);
                var mId = rNote.GetString(1);
                var tEval = rNote.GetString(2);
                decimal? val = rNote.IsDBNull(3) ? null : Convert.ToDecimal(rNote.GetDouble(3));
                notesDict[(elId, mId, tEval)] = val;
            }
        }

        // 5. Absences et sanctions par inscription (filtrées sur [date_debut, date_fin] de la séquence)
        // TotalAbsences = nombre de jours d'absence (justifiées ou non) sur la période de la séquence.
        var absencesDict = new Dictionary<string, int>();
        using (var cmdAbs = c.CreateCommand())
        {
            cmdAbs.CommandText = """
                SELECT a.inscription_id, COUNT(*)
                FROM absence a
                JOIN inscription i ON i.id = a.inscription_id
                WHERE i.classe_id = $classeId
                  AND a.date_absence >= $dateDebut AND a.date_absence <= $dateFin
                GROUP BY a.inscription_id
                """;
            cmdAbs.Parameters.AddWithValue("$classeId", classeId);
            cmdAbs.Parameters.AddWithValue("$dateDebut", seqDateDebut);
            cmdAbs.Parameters.AddWithValue("$dateFin", seqDateFin);
            using var rAbs = cmdAbs.ExecuteReader();
            while (rAbs.Read())
            {
                absencesDict[rAbs.GetString(0)] = rAbs.GetInt32(1);
            }
        }

        var sanctionsDict = new Dictionary<string, int>();
        using (var cmdSanc = c.CreateCommand())
        {
            cmdSanc.CommandText = """
                SELECT s.inscription_id, COUNT(*)
                FROM sanction s
                JOIN inscription i ON i.id = s.inscription_id
                WHERE i.classe_id = $classeId
                  AND s.date_sanction >= $dateDebut AND s.date_sanction <= $dateFin
                GROUP BY s.inscription_id
                """;
            cmdSanc.Parameters.AddWithValue("$classeId", classeId);
            cmdSanc.Parameters.AddWithValue("$dateDebut", seqDateDebut);
            cmdSanc.Parameters.AddWithValue("$dateFin", seqDateFin);
            using var rSanc = cmdSanc.ExecuteReader();
            while (rSanc.Read())
            {
                sanctionsDict[rSanc.GetString(0)] = rSanc.GetInt32(1);
            }
        }

        // 6. Calcul des lignes matières et moyennes de chaque élève
        var intermediateList = new List<(
            EleveRaw Eleve,
            List<LigneBulletinMatiere> LignesMatieres,
            decimal? MoyenneGenerale
        )>();

        foreach (var e in eleves)
        {
            var lignes = new List<LigneBulletinMatiere>();
            foreach (var m in matieres)
            {
                var anglo = classeInfo is not null && Pedagogie.EstAnglophone(classeInfo.SousSysteme);
                decimal? noteInt;
                decimal? noteDev;
                decimal? noteSeq;
                bool aAuMoinsUneNoteSaisie;
                (string TypeEval, decimal? Note)[] evals;

                if (anglo)
                {
                    notesDict.TryGetValue((e.EleveId, m.Id, TypeEval.Ca), out noteInt);
                    noteDev = null;
                    notesDict.TryGetValue((e.EleveId, m.Id, TypeEval.Exam), out noteSeq);
                    aAuMoinsUneNoteSaisie = notesDict.ContainsKey((e.EleveId, m.Id, TypeEval.Ca)
                        ) || notesDict.ContainsKey((e.EleveId, m.Id, TypeEval.Exam));
                    evals =
                    [
                        (TypeEval.Ca, noteInt),
                        (TypeEval.Exam, noteSeq)
                    ];
                }
                else
                {
                    notesDict.TryGetValue((e.EleveId, m.Id, TypeEval.Interrogation), out noteInt);
                    notesDict.TryGetValue((e.EleveId, m.Id, TypeEval.Devoir), out noteDev);
                    notesDict.TryGetValue((e.EleveId, m.Id, TypeEval.Sequentialle), out noteSeq);
                    aAuMoinsUneNoteSaisie = notesDict.ContainsKey((e.EleveId, m.Id, TypeEval.Interrogation))
                        || notesDict.ContainsKey((e.EleveId, m.Id, TypeEval.Devoir))
                        || notesDict.ContainsKey((e.EleveId, m.Id, TypeEval.Sequentialle));
                    evals =
                    [
                        (TypeEval.Interrogation, noteInt),
                        (TypeEval.Devoir, noteDev),
                        (TypeEval.Sequentialle, noteSeq)
                    ];
                }

                decimal? moyMatiere = aAuMoinsUneNoteSaisie ? Pedagogie.MoyenneMatiere(evals) : null;
                bool evaluee = moyMatiere is not null;
                var ss = classeInfo?.SousSysteme;
                string appreciation = evaluee ? Pedagogie.Appreciation(moyMatiere!.Value, ss) : string.Empty;
                string? grade = evaluee ? Pedagogie.Mention(moyMatiere!.Value, ss) : null;

                lignes.Add(new LigneBulletinMatiere(
                    m.Id,
                    m.Code,
                    classeInfo is null ? m.Libelle : m.LibellePour(classeInfo.SousSysteme),
                    m.Domaine,
                    m.Coefficient,
                    noteInt,
                    noteDev,
                    noteSeq,
                    moyMatiere,
                    evaluee,
                    null,
                    appreciation,
                    grade));
            }

            var matieresCalcules = lignes
                .Select(l => new MoyenneMatiere(l.Moyenne, l.Coefficient, l.Evaluee))
                .ToList();

            decimal? moyGenerale = Pedagogie.MoyenneGenerale(matieresCalcules);
            intermediateList.Add((e, lignes, moyGenerale));
        }

        // 7. Calcul des rangs généraux avec Pedagogie.Ranger
        var classement = Pedagogie.Ranger(intermediateList.Select(x => (x.Eleve.EleveId, x.MoyenneGenerale)));
        var classementDict = classement.ToDictionary(r => r.EleveId);
        int effectifClasse = classement.Count(r => !r.NonClasse);

        // 8. Calcul des rangs par matière
        foreach (var m in matieres)
        {
            var notesMatiereEleves = intermediateList
                .Select(item =>
                {
                    var lm = item.LignesMatieres.First(l => l.MatiereId == m.Id);
                    return (item.Eleve.EleveId, lm.Moyenne);
                })
                .ToList();

            var rangsMatiere = Pedagogie.Ranger(notesMatiereEleves).ToDictionary(r => r.EleveId);

            foreach (var item in intermediateList)
            {
                var idx = item.LignesMatieres.FindIndex(l => l.MatiereId == m.Id);
                var l = item.LignesMatieres[idx];
                int? rangM = null;
                if (rangsMatiere.TryGetValue(item.Eleve.EleveId, out var rm) && !rm.NonClasse)
                {
                    rangM = rm.Rang;
                }

                item.LignesMatieres[idx] = l with { RangMatiere = rangM };
            }
        }

        // 9. Assemblage des synthèses finales
        var dateAujourdhui = DateTime.Now.ToString("yyyy-MM-dd");
        var resultats = new List<BulletinSynthese>();

        foreach (var item in intermediateList)
        {
            var cl = classementDict[item.Eleve.EleveId];
            var ssClasse = classeInfo?.SousSysteme ?? SousSystemeScolaire.Francophone;
            string mention = item.MoyenneGenerale is not null
                ? Pedagogie.Mention(item.MoyenneGenerale.Value, ssClasse)
                : (Pedagogie.EstAnglophone(ssClasse) ? "Unranked" : "Non classé");

            int nbAbs = absencesDict.GetValueOrDefault(item.Eleve.InscriptionId, 0);
            int nbSanc = sanctionsDict.GetValueOrDefault(item.Eleve.InscriptionId, 0);

            string qrTexte = $"{item.Eleve.Matricule}|{(item.MoyenneGenerale?.ToString("0.00", CultureInfo.InvariantCulture) ?? "NC")}|{dateAujourdhui}";

            resultats.Add(new BulletinSynthese(
                item.Eleve.InscriptionId,
                item.Eleve.EleveId,
                item.Eleve.Matricule,
                item.Eleve.Nom,
                item.Eleve.Prenoms,
                classeId,
                classeLibelle,
                sequenceId,
                sequenceLibelle,
                item.LignesMatieres,
                item.MoyenneGenerale,
                cl.NonClasse ? null : cl.Rang,
                effectifClasse,
                cl.ExAequo,
                cl.NonClasse,
                mention,
                nbAbs,
                nbSanc,
                qrTexte,
                item.Eleve.Cycle,
                item.Eleve.Filiere,
                item.Eleve.MatriculeMinistere,
                item.Eleve.PhotoChemin,
                classeInfo?.SousSysteme ?? SousSystemeScolaire.Francophone));
        }

        return resultats;
    }

    public string ExporterFeuilleNotesCsv(string sequenceId, string classeId, string matiereId)
    {
        using var c = _db.Ouvrir();

        // 1. Informations d'en-tête
        string anneeCode;
        using (var cmdAnnee = c.CreateCommand())
        {
            cmdAnnee.CommandText = "SELECT code FROM annee_scolaire WHERE en_cours = 1 LIMIT 1";
            var obj = cmdAnnee.ExecuteScalar();
            anneeCode = obj?.ToString() ?? "2026-2027";
        }

        var eleves = new List<EleveCsv>();
        using (var cmdEl = c.CreateCommand())
        {
            cmdEl.CommandText = """
                SELECT e.id, e.matricule, e.nom, e.prenoms, e.sexe
                FROM inscription i
                JOIN eleve e ON e.id = i.eleve_id
                WHERE i.classe_id = $classeId
                ORDER BY e.nom ASC, e.prenoms ASC
                """;
            cmdEl.Parameters.AddWithValue("$classeId", classeId);
            using var r = cmdEl.ExecuteReader();
            while (r.Read())
            {
                eleves.Add(new EleveCsv(
                    r.GetString(0),
                    r.GetString(1),
                    r.GetString(2),
                    r.GetString(3),
                    r.GetString(4)));
            }
        }

        // 3. Notes existantes
        var notesExistantes = new Dictionary<(string EleveId, string TypeEval), decimal?>();
        using (var cmdN = c.CreateCommand())
        {
            cmdN.CommandText = """
                SELECT n.eleve_id, n.type_eval, n.valeur
                FROM note n
                JOIN inscription i ON i.eleve_id = n.eleve_id
                WHERE n.sequence_id = $seqId AND n.matiere_id = $matId AND i.classe_id = $classeId
                """;
            cmdN.Parameters.AddWithValue("$seqId", sequenceId);
            cmdN.Parameters.AddWithValue("$matId", matiereId);
            cmdN.Parameters.AddWithValue("$classeId", classeId);
            using var r = cmdN.ExecuteReader();
            while (r.Read())
            {
                var elId = r.GetString(0);
                var tEval = r.GetString(1);
                decimal? val = r.IsDBNull(2) ? null : Convert.ToDecimal(r.GetDouble(2));
                notesExistantes[(elId, tEval)] = val;
            }
        }

        var sb = new StringBuilder();
        sb.AppendLine("# NSANDA-GEST — FEUILLE DE NOTES");
        sb.AppendLine($"# ANNEE_ID={anneeCode}");
        sb.AppendLine($"# SEQUENCE_ID={sequenceId}");
        sb.AppendLine($"# CLASSE_ID={classeId}");
        sb.AppendLine($"# MATIERE_ID={matiereId}");
        sb.AppendLine($"# DATE={DateTime.Now:yyyy-MM-dd}");
        sb.AppendLine("MATRICULE;NOM;PRENOMS;SEXE;NOTE_1;NOTE_2;NOTE_3;OBSERVATION");

        foreach (var el in eleves)
        {
            string n1 = FormaterNoteCsv(notesExistantes, el.EleveId, TypeEval.Interrogation);
            string n2 = FormaterNoteCsv(notesExistantes, el.EleveId, TypeEval.Devoir);
            string n3 = FormaterNoteCsv(notesExistantes, el.EleveId, TypeEval.Sequentialle);

            sb.AppendLine($"{el.Matricule};{el.Nom};{el.Prenoms};{el.Sexe};{n1};{n2};{n3};");
        }

        return sb.ToString();
    }

    public byte[] ExporterFeuilleNotesPdf(string sequenceId, string classeId, string matiereId)
    {
        using var c = _db.Ouvrir();

        string denomination = "Collège Polyvalent Bilingue NSANDAMOUN";
        string sigle = "CSPBN";
        string devise = "Travail - Rigueur - Réussite";
        string localite = LocaliteEcole.Affichee;
        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = "SELECT denomination, sigle, devise, localite FROM etablissement LIMIT 1";
            using var rEtb = cmd.ExecuteReader();
            if (rEtb.Read())
            {
                if (!rEtb.IsDBNull(0)) denomination = rEtb.GetString(0);
                if (!rEtb.IsDBNull(1)) sigle = rEtb.GetString(1);
                if (!rEtb.IsDBNull(2)) devise = rEtb.GetString(2);
                if (!rEtb.IsDBNull(3)) localite = rEtb.GetString(3);
            }
        }

        string annee = "2026-2027";
        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = "SELECT code FROM annee_scolaire WHERE en_cours = 1 LIMIT 1";
            var o = cmd.ExecuteScalar();
            if (o is string s) annee = s;
        }

        string sequenceLibelle = sequenceId;
        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = "SELECT libelle FROM sequence_eval WHERE id = $id LIMIT 1";
            cmd.Parameters.AddWithValue("$id", sequenceId);
            var o = cmd.ExecuteScalar();
            if (o is string s) sequenceLibelle = s;
        }

        string classeLibelle = classeId;
        string cycle = "";
        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = "SELECT libelle, cycle FROM classe WHERE id = $id LIMIT 1";
            cmd.Parameters.AddWithValue("$id", classeId);
            using var rCls = cmd.ExecuteReader();
            if (rCls.Read())
            {
                classeLibelle = rCls.GetString(0);
                if (!rCls.IsDBNull(1)) cycle = rCls.GetString(1);
            }
        }
        bool estPrimaire = cycle is CycleScolaire.Maternelle or CycleScolaire.Primaire;

        string matiereLibelle = matiereId;
        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = "SELECT libelle, COALESCE(libelle_en, '') FROM matiere WHERE id = $id LIMIT 1";
            cmd.Parameters.AddWithValue("$id", matiereId);
            using var rMat = cmd.ExecuteReader();
            if (rMat.Read())
            {
                var fr = rMat.GetString(0);
                var en = rMat.IsDBNull(1) ? "" : rMat.GetString(1);
                matiereLibelle = LangueUi.EstAnglais && !string.IsNullOrWhiteSpace(en) ? en : fr;
            }
        }

        var eleves = new List<EleveCsv>();
        using (var cmdEl = c.CreateCommand())
        {
            cmdEl.CommandText = """
                SELECT e.id, e.matricule, e.nom, e.prenoms, e.sexe
                FROM inscription i
                JOIN eleve e ON e.id = i.eleve_id
                WHERE i.classe_id = $classeId
                ORDER BY e.nom ASC, e.prenoms ASC
                """;
            cmdEl.Parameters.AddWithValue("$classeId", classeId);
            using var r = cmdEl.ExecuteReader();
            while (r.Read())
            {
                eleves.Add(new EleveCsv(
                    r.GetString(0), r.GetString(1), r.GetString(2), r.GetString(3), r.GetString(4)));
            }
        }

        var notesExistantes = new Dictionary<(string EleveId, string TypeEval), decimal?>();
        using (var cmdN = c.CreateCommand())
        {
            cmdN.CommandText = """
                SELECT n.eleve_id, n.type_eval, n.valeur
                FROM note n
                JOIN inscription i ON i.eleve_id = n.eleve_id
                WHERE n.sequence_id = $seqId AND n.matiere_id = $matId AND i.classe_id = $classeId
                """;
            cmdN.Parameters.AddWithValue("$seqId", sequenceId);
            cmdN.Parameters.AddWithValue("$matId", matiereId);
            cmdN.Parameters.AddWithValue("$classeId", classeId);
            using var r = cmdN.ExecuteReader();
            while (r.Read())
            {
                notesExistantes[(r.GetString(0), r.GetString(1))] =
                    r.IsDBNull(2) ? null : Convert.ToDecimal(r.GetDouble(2));
            }
        }

        var lignes = eleves.Select(el => new PdfFeuilleNotesRenderer.LigneFeuille(
            el.Matricule,
            el.Nom,
            el.Prenoms,
            FormaterNoteCsv(notesExistantes, el.EleveId, TypeEval.Interrogation),
            FormaterNoteCsv(notesExistantes, el.EleveId, TypeEval.Devoir),
            FormaterNoteCsv(notesExistantes, el.EleveId, TypeEval.Sequentialle))).ToList();

        return PdfFeuilleNotesRenderer.Generer(
            denomination, annee, sequenceLibelle, classeLibelle, matiereLibelle,
            sequenceId, classeId, matiereId, lignes,
            sigle, devise, localite, estPrimaire);
    }

    public (int Importees, IReadOnlyList<string> Erreurs) ImporterFeuilleNotesCsv(string contenuCsv, SessionUtilisateur auteur)
    {
        var erreurs = new List<string>();
        if (string.IsNullOrWhiteSpace(contenuCsv))
        {
            erreurs.Add("Le fichier CSV est vide.");
            return (0, erreurs);
        }

        string? sequenceId = null;
        string? classeId = null;
        string? matiereId = null;

        var lignes = contenuCsv.Split(new[] { "\r\n", "\r", "\n" }, StringSplitOptions.None);
        var lignesDonnees = new List<(int NumLigne, string Ligne)>();

        for (int i = 0; i < lignes.Length; i++)
        {
            var l = lignes[i].Trim();
            if (string.IsNullOrWhiteSpace(l)) continue;

            if (l.StartsWith("#"))
            {
                var entete = l.TrimStart('#', ' ').Trim();
                if (entete.StartsWith("SEQUENCE_ID=", StringComparison.OrdinalIgnoreCase))
                    sequenceId = entete.Substring("SEQUENCE_ID=".Length).Trim();
                else if (entete.StartsWith("CLASSE_ID=", StringComparison.OrdinalIgnoreCase))
                    classeId = entete.Substring("CLASSE_ID=".Length).Trim();
                else if (entete.StartsWith("MATIERE_ID=", StringComparison.OrdinalIgnoreCase))
                    matiereId = entete.Substring("MATIERE_ID=".Length).Trim();
                continue;
            }

            if (l.StartsWith("SCEAU HMAC", StringComparison.OrdinalIgnoreCase))
                continue;

            if (l.StartsWith("MATRICULE", StringComparison.OrdinalIgnoreCase))
                continue;

            lignesDonnees.Add((i + 1, l));
        }

        if (string.IsNullOrWhiteSpace(sequenceId) || string.IsNullOrWhiteSpace(classeId) || string.IsNullOrWhiteSpace(matiereId))
        {
            erreurs.Add("Les métadonnées de la feuille (séquence, classe ou matière) sont manquantes dans l'en-tête.");
            return (0, erreurs);
        }

        using var c = _db.Ouvrir();
        try
        {
            ExigerPorteeEnseignant(c, auteur, classeId, matiereId);
        }
        catch (InvariantException ex)
        {
            erreurs.Add(ex.Message);
            return (0, erreurs);
        }
        using var tx = c.BeginTransaction();

        // Contrôle I6 : Séquence verrouillée -> refus global
        bool verrouillee = EstSequenceVerrouillee(c, tx, sequenceId, classeId);
        if (verrouillee)
        {
            Invariants.SequenceOuverte(verrouillee);
        }

        // Charger les élèves de la classe
        var elevesClasse = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        using (var cmdEl = c.CreateCommand())
        {
            cmdEl.Transaction = tx;
            cmdEl.CommandText = """
                SELECT e.matricule, e.id
                FROM inscription i
                JOIN eleve e ON e.id = i.eleve_id
                WHERE i.classe_id = $classeId
                """;
            cmdEl.Parameters.AddWithValue("$classeId", classeId);
            using var r = cmdEl.ExecuteReader();
            while (r.Read())
            {
                elevesClasse[r.GetString(0)] = r.GetString(1);
            }
        }

        var notesAInserer = new List<(string EleveId, string TypeEval, decimal? Valeur)>();

        foreach (var item in lignesDonnees)
        {
            var cols = item.Ligne.Split(';');
            if (cols.Length < 7)
            {
                erreurs.Add($"Ligne {item.NumLigne} : nombre de colonnes insuffisant.");
                continue;
            }

            var matricule = cols[0].Trim();
            if (string.IsNullOrWhiteSpace(matricule)) continue;

            if (!elevesClasse.TryGetValue(matricule, out var eleveId))
            {
                erreurs.Add($"Ligne {item.NumLigne} : le matricule '{matricule}' n'appartient pas à la classe sélectionnée.");
                continue;
            }

            // NOTE_1 = INT, NOTE_2 = DEV, NOTE_3 = SEQ
            TraiterColonneNote(cols[4], TypeEval.Interrogation, eleveId, item.NumLigne, "Interrogation", notesAInserer, erreurs);
            TraiterColonneNote(cols[5], TypeEval.Devoir, eleveId, item.NumLigne, "Devoir", notesAInserer, erreurs);
            TraiterColonneNote(cols[6], TypeEval.Sequentialle, eleveId, item.NumLigne, "Séquentielle", notesAInserer, erreurs);
        }

        // Si erreurs : tout ou rien (rollback)
        if (erreurs.Count > 0)
        {
            tx.Rollback();
            return (0, erreurs);
        }

        // Écriture atomique
        foreach (var note in notesAInserer)
        {
            var id = Guid.NewGuid().ToString("N");
            using var cmd = c.CreateCommand();
            cmd.Transaction = tx;
            cmd.CommandText = """
                INSERT INTO note (id, sequence_id, matiere_id, eleve_id, type_eval, valeur, saisi_par)
                VALUES ($id, $seqId, $matId, $eleveId, $typeEval, $valeur, $saisiPar)
                ON CONFLICT (sequence_id, matiere_id, type_eval, eleve_id)
                DO UPDATE SET valeur = excluded.valeur, saisi_par = excluded.saisi_par
                """;
            cmd.Parameters.AddWithValue("$id", id);
            cmd.Parameters.AddWithValue("$seqId", sequenceId);
            cmd.Parameters.AddWithValue("$matId", matiereId);
            cmd.Parameters.AddWithValue("$eleveId", note.EleveId);
            cmd.Parameters.AddWithValue("$typeEval", note.TypeEval);
            cmd.Parameters.AddWithValue("$valeur", (object?)note.Valeur ?? DBNull.Value);
            cmd.Parameters.AddWithValue("$saisiPar", auteur.Utilisateur.Id);
            cmd.ExecuteNonQuery();
        }

        EcrireAudit(c, tx, auteur, "IMPORT", sequenceId, classeId, matiereId, null, null,
            $"{notesAInserer.Count} note(s) importée(s)");

        tx.Commit();
        return (notesAInserer.Count, Array.Empty<string>());
    }

    public IReadOnlyList<AuditNoteInfo> ListerJournalAudit(int max = 80)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT id, date_heure, utilisateur, action, sequence_id, classe_id, matiere_id, detail
            FROM journal_audit_notes
            ORDER BY date_heure DESC
            LIMIT $max
            """;
        cmd.Parameters.AddWithValue("$max", max);

        var liste = new List<AuditNoteInfo>();
        try
        {
            using var r = cmd.ExecuteReader();
            while (r.Read())
            {
                liste.Add(new AuditNoteInfo(
                    r.GetString(0),
                    r.GetString(1),
                    r.GetString(2),
                    r.GetString(3),
                    r.IsDBNull(4) ? null : r.GetString(4),
                    r.IsDBNull(5) ? null : r.GetString(5),
                    r.IsDBNull(6) ? null : r.GetString(6),
                    r.IsDBNull(7) ? string.Empty : r.GetString(7)));
            }
        }
        catch (SqliteException)
        {
            // Table absente sur une vieille base : migration au prochain démarrage
        }

        return liste;
    }

    private static void EcrireAudit(
        SqliteConnection c,
        SqliteTransaction? tx,
        SessionUtilisateur auteur,
        string action,
        string? sequenceId,
        string? classeId,
        string? matiereId,
        string? eleveId,
        string? typeEval,
        string detail)
    {
        using var cmd = c.CreateCommand();
        cmd.Transaction = tx;
        cmd.CommandText = """
            INSERT INTO journal_audit_notes
                (id, date_heure, utilisateur, action, sequence_id, classe_id, matiere_id, eleve_id, type_eval, detail)
            VALUES
                ($id, $quand, $user, $action, $seq, $classe, $mat, $eleve, $type, $detail)
            """;
        cmd.Parameters.AddWithValue("$id", Guid.NewGuid().ToString("N"));
        cmd.Parameters.AddWithValue("$quand", DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss", CultureInfo.InvariantCulture));
        cmd.Parameters.AddWithValue("$user", auteur.Utilisateur.Identifiant);
        cmd.Parameters.AddWithValue("$action", action);
        cmd.Parameters.AddWithValue("$seq", (object?)sequenceId ?? DBNull.Value);
        cmd.Parameters.AddWithValue("$classe", (object?)classeId ?? DBNull.Value);
        cmd.Parameters.AddWithValue("$mat", (object?)matiereId ?? DBNull.Value);
        cmd.Parameters.AddWithValue("$eleve", (object?)eleveId ?? DBNull.Value);
        cmd.Parameters.AddWithValue("$type", (object?)typeEval ?? DBNull.Value);
        cmd.Parameters.AddWithValue("$detail", detail);
        try
        {
            cmd.ExecuteNonQuery();
        }
        catch (SqliteException)
        {
            // Ne jamais bloquer la saisie si le journal n'est pas encore migré
        }
    }

    private static void TraiterColonneNote(
        string texte,
        string typeEval,
        string eleveId,
        int numLigne,
        string nomEval,
        List<(string EleveId, string TypeEval, decimal? Valeur)> destination,
        List<string> erreurs)
    {
        var raw = texte.Trim();
        if (string.IsNullOrEmpty(raw))
            return; // Cellule vide : ne pas écraser

        if (string.Equals(raw, "ABS", StringComparison.OrdinalIgnoreCase))
        {
            destination.Add((eleveId, typeEval, 0m));
            return;
        }

        if (string.Equals(raw, "ABJ", StringComparison.OrdinalIgnoreCase))
        {
            destination.Add((eleveId, typeEval, null));
            return;
        }

        // Remplacement virgule par point pour parse
        var normalise = raw.Replace(',', '.');
        if (decimal.TryParse(normalise, NumberStyles.Number, CultureInfo.InvariantCulture, out var val))
        {
            if (val < 0 || val > 20)
            {
                erreurs.Add($"Ligne {numLigne} : la note {raw} n’est pas acceptée (maximum 20).");
                return;
            }

            destination.Add((eleveId, typeEval, val));
        }
        else
        {
            erreurs.Add($"Ligne {numLigne} : valeur '{raw}' invalide pour {nomEval}.");
        }
    }

    private static string FormaterNoteCsv(Dictionary<(string EleveId, string TypeEval), decimal?> notes, string eleveId, string typeEval)
    {
        if (!notes.TryGetValue((eleveId, typeEval), out var note))
            return string.Empty;

        if (note is null)
            return "ABJ";

        return note.Value.ToString("0.##", CultureInfo.InvariantCulture);
    }

    private static string? ClasseCouranteDeLeleve(SqliteConnection c, string eleveId)
    {
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT i.classe_id
            FROM inscription i
            JOIN annee_scolaire a ON a.id = i.annee_id AND a.en_cours = 1
            WHERE i.eleve_id = $eleve
            LIMIT 1
            """;
        cmd.Parameters.AddWithValue("$eleve", eleveId);
        return cmd.ExecuteScalar() as string;
    }

    private static void ExigerPorteeEnseignant(
        SqliteConnection c,
        SessionUtilisateur auteur,
        string? classeId,
        string matiereId)
    {
        if (auteur.Utilisateur.Role != Roles.Enseignant)
            return;

        if (string.IsNullOrWhiteSpace(classeId) || string.IsNullOrWhiteSpace(matiereId))
            throw new InvariantException("I9", "Cet enseignant ne peut saisir que les notes de sa classe et de sa matière.");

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

        var agentIds = agents
            .Where(a => a.UtilisateurId == auteur.Utilisateur.Id
                        || IdentiteEnseignant.Correspond(auteur.Utilisateur.NomComplet, a.Nom, a.Prenoms))
            .Select(a => a.Id)
            .ToHashSet();

        if (agentIds.Count == 0)
            throw new InvariantException("I9", "Aucune classe ne vous est affectée. Demandez au censeur de vous attribuer un cours.");

        using var verif = c.CreateCommand();
        verif.CommandText = """
            SELECT agent_id
            FROM affectation af
            JOIN annee_scolaire a ON a.id = af.annee_id AND a.en_cours = 1
            WHERE af.classe_id = $cls AND af.matiere_id = $mat
            """;
        verif.Parameters.AddWithValue("$cls", classeId);
        verif.Parameters.AddWithValue("$mat", matiereId);
        using var lect = verif.ExecuteReader();
        var autorise = false;
        while (lect.Read())
        {
            if (agentIds.Contains(lect.GetString(0)))
            {
                autorise = true;
                break;
            }
        }

        if (!autorise)
            throw new InvariantException("I9", "Vous ne pouvez saisir que les notes de votre classe et de votre matière.");
    }

    private static bool SequenceVerrouilleePourListe(SqliteConnection c, string sequenceId)
    {
        using var cmd = c.CreateCommand();
        var ctx = ContexteSession.Courant;
        if (ctx is null)
        {
            cmd.CommandText = "SELECT 1 FROM sequence_verrou WHERE sequence_id = $seqId LIMIT 1";
        }
        else
        {
            cmd.CommandText = """
                SELECT 1 FROM sequence_verrou
                WHERE sequence_id = $seqId AND portee IN ('*', $portee)
                LIMIT 1
                """;
            cmd.Parameters.AddWithValue("$portee", ctx.PorteeVerrou);
        }
        cmd.Parameters.AddWithValue("$seqId", sequenceId);
        return cmd.ExecuteScalar() is not null;
    }

    private static bool EstSequenceVerrouillee(
        SqliteConnection c, SqliteTransaction tx, string sequenceId, string? classeId)
    {
        using (var existe = c.CreateCommand())
        {
            existe.Transaction = tx;
            existe.CommandText = "SELECT 1 FROM sequence_eval WHERE id = $seqId LIMIT 1";
            existe.Parameters.AddWithValue("$seqId", sequenceId);
            if (existe.ExecuteScalar() is null)
                throw new InvariantException("I9", "Séquence introuvable.");
        }

        var portee = !string.IsNullOrWhiteSpace(classeId)
            ? PorteeDeClasse(c, tx, classeId) ?? ContexteScolaire.PorteeEffective()
            : ContexteScolaire.PorteeEffective();

        using var cmd = c.CreateCommand();
        cmd.Transaction = tx;
        cmd.CommandText = """
            SELECT 1 FROM sequence_verrou
            WHERE sequence_id = $seqId AND (portee = '*' OR portee = $portee)
            LIMIT 1
            """;
        cmd.Parameters.AddWithValue("$seqId", sequenceId);
        cmd.Parameters.AddWithValue("$portee", portee);
        return cmd.ExecuteScalar() is not null;
    }

    private static string? PorteeDeClasse(SqliteConnection c, SqliteTransaction? tx, string classeId)
    {
        using var cmd = c.CreateCommand();
        if (tx is not null) cmd.Transaction = tx;
        cmd.CommandText = """
            SELECT COALESCE(cycle, 'COLLEGE'),
                   COALESCE(sous_systeme, 'FRANCOPHONE'),
                   COALESCE(filiere, 'GENERALE')
            FROM classe WHERE id = $id LIMIT 1
            """;
        cmd.Parameters.AddWithValue("$id", classeId);
        using var r = cmd.ExecuteReader();
        if (!r.Read()) return null;
        return ContexteScolaire.PorteeDepuisClasse(r.GetString(0), r.GetString(1), r.GetString(2));
    }

    private static MatiereInfo LireMatiere(SqliteDataReader r) => new(
        r.GetString(0),
        r.GetString(1),
        r.GetString(2),
        r.GetString(3),
        r.GetInt32(4),
        r.FieldCount > 5 && !r.IsDBNull(5) ? r.GetString(5) : "",
        r.FieldCount > 6 && !r.IsDBNull(6) ? r.GetString(6) : FiliereScolaire.Commun,
        r.FieldCount > 7 && !r.IsDBNull(7) ? r.GetString(7) : CycleScolaire.College);

    private sealed record EleveRaw(
        string InscriptionId,
        string EleveId,
        string Matricule,
        string Nom,
        string Prenoms,
        string ClasseLibelle,
        string Cycle = CycleScolaire.College,
        string Filiere = FiliereScolaire.Generale,
        string? MatriculeMinistere = null,
        string? PhotoChemin = null);

    private sealed record EleveCsv(
        string EleveId,
        string Matricule,
        string Nom,
        string Prenoms,
        string Sexe);
}
