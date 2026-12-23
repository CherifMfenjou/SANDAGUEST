using System.Collections.ObjectModel;
using System.Diagnostics;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Langue;
using NsandaGest.Core.Services;

namespace NsandaGest.App.ViewModels;

public sealed record EcritureCaisseItem(
    string Id,
    string NumeroPiece,
    string Type,
    int Montant,
    string MontantFormate,
    string? InscriptionId,
    string ModeReglement,
    string ModeReglementLibelle,
    string? NomPayeur,
    string DateOperation,
    string? Motif,
    string CreePar,
    bool EstAnnulable)
{
    public string TypeOperation => Type == "Contre-passation" ? "CONTRE_PASSATION" : "ENCAISSEMENT";
}

public partial class CaisseViewModel : ViewModelBase
{
    private readonly ICaisseService _caisseService;
    private readonly IScolariteService _scolariteService;
    private readonly IAuthService _authService;
    private readonly IImpressionService? _impressionService;
    private SessionUtilisateur _sessionCourante = null!;

    // Onglets / Vues
    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(EstOngletEncaissement))]
    [NotifyPropertyChangedFor(nameof(EstOngletJournal))]
    [NotifyPropertyChangedFor(nameof(EstOngletImpayes))]
    private int _ongletSelectionneIndex; // 0 = Encaissement, 1 = Journal du jour, 2 = Impayés

    public bool EstOngletEncaissement => OngletSelectionneIndex == 0;
    public bool EstOngletJournal => OngletSelectionneIndex == 1;
    public bool EstOngletImpayes => OngletSelectionneIndex == 2;

    [RelayCommand]
    public void AfficherOngletEncaissement() => OngletSelectionneIndex = 0;

    [RelayCommand]
    public void AfficherOngletJournal() => OngletSelectionneIndex = 1;

    [RelayCommand]
    public void AfficherOngletImpayes() => OngletSelectionneIndex = 2;

    // Alias pour confort et scénarios de test
    public void Initialiser(SessionUtilisateur session) => Charger(session);

    public string TermeRecherche
    {
        get => TexteRecherche;
        set => TexteRecherche = value;
    }

    [RelayCommand]
    public void Rechercher() => RechercherEleve();

    public string ModeSelectionne
    {
        get => ModeReglementSelectionne;
        set => ModeReglementSelectionne = value;
    }

    public string NomPayeur
    {
        get => NomPayeurSaisi;
        set => NomPayeurSaisi = value;
    }

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(ARecuDisponible))]
    private string _dernierNumeroRecu = string.Empty;

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(ARecuDisponible))]
    private string? _cheminDernierRecu;

    public bool ARecuDisponible => !string.IsNullOrWhiteSpace(CheminDernierRecu) && File.Exists(CheminDernierRecu);

    public string MessageSucces => EstSucces ? MessageStatut : string.Empty;
    public string MessageErreur => EstEchec ? MessageStatut : string.Empty;

    public int TotalEncaisse => TotalGeneralJour;
    public ObservableCollection<EcritureCaisseItem> JournalPieces => PiecesDuJour;
    public ObservableCollection<LigneEcheancierInfo> EcheancierEleve => EcheancierLignes;

    public bool AfficherModaleContrePassation => EstVoletContrePassationVisible;

    [RelayCommand]
    public void InitierContrePassation(EcritureCaisseItem piece) => OuvrirContrePassation(piece);

    public string SecondAgentIdentifiant
    {
        get => IdentifiantSecondAgent;
        set => IdentifiantSecondAgent = value;
    }

    public string SecondAgentMotDePasse
    {
        get => MotDePasseSecondAgent;
        set => MotDePasseSecondAgent = value;
    }

    public bool AErreurModale => EstEchec && EstVoletContrePassationVisible;
    public string MessageErreurModale => EstEchec ? MessageStatut : string.Empty;

    [RelayCommand]
    public void ChargerImpayes() => ActualiserImpayes();

    // Recherche d'élève
    [ObservableProperty]
    private string _texteRecherche = string.Empty;

    [ObservableProperty]
    private bool _afficherListeResultats;

    public ObservableCollection<EleveInscritItem> ResultatsRecherche { get; } = new();

    [ObservableProperty]
    private EleveInscritItem? _eleveSelectionne;

    public ObservableCollection<LigneEcheancierInfo> EcheancierLignes { get; } = new();

    // Saisie d'encaissement
    [ObservableProperty]
    private string _montantSaisi = string.Empty;

    [ObservableProperty]
    private string _modeReglementSelectionne = "Espèces";

    public ObservableCollection<string> ModesReglement { get; } = new();

    [ObservableProperty]
    private string _nomPayeurSaisi = string.Empty;

    public string ConsignePlafond => EleveSelectionne is null
        ? string.Empty
        : EleveSelectionne.Solde <= 0
            ? (LangueUi.EstAnglais
                ? "Fees fully paid: no additional payment possible."
                : "Scolarité soldée : aucun versement n'est possible.")
            : (LangueUi.EstAnglais
                ? $"Payment cannot exceed remaining balance ({EleveSelectionne.Solde:#,##0} FCFA).".Replace(',', ' ')
                : $"Le versement ne peut pas dépasser le reste à payer ({EleveSelectionne.Solde:#,##0} FCFA).".Replace(',', ' '));

    // Journal du jour
    [ObservableProperty]
    private string _dateJournalAffichee = string.Empty;

    [ObservableProperty]
    private int _totalGeneralJour;

    [ObservableProperty]
    private string _totalGeneralJourFormate = "0 FCFA";

    [ObservableProperty]
    private string _totalEspecesJourFormate = "0 FCFA";

    [ObservableProperty]
    private string _totalMobileJourFormate = "0 FCFA";

    public ObservableCollection<EcritureCaisseItem> PiecesDuJour { get; } = new();

    // Volet Contre-passation
    [ObservableProperty]
    private EcritureCaisseItem? _pieceSelectionneePourCp;

    [ObservableProperty]
    private bool _estVoletContrePassationVisible;

    [ObservableProperty]
    private string _motifContrePassation = string.Empty;

    [ObservableProperty]
    private string _identifiantSecondAgent = string.Empty;

    [ObservableProperty]
    private string _motDePasseSecondAgent = string.Empty;

    // Impayés
    public ObservableCollection<ClasseOptionItem> ClassesFiltreImpayes { get; } = new();

    [ObservableProperty]
    private ClasseOptionItem? _filtreClasseImpayes;

    public ObservableCollection<EleveInscritItem> ListeImpayes { get; } = new();

    // Notifications d'état
    [ObservableProperty]
    private string _messageStatut = string.Empty;

    [ObservableProperty]
    private bool _estSucces;

    [ObservableProperty]
    private bool _estEchec;

    [ObservableProperty]
    private bool _aStatut;

    public CaisseViewModel(
        ICaisseService caisseService,
        IScolariteService scolariteService,
        IAuthService authService,
        IImpressionService? impressionService = null)
    {
        _caisseService = caisseService;
        _scolariteService = scolariteService;
        _authService = authService;
        _impressionService = impressionService;
        RechargerModesReglement();
    }

    private HashSet<string>? _classesVisiblesIds;

    public void Charger(SessionUtilisateur session)
    {
        _sessionCourante = session;
        _classesVisiblesIds = null;
        RechargerModesReglement();
        EffacerStatut();
        ChargerClassesImpayes();
        ActualiserJournalDuJour();
        ActualiserImpayes();
    }

    private void RechargerModesReglement()
    {
        ModesReglement.Clear();
        if (LangueUi.EstAnglais)
        {
            ModesReglement.Add("Cash");
            ModesReglement.Add("Mobile Money");
            ModeReglementSelectionne = "Cash";
        }
        else
        {
            ModesReglement.Add("Espèces");
            ModesReglement.Add("Mobile money");
            ModeReglementSelectionne = "Espèces";
        }
    }

    private HashSet<string>? ObtenirClassesVisiblesIds()
    {
        if (ContexteSession.Courant is null)
            return null;

        _classesVisiblesIds ??= _scolariteService.ListerClasses()
            .Where(ContexteSession.ClasseVisible)
            .Select(c => c.Id)
            .ToHashSet();

        return _classesVisiblesIds;
    }

    private void ChargerClassesImpayes()
    {
        ClassesFiltreImpayes.Clear();
        var libelleToutes = LangueUi.EstAnglais ? "All classes" : "Toutes les classes";
        var optionToutes = new ClasseOptionItem(string.Empty, libelleToutes);
        ClassesFiltreImpayes.Add(optionToutes);

        try
        {
            var classes = _scolariteService.ListerClasses().Where(ContexteSession.ClasseVisible).ToList();
            _classesVisiblesIds = ContexteSession.Courant is not null
                ? classes.Select(c => c.Id).ToHashSet()
                : null;

            foreach (var c in classes)
            {
                ClassesFiltreImpayes.Add(new ClasseOptionItem(c.Id, c.Libelle));
            }
        }
        catch { }

        FiltreClasseImpayes = optionToutes;
    }

    partial void OnTexteRechercheChanged(string value) => RechercherEleve();

    partial void OnMontantSaisiChanged(string value)
    {
        var propre = SaisieNombres.Entier(value);
        if (propre != value)
            MontantSaisi = propre;
    }

    [RelayCommand]
    public void RechercherEleve()
    {
        EffacerStatut();
        ResultatsRecherche.Clear();

        if (string.IsNullOrWhiteSpace(TexteRecherche))
        {
            return;
        }

        try
        {
            var eleves = _scolariteService.Rechercher(TexteRecherche);
            var visibles = ObtenirClassesVisiblesIds();
            if (visibles is not null)
            {
                eleves = eleves.Where(e => visibles.Contains(e.ClasseId)).ToList();
            }

            foreach (var r in eleves)
            {
                var typeLibelle = r.TypeInscription switch
                {
                    "NOUVEAU" => "Nouveau",
                    "REINSCRIPTION" => "Réinscription",
                    "REDOUBLANT" => "Redoublant",
                    _ => r.TypeInscription
                };

                var soldeFormate = $"{r.Solde:#,##0} FCFA".Replace(',', ' ');

                ResultatsRecherche.Add(new EleveInscritItem(
                    r.InscriptionId,
                    r.EleveId,
                    r.Matricule,
                    r.Nom,
                    r.Prenoms,
                    r.Sexe,
                    r.Sexe == "F" ? "Fille" : "Garçon",
                    r.DateNaissance,
                    r.DateNaissance ?? string.Empty,
                    r.TuteurNom,
                    r.TuteurTelephone,
                    r.ClasseId,
                    r.ClasseLibelle,
                    r.TypeInscription,
                    typeLibelle,
                    r.DateInscription,
                    r.TotalDu,
                    r.TotalRegle,
                    r.Solde,
                    soldeFormate));
            }

            if (ResultatsRecherche.Count == 1)
            {
                SelectionnerEleve(ResultatsRecherche[0]);
                AfficherListeResultats = false;
            }
            else if (ResultatsRecherche.Count > 1)
            {
                AfficherListeResultats = true;
            }
            else
            {
                AfficherListeResultats = false;
                SignalerErreur($"Aucun élève trouvé pour la recherche « {TexteRecherche} ».");
            }
        }
        catch (Exception ex)
        {
            AfficherListeResultats = false;
            SignalerErreur(ex.Message);
        }
    }

    [RelayCommand]
    public void SelectionnerEleve(EleveInscritItem eleve)
    {
        if (eleve == null) return;

        AfficherListeResultats = false;
        EleveSelectionne = eleve;
        NomPayeurSaisi = eleve.TuteurNom;
        MontantSaisi = string.Empty;
        ActualiserEcheancierEleve(eleve.InscriptionId);
        OnPropertyChanged(nameof(ConsignePlafond));
    }

    partial void OnEleveSelectionneChanged(EleveInscritItem? value)
        => OnPropertyChanged(nameof(ConsignePlafond));

    private void ActualiserEcheancierEleve(string inscriptionId)
    {
        EcheancierLignes.Clear();
        try
        {
            var lignes = _caisseService.ObtenirEcheancier(inscriptionId);
            foreach (var l in lignes)
            {
                EcheancierLignes.Add(l);
            }

            var fiche = _scolariteService.ObtenirFiche(inscriptionId);
            if (fiche != null)
            {
                var soldeFormate = $"{fiche.Solde:#,##0} FCFA".Replace(',', ' ');
                EleveSelectionne = new EleveInscritItem(
                    fiche.InscriptionId,
                    fiche.EleveId,
                    fiche.Matricule,
                    fiche.Nom,
                    fiche.Prenoms,
                    fiche.Sexe,
                    fiche.Sexe == "F" ? "Fille" : "Garçon",
                    fiche.DateNaissance,
                    fiche.DateNaissance ?? string.Empty,
                    fiche.TuteurNom,
                    fiche.TuteurTelephone,
                    fiche.ClasseId,
                    fiche.ClasseLibelle,
                    fiche.TypeInscription,
                    fiche.TypeInscription,
                    fiche.DateInscription,
                    fiche.TotalDu,
                    fiche.TotalRegle,
                    fiche.Solde,
                    soldeFormate);
            }
        }
        catch { }
    }

    [RelayCommand]
    public void Encaisser()
    {
        EffacerStatut();

        if (EleveSelectionne == null)
        {
            SignalerErreur("Veuillez d'abord rechercher et sélectionner un élève.");
            return;
        }

        var montantPropre = MontantSaisi.Replace(" ", "").Replace(".", "").Trim();
        if (!int.TryParse(montantPropre, out var montant) || montant <= 0)
        {
            SignalerErreur("Veuillez saisir un montant entier en FCFA strictement positif.");
            return;
        }

        if (EleveSelectionne.Solde <= 0)
        {
            SignalerErreur("La scolarité de cet élève est déjà soldée. Aucun versement supplémentaire n'est possible.");
            return;
        }

        if (montant > EleveSelectionne.Solde)
        {
            SignalerErreur($"Impossible d'encaisser {montant:#,##0} FCFA : il ne reste que {EleveSelectionne.Solde:#,##0} FCFA à payer.".Replace(',', ' '));
            return;
        }

        var modeCode = ModeReglementSelectionne switch
        {
            "Mobile money" or "Mobile Money" or "MOBILE_MONEY" => "MOBILE_MONEY",
            "Cheque" or "Chèque" or "CHEQUE" => "CHEQUE",
            _ => "ESPECES"
        };

        try
        {
            var recu = _caisseService.Encaisser(
                EleveSelectionne.InscriptionId,
                montant,
                modeCode,
                NomPayeurSaisi,
                _sessionCourante);

            ActualiserEcheancierEleve(EleveSelectionne.InscriptionId);
            ActualiserJournalDuJour();
            ActualiserImpayes();

            var resteDu = EleveSelectionne.Solde;
            var resteTexte = resteDu > 0
                ? (LangueUi.EstAnglais
                    ? $"Remaining balance: {resteDu:#,##0} FCFA.".Replace(',', ' ')
                    : $"Il reste {resteDu:#,##0} FCFA à solder.".Replace(',', ' '))
                : (LangueUi.EstAnglais
                    ? "Fees are fully paid."
                    : "La scolarité est intégralement soldée.");

            DernierNumeroRecu = recu.NumeroPiece;
            CheminDernierRecu = _impressionService?.DernierFichierGenere ?? CheminRecuAttendu(recu.NumeroPiece);
            var msgSucces = LangueUi.EstAnglais
                ? $"{montant:#,##0} FCFA recorded. Receipt No. {recu.NumeroPiece}. {resteTexte}".Replace(',', ' ')
                : $"{montant:#,##0} FCFA enregistrés. Reçu n° {recu.NumeroPiece}. {resteTexte}".Replace(',', ' ');
            SignalerSucces(msgSucces);
            MontantSaisi = string.Empty;
        }
        catch (InvariantException ex)
        {
            SignalerErreur(ex.Message);
        }
        catch (Exception ex)
        {
            SignalerErreur($"Erreur lors de l'encaissement : {ex.Message}");
        }
    }

    [RelayCommand]
    public void ImprimerDernierRecu()
    {
        if (!ARecuDisponible)
        {
            SignalerErreur("Aucun reçu n'est encore disponible. Encaissez d'abord.");
            return;
        }

        if (!OuvrirFichier(CheminDernierRecu!))
            SignalerErreur("Impossible d'ouvrir le reçu. Utilisez « Télécharger le reçu ».");
    }

    [RelayCommand]
    public void TelechargerDernierRecu()
    {
        if (!ARecuDisponible)
        {
            SignalerErreur("Aucun reçu n'est encore disponible. Encaissez d'abord.");
            return;
        }

        try
        {
            var source = CheminDernierRecu!;
            var dossier = DossierTelechargements();
            Directory.CreateDirectory(dossier);
            var destination = Path.Combine(dossier, Path.GetFileName(source));
            File.Copy(source, destination, overwrite: true);
            CheminDernierRecu = destination;
            SignalerSucces($"Reçu enregistré : {destination}");
            OuvrirFichier(destination);
        }
        catch (Exception ex)
        {
            SignalerErreur($"Impossible d'enregistrer le reçu : {ex.Message}");
        }
    }

    [RelayCommand]
    public void ImprimerRecuPiece(EcritureCaisseItem? piece)
    {
        if (piece is null)
            return;

        var ecriture = new EcritureCaisse(
            piece.Id,
            piece.NumeroPiece,
            piece.Type == "Encaissement" ? TypeEcriture.Encaissement : TypeEcriture.ContrePassation,
            piece.Montant,
            piece.InscriptionId,
            piece.ModeReglement,
            piece.NomPayeur,
            piece.DateOperation,
            piece.Motif,
            piece.CreePar);

        try
        {
            if (_impressionService is not null)
            {
                _impressionService.ImprimerRecu(ecriture);
                CheminDernierRecu = _impressionService.DernierFichierGenere ?? CheminRecuAttendu(piece.NumeroPiece);
            }
            else
            {
                CheminDernierRecu = CheminRecuAttendu(piece.NumeroPiece);
            }

            DernierNumeroRecu = piece.NumeroPiece;
            if (ARecuDisponible && OuvrirFichier(CheminDernierRecu!))
                SignalerSucces($"Reçu n° {piece.NumeroPiece} ouvert.");
            else
                SignalerErreur("Le reçu n'a pas pu être ouvert.");
        }
        catch (Exception ex)
        {
            SignalerErreur($"Impossible d'ouvrir le reçu : {ex.Message}");
        }
    }

    private static string CheminRecuAttendu(string numeroPiece)
    {
        var dossier = Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
            "NsandaGest",
            "Recus");
        return Path.Combine(dossier, $"recu_{numeroPiece.Replace('/', '_')}.pdf");
    }

    private static string DossierTelechargements()
    {
        var home = Environment.GetFolderPath(Environment.SpecialFolder.UserProfile);
        var downloads = Path.Combine(home, "Downloads");
        if (Directory.Exists(downloads))
            return downloads;
        var bureau = Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);
        return string.IsNullOrWhiteSpace(bureau) ? home : bureau;
    }

    private static bool OuvrirFichier(string chemin)
    {
        try
        {
            Process.Start(new ProcessStartInfo
            {
                FileName = chemin,
                UseShellExecute = true
            });
            return true;
        }
        catch
        {
            return false;
        }
    }

    [RelayCommand]
    public void ActualiserJournalDuJour()
    {
        PiecesDuJour.Clear();
        try
        {
            var etat = _caisseService.ObtenirEtatDuJour();
            DateJournalAffichee = DateTime.Now.ToString("dd/MM/yyyy");
            TotalGeneralJour = etat.TotalGeneral;
            TotalGeneralJourFormate = $"{etat.TotalGeneral:#,##0} FCFA".Replace(',', ' ');
            TotalEspecesJourFormate = $"{etat.TotalEspeces:#,##0} FCFA".Replace(',', ' ');
            TotalMobileJourFormate = $"{etat.TotalMobileMoney:#,##0} FCFA".Replace(',', ' ');

            foreach (var e in etat.Ecritures)
            {
                var modeLibelle = e.ModeReglement switch
                {
                    "MOBILE_MONEY" => "Mobile Money",
                    "CHEQUE" => LangueUi.EstAnglais ? "Cheque" : "Chèque",
                    _ => LangueUi.EstAnglais ? "Cash" : "Espèces"
                };

                var typeLibelle = e.Type == TypeEcriture.Encaissement
                    ? (LangueUi.EstAnglais ? "Collection" : "Encaissement")
                    : (LangueUi.EstAnglais ? "Reversal" : "Contre-passation");

                var estAnnulable = e.Type == TypeEcriture.Encaissement;

                PiecesDuJour.Add(new EcritureCaisseItem(
                    e.Id,
                    e.NumeroPiece,
                    typeLibelle,
                    e.Montant,
                    $"{e.Montant:#,##0} FCFA".Replace(',', ' '),
                    e.InscriptionId,
                    e.ModeReglement,
                    modeLibelle,
                    e.NomPayeur,
                    e.DateOperation,
                    e.Motif,
                    e.CreePar,
                    estAnnulable));
            }
        }
        catch { }
    }

    [RelayCommand]
    public void OuvrirContrePassation(EcritureCaisseItem piece)
    {
        if (piece == null || !piece.EstAnnulable) return;

        EffacerStatut();
        PieceSelectionneePourCp = piece;
        MotifContrePassation = string.Empty;
        IdentifiantSecondAgent = string.Empty;
        MotDePasseSecondAgent = string.Empty;
        EstVoletContrePassationVisible = true;
    }

    [RelayCommand]
    public void FermerContrePassation()
    {
        PieceSelectionneePourCp = null;
        EstVoletContrePassationVisible = false;
        MotifContrePassation = string.Empty;
        IdentifiantSecondAgent = string.Empty;
        MotDePasseSecondAgent = string.Empty;
    }

    [RelayCommand]
    public void ValiderContrePassation()
    {
        EffacerStatut();

        if (PieceSelectionneePourCp == null)
        {
            SignalerErreur("Aucune pièce n'est sélectionnée.");
            return;
        }

        if (string.IsNullOrWhiteSpace(MotifContrePassation))
        {
            SignalerErreur("Le motif de la contre-passation est obligatoire.");
            return;
        }

        if (string.IsNullOrWhiteSpace(IdentifiantSecondAgent) || string.IsNullOrWhiteSpace(MotDePasseSecondAgent))
        {
            SignalerErreur("L'identifiant et le mot de passe d'un second agent sont obligatoires pour valider l'opération.");
            return;
        }

        SessionUtilisateur sessionSecondAgent;
        try
        {
            sessionSecondAgent = _authService.Connecter(IdentifiantSecondAgent.Trim(), MotDePasseSecondAgent);
        }
        catch
        {
            SignalerErreur("Échec d'authentification du second agent. Vérifiez l'identifiant et le mot de passe.");
            return;
        }

        if (sessionSecondAgent.Utilisateur.Id == PieceSelectionneePourCp.CreePar)
        {
            SignalerErreur("L'agent ayant réalisé l'encaissement ne peut pas contre-passer seul. L'intervention d'un second agent est obligatoire.");
            return;
        }

        try
        {
            var cp = _caisseService.ContrePasser(
                PieceSelectionneePourCp.Id,
                MotifContrePassation,
                sessionSecondAgent);

            SignalerSucces($"Contre-passation enregistrée avec succès (Pièce n° {cp.NumeroPiece}). Le reçu d'origine {PieceSelectionneePourCp.NumeroPiece} est annulé.");

            if (EleveSelectionne != null && EleveSelectionne.InscriptionId == PieceSelectionneePourCp.InscriptionId)
            {
                ActualiserEcheancierEleve(EleveSelectionne.InscriptionId);
            }

            ActualiserJournalDuJour();
            ActualiserImpayes();
            FermerContrePassation();
        }
        catch (InvariantException ex)
        {
            SignalerErreur(ex.Message);
        }
        catch (Exception ex)
        {
            SignalerErreur($"Erreur lors de la contre-passation : {ex.Message}");
        }
    }

    [RelayCommand]
    public void ActualiserImpayes()
    {
        ListeImpayes.Clear();
        try
        {
            var classeId = string.IsNullOrWhiteSpace(FiltreClasseImpayes?.Id) ? null : FiltreClasseImpayes.Id;
            var impayes = _caisseService.Impayes(classeId);
            if (string.IsNullOrEmpty(classeId))
            {
                var visibles = ObtenirClassesVisiblesIds();
                if (visibles is not null)
                {
                    impayes = impayes.Where(e => visibles.Contains(e.ClasseId)).ToList();
                }
            }

            foreach (var r in impayes)
            {
                var soldeFormate = $"{r.Solde:#,##0} FCFA".Replace(',', ' ');

                ListeImpayes.Add(new EleveInscritItem(
                    r.InscriptionId,
                    r.EleveId,
                    r.Matricule,
                    r.Nom,
                    r.Prenoms,
                    r.Sexe,
                    r.Sexe == "F" ? "Fille" : "Garçon",
                    r.DateNaissance,
                    r.DateNaissance ?? string.Empty,
                    r.TuteurNom,
                    r.TuteurTelephone,
                    r.ClasseId,
                    r.ClasseLibelle,
                    r.TypeInscription,
                    r.TypeInscription,
                    r.DateInscription,
                    r.TotalDu,
                    r.TotalRegle,
                    r.Solde,
                    soldeFormate));
            }
        }
        catch { }
    }

    [RelayCommand]
    public void SelectionnerDepuisImpayes(EleveInscritItem eleve)
    {
        if (eleve == null) return;
        SelectionnerEleve(eleve);
        OngletSelectionneIndex = 0; // Basculer automatiquement vers l'encaissement
    }

    partial void OnFiltreClasseImpayesChanged(ClasseOptionItem? value)
    {
        ActualiserImpayes();
    }

    private void EffacerStatut()
    {
        AStatut = false;
        EstSucces = false;
        EstEchec = false;
        MessageStatut = string.Empty;
    }

    private void SignalerSucces(string message)
    {
        MessageStatut = message;
        EstSucces = true;
        EstEchec = false;
        AStatut = true;
    }

    private void SignalerErreur(string message)
    {
        MessageStatut = message;
        EstSucces = false;
        EstEchec = true;
        AStatut = true;
    }
}
