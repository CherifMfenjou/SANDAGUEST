-- =====================================================================
--  NSANDA-GEST — Base locale (SQLite) — version 2.1
--  Montants en FCFA entiers. Notes sur 20 (nombre décimal).
-- =====================================================================

PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;

-- Identité de l'établissement (une seule ligne).
CREATE TABLE etablissement (
    id              TEXT PRIMARY KEY,           -- identifiant interne
    denomination    TEXT NOT NULL,              -- nom officiel
    sigle           TEXT NOT NULL,              -- sigle
    devise          TEXT NOT NULL,              -- devise
    telephone       TEXT,                       -- téléphone
    localite        TEXT NOT NULL,              -- lieu
    nom_promoteur   TEXT,                       -- promoteur
    nom_principal   TEXT                        -- principal
);

-- Année scolaire.
CREATE TABLE annee_scolaire (
    id          TEXT PRIMARY KEY,               -- identifiant interne
    code        TEXT NOT NULL UNIQUE,           -- ex. 2026-2027
    date_debut  TEXT NOT NULL,                  -- début
    date_fin    TEXT NOT NULL,                  -- fin
    en_cours    INTEGER NOT NULL DEFAULT 1      -- 1 = année active
);

-- Les 6 séquences.
CREATE TABLE sequence_eval (
    id          TEXT PRIMARY KEY,               -- identifiant interne
    annee_id    TEXT NOT NULL REFERENCES annee_scolaire(id), -- année
    numero      INTEGER NOT NULL,               -- 1 à 6
    trimestre   INTEGER NOT NULL,               -- 1 à 3
    libelle     TEXT NOT NULL,                  -- ex. Sequence 1
    date_debut  TEXT NOT NULL,                  -- début
    date_fin    TEXT NOT NULL,                  -- fin
    verrouillee INTEGER NOT NULL DEFAULT 0,     -- historique ; le verrou réel est sequence_verrou
    UNIQUE (annee_id, numero)
);

-- Verrou pédagogique isolé par environnement (primaire/secondaire × sous-système × filière).
CREATE TABLE sequence_verrou (
    sequence_id TEXT NOT NULL REFERENCES sequence_eval(id),
    portee      TEXT NOT NULL,                  -- PRIMAIRE|FRANCOPHONE|  ou SECONDAIRE|ANGLOPHONE|GENERALE  ou *
    PRIMARY KEY (sequence_id, portee)
);

-- Classes de l'année (maternelle, primaire, collège — FR et EN).
CREATE TABLE classe (
    id              TEXT PRIMARY KEY,           -- identifiant interne
    annee_id        TEXT NOT NULL REFERENCES annee_scolaire(id), -- année
    niveau          TEXT NOT NULL,              -- PS, SIL, 6EME, N1, CLASS1, FORM1…
    libelle         TEXT NOT NULL,              -- ex. 6eme A, SIL, Nursery 1
    cycle           TEXT NOT NULL DEFAULT 'COLLEGE', -- MATERNELLE, PRIMAIRE, COLLEGE
    sous_systeme    TEXT NOT NULL DEFAULT 'FRANCOPHONE', -- FRANCOPHONE, ANGLOPHONE
    ordre_affichage INTEGER NOT NULL DEFAULT 0,
    filiere         TEXT NOT NULL DEFAULT 'GENERALE' -- GENERALE, TECHNIQUE (secondaire)
);

-- Matières.
CREATE TABLE matiere (
    id          TEXT PRIMARY KEY,               -- identifiant interne
    code        TEXT NOT NULL UNIQUE,           -- ex. MATH
    libelle     TEXT NOT NULL,                  -- nom français
    domaine     TEXT NOT NULL,                  -- regroupement bulletin
    coefficient INTEGER NOT NULL DEFAULT 1,     -- coefficient
    libelle_en  TEXT NOT NULL DEFAULT '',       -- nom anglais
    filiere     TEXT NOT NULL DEFAULT 'COMMUN', -- GENERALE | TECHNIQUE | COMMUN
    cycle       TEXT NOT NULL DEFAULT 'COLLEGE' -- MATERNELLE | PRIMAIRE | COLLEGE | COMMUN
);

-- Comptes de connexion.
CREATE TABLE utilisateur (
    id                  TEXT PRIMARY KEY,       -- identifiant interne
    identifiant         TEXT NOT NULL UNIQUE,   -- login
    nom_complet         TEXT NOT NULL,          -- nom affiché
    mot_de_passe_hache  TEXT NOT NULL,          -- mot de passe hashé
    role                TEXT NOT NULL,          -- PROMOTEUR, PRINCIPAL, CENSEUR, SURVGEN, ECONOME, ENSEIGNANT, PARENT
    actif               INTEGER NOT NULL DEFAULT 1, -- 1 = actif
    doit_changer_mdp    INTEGER NOT NULL DEFAULT 0  -- 1 = doit changer son mot de passe au prochain login
);

-- Élèves.
CREATE TABLE eleve (
    id               TEXT PRIMARY KEY,          -- identifiant interne
    matricule        TEXT NOT NULL UNIQUE,      -- matricule, jamais modifié
    nom              TEXT NOT NULL,             -- nom
    prenoms          TEXT NOT NULL,             -- prénoms
    sexe             TEXT NOT NULL,             -- M ou F
    date_naissance   TEXT,                      -- date de naissance
    tuteur_nom           TEXT NOT NULL,         -- tuteur
    tuteur_telephone     TEXT NOT NULL,         -- téléphone du tuteur
    matricule_ministere  TEXT,                  -- matricule MINEDUB / MINESEC
    photo_chemin         TEXT                   -- photo optionnelle (bulletin, carte)
);

-- Inscription d'un élève pour une année.
CREATE TABLE inscription (
    id               TEXT PRIMARY KEY,          -- identifiant interne
    eleve_id         TEXT NOT NULL REFERENCES eleve(id), -- élève
    annee_id         TEXT NOT NULL REFERENCES annee_scolaire(id), -- année
    classe_id        TEXT NOT NULL REFERENCES classe(id), -- classe
    type_inscription TEXT NOT NULL,             -- NOUVEAU, REINSCRIPTION, REDOUBLANT
    date_inscription TEXT NOT NULL,             -- date
    UNIQUE (eleve_id, annee_id)
);

-- Types de frais.
CREATE TABLE poste_frais (
    id      TEXT PRIMARY KEY,                   -- identifiant interne
    code    TEXT NOT NULL UNIQUE,               -- INSCRIPTION, APEE, PENSION
    libelle TEXT NOT NULL,                      -- libellé
    montant INTEGER NOT NULL,                   -- tarif de l'année, FCFA
    echeance TEXT NOT NULL                      -- date d'exigibilité
);

-- Ce que doit un élève inscrit.
CREATE TABLE echeancier (
    id             TEXT PRIMARY KEY,            -- identifiant interne
    inscription_id TEXT NOT NULL REFERENCES inscription(id), -- inscription
    poste_frais_id TEXT NOT NULL REFERENCES poste_frais(id), -- type de frais
    montant_du     INTEGER NOT NULL CHECK (montant_du >= 0),            -- dû, FCFA
    montant_regle  INTEGER NOT NULL DEFAULT 0 CHECK (montant_regle >= 0)   -- déjà versé, FCFA
);

-- Tarif par classe (surcharge le catalogue poste_frais). Sinon le montant catalogue s'applique.
CREATE TABLE tarif_classe (
    classe_id      TEXT NOT NULL REFERENCES classe(id),
    poste_frais_id TEXT NOT NULL REFERENCES poste_frais(id),
    montant        INTEGER NOT NULL CHECK (montant >= 0),
    PRIMARY KEY (classe_id, poste_frais_id)
);

-- Journal de caisse. Une ligne = un reçu. Pas de modification ni de suppression.
CREATE TABLE ecriture_caisse (
    id             TEXT PRIMARY KEY,            -- identifiant interne
    numero_piece   TEXT NOT NULL UNIQUE,        -- n° du reçu
    type_ecriture  TEXT NOT NULL,               -- ENCAISSEMENT, CONTRE_PASSATION, SORTIE
    montant        INTEGER NOT NULL,            -- FCFA (toujours positif)
    inscription_id TEXT REFERENCES inscription(id), -- élève, si encaissement
    mode_reglement TEXT NOT NULL DEFAULT 'ESPECES', -- ESPECES, MOBILE_MONEY
    nom_payeur     TEXT,                        -- qui paie
    date_operation TEXT NOT NULL,               -- date
    motif          TEXT,                        -- motif (obligatoire si contre-passation)
    cree_par       TEXT NOT NULL                -- caissier
);

-- Personnel.
CREATE TABLE agent (
    id              TEXT PRIMARY KEY,           -- identifiant interne
    nom             TEXT NOT NULL,              -- nom
    prenoms         TEXT NOT NULL,              -- prénoms
    telephone       TEXT,                       -- téléphone
    type_contrat    TEXT NOT NULL,              -- TITULAIRE ou VACATAIRE
    salaire_mensuel INTEGER NOT NULL DEFAULT 0, -- salaire, si titulaire
    taux_horaire    INTEGER NOT NULL DEFAULT 0, -- taux horaire, si vacataire
    utilisateur_id  TEXT REFERENCES utilisateur(id) -- lien optionnel vers utilisateur.id (Lot 4)
);

-- Cours assigné à un enseignant.
CREATE TABLE affectation (
    id         TEXT PRIMARY KEY,                -- identifiant interne
    annee_id   TEXT NOT NULL REFERENCES annee_scolaire(id), -- année
    agent_id   TEXT NOT NULL REFERENCES agent(id), -- enseignant
    matiere_id TEXT NOT NULL REFERENCES matiere(id), -- matière
    classe_id  TEXT NOT NULL REFERENCES classe(id) -- classe
);

-- Heures dispensées.
CREATE TABLE seance (
    id             TEXT PRIMARY KEY,            -- identifiant interne
    affectation_id TEXT NOT NULL REFERENCES affectation(id), -- cours
    date_seance    TEXT NOT NULL,               -- jour
    duree_heures   REAL NOT NULL DEFAULT 2,     -- durée en heures
    faite          INTEGER NOT NULL DEFAULT 0,  -- 1 = séance tenue
    visee          INTEGER NOT NULL DEFAULT 0,  -- 1 = visée par le censeur
    contenu_lecon  TEXT                         -- cahier de textes
);

-- Fiche de paie mensuelle.
CREATE TABLE bulletin_paie (
    id         TEXT PRIMARY KEY,                -- identifiant interne
    agent_id   TEXT NOT NULL REFERENCES agent(id), -- agent
    periode    TEXT NOT NULL,                   -- ex. 2027-03
    heures     REAL NOT NULL DEFAULT 0,         -- heures visées (vacataire)
    brut       INTEGER NOT NULL DEFAULT 0,      -- brut, FCFA
    retenues   INTEGER NOT NULL DEFAULT 0,      -- retenues, FCFA
    net        INTEGER NOT NULL DEFAULT 0,      -- net, FCFA
    calcule_par TEXT,                           -- auteur du calcul (Lot 4)
    valide_par  TEXT,                           -- auteur de la validation I8 (Lot 4, NULL = en attente)
    paye_par    TEXT,                           -- dernier versement
    date_paiement TEXT,                         -- jour du dernier versement, AAAA-MM-JJ
    montant_verse INTEGER NOT NULL DEFAULT 0,   -- cumul déjà remis, FCFA
    UNIQUE (agent_id, periode)
);

-- Note d'un élève.
CREATE TABLE note (
    id          TEXT PRIMARY KEY,               -- identifiant interne
    sequence_id TEXT NOT NULL REFERENCES sequence_eval(id), -- séquence
    matiere_id  TEXT NOT NULL REFERENCES matiere(id), -- matière
    eleve_id    TEXT NOT NULL REFERENCES eleve(id), -- élève
    type_eval   TEXT NOT NULL,                  -- INT, DEV ou SEQ
    valeur      REAL,                           -- note /20 ; NULL si absent
    saisi_par   TEXT NOT NULL,                  -- auteur
    UNIQUE (sequence_id, matiere_id, type_eval, eleve_id)
);

-- Absence.
CREATE TABLE absence (
    id             TEXT PRIMARY KEY,            -- identifiant interne
    inscription_id TEXT NOT NULL REFERENCES inscription(id), -- inscription
    date_absence   TEXT NOT NULL,               -- jour
    justifiee      INTEGER NOT NULL DEFAULT 0,  -- 1 = justifiée
    motif          TEXT,                        -- motif
    UNIQUE (inscription_id, date_absence)       -- index d'unicité d'une absence par élève et par jour
);

-- Sanction.
CREATE TABLE sanction (
    id             TEXT PRIMARY KEY,            -- identifiant interne
    inscription_id TEXT NOT NULL REFERENCES inscription(id), -- inscription
    date_sanction  TEXT NOT NULL,               -- date
    nature         TEXT NOT NULL,               -- type
    motif          TEXT NOT NULL                -- motif
);

-- Pas de modification ni de suppression d'une écriture de caisse.
CREATE TRIGGER trg_ecriture_no_update
BEFORE UPDATE ON ecriture_caisse
BEGIN
    SELECT RAISE(ABORT, 'Ecriture de caisse : corriger par contre-passation');
END;

CREATE TRIGGER trg_ecriture_no_delete
BEFORE DELETE ON ecriture_caisse
BEGIN
    SELECT RAISE(ABORT, 'Suppression d''une ecriture de caisse interdite');
END;

CREATE TRIGGER trg_eleve_matricule_immuable
BEFORE UPDATE OF matricule ON eleve
WHEN OLD.matricule <> NEW.matricule
BEGIN
    SELECT RAISE(ABORT, 'Le matricule ne peut pas etre modifie');
END;

CREATE TRIGGER trg_echeancier_regle_cap
BEFORE UPDATE OF montant_regle ON echeancier
BEGIN
    SELECT RAISE(ABORT, 'Montant regle superieur au du')
    WHERE NEW.montant_regle < 0 OR NEW.montant_regle > NEW.montant_du;
END;

CREATE TRIGGER trg_encaissement_cap_solde
BEFORE INSERT ON ecriture_caisse
WHEN NEW.type_ecriture = 'ENCAISSEMENT' AND NEW.inscription_id IS NOT NULL
BEGIN
    SELECT RAISE(ABORT, 'Versement superieur au solde restant')
    WHERE NEW.montant <= 0 OR NEW.montant > (
        SELECT COALESCE(SUM(montant_du - montant_regle), 0)
        FROM echeancier WHERE inscription_id = NEW.inscription_id
    );
END;

-- Soldes élèves.
CREATE VIEW v_solde_eleve AS
SELECT
    i.id AS inscription_id,
    e.matricule,
    e.nom || ' ' || e.prenoms AS eleve,
    c.libelle AS classe,
    SUM(ec.montant_du) AS total_du,
    SUM(ec.montant_regle) AS total_regle,
    SUM(ec.montant_du - ec.montant_regle) AS solde
FROM inscription i
JOIN eleve e ON e.id = i.eleve_id
JOIN classe c ON c.id = i.classe_id
LEFT JOIN echeancier ec ON ec.inscription_id = i.id
GROUP BY i.id;

-- Journal des opérations sur les notes (qui a saisi, modifié, importé).
CREATE TABLE journal_audit_notes (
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

-- Liaison parent d'élève (Lot 6). Un compte parent peut suivre un ou plusieurs enfants (fratrie).
CREATE TABLE lien_parent_eleve (
    utilisateur_id TEXT NOT NULL REFERENCES utilisateur(id), -- compte parent
    eleve_id       TEXT NOT NULL REFERENCES eleve(id),       -- élève suivi
    PRIMARY KEY (utilisateur_id, eleve_id)
);

-- Créneaux de la semaine (emploi du temps manuel, RG-411).
CREATE TABLE creneau_horaire (
    id          TEXT PRIMARY KEY,
    annee_id    TEXT NOT NULL REFERENCES annee_scolaire(id),
    ordre       INTEGER NOT NULL,
    heure_debut TEXT NOT NULL,
    heure_fin   TEXT NOT NULL,
    libelle     TEXT NOT NULL,
    pause       INTEGER NOT NULL DEFAULT 0,
    UNIQUE (annee_id, ordre)
);

-- Séance placée dans la grille (un cours par classe, jour et créneau).
CREATE TABLE seance_edt (
    id             TEXT PRIMARY KEY,
    annee_id       TEXT NOT NULL REFERENCES annee_scolaire(id),
    classe_id      TEXT NOT NULL REFERENCES classe(id),
    jour           INTEGER NOT NULL,
    creneau_id     TEXT NOT NULL REFERENCES creneau_horaire(id),
    affectation_id TEXT NOT NULL REFERENCES affectation(id),
    salle          TEXT,
    UNIQUE (classe_id, jour, creneau_id)
);

-- Transport scolaire : circuits, arrêts, inscriptions, pointage du jour.
CREATE TABLE transport_circuit (
    id                  TEXT PRIMARY KEY,
    code                TEXT NOT NULL UNIQUE,
    libelle_fr          TEXT NOT NULL,
    libelle_en          TEXT NOT NULL,
    vehicule            TEXT,
    chauffeur           TEXT,
    telephone_chauffeur TEXT
);

CREATE TABLE transport_arret (
    id          TEXT PRIMARY KEY,
    circuit_id  TEXT NOT NULL REFERENCES transport_circuit(id),
    ordre       INTEGER NOT NULL,
    libelle_fr  TEXT NOT NULL,
    libelle_en  TEXT NOT NULL,
    heure_aller TEXT NOT NULL,
    heure_retour TEXT NOT NULL,
    UNIQUE (circuit_id, ordre)
);

CREATE TABLE transport_inscription (
    id             TEXT PRIMARY KEY,
    inscription_id TEXT NOT NULL REFERENCES inscription(id),
    circuit_id     TEXT NOT NULL REFERENCES transport_circuit(id),
    arret_id       TEXT NOT NULL REFERENCES transport_arret(id),
    actif          INTEGER NOT NULL DEFAULT 1,
    UNIQUE (inscription_id)
);

CREATE TABLE transport_pointage (
    id                       TEXT PRIMARY KEY,
    transport_inscription_id TEXT NOT NULL REFERENCES transport_inscription(id),
    date_iso                 TEXT NOT NULL,
    statut                   TEXT NOT NULL,
    heure                    TEXT,
    commentaire              TEXT,
    cree_par                 TEXT,
    UNIQUE (transport_inscription_id, date_iso, statut)
);

