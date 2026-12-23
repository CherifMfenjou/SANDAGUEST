using System.Collections.ObjectModel;
using System.Globalization;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Langue;
using NsandaGest.Core.Services;
using NsandaGest.Data;

namespace NsandaGest.App.ViewModels;

public sealed record ClasseOptionItem(string Id, string Libelle, string Cycle = "", string SousSysteme = "");

public sealed record EleveInscritItem(
    string InscriptionId,
    string EleveId,
    string Matricule,
    string Nom,
    string Prenoms,
    string Sexe,
    string SexeLibelle,
    string? DateNaissance,
    string DateNaissanceAffichee,
    string TuteurNom,
    string TuteurTelephone,
    string ClasseId,
    string ClasseLibelle,
    string TypeInscription,
    string TypeInscriptionLibelle,
    string DateInscription,
    int TotalDu,
    int TotalRegle,
    int Solde,
    string SoldeFormate,
    string? MatriculeMinistere = null,
    string? PhotoChemin = null) : System.ComponentModel.INotifyPropertyChanged
{
    public string NomComplet => string.IsNullOrWhiteSpace(Prenoms) ? Nom : $"{Nom} {Prenoms}";

    public event System.ComponentModel.PropertyChangedEventHandler? PropertyChanged;

    private bool _estSelectionne;
    public bool EstSelectionne
    {
        get => _estSelectionne;
        set
        {
            if (_estSelectionne == value) return;
            _estSelectionne = value;
            PropertyChanged?.Invoke(this, new System.ComponentModel.PropertyChangedEventArgs(nameof(EstSelectionne)));
        }
    }
}

public partial class ScolariteViewModel : ViewModelBase
{
    private readonly IScolariteService _scolariteService;

    public Func<Task<string?>>? DialogueSelectionFichier { get; set; }
    public Func<Task<string?>>? DialogueSelectionPhoto { get; set; }

    // Recherche et filtre
    [ObservableProperty]
    private string _texteRecherche = string.Empty;

    [ObservableProperty]
    private ClasseOptionItem? _filtreClasse;

    public ObservableCollection<ClasseOptionItem> ClassesFiltre { get; } = new();
    public ObservableCollection<ClasseOptionItem> ClassesDisponibles { get; } = new();
    public ObservableCollection<ClasseOptionItem> CyclesFiltre { get; } = new();
    public ObservableCollection<ClasseOptionItem> SousSystemesFiltre { get; } = new();
    public bool AfficherFiltreSousSysteme => ContexteSession.Courant is null;
    public bool AfficherFiltreCycle =>
        ContexteSession.Courant is null || ContexteSession.Courant.EstPrimaire;

    [ObservableProperty]
    private ClasseOptionItem? _filtreCycle;

    [ObservableProperty]
    private ClasseOptionItem? _filtreSousSysteme;

    private IReadOnlyList<ClasseInfo> _toutesClasses = Array.Empty<ClasseInfo>();
    public ObservableCollection<string> TypesInscriptionDisponibles { get; } = new();
    public ObservableCollection<string> SexesDisponibles { get; } = new();

    // Liste des élèves
    public ObservableCollection<EleveInscritItem> Eleves { get; } = new();

    [ObservableProperty]
    private EleveInscritItem? _eleveSelectionne;

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(ResumeListe))]
    private bool _aucunEleve = true;

    public string ResumeListe => LangueUi.EstAnglais
        ? (Eleves.Count <= 1 ? $"{Eleves.Count} file shown" : $"{Eleves.Count} files shown")
        : (Eleves.Count <= 1 ? $"{Eleves.Count} dossier affiché" : $"{Eleves.Count} dossiers affichés");

    public string BadgeInscrits => LangueUi.EstAnglais
        ? $"{Eleves.Count} enrolled"
        : $"{Eleves.Count} inscrit(s)";

    public string MatriculeFiche => EleveSelectionne is null
        ? string.Empty
        : LangueUi.EstAnglais
            ? $"Reg. no.: {EleveSelectionne.Matricule}"
            : $"Matricule : {EleveSelectionne.Matricule}";

    [ObservableProperty]
    private bool _estModeFiche;

    // Champs Formulaire (Nouvel élève / Fiche)
    [ObservableProperty]
    private string _formulaireNom = string.Empty;

    [ObservableProperty]
    private string _formulairePrenoms = string.Empty;

    [ObservableProperty]
    private string _formulaireSexe = "Garçon";

    [ObservableProperty]
    private string _formulaireDateNaissance = string.Empty;

    public DateTime DateNaissanceMin => DateTime.Today.AddYears(-20);
    public DateTime DateNaissanceMax => DateTime.Today.AddYears(-2);
    public DateTime DateNaissanceCalendrier => DateTime.Today.AddYears(-8);

    [ObservableProperty]
    private string _formulaireTuteurNom = string.Empty;

    [ObservableProperty]
    private string _formulaireTuteurTelephone = string.Empty;

    [ObservableProperty]
    private ClasseOptionItem? _formulaireClasse;

    [ObservableProperty]
    private string _formulaireTypeInscription = "Nouveau";

    [ObservableProperty]
    private string _formulaireMatriculeMinistere = string.Empty;

    [ObservableProperty]
    private string? _formulairePhotoChemin;

    public string FormulairePhotoLibelle => string.IsNullOrWhiteSpace(FormulairePhotoChemin)
        ? LangueUi.T("scol.sans.photo")
        : Path.GetFileName(FormulairePhotoChemin);

    // Mutation de classe
    [ObservableProperty]
    private ClasseOptionItem? _mutationNouvelleClasse;

    [ObservableProperty]
    private string _messageConfirmationMutation = string.Empty;

    // Messages de statut et import
    [ObservableProperty]
    private string _messageStatut = string.Empty;

    [ObservableProperty]
    private bool _estSucces;

    [ObservableProperty]
    private bool _estEchec;

    [ObservableProperty]
    private bool _aStatut;

    public ObservableCollection<string> RapportErreursImport { get; } = new();

    [ObservableProperty]
    private bool _aRapportErreurs;

    public ScolariteViewModel(IScolariteService scolariteService)
    {
        _scolariteService = scolariteService;
    }

    public void Charger()
    {
        EffacerStatut();
        RemplirListesSaisie();
        ChargerClasses();
        Rechercher();
        InitialiserNouveauFormulaire();
        OnPropertyChanged(nameof(AfficherFiltreSousSysteme));
        OnPropertyChanged(nameof(AfficherFiltreCycle));
        OnPropertyChanged(nameof(ResumeListe));
    }

    private void RemplirListesSaisie()
    {
        SexesDisponibles.Clear();
        SexesDisponibles.Add(LangueUi.T("scol.garcon"));
        SexesDisponibles.Add(LangueUi.T("scol.fille"));
        TypesInscriptionDisponibles.Clear();
        TypesInscriptionDisponibles.Add(LangueUi.T("scol.type.nouveau"));
        TypesInscriptionDisponibles.Add(LangueUi.T("scol.type.reinsc"));
        TypesInscriptionDisponibles.Add(LangueUi.T("scol.type.redoub"));
    }

    private void ChargerClasses()
    {
        try { _toutesClasses = _scolariteService.ListerClasses().Where(ContexteSession.ClasseVisible).ToList(); }
        catch { _toutesClasses = Array.Empty<ClasseInfo>(); }

        CyclesFiltre.Clear();
        SousSystemesFiltre.Clear();
        var tousCycles = new ClasseOptionItem(string.Empty, LangueUi.T("scol.tous.cycles"));
        CyclesFiltre.Add(tousCycles);
        var cyclesVisibles = ContexteSession.Courant?.EstPrimaire == true
            ? new[] { CycleScolaire.Maternelle, CycleScolaire.Primaire }
            : ContexteSession.Courant?.EstSecondaire == true
                ? new[] { CycleScolaire.College }
                : CycleScolaire.Tous.ToArray();
        foreach (var cycle in cyclesVisibles)
            CyclesFiltre.Add(new ClasseOptionItem(cycle, CycleScolaire.Libelle(cycle, LangueUi.Code)));
        FiltreCycle = tousCycles;
        FiltreSousSysteme = new ClasseOptionItem(
            ContexteSession.Courant?.SousSysteme ?? string.Empty,
            SousSystemeScolaire.Libelle(ContexteSession.Courant?.SousSysteme ?? string.Empty, LangueUi.Code));
        ReconstruireListesClasses();
    }

    private void ReconstruireListesClasses()
    {
        ClassesFiltre.Clear();
        ClassesDisponibles.Clear();

        var optionToutes = new ClasseOptionItem(string.Empty, LangueUi.T("scol.toutes"));
        ClassesFiltre.Add(optionToutes);

        foreach (var c in _toutesClasses)
        {
            if (!string.IsNullOrEmpty(FiltreCycle?.Id) && c.Cycle != FiltreCycle.Id) continue;
            if (!string.IsNullOrEmpty(FiltreSousSysteme?.Id) && c.SousSysteme != FiltreSousSysteme.Id) continue;
            var item = new ClasseOptionItem(c.Id, c.Libelle, c.Cycle, c.SousSysteme);
            ClassesFiltre.Add(item);
            ClassesDisponibles.Add(item);
        }

        FiltreClasse = optionToutes;
        if (ClassesDisponibles.Count > 0)
        {
            FormulaireClasse = ClassesDisponibles[0];
            MutationNouvelleClasse = ClassesDisponibles[0];
        }
    }

    partial void OnTexteRechercheChanged(string value) => Rechercher();

    partial void OnFiltreClasseChanged(ClasseOptionItem? value) => Rechercher();

    partial void OnFiltreCycleChanged(ClasseOptionItem? value)
    {
        ReconstruireListesClasses();
        Rechercher();
    }

    partial void OnFiltreSousSystemeChanged(ClasseOptionItem? value)
    {
        ReconstruireListesClasses();
        Rechercher();
    }

    partial void OnFormulaireTuteurTelephoneChanged(string value)
    {
        var propre = SaisieNombres.Entier(value);
        if (propre != value)
            FormulaireTuteurTelephone = propre;
    }

    private static bool DateNaissanceAcceptable(string? texte, out string message)
    {
        message = string.Empty;
        if (string.IsNullOrWhiteSpace(texte))
            return true;

        if (!DateTime.TryParseExact(texte.Trim(), new[] { "dd/MM/yyyy", "yyyy-MM-dd" },
                System.Globalization.CultureInfo.GetCultureInfo("fr-FR"),
                System.Globalization.DateTimeStyles.None, out var date)
            && !DateTime.TryParse(texte, out date))
        {
            message = LangueUi.EstAnglais ? "The date of birth is not valid." : "La date de naissance n'est pas valide.";
            return false;
        }

        var max = DateTime.Today.AddYears(-2);
        var min = DateTime.Today.AddYears(-20);
        if (date > max)
        {
            message = LangueUi.EstAnglais
                ? "A pupil cannot have been born less than 2 years ago (nursery)."
                : "Un élève ne peut pas être né il y a moins de 2 ans (maternelle).";
            return false;
        }

        if (date < min)
        {
            message = LangueUi.EstAnglais
                ? "The date of birth is too old for a pupil enrolled here."
                : "La date de naissance est trop ancienne pour un élève scolarisé ici.";
            return false;
        }

        return true;
    }

    [RelayCommand]
    public void Rechercher()
    {
        Eleves.Clear();
        try
        {
            var classeId = string.IsNullOrWhiteSpace(FiltreClasse?.Id) ? null : FiltreClasse.Id;
            var resultats = _scolariteService.Rechercher(TexteRecherche, classeId).AsEnumerable();
            if (string.IsNullOrEmpty(classeId))
            {
                if (ContexteSession.Courant is not null)
                {
                    var ids = _toutesClasses.Select(c => c.Id).ToHashSet();
                    resultats = resultats.Where(e => ids.Contains(e.ClasseId));
                }
                else if (!string.IsNullOrEmpty(FiltreCycle?.Id) || !string.IsNullOrEmpty(FiltreSousSysteme?.Id))
                {
                    var ids = _toutesClasses
                        .Where(c => (string.IsNullOrEmpty(FiltreCycle?.Id) || c.Cycle == FiltreCycle.Id)
                                 && (string.IsNullOrEmpty(FiltreSousSysteme?.Id) || c.SousSysteme == FiltreSousSysteme.Id))
                        .Select(c => c.Id)
                        .ToHashSet();
                    resultats = resultats.Where(e => ids.Contains(e.ClasseId));
                }
            }

            foreach (var r in resultats)
            {
                var typeLibelle = r.TypeInscription switch
                {
                    "NOUVEAU" => LangueUi.T("scol.type.nouveau"),
                    "REINSCRIPTION" => LangueUi.T("scol.type.reinsc"),
                    "REDOUBLANT" => LangueUi.T("scol.type.redoub"),
                    _ => r.TypeInscription
                };

                var dobAffichee = string.Empty;
                if (!string.IsNullOrWhiteSpace(r.DateNaissance) &&
                    DateTime.TryParse(r.DateNaissance, out var dt))
                {
                    dobAffichee = dt.ToString("dd/MM/yyyy");
                }
                else
                {
                    dobAffichee = r.DateNaissance ?? string.Empty;
                }

                var soldeFormate = $"{r.Solde:#,##0} FCFA".Replace(',', ' ');

                Eleves.Add(new EleveInscritItem(
                    r.InscriptionId,
                    r.EleveId,
                    r.Matricule,
                    r.Nom,
                    r.Prenoms,
                    r.Sexe,
                    r.Sexe == "F" ? LangueUi.T("scol.fille") : LangueUi.T("scol.garcon"),
                    r.DateNaissance,
                    dobAffichee,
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
                    soldeFormate,
                    r.MatriculeMinistere,
                    r.PhotoChemin));
            }
        }
        catch (Exception ex)
        {
            SignalerErreur(ex.Message);
        }

        AucunEleve = Eleves.Count == 0;
        OnPropertyChanged(nameof(ResumeListe));
        OnPropertyChanged(nameof(BadgeInscrits));
        OnPropertyChanged(nameof(MatriculeFiche));
        MarquerSelection(EleveSelectionne?.InscriptionId);
    }

    [RelayCommand]
    public void ReinitialiserRecherche()
    {
        TexteRecherche = string.Empty;
        if (ClassesFiltre.Count > 0)
        {
            FiltreClasse = ClassesFiltre[0];
        }
        Rechercher();
    }

    [RelayCommand]
    public void AfficherNouveau()
    {
        InitialiserNouveauFormulaire();
    }

    private void InitialiserNouveauFormulaire()
    {
        EstModeFiche = false;
        EleveSelectionne = null;
        MarquerSelection(null);
        MessageConfirmationMutation = string.Empty;

        FormulaireNom = string.Empty;
        FormulairePrenoms = string.Empty;
        FormulaireSexe = LangueUi.T("scol.garcon");
        FormulaireDateNaissance = string.Empty;
        FormulaireTuteurNom = string.Empty;
        FormulaireTuteurTelephone = string.Empty;
        FormulaireTypeInscription = LangueUi.T("scol.type.nouveau");
        FormulaireMatriculeMinistere = string.Empty;
        FormulairePhotoChemin = null;
        OnPropertyChanged(nameof(FormulairePhotoLibelle));

        if (ClassesDisponibles.Count > 0 && FormulaireClasse == null)
        {
            FormulaireClasse = ClassesDisponibles[0];
        }
    }

    [RelayCommand]
    public void SelectionnerEleve(EleveInscritItem eleve)
    {
        ChargerFicheEleve(eleve, effacerStatut: true);
    }

    private void ChargerFicheEleve(EleveInscritItem eleve, bool effacerStatut)
    {
        if (eleve == null) return;

        if (effacerStatut)
        {
            EffacerStatut();
            MessageConfirmationMutation = string.Empty;
        }

        EleveSelectionne = eleve;
        EstModeFiche = true;
        MarquerSelection(eleve.InscriptionId);
        OnPropertyChanged(nameof(MatriculeFiche));

        FormulaireNom = eleve.Nom;
        FormulairePrenoms = eleve.Prenoms;
        FormulaireSexe = eleve.Sexe == "F" ? LangueUi.T("scol.fille") : LangueUi.T("scol.garcon");
        FormulaireDateNaissance = eleve.DateNaissanceAffichee;
        FormulaireTuteurNom = eleve.TuteurNom;
        FormulaireTuteurTelephone = eleve.TuteurTelephone;
        FormulaireTypeInscription = eleve.TypeInscriptionLibelle;
        FormulaireMatriculeMinistere = eleve.MatriculeMinistere ?? string.Empty;
        FormulairePhotoChemin = eleve.PhotoChemin;
        OnPropertyChanged(nameof(FormulairePhotoLibelle));

        FormulaireClasse = ClassesDisponibles.FirstOrDefault(c => c.Id == eleve.ClasseId) ?? ClassesDisponibles.FirstOrDefault();
        MutationNouvelleClasse = ClassesDisponibles.FirstOrDefault(c => c.Id != eleve.ClasseId) ?? FormulaireClasse;
    }

    private void MarquerSelection(string? inscriptionId)
    {
        foreach (var ligne in Eleves)
            ligne.EstSelectionne = inscriptionId is not null && ligne.InscriptionId == inscriptionId;
    }

    private bool FormulaireValide()
    {
        if (string.IsNullOrWhiteSpace(FormulaireNom))
        {
            SignalerErreur(LangueUi.EstAnglais ? "Please enter the pupil's surname." : "Veuillez renseigner le nom de l'élève.");
            return false;
        }

        if (string.IsNullOrWhiteSpace(FormulairePrenoms))
        {
            SignalerErreur(LangueUi.EstAnglais ? "Please enter the pupil's given names." : "Veuillez renseigner le prénom de l'élève.");
            return false;
        }

        if (string.IsNullOrWhiteSpace(FormulaireTuteurNom))
        {
            SignalerErreur(LangueUi.EstAnglais ? "Please enter the guardian's name." : "Veuillez renseigner le nom du tuteur.");
            return false;
        }

        if (string.IsNullOrWhiteSpace(FormulaireTuteurTelephone))
        {
            SignalerErreur(LangueUi.EstAnglais ? "Please enter the guardian's phone number." : "Veuillez renseigner le téléphone du tuteur.");
            return false;
        }

        if (!DateNaissanceAcceptable(FormulaireDateNaissance, out var messageDate))
        {
            SignalerErreur(messageDate);
            return false;
        }

        if (FormulaireClasse == null || string.IsNullOrWhiteSpace(FormulaireClasse.Id))
        {
            SignalerErreur(LangueUi.EstAnglais ? "Please select a class." : "Veuillez sélectionner une classe.");
            return false;
        }

        return true;
    }

    [RelayCommand]
    public void Inscrire()
    {
        EffacerStatut();
        if (!FormulaireValide()) return;

        var sexeCode = EncoderSexe(FormulaireSexe);
        var typeCode = EncoderType(FormulaireTypeInscription);

        var nouvelEleve = new Eleve(
            string.Empty,
            string.Empty,
            FormulaireNom.Trim(),
            FormulairePrenoms.Trim(),
            sexeCode,
            FormulaireDateNaissance.Trim(),
            FormulaireTuteurNom.Trim(),
            FormulaireTuteurTelephone.Trim(),
            string.IsNullOrWhiteSpace(FormulaireMatriculeMinistere) ? null : FormulaireMatriculeMinistere.Trim(),
            FormulairePhotoChemin);

        try
        {
            var persiste = _scolariteService.Inscrire(nouvelEleve, FormulaireClasse!.Id, typeCode, 0);
            var photo = PhotosEleves.Copier(FormulairePhotoChemin, persiste.Id);
            if (photo is not null || !string.IsNullOrWhiteSpace(FormulaireMatriculeMinistere))
            {
                _scolariteService.MettreAJourPhotoEtMatriculeMinistere(
                    persiste.Id,
                    string.IsNullOrWhiteSpace(FormulaireMatriculeMinistere) ? null : FormulaireMatriculeMinistere.Trim(),
                    photo ?? FormulairePhotoChemin);
            }
            SignalerSucces(LangueUi.EstAnglais
                ? $"Pupil enrolled. Registration number: {persiste.Matricule}."
                : $"Élève inscrit avec succès. Matricule attribué : {persiste.Matricule}.");

            Rechercher();
            InitialiserNouveauFormulaire();
        }
        catch (InvariantException ex)
        {
            SignalerErreur(ex.Message);
        }
        catch (Exception ex)
        {
            SignalerErreur($"Erreur lors de l'inscription : {ex.Message}");
        }
    }

    [RelayCommand]
    public void ChangerClasse()
    {
        EffacerStatut();

        if (EleveSelectionne == null)
        {
            SignalerErreur("Aucun élève n'est sélectionné.");
            return;
        }

        if (MutationNouvelleClasse == null)
        {
            SignalerErreur("Veuillez choisir une nouvelle classe.");
            return;
        }

        if (MutationNouvelleClasse.Id == EleveSelectionne.ClasseId)
        {
            SignalerErreur("L'élève est déjà dans cette classe.");
            return;
        }

        try
        {
            var nomEleve = $"{EleveSelectionne.Nom} {EleveSelectionne.Prenoms}";
            var ancienneClasse = EleveSelectionne.ClasseLibelle;
            var nouvelleClasse = MutationNouvelleClasse.Libelle;

            _scolariteService.MuterClasse(EleveSelectionne.InscriptionId, MutationNouvelleClasse.Id);

            SignalerSucces($"Changement de classe effectué : {nomEleve} est passé de {ancienneClasse} à {nouvelleClasse}. Son matricule ({EleveSelectionne.Matricule}) reste inchangé.");
            MessageConfirmationMutation = $"Mutation confirmée en {nouvelleClasse}.";

            Rechercher();

            var ficheActualisee = Eleves.FirstOrDefault(e => e.InscriptionId == EleveSelectionne.InscriptionId);
            if (ficheActualisee != null)
            {
                ChargerFicheEleve(ficheActualisee, effacerStatut: false);
            }
        }
        catch (InvariantException ex)
        {
            SignalerErreur(ex.Message);
        }
        catch (Exception ex)
        {
            SignalerErreur($"Erreur lors de la mutation : {ex.Message}");
        }
    }

    [RelayCommand]
    public async Task ImporterFichierCsvAsync()
    {
        EffacerStatut();

        if (DialogueSelectionFichier == null)
        {
            SignalerErreur("Le sélecteur de fichier n'est pas disponible.");
            return;
        }

        string? cheminFichier = null;
        try
        {
            cheminFichier = await DialogueSelectionFichier();
        }
        catch (Exception ex)
        {
            SignalerErreur($"Impossible d'ouvrir le fichier : {ex.Message}");
            return;
        }

        if (string.IsNullOrWhiteSpace(cheminFichier))
        {
            return; // Annulé par l'utilisateur
        }

        try
        {
            var (importes, erreurs) = _scolariteService.ImporterElevesCsv(cheminFichier);

            if (erreurs.Count > 0)
            {
                RapportErreursImport.Clear();
                foreach (var err in erreurs)
                {
                    RapportErreursImport.Add(err);
                }
                ARapportErreurs = true;
                SignalerErreur($"L'importation a été refusée ({erreurs.Count} anomalie(s) détectée(s)). Aucun élève n'a été enregistré.");
            }
            else
            {
                SignalerSucces($"{importes} élève(s) inscrit(s) avec succès depuis le fichier.");
                Rechercher();
            }
        }
        catch (Exception ex)
        {
            SignalerErreur($"Erreur lors de la lecture du fichier : {ex.Message}");
        }
    }

    [RelayCommand]
    public async Task ChoisirPhoto()
    {
        if (DialogueSelectionPhoto is null) return;
        var chemin = await DialogueSelectionPhoto();
        if (string.IsNullOrWhiteSpace(chemin)) return;
        FormulairePhotoChemin = chemin;
        OnPropertyChanged(nameof(FormulairePhotoLibelle));
        if (EstModeFiche && EleveSelectionne is not null)
        {
            var copie = PhotosEleves.Copier(chemin, EleveSelectionne.EleveId) ?? chemin;
            FormulairePhotoChemin = copie;
            _scolariteService.MettreAJourPhotoEtMatriculeMinistere(
                EleveSelectionne.EleveId,
                string.IsNullOrWhiteSpace(FormulaireMatriculeMinistere) ? null : FormulaireMatriculeMinistere.Trim(),
                copie);
            OnPropertyChanged(nameof(FormulairePhotoLibelle));
            SignalerSucces("Photo enregistrée. Elle figurera sur le bulletin et la carte.");
        }
    }

    [RelayCommand]
    public void EnregistrerDossier()
    {
        if (EleveSelectionne is null) return;
        EffacerStatut();
        if (!FormulaireValide()) return;

        var photo = PhotosEleves.Copier(FormulairePhotoChemin, EleveSelectionne.EleveId) ?? FormulairePhotoChemin;
        var identite = new Eleve(
            EleveSelectionne.EleveId,
            EleveSelectionne.Matricule,
            FormulaireNom.Trim(),
            FormulairePrenoms.Trim(),
            EncoderSexe(FormulaireSexe),
            FormulaireDateNaissance.Trim(),
            FormulaireTuteurNom.Trim(),
            FormulaireTuteurTelephone.Trim(),
            string.IsNullOrWhiteSpace(FormulaireMatriculeMinistere) ? null : FormulaireMatriculeMinistere.Trim(),
            photo);

        try
        {
            _scolariteService.ModifierDossier(EleveSelectionne.InscriptionId, identite, EncoderType(FormulaireTypeInscription));
            if (FormulaireClasse is not null && FormulaireClasse.Id != EleveSelectionne.ClasseId)
                _scolariteService.MuterClasse(EleveSelectionne.InscriptionId, FormulaireClasse.Id);

            SignalerSucces(LangueUi.T("scol.dossier.ok"));
            var inscriptionId = EleveSelectionne.InscriptionId;
            Rechercher();
            var fiche = Eleves.FirstOrDefault(e => e.InscriptionId == inscriptionId);
            if (fiche is not null)
                ChargerFicheEleve(fiche, effacerStatut: false);
        }
        catch (InvariantException ex)
        {
            SignalerErreur(ex.Message);
        }
        catch (Exception ex)
        {
            SignalerErreur(ex.Message);
        }
    }

    [RelayCommand]
    public void EnregistrerMatriculeMinistere() => EnregistrerDossier();

    [RelayCommand]
    public void FermerRapportErreurs()
    {
        RapportErreursImport.Clear();
        ARapportErreurs = false;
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

    private static string EncoderSexe(string libelle)
        => libelle is "Fille" or "Girl" or "F" ? "F" : "M";

    private static string EncoderType(string libelle) => libelle switch
    {
        "Réinscription" or "Re-enrolment" or "Reenrollment" => "REINSCRIPTION",
        "Redoublant" or "Repeater" => "REDOUBLANT",
        _ => "NOUVEAU"
    };
}
