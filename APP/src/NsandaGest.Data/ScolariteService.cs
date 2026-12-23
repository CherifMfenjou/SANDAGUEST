using System.Globalization;
using System.Text;
using Microsoft.Data.Sqlite;
using NsandaGest.Core.Calculs;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;

namespace NsandaGest.Data;

public sealed class ScolariteService : IScolariteService
{
    private readonly Database _db;

    public ScolariteService(Database db)
    {
        _db = db;
    }

    public AnneeScolaire ObtenirAnneeEnCours()
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            SELECT id, code, date_debut, date_fin, en_cours
            FROM annee_scolaire
            WHERE en_cours = 1
            LIMIT 1
            """;

        using var r = cmd.ExecuteReader();
        if (!r.Read())
            throw new InvariantException("I9", "Aucune année scolaire active n'est paramétrée.");

        var ordId = r.GetOrdinal("id");
        var ordCode = r.GetOrdinal("code");
        var ordDebut = r.GetOrdinal("date_debut");
        var ordFin = r.GetOrdinal("date_fin");
        var ordEnCours = r.GetOrdinal("en_cours");

        return new AnneeScolaire(
            r.GetString(ordId),
            r.GetString(ordCode),
            r.GetString(ordDebut),
            r.GetString(ordFin),
            r.GetInt32(ordEnCours) == 1);
    }

    public IReadOnlyList<ClasseInfo> ListerClasses(string? anneeId = null)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();

        if (string.IsNullOrWhiteSpace(anneeId))
        {
            cmd.CommandText = """
                SELECT c.id, c.niveau, c.libelle,
                       COALESCE(c.cycle, 'COLLEGE') AS cycle,
                       COALESCE(c.sous_systeme, 'FRANCOPHONE') AS sous_systeme,
                       COALESCE(c.ordre_affichage, 0) AS ordre_affichage,
                       COALESCE(c.filiere, 'GENERALE') AS filiere
                FROM classe c
                JOIN annee_scolaire a ON a.id = c.annee_id
                WHERE a.en_cours = 1
                ORDER BY COALESCE(c.ordre_affichage, 999), c.niveau, c.libelle
                """;
        }
        else
        {
            cmd.CommandText = """
                SELECT id, niveau, libelle,
                       COALESCE(cycle, 'COLLEGE') AS cycle,
                       COALESCE(sous_systeme, 'FRANCOPHONE') AS sous_systeme,
                       COALESCE(ordre_affichage, 0) AS ordre_affichage,
                       COALESCE(filiere, 'GENERALE') AS filiere
                FROM classe
                WHERE annee_id = $anneeId
                ORDER BY COALESCE(ordre_affichage, 999), niveau, libelle
                """;
            cmd.Parameters.AddWithValue("$anneeId", anneeId);
        }

        using var r = cmd.ExecuteReader();
        var classes = new List<ClasseInfo>();
        var ordId = r.GetOrdinal("id");
        var ordNiveau = r.GetOrdinal("niveau");
        var ordLibelle = r.GetOrdinal("libelle");
        var ordCycle = r.GetOrdinal("cycle");
        var ordSs = r.GetOrdinal("sous_systeme");
        var ordOrdre = r.GetOrdinal("ordre_affichage");
        var ordFiliere = r.GetOrdinal("filiere");

        while (r.Read())
        {
            classes.Add(new ClasseInfo(
                r.GetString(ordId),
                r.GetString(ordNiveau),
                r.GetString(ordLibelle),
                r.GetString(ordCycle),
                r.GetString(ordSs),
                r.GetInt32(ordOrdre),
                r.GetString(ordFiliere)));
        }

        return classes;
    }

    public Eleve Inscrire(Eleve eleve, string classeId, string typeInscription, int premierVersementFcfa)
    {
        var nom = eleve.Nom?.Trim() ?? string.Empty;
        var prenoms = eleve.Prenoms?.Trim() ?? string.Empty;
        var sexe = eleve.Sexe?.Trim().ToUpperInvariant() ?? string.Empty;
        var tuteurNom = eleve.TuteurNom?.Trim() ?? string.Empty;
        var tuteurTel = eleve.TuteurTelephone?.Trim() ?? string.Empty;
        var typeIns = typeInscription?.Trim().ToUpperInvariant() ?? string.Empty;

        if (string.IsNullOrWhiteSpace(nom))
            throw new InvariantException("I9", "Le nom de l'élève est obligatoire.");
        if (string.IsNullOrWhiteSpace(prenoms))
            throw new InvariantException("I9", "Le prénom de l'élève est obligatoire.");
        if (sexe != "M" && sexe != "F")
            throw new InvariantException("I9", "Le sexe doit être M ou F.");
        if (string.IsNullOrWhiteSpace(tuteurNom))
            throw new InvariantException("I9", "Le nom du tuteur est obligatoire.");
        if (string.IsNullOrWhiteSpace(tuteurTel))
            throw new InvariantException("I9", "Le téléphone du tuteur est obligatoire.");

        if (typeIns is not ("NOUVEAU" or "REINSCRIPTION" or "REDOUBLANT"))
            throw new InvariantException("I9", "Le type d'inscription doit être Nouveau, Réinscription ou Redoublant.");

        if (string.IsNullOrWhiteSpace(classeId))
            throw new InvariantException("I9", "Veuillez sélectionner une classe.");

        string? dateNaissance = null;
        if (!string.IsNullOrWhiteSpace(eleve.DateNaissance))
        {
            if (DateTime.TryParseExact(
                eleve.DateNaissance.Trim(),
                new[] { "yyyy-MM-dd", "dd/MM/yyyy", "d/M/yyyy" },
                CultureInfo.InvariantCulture,
                DateTimeStyles.None,
                out var dob))
            {
                dateNaissance = dob.ToString("yyyy-MM-dd");
            }
            else
            {
                throw new InvariantException("I9", "La date de naissance doit être au format JJ/MM/AAAA.");
            }
        }

        using var c = _db.Ouvrir();
        using var tx = c.BeginTransaction();

        // 1. Année en cours
        string anneeId;
        string anneeCode;
        string dateDebut;
        using (var cmdAnnee = c.CreateCommand())
        {
            cmdAnnee.Transaction = tx;
            cmdAnnee.CommandText = "SELECT id, code, date_debut FROM annee_scolaire WHERE en_cours = 1 LIMIT 1";
            using var rAnnee = cmdAnnee.ExecuteReader();
            if (!rAnnee.Read())
                throw new InvariantException("I9", "Aucune année scolaire active n'est paramétrée.");
            anneeId = rAnnee.GetString(0);
            anneeCode = rAnnee.GetString(1);
            dateDebut = rAnnee.GetString(2);
        }

        // 2. Vérification de la classe
        using (var cmdClasse = c.CreateCommand())
        {
            cmdClasse.Transaction = tx;
            cmdClasse.CommandText = "SELECT annee_id FROM classe WHERE id = $classeId";
            cmdClasse.Parameters.AddWithValue("$classeId", classeId);
            var classeAnneeId = cmdClasse.ExecuteScalar() as string;
            if (classeAnneeId is null)
                throw new InvariantException("I9", "La classe sélectionnée est introuvable.");
            if (classeAnneeId != anneeId)
                throw new InvariantException("I9", "La classe sélectionnée n'appartient pas à l'année scolaire en cours.");
        }

        // 3. Détection de doublon probable (même nom + prénoms + date de naissance)
        string? eleveExistantId = null;
        string? matriculeExistant = null;
        using (var cmdDoublon = c.CreateCommand())
        {
            cmdDoublon.Transaction = tx;
            cmdDoublon.CommandText = """
                SELECT id, matricule FROM eleve
                WHERE UPPER(TRIM(nom)) = UPPER(TRIM($nom))
                  AND UPPER(TRIM(prenoms)) = UPPER(TRIM($prenoms))
                  AND (
                      ($dob IS NULL AND date_naissance IS NULL)
                      OR date_naissance = $dob
                  )
                LIMIT 1
                """;
            cmdDoublon.Parameters.AddWithValue("$nom", nom);
            cmdDoublon.Parameters.AddWithValue("$prenoms", prenoms);
            cmdDoublon.Parameters.AddWithValue("$dob", (object?)dateNaissance ?? DBNull.Value);

            using var rDoublon = cmdDoublon.ExecuteReader();
            if (rDoublon.Read())
            {
                eleveExistantId = rDoublon.GetString(0);
                matriculeExistant = rDoublon.GetString(1);
            }
        }

        var eleveId = string.IsNullOrWhiteSpace(eleve.Id)
            ? (eleveExistantId ?? Guid.NewGuid().ToString("N"))
            : eleve.Id;

        if (eleveExistantId != null && eleveExistantId != eleveId)
        {
            throw new InvariantException("I4", $"Un élève avec le même nom, prénom et date de naissance existe déjà (matricule : {matriculeExistant}).");
        }

        // 4. Matricule (I4)
        string matriculeFinal;
        if (!string.IsNullOrWhiteSpace(eleve.Matricule))
        {
            using var cmdVerifMat = c.CreateCommand();
            cmdVerifMat.Transaction = tx;
            cmdVerifMat.CommandText = "SELECT id FROM eleve WHERE matricule = $mat";
            cmdVerifMat.Parameters.AddWithValue("$mat", eleve.Matricule.Trim());
            var possesseurMatricule = cmdVerifMat.ExecuteScalar() as string;
            if (possesseurMatricule != null && possesseurMatricule != eleveId)
            {
                throw new InvariantException("I4", $"Le matricule {eleve.Matricule} est déjà attribué à un autre élève.");
            }
            matriculeFinal = eleve.Matricule.Trim();
        }
        else if (!string.IsNullOrWhiteSpace(matriculeExistant))
        {
            matriculeFinal = matriculeExistant;
        }
        else
        {
            var anneeCourte = ExtraireAnneeCourte(anneeCode, dateDebut);
            var prefixe = $"CPBN-{anneeCourte:00}-";

            using var cmdMaxMat = c.CreateCommand();
            cmdMaxMat.Transaction = tx;
            cmdMaxMat.CommandText = "SELECT matricule FROM eleve WHERE matricule LIKE $pattern";
            cmdMaxMat.Parameters.AddWithValue("$pattern", prefixe + "%");

            var maxOrdre = 0;
            using (var rMax = cmdMaxMat.ExecuteReader())
            {
                while (rMax.Read())
                {
                    var m = rMax.GetString(0);
                    var tiretIdx = m.LastIndexOf('-');
                    if (tiretIdx >= 0)
                    {
                        var suffixe = m.AsSpan(tiretIdx + 1);
                        if (int.TryParse(suffixe, out var ord) && ord > maxOrdre)
                        {
                            maxOrdre = ord;
                        }
                    }
                }
            }

            matriculeFinal = Finance.Matricule(anneeCourte, maxOrdre + 1);
        }

        // 5. Persistence élève (I4 : AUCUN UPDATE eleve.matricule)
        using (var cmdExiste = c.CreateCommand())
        {
            cmdExiste.Transaction = tx;
            cmdExiste.CommandText = "SELECT COUNT(*) FROM eleve WHERE id = $id";
            cmdExiste.Parameters.AddWithValue("$id", eleveId);
            var existe = Convert.ToInt32(cmdExiste.ExecuteScalar()) > 0;

            if (!existe)
            {
                using var cmdInsEleve = c.CreateCommand();
                cmdInsEleve.Transaction = tx;
                cmdInsEleve.CommandText = """
                    INSERT INTO eleve (id, matricule, nom, prenoms, sexe, date_naissance, tuteur_nom, tuteur_telephone, matricule_ministere, photo_chemin)
                    VALUES ($id, $matricule, $nom, $prenoms, $sexe, $dob, $tutNom, $tutTel, $matMin, $photo)
                    """;
                cmdInsEleve.Parameters.AddWithValue("$id", eleveId);
                cmdInsEleve.Parameters.AddWithValue("$matricule", matriculeFinal);
                cmdInsEleve.Parameters.AddWithValue("$nom", nom);
                cmdInsEleve.Parameters.AddWithValue("$prenoms", prenoms);
                cmdInsEleve.Parameters.AddWithValue("$sexe", sexe);
                cmdInsEleve.Parameters.AddWithValue("$dob", (object?)dateNaissance ?? DBNull.Value);
                cmdInsEleve.Parameters.AddWithValue("$tutNom", tuteurNom);
                cmdInsEleve.Parameters.AddWithValue("$tutTel", tuteurTel);
                cmdInsEleve.Parameters.AddWithValue("$matMin", (object?)eleve.MatriculeMinistere ?? DBNull.Value);
                cmdInsEleve.Parameters.AddWithValue("$photo", (object?)eleve.PhotoChemin ?? DBNull.Value);
                cmdInsEleve.ExecuteNonQuery();
            }
            else
            {
                using var cmdUpdEleve = c.CreateCommand();
                cmdUpdEleve.Transaction = tx;
                cmdUpdEleve.CommandText = """
                    UPDATE eleve
                    SET nom = $nom, prenoms = $prenoms, sexe = $sexe, date_naissance = $dob,
                        tuteur_nom = $tutNom, tuteur_telephone = $tutTel,
                        matricule_ministere = COALESCE($matMin, matricule_ministere),
                        photo_chemin = COALESCE($photo, photo_chemin)
                    WHERE id = $id
                    """;
                cmdUpdEleve.Parameters.AddWithValue("$id", eleveId);
                cmdUpdEleve.Parameters.AddWithValue("$nom", nom);
                cmdUpdEleve.Parameters.AddWithValue("$prenoms", prenoms);
                cmdUpdEleve.Parameters.AddWithValue("$sexe", sexe);
                cmdUpdEleve.Parameters.AddWithValue("$dob", (object?)dateNaissance ?? DBNull.Value);
                cmdUpdEleve.Parameters.AddWithValue("$tutNom", tuteurNom);
                cmdUpdEleve.Parameters.AddWithValue("$tutTel", tuteurTel);
                cmdUpdEleve.Parameters.AddWithValue("$matMin", (object?)eleve.MatriculeMinistere ?? DBNull.Value);
                cmdUpdEleve.Parameters.AddWithValue("$photo", (object?)eleve.PhotoChemin ?? DBNull.Value);
                cmdUpdEleve.ExecuteNonQuery();
            }
        }

        // 6. Inscription (I5)
        using (var cmdVerifIns = c.CreateCommand())
        {
            cmdVerifIns.Transaction = tx;
            cmdVerifIns.CommandText = "SELECT COUNT(*) FROM inscription WHERE eleve_id = $eleveId AND annee_id = $anneeId";
            cmdVerifIns.Parameters.AddWithValue("$eleveId", eleveId);
            cmdVerifIns.Parameters.AddWithValue("$anneeId", anneeId);
            if (Convert.ToInt32(cmdVerifIns.ExecuteScalar()) > 0)
            {
                throw new InvariantException("I5", "Cet élève est déjà inscrit pour l’année en cours. Utilisez le changement de classe.");
            }
        }

        var inscriptionId = Guid.NewGuid().ToString("N");
        var dateInscription = DateTime.Today.ToString("yyyy-MM-dd");

        using (var cmdIns = c.CreateCommand())
        {
            cmdIns.Transaction = tx;
            cmdIns.CommandText = """
                INSERT INTO inscription (id, eleve_id, annee_id, classe_id, type_inscription, date_inscription)
                VALUES ($id, $eleveId, $anneeId, $classeId, $typeIns, $dateIns)
                """;
            cmdIns.Parameters.AddWithValue("$id", inscriptionId);
            cmdIns.Parameters.AddWithValue("$eleveId", eleveId);
            cmdIns.Parameters.AddWithValue("$anneeId", anneeId);
            cmdIns.Parameters.AddWithValue("$classeId", classeId);
            cmdIns.Parameters.AddWithValue("$typeIns", typeIns);
            cmdIns.Parameters.AddWithValue("$dateIns", dateInscription);
            cmdIns.ExecuteNonQuery();
        }

        var postes = LirePostesPourClasse(c, tx, classeId);

        foreach (var p in postes)
        {
            using var cmdEch = c.CreateCommand();
            cmdEch.Transaction = tx;
            cmdEch.CommandText = """
                INSERT INTO echeancier (id, inscription_id, poste_frais_id, montant_du, montant_regle)
                VALUES ($id, $insId, $posteId, $montantDu, 0)
                """;
            cmdEch.Parameters.AddWithValue("$id", Guid.NewGuid().ToString("N"));
            cmdEch.Parameters.AddWithValue("$insId", inscriptionId);
            cmdEch.Parameters.AddWithValue("$posteId", p.Id);
            cmdEch.Parameters.AddWithValue("$montantDu", p.Montant);
            cmdEch.ExecuteNonQuery();
        }

        tx.Commit();

        return new Eleve(
            eleveId,
            matriculeFinal,
            nom,
            prenoms,
            sexe,
            dateNaissance,
            tuteurNom,
            tuteurTel,
            eleve.MatriculeMinistere,
            eleve.PhotoChemin);
    }

    public void MuterClasse(string inscriptionId, string nouvelleClasseId)
    {
        if (string.IsNullOrWhiteSpace(inscriptionId))
            throw new InvariantException("I9", "L'inscription est obligatoire.");
        if (string.IsNullOrWhiteSpace(nouvelleClasseId))
            throw new InvariantException("I9", "Veuillez choisir une nouvelle classe.");

        using var c = _db.Ouvrir();
        using var tx = c.BeginTransaction();

        string anneeId;
        string classeActuelleId;
        using (var cmdIns = c.CreateCommand())
        {
            cmdIns.Transaction = tx;
            cmdIns.CommandText = "SELECT annee_id, classe_id FROM inscription WHERE id = $id";
            cmdIns.Parameters.AddWithValue("$id", inscriptionId);
            using var r = cmdIns.ExecuteReader();
            if (!r.Read())
                throw new InvariantException("I9", "Inscription introuvable.");
            anneeId = r.GetString(0);
            classeActuelleId = r.GetString(1);
        }

        string classeAnneeId;
        using (var cmdCls = c.CreateCommand())
        {
            cmdCls.Transaction = tx;
            cmdCls.CommandText = "SELECT annee_id FROM classe WHERE id = $id";
            cmdCls.Parameters.AddWithValue("$id", nouvelleClasseId);
            using var r = cmdCls.ExecuteReader();
            if (!r.Read())
                throw new InvariantException("I9", "La nouvelle classe demandée n'existe pas.");
            classeAnneeId = r.GetString(0);
        }

        if (classeAnneeId != anneeId)
            throw new InvariantException("I9", "La nouvelle classe doit appartenir à la même année scolaire.");

        if (classeActuelleId != nouvelleClasseId)
        {
            using var cmdUpd = c.CreateCommand();
            cmdUpd.Transaction = tx;
            cmdUpd.CommandText = "UPDATE inscription SET classe_id = $nouvelleClasseId WHERE id = $id";
            cmdUpd.Parameters.AddWithValue("$nouvelleClasseId", nouvelleClasseId);
            cmdUpd.Parameters.AddWithValue("$id", inscriptionId);
            cmdUpd.ExecuteNonQuery();
        }

        tx.Commit();
    }

    public IReadOnlyList<EleveInscrit> Rechercher(string? texte = null, string? classeId = null)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();

        var aTexte = !string.IsNullOrWhiteSpace(texte);
        var aClasse = !string.IsNullOrWhiteSpace(classeId);

        var sb = new StringBuilder("""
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
                e.matricule_ministere,
                e.photo_chemin,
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
            """);

        if (aClasse)
        {
            sb.AppendLine();
            sb.Append(" AND i.classe_id = $classeId");
            cmd.Parameters.AddWithValue("$classeId", classeId!.Trim());
        }

        if (aTexte)
        {
            sb.AppendLine();
            sb.Append(" AND (UPPER(e.nom) LIKE $pattern OR UPPER(e.prenoms) LIKE $pattern OR UPPER(e.matricule) LIKE $pattern OR UPPER(COALESCE(e.matricule_ministere,'')) LIKE $pattern)");
            cmd.Parameters.AddWithValue("$pattern", $"%{texte!.Trim().ToUpperInvariant()}%");
        }

        sb.AppendLine();
        sb.Append("""
            GROUP BY i.id, e.id, e.matricule, e.nom, e.prenoms, e.sexe, e.date_naissance,
                     e.tuteur_nom, e.tuteur_telephone, e.matricule_ministere, e.photo_chemin,
                     c.id, c.libelle, i.type_inscription, i.date_inscription
            ORDER BY c.libelle, e.nom, e.prenoms
            """);

        cmd.CommandText = sb.ToString();

        var resultats = new List<EleveInscrit>();
        using var r = cmd.ExecuteReader();
        while (r.Read())
            resultats.Add(LireEleveInscrit(r));

        return resultats;
    }

    public EleveInscrit? ObtenirFiche(string inscriptionId)
    {
        if (string.IsNullOrWhiteSpace(inscriptionId))
            return null;

        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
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
                e.matricule_ministere,
                e.photo_chemin,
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
                     e.tuteur_nom, e.tuteur_telephone, e.matricule_ministere, e.photo_chemin,
                     c.id, c.libelle, i.type_inscription, i.date_inscription
            LIMIT 1
            """;
        cmd.Parameters.AddWithValue("$id", inscriptionId);

        using var r = cmd.ExecuteReader();
        if (!r.Read()) return null;

        return LireEleveInscrit(r);
    }

    public (int Importes, IReadOnlyList<string> Erreurs) ImporterElevesCsv(string cheminOuContenuCsv, string? classeIdParDefaut = null)
    {
        var lignesBrutes = ObtenirLignes(cheminOuContenuCsv);
        if (lignesBrutes.Count == 0)
        {
            return (0, new[] { "Le fichier est vide." });
        }

        var erreurs = new List<string>();

        // 1. Découpage et recherche de l'en-tête
        int indexEntete = -1;
        string[]? entetes = null;

        for (int i = 0; i < lignesBrutes.Count; i++)
        {
            var ligne = lignesBrutes[i].Trim();
            if (string.IsNullOrWhiteSpace(ligne) || ligne.StartsWith('#'))
                continue;

            entetes = ligne.Split(';');
            indexEntete = i;
            break;
        }

        if (indexEntete == -1 || entetes is null)
        {
            return (0, new[] { "Aucun en-tête valide trouvé dans le fichier." });
        }

        var dicoColonnes = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
        for (int i = 0; i < entetes.Length; i++)
        {
            var nomCol = entetes[i].Trim();
            if (!string.IsNullOrEmpty(nomCol) && !dicoColonnes.ContainsKey(nomCol))
            {
                dicoColonnes[nomCol] = i;
            }
        }

        int ObtenirIndex(string nom) => dicoColonnes.TryGetValue(nom, out var idx) ? idx : -1;

        var idxMatricule = ObtenirIndex("MATRICULE");
        var idxNom = ObtenirIndex("NOM");
        var idxPrenoms = ObtenirIndex("PRENOMS");
        var idxSexe = ObtenirIndex("SEXE");
        var idxDob = ObtenirIndex("DATE_NAISSANCE");
        var idxNiveau = ObtenirIndex("NIVEAU");
        var idxClasse = ObtenirIndex("CLASSE");
        var idxStatut = ObtenirIndex("STATUT");
        var idxTutNom = ObtenirIndex("NOM_TUTEUR1");
        var idxTutTel = ObtenirIndex("TELEPHONE_TUTEUR1");

        if (idxNom < 0 || idxPrenoms < 0 || idxSexe < 0 || idxDob < 0 || idxTutNom < 0 || idxTutTel < 0)
        {
            return (0, new[] { "L'en-tête du fichier doit contenir au moins NOM, PRENOMS, SEXE, DATE_NAISSANCE, NOM_TUTEUR1 et TELEPHONE_TUTEUR1." });
        }

        // Pré-charger les classes de l'année active
        var classesEnCours = ListerClasses();
        if (classesEnCours.Count == 0)
        {
            return (0, new[] { "Aucune classe n'est paramétrée pour l'année scolaire active." });
        }

        var classesParLibelle = new Dictionary<string, ClasseInfo>(StringComparer.OrdinalIgnoreCase);
        var classesParNiveau = new Dictionary<string, ClasseInfo>(StringComparer.OrdinalIgnoreCase);

        foreach (var cl in classesEnCours)
        {
            classesParLibelle[cl.Libelle] = cl;
            if (!classesParNiveau.ContainsKey(cl.Niveau))
            {
                classesParNiveau[cl.Niveau] = cl;
            }
        }

        ClasseInfo? classeDefaut = null;
        if (!string.IsNullOrWhiteSpace(classeIdParDefaut))
        {
            classeDefaut = classesEnCours.FirstOrDefault(c => c.Id == classeIdParDefaut);
        }

        var lignesValides = new List<LigneImport>();

        for (int i = indexEntete + 1; i < lignesBrutes.Count; i++)
        {
            var texteLigne = lignesBrutes[i].Trim();
            if (string.IsNullOrWhiteSpace(texteLigne) || texteLigne.StartsWith('#'))
                continue;

            var numLigneAffichage = i + 1;
            var cols = texteLigne.Split(';');

            string Valeur(int idx) => (idx >= 0 && idx < cols.Length) ? cols[idx].Trim() : string.Empty;

            var nom = Valeur(idxNom);
            var prenoms = Valeur(idxPrenoms);
            var sexe = Valeur(idxSexe).ToUpperInvariant();
            var dobStr = Valeur(idxDob);
            var niveau = Valeur(idxNiveau);
            var classeStr = Valeur(idxClasse);
            var statutStr = Valeur(idxStatut).ToUpperInvariant();
            var tutNom = Valeur(idxTutNom);
            var tutTel = Valeur(idxTutTel);
            var matricule = Valeur(idxMatricule);

            if (string.IsNullOrWhiteSpace(nom))
            {
                erreurs.Add($"Ligne {numLigneAffichage} : le nom est obligatoire.");
            }

            if (string.IsNullOrWhiteSpace(prenoms))
            {
                erreurs.Add($"Ligne {numLigneAffichage} : le prénom est obligatoire.");
            }

            if (sexe != "M" && sexe != "F")
            {
                erreurs.Add($"Ligne {numLigneAffichage} : le sexe doit être M ou F.");
            }

            string? dateNaissanceFormatee = null;
            if (!string.IsNullOrWhiteSpace(dobStr))
            {
                if (DateTime.TryParseExact(dobStr, new[] { "dd/MM/yyyy", "d/M/yyyy", "yyyy-MM-dd" }, CultureInfo.InvariantCulture, DateTimeStyles.None, out var parsedDob))
                {
                    dateNaissanceFormatee = parsedDob.ToString("yyyy-MM-dd");
                }
                else
                {
                    erreurs.Add($"Ligne {numLigneAffichage} : la date de naissance doit être au format JJ/MM/AAAA.");
                }
            }

            string typeIns;
            switch (statutStr)
            {
                case "NOUVEAU":
                    typeIns = "NOUVEAU";
                    break;
                case "REDOUBLANT":
                    typeIns = "REDOUBLANT";
                    break;
                case "ANCIEN":
                case "REINSCRIPTION":
                    typeIns = "REINSCRIPTION";
                    break;
                case "":
                    typeIns = "NOUVEAU";
                    break;
                default:
                    erreurs.Add($"Ligne {numLigneAffichage} : le statut doit être NOUVEAU, ANCIEN ou REDOUBLANT.");
                    typeIns = "NOUVEAU";
                    break;
            }

            if (string.IsNullOrWhiteSpace(tutNom))
            {
                erreurs.Add($"Ligne {numLigneAffichage} : le nom du tuteur est obligatoire.");
            }

            if (string.IsNullOrWhiteSpace(tutTel))
            {
                erreurs.Add($"Ligne {numLigneAffichage} : le téléphone du tuteur est obligatoire.");
            }

            // Résolution classe
            ClasseInfo? classeTrouvee = null;
            if (!string.IsNullOrWhiteSpace(classeStr) && classesParLibelle.TryGetValue(classeStr, out var cLib))
            {
                classeTrouvee = cLib;
            }
            else if (classeDefaut != null)
            {
                classeTrouvee = classeDefaut;
            }
            else if (!string.IsNullOrWhiteSpace(niveau) && classesParNiveau.TryGetValue(niveau, out var cNiv))
            {
                classeTrouvee = cNiv;
            }

            if (classeTrouvee == null)
            {
                erreurs.Add($"Ligne {numLigneAffichage} : classe introuvable pour '{classeStr}' (niveau '{niveau}').");
            }
            else
            {
                lignesValides.Add(new LigneImport(
                    numLigneAffichage,
                    matricule,
                    nom,
                    prenoms,
                    sexe,
                    dateNaissanceFormatee,
                    classeTrouvee.Id,
                    typeIns,
                    tutNom,
                    tutTel));
            }
        }

        // Si erreurs de validation préliminaire : arrêt immédiat
        if (erreurs.Count > 0)
        {
            return (0, erreurs);
        }

        if (lignesValides.Count == 0)
        {
            return (0, new[] { "Aucune ligne d'élève à importer." });
        }

        // 2. Transaction SQL atomique
        using var cDb = _db.Ouvrir();
        using var tx = cDb.BeginTransaction();

        try
        {
            string anneeId;
            string anneeCode;
            string dateDebut;
            using (var cmdAnnee = cDb.CreateCommand())
            {
                cmdAnnee.Transaction = tx;
                cmdAnnee.CommandText = "SELECT id, code, date_debut FROM annee_scolaire WHERE en_cours = 1 LIMIT 1";
                using var rAnnee = cmdAnnee.ExecuteReader();
                if (!rAnnee.Read())
                    throw new InvariantException("I9", "Aucune année scolaire active n'est paramétrée.");
                anneeId = rAnnee.GetString(0);
                anneeCode = rAnnee.GetString(1);
                dateDebut = rAnnee.GetString(2);
            }

            var anneeCourte = ExtraireAnneeCourte(anneeCode, dateDebut);
            var prefixe = $"CPBN-{anneeCourte:00}-";

            // Calcul du max ordre actuel
            int maxOrdre = 0;
            using (var cmdMaxMat = cDb.CreateCommand())
            {
                cmdMaxMat.Transaction = tx;
                cmdMaxMat.CommandText = "SELECT matricule FROM eleve WHERE matricule LIKE $pattern";
                cmdMaxMat.Parameters.AddWithValue("$pattern", prefixe + "%");
                using var rMax = cmdMaxMat.ExecuteReader();
                while (rMax.Read())
                {
                    var m = rMax.GetString(0);
                    var tiretIdx = m.LastIndexOf('-');
                    if (tiretIdx >= 0 && int.TryParse(m.AsSpan(tiretIdx + 1), out var ord) && ord > maxOrdre)
                    {
                        maxOrdre = ord;
                    }
                }
            }

            var postesParClasse = new Dictionary<string, List<(string Id, int Montant)>>(StringComparer.Ordinal);
            var matriculesVusDansFichier = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

            foreach (var ligne in lignesValides)
            {
                // Vérifier si un élève existe déjà
                string? eleveExistantId = null;
                string? exMatricule = null;
                using (var cmdDoublon = cDb.CreateCommand())
                {
                    cmdDoublon.Transaction = tx;
                    cmdDoublon.CommandText = """
                        SELECT id, matricule FROM eleve
                        WHERE UPPER(TRIM(nom)) = UPPER(TRIM($nom))
                          AND UPPER(TRIM(prenoms)) = UPPER(TRIM($prenoms))
                          AND (
                              ($dob IS NULL AND date_naissance IS NULL)
                              OR date_naissance = $dob
                          )
                        LIMIT 1
                        """;
                    cmdDoublon.Parameters.AddWithValue("$nom", ligne.Nom);
                    cmdDoublon.Parameters.AddWithValue("$prenoms", ligne.Prenoms);
                    cmdDoublon.Parameters.AddWithValue("$dob", (object?)ligne.DateNaissance ?? DBNull.Value);

                    using var rD = cmdDoublon.ExecuteReader();
                    if (rD.Read())
                    {
                        eleveExistantId = rD.GetString(0);
                        exMatricule = rD.GetString(1);
                    }
                }

                var eleveId = eleveExistantId ?? Guid.NewGuid().ToString("N");

                // Matricule
                string matriculeFinal;
                if (!string.IsNullOrWhiteSpace(ligne.Matricule))
                {
                    var matCandidat = ligne.Matricule.Trim();
                    if (!matriculesVusDansFichier.Add(matCandidat))
                    {
                        erreurs.Add($"Ligne {ligne.NumeroLigne} : le matricule {matCandidat} apparaît en double dans le fichier.");
                        break;
                    }

                    using var cmdCheckMat = cDb.CreateCommand();
                    cmdCheckMat.Transaction = tx;
                    cmdCheckMat.CommandText = "SELECT id FROM eleve WHERE matricule = $mat";
                    cmdCheckMat.Parameters.AddWithValue("$mat", matCandidat);
                    var possesseur = cmdCheckMat.ExecuteScalar() as string;
                    if (possesseur != null && possesseur != eleveId)
                    {
                        erreurs.Add($"Ligne {ligne.NumeroLigne} : le matricule {matCandidat} est déjà utilisé par un autre élève.");
                        break;
                    }
                    matriculeFinal = matCandidat;
                }
                else if (!string.IsNullOrWhiteSpace(exMatricule))
                {
                    matriculeFinal = exMatricule;
                }
                else
                {
                    maxOrdre++;
                    matriculeFinal = Finance.Matricule(anneeCourte, maxOrdre);
                    matriculesVusDansFichier.Add(matriculeFinal);
                }

                // Insertion ou mise à jour de l'élève
                if (eleveExistantId == null)
                {
                    using var cmdInsEleve = cDb.CreateCommand();
                    cmdInsEleve.Transaction = tx;
                    cmdInsEleve.CommandText = """
                        INSERT INTO eleve (id, matricule, nom, prenoms, sexe, date_naissance, tuteur_nom, tuteur_telephone)
                        VALUES ($id, $matricule, $nom, $prenoms, $sexe, $dob, $tutNom, $tutTel)
                        """;
                    cmdInsEleve.Parameters.AddWithValue("$id", eleveId);
                    cmdInsEleve.Parameters.AddWithValue("$matricule", matriculeFinal);
                    cmdInsEleve.Parameters.AddWithValue("$nom", ligne.Nom);
                    cmdInsEleve.Parameters.AddWithValue("$prenoms", ligne.Prenoms);
                    cmdInsEleve.Parameters.AddWithValue("$sexe", ligne.Sexe);
                    cmdInsEleve.Parameters.AddWithValue("$dob", (object?)ligne.DateNaissance ?? DBNull.Value);
                    cmdInsEleve.Parameters.AddWithValue("$tutNom", ligne.TuteurNom);
                    cmdInsEleve.Parameters.AddWithValue("$tutTel", ligne.TuteurTelephone);
                    cmdInsEleve.ExecuteNonQuery();
                }
                else
                {
                    using var cmdUpdEleve = cDb.CreateCommand();
                    cmdUpdEleve.Transaction = tx;
                    cmdUpdEleve.CommandText = """
                        UPDATE eleve
                        SET nom = $nom, prenoms = $prenoms, sexe = $sexe, date_naissance = $dob,
                            tuteur_nom = $tutNom, tuteur_telephone = $tutTel
                        WHERE id = $id
                        """;
                    cmdUpdEleve.Parameters.AddWithValue("$id", eleveId);
                    cmdUpdEleve.Parameters.AddWithValue("$nom", ligne.Nom);
                    cmdUpdEleve.Parameters.AddWithValue("$prenoms", ligne.Prenoms);
                    cmdUpdEleve.Parameters.AddWithValue("$sexe", ligne.Sexe);
                    cmdUpdEleve.Parameters.AddWithValue("$dob", (object?)ligne.DateNaissance ?? DBNull.Value);
                    cmdUpdEleve.Parameters.AddWithValue("$tutNom", ligne.TuteurNom);
                    cmdUpdEleve.Parameters.AddWithValue("$tutTel", ligne.TuteurTelephone);
                    cmdUpdEleve.ExecuteNonQuery();
                }

                // Vérifier inscription existante pour cette année (I5)
                using var cmdVerifIns = cDb.CreateCommand();
                cmdVerifIns.Transaction = tx;
                cmdVerifIns.CommandText = "SELECT COUNT(*) FROM inscription WHERE eleve_id = $eleveId AND annee_id = $anneeId";
                cmdVerifIns.Parameters.AddWithValue("$eleveId", eleveId);
                cmdVerifIns.Parameters.AddWithValue("$anneeId", anneeId);
                if (Convert.ToInt32(cmdVerifIns.ExecuteScalar()) > 0)
                {
                    erreurs.Add($"Ligne {ligne.NumeroLigne} : l'élève {ligne.Nom} {ligne.Prenoms} est déjà inscrit pour l’année en cours.");
                    break;
                }

                var inscriptionId = Guid.NewGuid().ToString("N");
                var dateInscription = DateTime.Today.ToString("yyyy-MM-dd");

                using var cmdInsIns = cDb.CreateCommand();
                cmdInsIns.Transaction = tx;
                cmdInsIns.CommandText = """
                    INSERT INTO inscription (id, eleve_id, annee_id, classe_id, type_inscription, date_inscription)
                    VALUES ($id, $eleveId, $anneeId, $classeId, $typeIns, $dateIns)
                    """;
                cmdInsIns.Parameters.AddWithValue("$id", inscriptionId);
                cmdInsIns.Parameters.AddWithValue("$eleveId", eleveId);
                cmdInsIns.Parameters.AddWithValue("$anneeId", anneeId);
                cmdInsIns.Parameters.AddWithValue("$classeId", ligne.ClasseId);
                cmdInsIns.Parameters.AddWithValue("$typeIns", ligne.TypeInscription);
                cmdInsIns.Parameters.AddWithValue("$dateIns", dateInscription);
                cmdInsIns.ExecuteNonQuery();

                if (!postesParClasse.TryGetValue(ligne.ClasseId, out var postes))
                {
                    postes = LirePostesPourClasse(cDb, tx, ligne.ClasseId);
                    postesParClasse[ligne.ClasseId] = postes;
                }

                foreach (var p in postes)
                {
                    using var cmdEch = cDb.CreateCommand();
                    cmdEch.Transaction = tx;
                    cmdEch.CommandText = """
                        INSERT INTO echeancier (id, inscription_id, poste_frais_id, montant_du, montant_regle)
                        VALUES ($id, $insId, $posteId, $montantDu, 0)
                        """;
                    cmdEch.Parameters.AddWithValue("$id", Guid.NewGuid().ToString("N"));
                    cmdEch.Parameters.AddWithValue("$insId", inscriptionId);
                    cmdEch.Parameters.AddWithValue("$posteId", p.Id);
                    cmdEch.Parameters.AddWithValue("$montantDu", p.Montant);
                    cmdEch.ExecuteNonQuery();
                }
            }

            if (erreurs.Count > 0)
            {
                tx.Rollback();
                return (0, erreurs);
            }

            tx.Commit();
            return (lignesValides.Count, Array.Empty<string>());
        }
        catch (Exception ex)
        {
            tx.Rollback();
            return (0, new[] { $"Erreur technique lors de l'import : {ex.Message}" });
        }
    }

    private static IReadOnlyList<string> ObtenirLignes(string cheminOuContenu)
        => LecteurTableImport.LireLignes(cheminOuContenu);

    public void MettreAJourPhotoEtMatriculeMinistere(string eleveId, string? matriculeMinistere, string? photoChemin)
    {
        using var c = _db.Ouvrir();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            UPDATE eleve
            SET matricule_ministere = $mat, photo_chemin = COALESCE($photo, photo_chemin)
            WHERE id = $id
            """;
        cmd.Parameters.AddWithValue("$id", eleveId);
        cmd.Parameters.AddWithValue("$mat", string.IsNullOrWhiteSpace(matriculeMinistere) ? DBNull.Value : matriculeMinistere.Trim());
        cmd.Parameters.AddWithValue("$photo", string.IsNullOrWhiteSpace(photoChemin) ? DBNull.Value : photoChemin);
        cmd.ExecuteNonQuery();
    }

    public void ModifierDossier(string inscriptionId, Eleve identite, string? typeInscription = null)
    {
        var nom = identite.Nom?.Trim() ?? string.Empty;
        var prenoms = identite.Prenoms?.Trim() ?? string.Empty;
        var sexe = identite.Sexe?.Trim().ToUpperInvariant() ?? string.Empty;
        var tuteurNom = identite.TuteurNom?.Trim() ?? string.Empty;
        var tuteurTel = identite.TuteurTelephone?.Trim() ?? string.Empty;

        if (string.IsNullOrWhiteSpace(inscriptionId))
            throw new InvariantException("I9", "Dossier introuvable.");
        if (string.IsNullOrWhiteSpace(nom))
            throw new InvariantException("I9", "Le nom de l'élève est obligatoire.");
        if (string.IsNullOrWhiteSpace(prenoms))
            throw new InvariantException("I9", "Le prénom de l'élève est obligatoire.");
        if (sexe is not ("M" or "F"))
            throw new InvariantException("I9", "Le sexe doit être M ou F.");
        if (string.IsNullOrWhiteSpace(tuteurNom))
            throw new InvariantException("I9", "Le nom du tuteur est obligatoire.");
        if (string.IsNullOrWhiteSpace(tuteurTel))
            throw new InvariantException("I9", "Le téléphone du tuteur est obligatoire.");

        string? dateNaissance = null;
        if (!string.IsNullOrWhiteSpace(identite.DateNaissance))
        {
            if (DateTime.TryParseExact(
                identite.DateNaissance.Trim(),
                new[] { "yyyy-MM-dd", "dd/MM/yyyy", "d/M/yyyy" },
                CultureInfo.InvariantCulture,
                DateTimeStyles.None,
                out var dob))
            {
                dateNaissance = dob.ToString("yyyy-MM-dd");
            }
            else
            {
                throw new InvariantException("I9", "La date de naissance doit être au format JJ/MM/AAAA.");
            }
        }

        string? typeIns = null;
        if (!string.IsNullOrWhiteSpace(typeInscription))
        {
            typeIns = typeInscription.Trim().ToUpperInvariant();
            if (typeIns is not ("NOUVEAU" or "REINSCRIPTION" or "REDOUBLANT"))
                throw new InvariantException("I9", "Le type d'inscription doit être Nouveau, Réinscription ou Redoublant.");
        }

        using var c = _db.Ouvrir();
        using var tx = c.BeginTransaction();

        string eleveId;
        using (var cmd = c.CreateCommand())
        {
            cmd.Transaction = tx;
            cmd.CommandText = "SELECT eleve_id FROM inscription WHERE id = $id";
            cmd.Parameters.AddWithValue("$id", inscriptionId);
            eleveId = cmd.ExecuteScalar() as string
                ?? throw new InvariantException("I9", "Dossier introuvable.");
        }

        using (var cmd = c.CreateCommand())
        {
            cmd.Transaction = tx;
            cmd.CommandText = """
                UPDATE eleve
                SET nom = $nom, prenoms = $prenoms, sexe = $sexe, date_naissance = $dob,
                    tuteur_nom = $tutNom, tuteur_telephone = $tutTel,
                    matricule_ministere = $matMin,
                    photo_chemin = COALESCE($photo, photo_chemin)
                WHERE id = $id
                """;
            cmd.Parameters.AddWithValue("$id", eleveId);
            cmd.Parameters.AddWithValue("$nom", nom);
            cmd.Parameters.AddWithValue("$prenoms", prenoms);
            cmd.Parameters.AddWithValue("$sexe", sexe);
            cmd.Parameters.AddWithValue("$dob", (object?)dateNaissance ?? DBNull.Value);
            cmd.Parameters.AddWithValue("$tutNom", tuteurNom);
            cmd.Parameters.AddWithValue("$tutTel", tuteurTel);
            cmd.Parameters.AddWithValue("$matMin",
                string.IsNullOrWhiteSpace(identite.MatriculeMinistere)
                    ? DBNull.Value
                    : identite.MatriculeMinistere.Trim());
            cmd.Parameters.AddWithValue("$photo",
                string.IsNullOrWhiteSpace(identite.PhotoChemin) ? DBNull.Value : identite.PhotoChemin);
            cmd.ExecuteNonQuery();
        }

        if (typeIns is not null)
        {
            using var cmd = c.CreateCommand();
            cmd.Transaction = tx;
            cmd.CommandText = "UPDATE inscription SET type_inscription = $type WHERE id = $id";
            cmd.Parameters.AddWithValue("$type", typeIns);
            cmd.Parameters.AddWithValue("$id", inscriptionId);
            cmd.ExecuteNonQuery();
        }

        tx.Commit();
    }

    private static EleveInscrit LireEleveInscrit(Microsoft.Data.Sqlite.SqliteDataReader r)
    {
        string? Optionnel(string colonne)
        {
            var i = r.GetOrdinal(colonne);
            return r.IsDBNull(i) ? null : r.GetString(i);
        }

        return new EleveInscrit(
            r.GetString(r.GetOrdinal("inscription_id")),
            r.GetString(r.GetOrdinal("eleve_id")),
            r.GetString(r.GetOrdinal("matricule")),
            r.GetString(r.GetOrdinal("nom")),
            r.GetString(r.GetOrdinal("prenoms")),
            r.GetString(r.GetOrdinal("sexe")),
            Optionnel("date_naissance"),
            r.GetString(r.GetOrdinal("tuteur_nom")),
            r.GetString(r.GetOrdinal("tuteur_telephone")),
            r.GetString(r.GetOrdinal("classe_id")),
            r.GetString(r.GetOrdinal("classe_libelle")),
            r.GetString(r.GetOrdinal("type_inscription")),
            r.GetString(r.GetOrdinal("date_inscription")),
            r.GetInt32(r.GetOrdinal("total_du")),
            r.GetInt32(r.GetOrdinal("total_regle")),
            Optionnel("matricule_ministere"),
            Optionnel("photo_chemin"));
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

    internal static List<(string Id, int Montant)> LirePostesPourClasse(
        SqliteConnection c, SqliteTransaction? tx, string classeId)
    {
        var postes = new List<(string Id, int Montant)>();
        using var cmd = c.CreateCommand();
        if (tx is not null) cmd.Transaction = tx;
        cmd.CommandText = """
            SELECT p.id, COALESCE(t.montant, p.montant) AS montant
            FROM poste_frais p
            LEFT JOIN tarif_classe t ON t.poste_frais_id = p.id AND t.classe_id = $classe
            WHERE p.code NOT LIKE 'TRANSPORT%'
            ORDER BY CASE p.code
                WHEN 'INSCRIPTION' THEN 1
                WHEN 'APEE' THEN 2
                WHEN 'PENSION' THEN 3
                ELSE 4 END, p.libelle
            """;
        cmd.Parameters.AddWithValue("$classe", classeId);
        using var r = cmd.ExecuteReader();
        while (r.Read())
            postes.Add((r.GetString(0), r.GetInt32(1)));
        return postes;
    }

    private sealed record LigneImport(
        int NumeroLigne,
        string Matricule,
        string Nom,
        string Prenoms,
        string Sexe,
        string? DateNaissance,
        string ClasseId,
        string TypeInscription,
        string TuteurNom,
        string TuteurTelephone);
}
