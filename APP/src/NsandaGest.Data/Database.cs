using Microsoft.Data.Sqlite;
using NsandaGest.Core.Domain;

namespace NsandaGest.Data;

/// <summary>
/// Une connexion SQLite, WAL, clés étrangères. Chemin local uniquement.
/// </summary>
public sealed class Database : IDisposable
{
    private readonly string _chemin;
    public Database(string chemin) => _chemin = chemin;

    public string Chemin => _chemin;

    public SqliteConnection Ouvrir()
    {
        var c = new SqliteConnection($"Data Source={_chemin}");
        c.Open();
        using var cmd = c.CreateCommand();
        cmd.CommandText = "PRAGMA foreign_keys=ON; PRAGMA journal_mode=WAL; PRAGMA busy_timeout=5000;";
        cmd.ExecuteNonQuery();
        return c;
    }

    public void InitialiserSiVide(string cheminSchema, string cheminSeed, string? motDePasseAdminInitial = null)
    {
        using var c = Ouvrir();
        using var check = c.CreateCommand();
        check.CommandText = "SELECT count(*) FROM sqlite_master WHERE type='table' AND name='etablissement'";
        var existe = Convert.ToInt32(check.ExecuteScalar()) > 0;
        if (!existe)
        {
            ExecuterScript(c, File.ReadAllText(cheminSchema));
            ExecuterScript(c, File.ReadAllText(cheminSeed));
        }

        if (!string.IsNullOrEmpty(motDePasseAdminInitial))
        {
            InitialiserAdminSiAbsent(c, motDePasseAdminInitial);
        }

        MigrerColonnesOptionnelles(c);
    }

    private static void MigrerColonnesOptionnelles(SqliteConnection c)
    {
        if (!ColonneExiste(c, "agent", "utilisateur_id"))
        {
            using var cmd = c.CreateCommand();
            cmd.CommandText = "ALTER TABLE agent ADD COLUMN utilisateur_id TEXT REFERENCES utilisateur(id);";
            cmd.ExecuteNonQuery();
        }
        if (!ColonneExiste(c, "bulletin_paie", "calcule_par"))
        {
            using var cmd = c.CreateCommand();
            cmd.CommandText = "ALTER TABLE bulletin_paie ADD COLUMN calcule_par TEXT;";
            cmd.ExecuteNonQuery();
        }
        if (!ColonneExiste(c, "bulletin_paie", "valide_par"))
        {
            using var cmd = c.CreateCommand();
            cmd.CommandText = "ALTER TABLE bulletin_paie ADD COLUMN valide_par TEXT;";
            cmd.ExecuteNonQuery();
        }
        if (!ColonneExiste(c, "bulletin_paie", "paye_par"))
        {
            using var cmd = c.CreateCommand();
            cmd.CommandText = "ALTER TABLE bulletin_paie ADD COLUMN paye_par TEXT;";
            cmd.ExecuteNonQuery();
        }
        if (!ColonneExiste(c, "bulletin_paie", "date_paiement"))
        {
            using var cmd = c.CreateCommand();
            cmd.CommandText = "ALTER TABLE bulletin_paie ADD COLUMN date_paiement TEXT;";
            cmd.ExecuteNonQuery();
        }
        if (!ColonneExiste(c, "bulletin_paie", "montant_verse"))
        {
            using var cmd = c.CreateCommand();
            cmd.CommandText = "ALTER TABLE bulletin_paie ADD COLUMN montant_verse INTEGER NOT NULL DEFAULT 0;";
            cmd.ExecuteNonQuery();
        }

        using (var cmdSoldeAncien = c.CreateCommand())
        {
            cmdSoldeAncien.CommandText = """
                UPDATE bulletin_paie
                SET montant_verse = net
                WHERE paye_par IS NOT NULL
                  AND COALESCE(montant_verse, 0) = 0
                  AND net > 0;
                """;
            cmdSoldeAncien.ExecuteNonQuery();
        }

        using (var cmdIdx = c.CreateCommand())
        {
            cmdIdx.CommandText = "CREATE UNIQUE INDEX IF NOT EXISTS idx_absence_unique ON absence(inscription_id, date_absence);";
            cmdIdx.ExecuteNonQuery();
        }

        using (var cmdAudit = c.CreateCommand())
        {
            cmdAudit.CommandText = """
                CREATE TABLE IF NOT EXISTS journal_audit_notes (
                    id           TEXT PRIMARY KEY,
                    date_heure   TEXT NOT NULL,
                    utilisateur  TEXT NOT NULL,
                    action       TEXT NOT NULL,
                    sequence_id  TEXT,
                    classe_id    TEXT,
                    matiere_id   TEXT,
                    eleve_id     TEXT,
                    type_eval    TEXT,
                    detail       TEXT
                );
                """;
            cmdAudit.ExecuteNonQuery();
        }

        using (var cmdLien = c.CreateCommand())
        {
            cmdLien.CommandText = """
                CREATE TABLE IF NOT EXISTS lien_parent_eleve (
                    utilisateur_id TEXT NOT NULL REFERENCES utilisateur(id),
                    eleve_id       TEXT NOT NULL REFERENCES eleve(id),
                    PRIMARY KEY (utilisateur_id, eleve_id)
                );
                """;
            cmdLien.ExecuteNonQuery();
        }

        using (var cmdCreneau = c.CreateCommand())
        {
            cmdCreneau.CommandText = """
                CREATE TABLE IF NOT EXISTS creneau_horaire (
                    id          TEXT PRIMARY KEY,
                    annee_id    TEXT NOT NULL REFERENCES annee_scolaire(id),
                    ordre       INTEGER NOT NULL,
                    heure_debut TEXT NOT NULL,
                    heure_fin   TEXT NOT NULL,
                    libelle     TEXT NOT NULL,
                    pause       INTEGER NOT NULL DEFAULT 0,
                    UNIQUE (annee_id, ordre)
                );
                """;
            cmdCreneau.ExecuteNonQuery();
        }

        using (var cmdEdt = c.CreateCommand())
        {
            cmdEdt.CommandText = """
                CREATE TABLE IF NOT EXISTS seance_edt (
                    id             TEXT PRIMARY KEY,
                    annee_id       TEXT NOT NULL REFERENCES annee_scolaire(id),
                    classe_id      TEXT NOT NULL REFERENCES classe(id),
                    jour           INTEGER NOT NULL,
                    creneau_id     TEXT NOT NULL REFERENCES creneau_horaire(id),
                    affectation_id TEXT NOT NULL REFERENCES affectation(id),
                    salle          TEXT,
                    UNIQUE (classe_id, jour, creneau_id)
                );
                """;
            cmdEdt.ExecuteNonQuery();
        }

        AssurerCyclesEtTransport(c);
        AssurerMatieres(c);
        AssurerIntegriteFinanciere(c);
        AssurerVerrousSequences(c);
        AssurerLocaliteEcole(c);
    }

    private static void AssurerLocaliteEcole(SqliteConnection c)
    {
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            UPDATE etablissement
            SET localite = $localite
            WHERE localite IS NULL
               OR TRIM(localite) = ''
               OR localite IN (
                    'Nsandamoun / Njikpara',
                    'Nsandamoun / Njikpara, Magba',
                    'Magba',
                    'Magba - Noun',
                    'Magba — Noun'
               );
            """;
        cmd.Parameters.AddWithValue("$localite", LocaliteEcole.Affichee);
        cmd.ExecuteNonQuery();
    }

    private static void AssurerVerrousSequences(SqliteConnection c)
    {
        ExecuterScript(c, """
            CREATE TABLE IF NOT EXISTS sequence_verrou (
                sequence_id TEXT NOT NULL REFERENCES sequence_eval(id),
                portee      TEXT NOT NULL,
                PRIMARY KEY (sequence_id, portee)
            );
            """);

        ExecuterScript(c, """
            INSERT OR IGNORE INTO sequence_verrou (sequence_id, portee)
            SELECT id, 'SECONDAIRE|FRANCOPHONE|GENERALE'
            FROM sequence_eval
            WHERE verrouillee = 1;
            """);

        ExecuterScript(c, "UPDATE sequence_eval SET verrouillee = 0 WHERE verrouillee = 1;");
    }

    private static void AssurerIntegriteFinanciere(SqliteConnection c)
    {
        ExecuterScript(c, """
            CREATE TABLE IF NOT EXISTS tarif_classe (
                classe_id      TEXT NOT NULL REFERENCES classe(id),
                poste_frais_id TEXT NOT NULL REFERENCES poste_frais(id),
                montant        INTEGER NOT NULL CHECK (montant >= 0),
                PRIMARY KEY (classe_id, poste_frais_id)
            );

            CREATE TRIGGER IF NOT EXISTS trg_echeancier_regle_cap
            BEFORE UPDATE OF montant_regle ON echeancier
            BEGIN
                SELECT RAISE(ABORT, 'Montant regle superieur au du')
                WHERE NEW.montant_regle < 0 OR NEW.montant_regle > NEW.montant_du;
            END;

            CREATE TRIGGER IF NOT EXISTS trg_encaissement_cap_solde
            BEFORE INSERT ON ecriture_caisse
            WHEN NEW.type_ecriture = 'ENCAISSEMENT' AND NEW.inscription_id IS NOT NULL
            BEGIN
                SELECT RAISE(ABORT, 'Versement superieur au solde restant')
                WHERE NEW.montant <= 0 OR NEW.montant > (
                    SELECT COALESCE(SUM(montant_du - montant_regle), 0)
                    FROM echeancier WHERE inscription_id = NEW.inscription_id
                );
            END;
            """);
    }

    private static void AssurerCyclesEtTransport(SqliteConnection c)
    {
        if (!ColonneExiste(c, "classe", "cycle"))
        {
            using var cmd = c.CreateCommand();
            cmd.CommandText = "ALTER TABLE classe ADD COLUMN cycle TEXT NOT NULL DEFAULT 'COLLEGE';";
            cmd.ExecuteNonQuery();
        }
        if (!ColonneExiste(c, "classe", "sous_systeme"))
        {
            using var cmd = c.CreateCommand();
            cmd.CommandText = "ALTER TABLE classe ADD COLUMN sous_systeme TEXT NOT NULL DEFAULT 'FRANCOPHONE';";
            cmd.ExecuteNonQuery();
        }
        if (!ColonneExiste(c, "classe", "ordre_affichage"))
        {
            using var cmd = c.CreateCommand();
            cmd.CommandText = "ALTER TABLE classe ADD COLUMN ordre_affichage INTEGER NOT NULL DEFAULT 0;";
            cmd.ExecuteNonQuery();
        }
        if (!ColonneExiste(c, "classe", "filiere"))
        {
            using var cmd = c.CreateCommand();
            cmd.CommandText = "ALTER TABLE classe ADD COLUMN filiere TEXT NOT NULL DEFAULT 'GENERALE';";
            cmd.ExecuteNonQuery();
        }
        if (!ColonneExiste(c, "eleve", "matricule_ministere"))
        {
            using var cmd = c.CreateCommand();
            cmd.CommandText = "ALTER TABLE eleve ADD COLUMN matricule_ministere TEXT;";
            cmd.ExecuteNonQuery();
        }
        if (!ColonneExiste(c, "eleve", "photo_chemin"))
        {
            using var cmd = c.CreateCommand();
            cmd.CommandText = "ALTER TABLE eleve ADD COLUMN photo_chemin TEXT;";
            cmd.ExecuteNonQuery();
        }

        using (var majCollege = c.CreateCommand())
        {
            majCollege.CommandText = """
                UPDATE classe SET cycle = 'COLLEGE', sous_systeme = 'FRANCOPHONE',
                    ordre_affichage = CASE niveau
                        WHEN '6EME' THEN 30 WHEN '5EME' THEN 32 WHEN '4EME' THEN 33 WHEN '3EME' THEN 34
                        ELSE ordre_affichage END
                WHERE COALESCE(cycle, '') IN ('', 'COLLEGE')
                  AND niveau IN ('6EME', '5EME', '4EME', '3EME')
                  AND COALESCE(ordre_affichage, 0) = 0;
                """;
            majCollege.ExecuteNonQuery();
        }

        using (var annee = c.CreateCommand())
        {
            annee.CommandText = "SELECT id FROM annee_scolaire WHERE en_cours = 1 LIMIT 1";
            var anneeId = annee.ExecuteScalar()?.ToString();
            if (!string.IsNullOrWhiteSpace(anneeId))
                InsererClassesCycles(c, anneeId);
        }

        using (var cmdCircuit = c.CreateCommand())
        {
            cmdCircuit.CommandText = """
                CREATE TABLE IF NOT EXISTS transport_circuit (
                    id                  TEXT PRIMARY KEY,
                    code                TEXT NOT NULL UNIQUE,
                    libelle_fr          TEXT NOT NULL,
                    libelle_en          TEXT NOT NULL,
                    vehicule            TEXT,
                    chauffeur           TEXT,
                    telephone_chauffeur TEXT
                );
                """;
            cmdCircuit.ExecuteNonQuery();
        }

        using (var cmdArret = c.CreateCommand())
        {
            cmdArret.CommandText = """
                CREATE TABLE IF NOT EXISTS transport_arret (
                    id           TEXT PRIMARY KEY,
                    circuit_id   TEXT NOT NULL REFERENCES transport_circuit(id),
                    ordre        INTEGER NOT NULL,
                    libelle_fr   TEXT NOT NULL,
                    libelle_en   TEXT NOT NULL,
                    heure_aller  TEXT NOT NULL,
                    heure_retour TEXT NOT NULL,
                    UNIQUE (circuit_id, ordre)
                );
                """;
            cmdArret.ExecuteNonQuery();
        }

        using (var cmdInsc = c.CreateCommand())
        {
            cmdInsc.CommandText = """
                CREATE TABLE IF NOT EXISTS transport_inscription (
                    id             TEXT PRIMARY KEY,
                    inscription_id TEXT NOT NULL REFERENCES inscription(id),
                    circuit_id     TEXT NOT NULL REFERENCES transport_circuit(id),
                    arret_id       TEXT NOT NULL REFERENCES transport_arret(id),
                    actif          INTEGER NOT NULL DEFAULT 1,
                    UNIQUE (inscription_id)
                );
                """;
            cmdInsc.ExecuteNonQuery();
        }

        using (var cmdPt = c.CreateCommand())
        {
            cmdPt.CommandText = """
                CREATE TABLE IF NOT EXISTS transport_pointage (
                    id                       TEXT PRIMARY KEY,
                    transport_inscription_id TEXT NOT NULL REFERENCES transport_inscription(id),
                    date_iso                 TEXT NOT NULL,
                    statut                   TEXT NOT NULL,
                    heure                    TEXT,
                    commentaire              TEXT,
                    cree_par                 TEXT,
                    UNIQUE (transport_inscription_id, date_iso, statut)
                );
                """;
            cmdPt.ExecuteNonQuery();
        }

        InsererCircuitsDemonstration(c);
        AssurerPostesTransport(c);
    }

    private static void AssurerPostesTransport(SqliteConnection c)
    {
        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = """
                INSERT OR IGNORE INTO poste_frais (id, code, libelle, montant, echeance) VALUES
                 ('PFTR1','TRANSPORT_T1','Transport 1er trimestre',15000,'2026-09-15'),
                 ('PFTR2','TRANSPORT_T2','Transport 2e trimestre',15000,'2027-01-15'),
                 ('PFTR3','TRANSPORT_T3','Transport 3e trimestre',15000,'2027-04-15');
                """;
            cmd.ExecuteNonQuery();
        }

        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = """
                INSERT INTO echeancier (id, inscription_id, poste_frais_id, montant_du, montant_regle)
                SELECT lower(hex(randomblob(16))), ti.inscription_id, p.id, p.montant, 0
                FROM transport_inscription ti
                CROSS JOIN poste_frais p
                WHERE ti.actif = 1
                  AND p.code LIKE 'TRANSPORT%'
                  AND NOT EXISTS (
                      SELECT 1 FROM echeancier e
                      WHERE e.inscription_id = ti.inscription_id AND e.poste_frais_id = p.id);
                """;
            cmd.ExecuteNonQuery();
        }
    }

    private static void AssurerMatieres(SqliteConnection c)
    {
        if (!ColonneExiste(c, "matiere", "libelle_en"))
        {
            using var cmd = c.CreateCommand();
            cmd.CommandText = "ALTER TABLE matiere ADD COLUMN libelle_en TEXT NOT NULL DEFAULT '';";
            cmd.ExecuteNonQuery();
        }
        if (!ColonneExiste(c, "matiere", "filiere"))
        {
            using var cmd = c.CreateCommand();
            cmd.CommandText = "ALTER TABLE matiere ADD COLUMN filiere TEXT NOT NULL DEFAULT 'COMMUN';";
            cmd.ExecuteNonQuery();
        }
        if (!ColonneExiste(c, "matiere", "cycle"))
        {
            using var cmd = c.CreateCommand();
            cmd.CommandText = "ALTER TABLE matiere ADD COLUMN cycle TEXT NOT NULL DEFAULT 'COLLEGE';";
            cmd.ExecuteNonQuery();
        }

        var catalogue = new (string Id, string Code, string Libelle, string Domaine, int Coeff, string En, string Filiere, string Cycle)[]
        {
            ("MFR", "FRANC", "Francais", "Langues", 4, "French", "COMMUN", "COMMUN"),
            ("MAN", "ANGL", "Anglais", "Langues", 4, "English", "COMMUN", "COMMUN"),
            ("MMA", "MATH", "Mathematiques", "Sciences", 4, "Mathematics", "COMMUN", "COMMUN"),
            ("MSV", "SVT", "Sciences de la Vie et de la Terre", "Sciences", 2, "Biology", "GENERALE", "COLLEGE"),
            ("MPC", "PCT", "Physique-Chimie-Technologie", "Sciences", 2, "Physics-Chemistry-Technology", "COMMUN", "COLLEGE"),
            ("MIN", "INFO", "Informatique", "Sciences", 2, "Computer science", "COMMUN", "COLLEGE"),
            ("MHG", "HG", "Histoire-Geographie", "Sciences humaines", 2, "History-Geography", "GENERALE", "COLLEGE"),
            ("MEC", "ECM", "Education a la Citoyennete et a la Morale", "Sciences humaines", 2, "Citizenship", "GENERALE", "COLLEGE"),
            ("MEP", "EPS", "Education Physique et Sportive", "Developpement personnel", 1, "Physical education", "COMMUN", "COMMUN"),
            ("MTM", "TM", "Travail Manuel", "Developpement personnel", 1, "Manual work", "GENERALE", "COLLEGE"),
            ("MTEC", "TECH", "Technologie", "Sciences", 3, "Technology", "TECHNIQUE", "COLLEGE"),
            ("MDES", "DESS", "Dessin technique", "Sciences", 2, "Technical drawing", "TECHNIQUE", "COLLEGE"),
            ("MATL", "ATEL", "Atelier", "Pratique", 3, "Workshop", "TECHNIQUE", "COLLEGE"),
            ("MENT", "ENTR", "Entrepreneuriat", "Sciences humaines", 1, "Entrepreneurship", "TECHNIQUE", "COLLEGE"),
            ("MEVE", "EVEIL", "Eveil scientifique", "Sciences", 2, "Science", "COMMUN", "PRIMAIRE"),
            ("MART", "ARTS", "Arts plastiques", "Developpement personnel", 1, "Arts", "COMMUN", "PRIMAIRE"),
            ("MLAN", "LANG", "Langage", "Langues", 3, "Language", "COMMUN", "MATERNELLE"),
            ("MMOT", "MOTR", "Motricite", "Developpement personnel", 2, "Motor skills", "COMMUN", "MATERNELLE"),
            ("MEVM", "EVEILM", "Eveil", "Sciences", 2, "Discovery", "COMMUN", "MATERNELLE"),
        };

        foreach (var m in catalogue)
        {
            using (var ins = c.CreateCommand())
            {
                ins.CommandText = """
                    INSERT OR IGNORE INTO matiere (id, code, libelle, domaine, coefficient, libelle_en, filiere, cycle)
                    VALUES ($id, $code, $libelle, $domaine, $coeff, $en, $filiere, $cycle);
                    """;
                ins.Parameters.AddWithValue("$id", m.Id);
                ins.Parameters.AddWithValue("$code", m.Code);
                ins.Parameters.AddWithValue("$libelle", m.Libelle);
                ins.Parameters.AddWithValue("$domaine", m.Domaine);
                ins.Parameters.AddWithValue("$coeff", m.Coeff);
                ins.Parameters.AddWithValue("$en", m.En);
                ins.Parameters.AddWithValue("$filiere", m.Filiere);
                ins.Parameters.AddWithValue("$cycle", m.Cycle);
                ins.ExecuteNonQuery();
            }

            using var maj = c.CreateCommand();
            maj.CommandText = """
                UPDATE matiere
                SET libelle_en = $en, filiere = $filiere, cycle = $cycle
                WHERE id = $id;
                """;
            maj.Parameters.AddWithValue("$en", m.En);
            maj.Parameters.AddWithValue("$filiere", m.Filiere);
            maj.Parameters.AddWithValue("$cycle", m.Cycle);
            maj.Parameters.AddWithValue("$id", m.Id);
            maj.ExecuteNonQuery();
        }
    }

    private static void InsererClassesCycles(SqliteConnection c, string anneeId)
    {
        var classes = new (string Id, string Niveau, string Libelle, string Cycle, string Ss, int Ordre, string Filiere)[]
        {
            ("CLSPS", "PS", "Petite section", "MATERNELLE", "FRANCOPHONE", 10, "GENERALE"),
            ("CLSMS", "MS", "Moyenne section", "MATERNELLE", "FRANCOPHONE", 11, "GENERALE"),
            ("CLSGS", "GS", "Grande section", "MATERNELLE", "FRANCOPHONE", 12, "GENERALE"),
            ("CLSSIL", "SIL", "SIL", "PRIMAIRE", "FRANCOPHONE", 20, "GENERALE"),
            ("CLSCP", "CP", "CP", "PRIMAIRE", "FRANCOPHONE", 21, "GENERALE"),
            ("CLSCE1", "CE1", "CE1", "PRIMAIRE", "FRANCOPHONE", 22, "GENERALE"),
            ("CLSCE2", "CE2", "CE2", "PRIMAIRE", "FRANCOPHONE", 23, "GENERALE"),
            ("CLSCM1", "CM1", "CM1", "PRIMAIRE", "FRANCOPHONE", 24, "GENERALE"),
            ("CLSCM2", "CM2", "CM2", "PRIMAIRE", "FRANCOPHONE", 25, "GENERALE"),
            ("CLS4TI", "4TI", "4eme TI", "COLLEGE", "FRANCOPHONE", 40, "TECHNIQUE"),
            ("CLS3TI", "3TI", "3eme TI", "COLLEGE", "FRANCOPHONE", 41, "TECHNIQUE"),
            ("CLSN1", "N1", "Nursery 1", "MATERNELLE", "ANGLOPHONE", 110, "GENERALE"),
            ("CLSN2", "N2", "Nursery 2", "MATERNELLE", "ANGLOPHONE", 111, "GENERALE"),
            ("CLSC1", "CLASS1", "Class 1", "PRIMAIRE", "ANGLOPHONE", 120, "GENERALE"),
            ("CLSC2", "CLASS2", "Class 2", "PRIMAIRE", "ANGLOPHONE", 121, "GENERALE"),
            ("CLSC3", "CLASS3", "Class 3", "PRIMAIRE", "ANGLOPHONE", 122, "GENERALE"),
            ("CLSC4", "CLASS4", "Class 4", "PRIMAIRE", "ANGLOPHONE", 123, "GENERALE"),
            ("CLSC5", "CLASS5", "Class 5", "PRIMAIRE", "ANGLOPHONE", 124, "GENERALE"),
            ("CLSC6", "CLASS6", "Class 6", "PRIMAIRE", "ANGLOPHONE", 125, "GENERALE"),
            ("CLSF1", "FORM1", "Form 1", "COLLEGE", "ANGLOPHONE", 130, "GENERALE"),
            ("CLSF2", "FORM2", "Form 2", "COLLEGE", "ANGLOPHONE", 131, "GENERALE"),
            ("CLSF3", "FORM3", "Form 3", "COLLEGE", "ANGLOPHONE", 132, "GENERALE"),
            ("CLSF4", "FORM4", "Form 4", "COLLEGE", "ANGLOPHONE", 133, "GENERALE"),
            ("CLSF1T", "FORM1T", "Form 1 Tech", "COLLEGE", "ANGLOPHONE", 140, "TECHNIQUE"),
            ("CLSF2T", "FORM2T", "Form 2 Tech", "COLLEGE", "ANGLOPHONE", 141, "TECHNIQUE"),
        };

        foreach (var cl in classes)
        {
            using var cmd = c.CreateCommand();
            cmd.CommandText = """
                INSERT OR IGNORE INTO classe (id, annee_id, niveau, libelle, cycle, sous_systeme, ordre_affichage, filiere)
                VALUES ($id, $annee, $niveau, $libelle, $cycle, $ss, $ordre, $filiere);
                """;
            cmd.Parameters.AddWithValue("$id", cl.Id);
            cmd.Parameters.AddWithValue("$annee", anneeId);
            cmd.Parameters.AddWithValue("$niveau", cl.Niveau);
            cmd.Parameters.AddWithValue("$libelle", cl.Libelle);
            cmd.Parameters.AddWithValue("$cycle", cl.Cycle);
            cmd.Parameters.AddWithValue("$ss", cl.Ss);
            cmd.Parameters.AddWithValue("$ordre", cl.Ordre);
            cmd.Parameters.AddWithValue("$filiere", cl.Filiere);
            cmd.ExecuteNonQuery();
        }
    }

    private static void InsererCircuitsDemonstration(SqliteConnection c)
    {
        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = """
                INSERT OR IGNORE INTO transport_circuit (id, code, libelle_fr, libelle_en, vehicule, chauffeur, telephone_chauffeur)
                VALUES
                 ('CIR-MAGBA','MAGBA','Magba Centre','Magba Town','Bus 1 — Toyota Coaster','M. FOPA Jean','677111222'),
                 ('CIR-NJIK','NJIKPARA','Njikpara','Njikpara','Bus 2 — Hiace','M. NGANDO Paul','677333444');
                """;
            cmd.ExecuteNonQuery();
        }

        using (var cmd = c.CreateCommand())
        {
            cmd.CommandText = """
                INSERT OR IGNORE INTO transport_arret (id, circuit_id, ordre, libelle_fr, libelle_en, heure_aller, heure_retour)
                VALUES
                 ('ARR-MARCHE','CIR-MAGBA',1,'Marché central','Central market','06:30','15:45'),
                 ('ARR-GARE','CIR-MAGBA',2,'Gare routière','Bus station','06:45','15:30'),
                 ('ARR-EGLISE','CIR-NJIK',1,'Église de Njikpara','Njikpara church','06:50','15:20'),
                 ('ARR-CARREFOUR','CIR-NJIK',2,'Carrefour Njikpara','Njikpara junction','07:00','15:10');
                """;
            cmd.ExecuteNonQuery();
        }
    }

    private static bool ColonneExiste(SqliteConnection c, string table, string colonne)
    {
        using var cmd = c.CreateCommand();
        cmd.CommandText = $"PRAGMA table_info({table});";
        using var reader = cmd.ExecuteReader();
        while (reader.Read())
        {
            if (string.Equals(reader.GetString(1), colonne, StringComparison.OrdinalIgnoreCase))
                return true;
        }
        return false;
    }

    private static void InitialiserAdminSiAbsent(SqliteConnection c, string motDePasseInitial)
    {
        using var check = c.CreateCommand();
        check.CommandText = "SELECT count(*) FROM utilisateur";
        var count = Convert.ToInt32(check.ExecuteScalar());
        if (count > 0) return;

        using var ins = c.CreateCommand();
        ins.CommandText = """
            INSERT INTO utilisateur (id, identifiant, nom_complet, mot_de_passe_hache, role, actif, doit_changer_mdp)
            VALUES ($id, 'admin', 'Principal de l''établissement', $mdp, 'PRINCIPAL', 1, 1);
            """;
        ins.Parameters.AddWithValue("$id", Guid.NewGuid().ToString("N"));
        ins.Parameters.AddWithValue("$mdp", PasswordHasher.Hacher(motDePasseInitial));
        ins.ExecuteNonQuery();
    }

    private static void ExecuterScript(SqliteConnection c, string sql)
    {
        using var cmd = c.CreateCommand();
        cmd.CommandText = sql;
        cmd.ExecuteNonQuery();
    }

    public void Dispose()
    {
        // Libère les connexions SQLite en pool pour déverrouiller le fichier et les fichiers WAL/SHM
        SqliteConnection.ClearAllPools();
    }
}
