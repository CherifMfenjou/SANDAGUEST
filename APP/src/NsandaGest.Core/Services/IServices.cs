using NsandaGest.Core.Domain;

namespace NsandaGest.Core.Services;

public sealed record SessionUtilisateur(Utilisateur Utilisateur);

public interface IAuthService
{
    SessionUtilisateur Connecter(string identifiant, string motDePasse);
    SessionUtilisateur ChangerMotDePasse(string utilisateurId, string ancienMotDePasse, string nouveauMotDePasse);
    bool EstPremierDemarrageAdmin();
    Utilisateur CreerUtilisateur(string identifiant, string nomComplet, string motDePasse, string role, bool doitChangerMdp = false);
    int CreerComptesDemonstrationSiAbsents();
    IReadOnlyList<Utilisateur> ListerUtilisateurs();
    void LierParentEleve(string utilisateurId, string eleveId);
    void DelierParentEleve(string utilisateurId, string eleveId);
    IReadOnlyList<string> ObtenirEleveIdsParParent(string utilisateurId);
    IReadOnlyList<string> ObtenirParentUtilisateurIdsParEleve(string eleveId);
}

public interface ISauvegardeService
{
    string Sauvegarder(string? dossierDestination = null);
    string ObtenirDossierSauvegardeParDefaut();
    IReadOnlyList<(string NomFichier, long TailleOctets, DateTime DateCreation)> ListerSauvegardes(string? dossier = null);
}

public interface IEtablissementService
{
    Etablissement ObtenirEtablissement();
    AnneeScolaire ObtenirAnneeEnCours();
    (int TotalUtilisateurs, int TotalElevesInscrits, DateTime? DerniereSauvegarde) ObtenirStatistiquesAccueil();
    void EnregistrerSignataires(string? nomPromoteur, string? nomPrincipal);
}

public interface IScolariteService
{
    Eleve Inscrire(Eleve eleve, string classeId, string typeInscription, int premierVersementFcfa);
    void MuterClasse(string inscriptionId, string nouvelleClasseId);
    AnneeScolaire ObtenirAnneeEnCours();
    IReadOnlyList<ClasseInfo> ListerClasses(string? anneeId = null);
    IReadOnlyList<EleveInscrit> Rechercher(string? texte = null, string? classeId = null);
    EleveInscrit? ObtenirFiche(string inscriptionId);
    (int Importes, IReadOnlyList<string> Erreurs) ImporterElevesCsv(string cheminOuContenuCsv, string? classeIdParDefaut = null);
    void MettreAJourPhotoEtMatriculeMinistere(string eleveId, string? matriculeMinistere, string? photoChemin);
    void ModifierDossier(string inscriptionId, Eleve identite, string? typeInscription = null);
}

public interface ICaisseService
{
    EcritureCaisse Encaisser(string inscriptionId, int montant, string mode, string? nomPayeur, SessionUtilisateur caissier);
    EcritureCaisse ContrePasser(string ecritureId, string motif, SessionUtilisateur auteurContrePassation);
    IReadOnlyList<EleveInscrit> Impayes(string? classeId = null);
    EtatJourCaisse ObtenirEtatDuJour(string? dateIso = null);
    RecuDetail? ObtenirRecuDetail(string ecritureId);
    IReadOnlyList<EcritureCaisse> ListerEcritures(string? inscriptionId = null, string? dateIso = null);
    IReadOnlyList<LigneEcheancierInfo> ObtenirEcheancier(string inscriptionId);
}

public interface IEvaluationService
{
    IReadOnlyList<SequenceInfo> ListerSequences(string? anneeId = null);
    IReadOnlyList<MatiereInfo> ListerMatieres();
    void SaisirNote(NoteSaisie note, SessionUtilisateur auteur);
    void EnregistrerGrille(string sequenceId, string matiereId, string classeId,
        IReadOnlyList<(string EleveId, string TypeEval, decimal? Note)> notes,
        SessionUtilisateur auteur);
    void VerrouillerSequence(string sequenceId, SessionUtilisateur auteur);
    void DeverrouillerSequence(string sequenceId, SessionUtilisateur auteur);
    IReadOnlyList<NoteSaisie> ObtenirNotesClasseMatiere(string sequenceId, string classeId, string matiereId);
    BulletinSynthese CalculerBulletin(string inscriptionId, string sequenceId);
    IReadOnlyList<BulletinSynthese> CalculerBulletinsClasse(string classeId, string sequenceId);
    string ExporterFeuilleNotesCsv(string sequenceId, string classeId, string matiereId);
    byte[] ExporterFeuilleNotesPdf(string sequenceId, string classeId, string matiereId);
    (int Importees, IReadOnlyList<string> Erreurs) ImporterFeuilleNotesCsv(string contenuCsv, SessionUtilisateur auteur);
    IReadOnlyList<AuditNoteInfo> ListerJournalAudit(int max = 80);
}

public interface IPaieService
{
    IReadOnlyList<AgentInfo> ListerAgents();
    AgentInfo EnregistrerAgent(AgentInfo agent);
    AgentInfo? TrouverAgentDuCompte(string utilisateurId, string? nomComplet = null);
    IReadOnlyList<AffectationInfo> ListerAffectations(string? anneeId = null);
    IReadOnlyList<AffectationInfo> ListerAffectationsEnseignant(string utilisateurId, string? nomComplet = null);
    AffectationInfo Affecter(string agentId, string matiereId, string classeId, string? anneeId = null);
    void RetirerAffectation(string affectationId);

    void EnregistrerSeance(string affectationId, string dateIso, decimal heures, bool faite, string? contenu, SessionUtilisateur auteur);
    void ViserSeance(string seanceId, SessionUtilisateur viseur);
    IReadOnlyList<SeanceInfo> ListerSeances(string? agentId = null, string? classeId = null, string? periodeMois = null);

    void CalculerPaie(string periode, int retenuesFixes, SessionUtilisateur calculateur);
    void ValiderPaie(string periode, SessionUtilisateur valideur);
    void VerserPaie(string bulletinId, int montant, SessionUtilisateur payeur);
    IReadOnlyList<BulletinPaieInfo> ListerBulletinsPaie(string periode);

    (int Importes, IReadOnlyList<string> Erreurs) ImporterPersonnelCsv(string contenuCsv);
    (int Importes, IReadOnlyList<string> Erreurs) ImporterAffectationsCsv(string contenuCsv);
    (int Importes, IReadOnlyList<string> Erreurs) ImporterSeancesCsv(string contenuCsv, SessionUtilisateur auteur);
}

public interface IImpressionService
{
    void ImprimerRecu(EcritureCaisse ecriture);
    byte[] BulletinPdf(string inscriptionId, string sequenceId);
    byte[] BulletinsClassePdf(IReadOnlyList<(string InscriptionId, string SequenceId)> cibles);
    byte[] CarnetCompletPdf(string inscriptionId, string sequenceId);
    byte[] CarnetsClassePdf(IReadOnlyList<(string InscriptionId, string SequenceId)> cibles);
    string ImprimerFichePaie(BulletinPaieInfo fiche);
    string ImprimerEmploiDuTemps(GrilleEdt grille);
    byte[] EmploiDuTempsPdf(GrilleEdt grille);
    string ImprimerCartesIdentite(IReadOnlyList<EleveInscrit> eleves);
    byte[] CartesIdentitePdf(IReadOnlyList<EleveInscrit> eleves);
    IReadOnlyList<string> FileAttente { get; }
    string? DernierFichierGenere { get; }
}

public interface IVieScolaireService
{
    void EnregistrerAppel(string classeId, string dateIso, IReadOnlyList<string> inscriptionIdsAbsents, SessionUtilisateur auteur);
    void JustifierAbsence(string absenceId, string motif, SessionUtilisateur auteur);
    IReadOnlyList<AbsenceInfo> ListerAbsences(string? classeId = null, string? dateDebutIso = null, string? dateFinIso = null);
    AbsenceInfo? ObtenirAbsence(string absenceId);

    void EnregistrerSanction(string inscriptionId, string dateIso, string nature, string motif, SessionUtilisateur auteur);
    IReadOnlyList<SanctionInfo> ListerSanctions(string? classeId = null, string? dateDebutIso = null, string? dateFinIso = null);
}

public interface IEmploiDuTempsService
{
    IReadOnlyList<CreneauHoraire> ListerCreneaux(string? anneeId = null);
    void AssurerCreneauxParDefaut(string? anneeId = null);
    GrilleEdt ObtenirGrille(string classeId, string? anneeId = null);
    IReadOnlyList<AffectationInfo> ListerAffectationsClasse(string classeId, string? anneeId = null);
    SeanceEdtInfo PlacerSeance(string classeId, int jour, string creneauId, string affectationId, string? salle, SessionUtilisateur auteur);
    void RetirerSeance(string seanceId, SessionUtilisateur auteur);
}

public interface ISynchroService
{
    string ExporterMiroir(string? dossierDestination = null);
    bool PublierSiPossible(string cheminMiroir);
    DateTime? DerniereExportation { get; }
    bool AUrlDistante { get; }
}

public interface IParametrageService
{
    IReadOnlyList<PosteFraisInfo> ListerPostes();
    PosteFraisInfo EnregistrerPoste(PosteFraisInfo poste);
    IReadOnlyList<TarifClasseInfo> ListerTarifs(string? classeId = null);
    void EnregistrerTarif(string classeId, string posteId, int montant);
    ClasseInfo CreerClasse(string niveau, string libelle, string cycle, string sousSysteme, string filiere);
    IReadOnlyList<MatiereInfo> ListerMatieres();
    MatiereInfo EnregistrerMatiere(MatiereInfo matiere);
}

public interface ITransportService
{
    IReadOnlyList<CircuitTransport> ListerCircuits();
    IReadOnlyList<ArretTransport> ListerArrets(string circuitId);
    IReadOnlyList<InscriptionTransportInfo> ListerInscrits(string? circuitId = null);
    (int Mensuel, int Trimestre, int Annuel) ObtenirTarif();
    void InscrireEleve(string inscriptionId, string circuitId, string arretId);
    void RetirerEleve(string transportInscriptionId);
    PointageTransportInfo Pointer(string transportInscriptionId, string dateIso, string statut, SessionUtilisateur auteur, string? commentaire = null);
    SuiviTransportEnfant ObtenirSuivi(string inscriptionId, string? dateIso = null, string langue = "fr");
}



