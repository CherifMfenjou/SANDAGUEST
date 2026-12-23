using System.Collections.ObjectModel;
using System.Diagnostics;
using System.Globalization;
using System.Linq;
using System.Net;
using System.Net.NetworkInformation;
using System.Net.Sockets;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Langue;
using NsandaGest.Core.Services;
using NsandaGest.Data;

namespace NsandaGest.App.ViewModels;

public partial class LigneGrilleNoteItem : ObservableObject
{
    public string EleveId { get; }
    public string InscriptionId { get; }
    public string Matricule { get; }
    public string NomComplet { get; }

    [ObservableProperty]
    private string _noteInt = string.Empty;

    [ObservableProperty]
    private string _noteDev = string.Empty;

    [ObservableProperty]
    private string _noteSeq = string.Empty;

    [ObservableProperty]
    private bool _estLectureSeule;

    partial void OnNoteIntChanged(string value)
    {
        var propre = SaisieNombres.NoteOuAbsence(value);
        if (propre != value) NoteInt = propre;
    }

    partial void OnNoteDevChanged(string value)
    {
        var propre = SaisieNombres.NoteOuAbsence(value);
        if (propre != value) NoteDev = propre;
    }

    partial void OnNoteSeqChanged(string value)
    {
        var propre = SaisieNombres.NoteOuAbsence(value);
        if (propre != value) NoteSeq = propre;
    }

    public LigneGrilleNoteItem(
        string eleveId,
        string inscriptionId,
        string matricule,
        string nomComplet,
        string noteInt,
        string noteDev,
        string noteSeq,
        bool estLectureSeule)
    {
        EleveId = eleveId;
        InscriptionId = inscriptionId;
        Matricule = matricule;
        NomComplet = nomComplet;
        _noteInt = noteInt;
        _noteDev = noteDev;
        _noteSeq = noteSeq;
        _estLectureSeule = estLectureSeule;
    }
}

public partial class NotesViewModel : ViewModelBase
{
    private readonly IEvaluationService _evaluationService;
    private readonly IScolariteService _scolariteService;
    private readonly IImpressionService _impressionService;
    private readonly IPaieService? _paieService;
    private SessionUtilisateur _sessionCourante = null!;
    private bool _chargementEnCours;
    private readonly List<MatiereInfo> _toutesMatieres = new();
    private readonly List<AffectationInfo> _affectationsEnseignant = new();

    public Func<Task<string?>>? DialogueSelectionFichier { get; set; }
    public Func<string, Task<string?>>? DialogueSauvegardeFichier { get; set; }

    // Onglets / Volets
    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(EstOngletGrille))]
    [NotifyPropertyChangedFor(nameof(EstOngletBulletins))]
    [NotifyPropertyChangedFor(nameof(EstOngletModeA))]
    [NotifyPropertyChangedFor(nameof(EstOngletJournal))]
    private int _ongletIndex = 0; // 0 = Grille, 1 = Bulletins, 2 = Feuilles, 3 = Journal

    public bool EstOngletGrille => OngletIndex == 0;
    public bool EstOngletBulletins => OngletIndex == 1;
    public bool EstOngletModeA => OngletIndex == 2;
    public bool EstOngletJournal => OngletIndex == 3;

    [RelayCommand]
    public void AfficherGrille() => OngletIndex = 0;

    [RelayCommand]
    public void AfficherBulletins() => OngletIndex = 1;

    [RelayCommand]
    public void AfficherModeA() => OngletIndex = 2;

    [RelayCommand]
    public void AfficherJournal()
    {
        OngletIndex = 3;
        ChargerJournal();
    }

    public ObservableCollection<AuditNoteInfo> JournalAudit { get; } = new();

    // Sélecteurs
    public ObservableCollection<SequenceInfo> Sequences { get; } = new();
    public ObservableCollection<ClasseInfo> Classes { get; } = new();
    public ObservableCollection<MatiereInfo> Matieres { get; } = new();

    [ObservableProperty]
    private SequenceInfo? _sequenceSelectionnee;

    [ObservableProperty]
    private ClasseInfo? _classeSelectionnee;

    [ObservableProperty]
    private MatiereInfo? _matiereSelectionnee;

    // Grille
    public ObservableCollection<LigneGrilleNoteItem> LignesGrille { get; } = new();

    // Bulletins & Classement
    private readonly List<BulletinSynthese> _tousBulletins = new();
    public ObservableCollection<BulletinSynthese> BulletinsClasse { get; } = new();
    public ObservableCollection<string>         MentionsFiltre { get; } = new()
    {
        "Toutes", "Excellent", "Très Bien", "Bien", "Assez Bien", "Passable", "Insuffisant", "Non classé"
    };

    private void RemplirMentionsFiltre()
    {
        MentionsFiltre.Clear();
        if (EstAnglophone)
        {
            foreach (var m in new[] { "All", "A", "B", "C", "D", "E", "U", "Unranked" })
                MentionsFiltre.Add(m);
            FiltreMention = "All";
        }
        else
        {
            foreach (var m in new[] { "Toutes", "Excellent", "Très Bien", "Bien", "Assez Bien", "Passable", "Insuffisant", "Non classé" })
                MentionsFiltre.Add(m);
            FiltreMention = "Toutes";
        }
    }

    [ObservableProperty]
    private string _filtreClassement = string.Empty;

    [ObservableProperty]
    private string _filtreMention = "Toutes";

    [ObservableProperty]
    private string _resumeFiltreClassement = string.Empty;

    // Mode A (Rapport erreurs)
    public ObservableCollection<string> RapportErreursImport { get; } = new();

    [ObservableProperty]
    private bool _aRapportErreurs;

    // Statuts et permissions
    [ObservableProperty]
    private bool _estVerrouillee;

    [ObservableProperty]
    private bool _peutVerrouiller;

    [ObservableProperty]
    private bool _peutDeverrouiller;

    [ObservableProperty]
    private string _messageStatut = string.Empty;

    [ObservableProperty]
    private bool _estSucces;

    [ObservableProperty]
    private bool _estEchec;

    [ObservableProperty]
    private bool _aStatut;

    [ObservableProperty]
    private string _messageAvertissementVerrouillee = string.Empty;

    [ObservableProperty]
    private bool _peutVoirOngletsDirection = true;

    [ObservableProperty]
    private bool _estPorteeRestreinte;

    [ObservableProperty]
    private bool _aAucuneAffectation;

    [ObservableProperty]
    private string _messagePortee = string.Empty;

    public NotesViewModel(
        IEvaluationService evaluationService,
        IScolariteService scolariteService,
        IImpressionService impressionService,
        IPaieService? paieService = null)
    {
        _evaluationService = evaluationService;
        _scolariteService = scolariteService;
        _impressionService = impressionService;
        _paieService = paieService;
        LangueUi.Changee += NotifierTextes;
    }

    public bool EstAnglophone =>
        (ClasseSelectionnee?.SousSysteme ?? ContexteSession.Courant?.SousSysteme)
        == SousSystemeScolaire.Anglophone;
    public bool EstFrancophone => !EstAnglophone;

    public bool EstMaternelle => ClasseSelectionnee?.Cycle == CycleScolaire.Maternelle;
    public bool EstSecondaire => ClasseSelectionnee?.Cycle == CycleScolaire.College;

    public string THero => EstAnglophone ? "Marks and report cards" : "Notes et bulletins";
    public string TLead => EstAnglophone
        ? (ContexteSession.Courant?.EstPrimaire == true
            ? "Marks 0-20, three terms (MINEDUB). Term mark = CA 30% + Exam 70%. An empty cell is not a zero."
            : "Marks 0-20, three terms. Term mark = CA 30% + Exam 70%. Grades: A 16-20 · B 14 · C 12 · D 10 · E 8 · U below 8. An empty cell is not a zero.")
        : (ContexteSession.Courant?.EstPrimaire == true
            ? "Grille 0-20, évaluations MINEDUB. Une case vide n'est pas un zéro."
            : "Grille 0-20, six séquences MINESEC. Une case vide n'est pas un zéro.");
    public string TBadge => EstAnglophone ? "Grid" : "Grille";
    public string TEleves => EstAnglophone
        ? $"{LignesGrille.Count} pupil{(LignesGrille.Count == 1 ? "" : "s")}"
        : $"{LignesGrille.Count} élève{(LignesGrille.Count == 1 ? "" : "s")}";
    public string TVerrouillee => EstAnglophone ? "Term locked" : "Séquence verrouillée";
    public string TOuverte => EstAnglophone ? "Entry open" : "Saisie ouverte";
    public string TTabGrille => EstAnglophone ? "Grid" : "Grille";
    public string TTabBulletins => EstAnglophone ? "Report cards" : "Bulletins";
    public string TTabFeuilles => EstAnglophone ? "Sheets" : "Feuilles";
    public string TTabJournal => EstAnglophone ? "Log" : "Journal";
    public string TSequence => EstAnglophone ? "Term:" : "Séquence :";
    public string TClasse => EstAnglophone ? "Class:" : "Classe :";
    public string TMatiere => EstAnglophone ? "Subject:" : "Matière :";
    public string TEchelle => EstAnglophone
        ? "Marks (0 to 20, ABS or ABJ)  ·  CA 30% + Exam 70%"
        : "Notes (0 à 20, ABS ou ABJ)";
    public string TActualiser => EstAnglophone ? "Refresh" : "Actualiser";
    public string TEnregistrer => EstAnglophone ? "Save the grid" : "Enregistrer la grille";
    public string TMatricule => EstAnglophone ? "Reg. no." : "Matricule";
    public string TNom => EstAnglophone ? "Name" : "Nom & Prénoms";
    public string TInt => EstAnglophone ? "CA (30%)" : "Interrogation (INT)";
    public string TDev => EstAnglophone ? "Exam (70%)" : "Devoir (DEV)";
    public string TSeq => EstAnglophone ? "Exam (70%)" : "Séquentielle (SEQ)";
    public string TTotal => EstAnglophone
        ? $"Enrolled pupils: {LignesGrille.Count}"
        : $"Total élèves inscrits : {LignesGrille.Count}";
    public string TCalculTitre => EstAnglophone
        ? "Term mark (CA × 30% + Exam × 70%)"
        : "Calcul des moyennes (MINESEC, 6 séquences)";
    public string TCalculMatiere => EstAnglophone
        ? "Subject: (CA × 3 + Exam × 7) ÷ 10 when both are entered. An empty cell is not a zero: it is ignored."
        : "Matière : (interrogation × 1 + devoir × 2 + séquentielle × 2) ÷ somme des poids des notes saisies. Une case vide n'est pas un zéro : elle est ignorée.";
    public string TCalculMoy => EstAnglophone
        ? "Average: sum (subject total × coefficient) ÷ sum of coefficients of assessed subjects. Position: 1st, 2nd, 2nd, 2nd, 5th. No mark: unranked."
        : "Moyenne générale : somme (moyenne matière × coefficient) ÷ somme des coefficients des matières évaluées. Rang : 1, 2, 2, 2, 5. Sans note : non classé.";
    public string TCalculMentions => EstAnglophone
        ? "Grades: A ≥ 16 Excellent · B ≥ 14 Very Good · C ≥ 12 Good · D ≥ 10 Average · E ≥ 8 Below Average · U Fail."
        : "Mentions : ≥ 18 Excellent · ≥ 16 Très Bien · ≥ 14 Bien · ≥ 12 Assez Bien · ≥ 10 Passable · sinon Insuffisant.";
    public string TClassement => EstAnglophone ? "Class ranking" : "Classement de la classe";
    public string TCalculer => EstAnglophone ? "Compute the class" : "Calculer la classe";
    public string TEditerTous => EstAnglophone ? "Print all" : "Imprimer tous";
    public string TTelechargerTous => EstAnglophone ? "Download all" : "Télécharger tous";
    public string TRechercher => EstAnglophone ? "Search (reg. no. or name)" : "Rechercher (matricule ou nom)";
    public string TMention => EstAnglophone ? "Grade" : "Mention";
    public string TRang => EstAnglophone ? "Position" : "Rang";
    public string TMoyenne => EstAnglophone ? "Average" : "Moyenne";
    public string TAction => LangueUi.T("notes.action");
    public string TEditer => EstAnglophone ? "Print" : "Imprimer";
    public string TTelecharger => EstAnglophone ? "Download" : "Télécharger";
    public string TCarnet => EstAnglophone ? "Full booklet" : "Carnet complet";
    public string TCarnetAide => EstAnglophone
        ? "Open the official complete booklet (regulations, campus photo, competency grid/cards)"
        : "Ouvrir le carnet officiel complet (règlement intérieur, campus, grilles)";
    public string TCarnetsTous => EstAnglophone ? "All booklets" : "Tous les carnets";
    public string TCarnetsTousAide => EstAnglophone
        ? "Print official complete booklets for all pupils in class"
        : "Imprimer tous les carnets officiels complets de la classe";
    public string TTelechargerCarnetAide => EstAnglophone
        ? "Download official booklet as PDF"
        : "Télécharger le carnet officiel complet en PDF";
    public string TFormatMaternelleAide => EstAnglophone
        ? "Curriculum 2018 MINEDUB · Competency-based nursery evaluation (A = Acquired, ECA = In progress, NA = Not acquired) · 6 spreads booklet"
        : "Curriculum 2018 MINEDUB · Évaluation par compétences (A = Acquis, ECA = En cours, NA = Non acquis) · Carnet de suivi en 6 planches";
    public string TFormatSecondaireAide => EstAnglophone
        ? "Official CSPBN Secondary booklet · Bilingual regulations (FR/EN), pupil identification sheet, campus photo & report cards"
        : "Carnet officiel du secondaire CSPBN · Règlement intérieur bilingue (FR/EN), fiche de renseignements, photo campus et relevés";
    public string TFeuille => LangueUi.T("notes.feuille");
    public string TFeuilleAide => LangueUi.T("notes.feuille.aide");
    public string TExporter => LangueUi.T("notes.exporter");
    public string TImporter => LangueUi.T("notes.importer");
    public string TAnomalies => LangueUi.T("notes.anomalies");
    public string TFermer => LangueUi.T("notes.fermer");
    public string THotspot => LangueUi.T("notes.hotspot");
    public string THotspotAide => LangueUi.T("notes.hotspot.aide");
    public string THotspotOuvrir => LangueUi.T("notes.hotspot.ouvrir");
    public string TJournal => LangueUi.T("notes.journal");
    public string TQuand => LangueUi.T("notes.quand");
    public string TQui => LangueUi.T("notes.qui");
    public string TDetail => LangueUi.T("notes.detail");

    private void NotifierTextes()
    {
        OnPropertyChanged(nameof(EstAnglophone));
        OnPropertyChanged(nameof(EstFrancophone));
        OnPropertyChanged(nameof(THero));
        OnPropertyChanged(nameof(TLead));
        OnPropertyChanged(nameof(TBadge));
        OnPropertyChanged(nameof(TEleves));
        OnPropertyChanged(nameof(TVerrouillee));
        OnPropertyChanged(nameof(TOuverte));
        OnPropertyChanged(nameof(TTabGrille));
        OnPropertyChanged(nameof(TTabBulletins));
        OnPropertyChanged(nameof(TTabFeuilles));
        OnPropertyChanged(nameof(TTabJournal));
        OnPropertyChanged(nameof(TSequence));
        OnPropertyChanged(nameof(TClasse));
        OnPropertyChanged(nameof(TMatiere));
        OnPropertyChanged(nameof(TEchelle));
        OnPropertyChanged(nameof(TActualiser));
        OnPropertyChanged(nameof(TEnregistrer));
        OnPropertyChanged(nameof(TMatricule));
        OnPropertyChanged(nameof(TNom));
        OnPropertyChanged(nameof(TInt));
        OnPropertyChanged(nameof(TDev));
        OnPropertyChanged(nameof(TSeq));
        OnPropertyChanged(nameof(TTotal));
        OnPropertyChanged(nameof(TCalculTitre));
        OnPropertyChanged(nameof(TCalculMatiere));
        OnPropertyChanged(nameof(TCalculMoy));
        OnPropertyChanged(nameof(TCalculMentions));
        OnPropertyChanged(nameof(TClassement));
        OnPropertyChanged(nameof(TCalculer));
        OnPropertyChanged(nameof(TEditerTous));
        OnPropertyChanged(nameof(TTelechargerTous));
        OnPropertyChanged(nameof(TRechercher));
        OnPropertyChanged(nameof(TMention));
        OnPropertyChanged(nameof(TRang));
        OnPropertyChanged(nameof(TMoyenne));
        OnPropertyChanged(nameof(TAction));
        OnPropertyChanged(nameof(TEditer));
        OnPropertyChanged(nameof(TTelecharger));
        OnPropertyChanged(nameof(EstMaternelle));
        OnPropertyChanged(nameof(EstSecondaire));
        OnPropertyChanged(nameof(TCarnet));
        OnPropertyChanged(nameof(TCarnetAide));
        OnPropertyChanged(nameof(TCarnetsTous));
        OnPropertyChanged(nameof(TCarnetsTousAide));
        OnPropertyChanged(nameof(TTelechargerCarnetAide));
        OnPropertyChanged(nameof(TFormatMaternelleAide));
        OnPropertyChanged(nameof(TFormatSecondaireAide));
        OnPropertyChanged(nameof(TFeuille));
        OnPropertyChanged(nameof(TFeuilleAide));
        OnPropertyChanged(nameof(TExporter));
        OnPropertyChanged(nameof(TImporter));
        OnPropertyChanged(nameof(TAnomalies));
        OnPropertyChanged(nameof(TFermer));
        OnPropertyChanged(nameof(THotspot));
        OnPropertyChanged(nameof(THotspotAide));
        OnPropertyChanged(nameof(THotspotOuvrir));
        OnPropertyChanged(nameof(TJournal));
        OnPropertyChanged(nameof(TQuand));
        OnPropertyChanged(nameof(TQui));
        OnPropertyChanged(nameof(TDetail));

        var seqId = SequenceSelectionnee?.Id;
        var matId = MatiereSelectionnee?.Id;
        _chargementEnCours = true;
        var sequences = Sequences.ToList();
        Sequences.Clear();
        foreach (var s in sequences)
            Sequences.Add(s);
        SequenceSelectionnee = Sequences.FirstOrDefault(s => s.Id == seqId) ?? Sequences.FirstOrDefault();

        var matieres = Matieres.ToList();
        Matieres.Clear();
        foreach (var m in matieres)
            Matieres.Add(m);
        MatiereSelectionnee = Matieres.FirstOrDefault(m => m.Id == matId) ?? Matieres.FirstOrDefault();
        _chargementEnCours = false;
    }

    public void Charger(SessionUtilisateur session)
    {
        _sessionCourante = session;
        EffacerStatut();
        _chargementEnCours = true;

        PeutVerrouiller = session.Utilisateur.Role is Roles.Censeur or Roles.Principal or Roles.Promoteur
            or Roles.DirecteurPrimaire or Roles.DirecteurMaternelle;
        PeutDeverrouiller = session.Utilisateur.Role is Roles.Principal or Roles.Promoteur or Roles.DirecteurPrimaire;
        PeutVoirOngletsDirection = session.Utilisateur.Role is not Roles.Enseignant;
        if (!PeutVoirOngletsDirection)
            OngletIndex = 0;

        Sequences.Clear();
        var sousSysteme = ContexteSession.Courant?.SousSysteme;
        foreach (var s in SequenceInfo.PeriodesPour(_evaluationService.ListerSequences(), sousSysteme))
            Sequences.Add(s);
        SequenceSelectionnee = Sequences.FirstOrDefault();

        _toutesMatieres.Clear();
        _toutesMatieres.AddRange(_evaluationService.ListerMatieres());

        _affectationsEnseignant.Clear();
        EstPorteeRestreinte = session.Utilisateur.Role == Roles.Enseignant;
        if (EstPorteeRestreinte && _paieService is not null)
        {
            _affectationsEnseignant.AddRange(
                _paieService.ListerAffectationsEnseignant(session.Utilisateur.Id, session.Utilisateur.NomComplet));
        }

        AAucuneAffectation = EstPorteeRestreinte && _affectationsEnseignant.Count == 0;
        MessagePortee = AAucuneAffectation
            ? LangueUi.T("notes.portee.aucune")
            : EstPorteeRestreinte
                ? LangueUi.T("notes.portee.restreinte")
                : string.Empty;

        Classes.Clear();
        var classes = _scolariteService.ListerClasses().Where(ContexteSession.ClasseVisible).ToList();
        if (session.Utilisateur.Role is Roles.DirecteurMaternelle or Roles.ResponsableMaternelle)
            classes = classes.Where(c => c.Cycle == CycleScolaire.Maternelle).ToList();
        if (EstPorteeRestreinte)
        {
            var ids = _affectationsEnseignant.Select(a => a.ClasseId).ToHashSet();
            classes = classes.Where(c => ids.Contains(c.Id)).ToList();
        }
        foreach (var c in classes)
            Classes.Add(c);
        ClasseSelectionnee = Classes.FirstOrDefault();

        AppliquerMatieresPourClasse();
        RemplirMentionsFiltre();
        NotifierTextes();

        _chargementEnCours = false;
        RechargerGrille();
    }

    private void AppliquerMatieresPourClasse()
    {
        Matieres.Clear();
        IEnumerable<MatiereInfo> source = _toutesMatieres;
        if (EstPorteeRestreinte && ClasseSelectionnee is not null)
        {
            var ids = _affectationsEnseignant
                .Where(a => a.ClasseId == ClasseSelectionnee.Id)
                .Select(a => a.MatiereId)
                .ToHashSet();
            source = _toutesMatieres.Where(m => ids.Contains(m.Id));
        }
        else if (EstPorteeRestreinte)
        {
            source = Array.Empty<MatiereInfo>();
        }

        if (ClasseSelectionnee is not null)
            source = source.Where(m => m.AdmisePour(ClasseSelectionnee));

        foreach (var m in source)
            Matieres.Add(m);
        MatiereSelectionnee = Matieres.FirstOrDefault();
    }

    partial void OnSequenceSelectionneeChanged(SequenceInfo? value)
    {
        if (_chargementEnCours) return;
        MettreAJourEtatVerrouillage();
        RechargerGrille();
    }

    partial void OnClasseSelectionneeChanged(ClasseInfo? value)
    {
        if (_chargementEnCours) return;
        RemplirMentionsFiltre();
        NotifierTextes();
        AppliquerMatieresPourClasse();
        RechargerGrille();
        BulletinsClasse.Clear();
    }

    partial void OnMatiereSelectionneeChanged(MatiereInfo? value)
    {
        if (_chargementEnCours) return;
        RechargerGrille();
    }

    private void MettreAJourEtatVerrouillage()
    {
        if (SequenceSelectionnee is null)
        {
            EstVerrouillee = false;
            MessageAvertissementVerrouillee = string.Empty;
            return;
        }

        // Recharger le statut à jour depuis la base
        var sequences = _evaluationService.ListerSequences();
        var seqAJour = sequences.FirstOrDefault(s => s.Id == SequenceSelectionnee.Id);
        EstVerrouillee = seqAJour?.Verrouillee ?? SequenceSelectionnee.Verrouillee;

        if (EstVerrouillee)
        {
            MessageAvertissementVerrouillee = LangueUi.T("notes.verrou.msg");
        }
        else
        {
            MessageAvertissementVerrouillee = string.Empty;
        }

        foreach (var ligne in LignesGrille)
        {
            ligne.EstLectureSeule = EstVerrouillee;
        }
    }

    [RelayCommand]
    public void RechargerGrille()
    {
        LignesGrille.Clear();
        if (SequenceSelectionnee is null || ClasseSelectionnee is null || MatiereSelectionnee is null)
        {
            OnPropertyChanged(nameof(TEleves));
            OnPropertyChanged(nameof(TTotal));
            return;
        }

        MettreAJourEtatVerrouillage();

        var eleves = _scolariteService.Rechercher(null, ClasseSelectionnee.Id);
        var notes = _evaluationService.ObtenirNotesClasseMatiere(
            SequenceSelectionnee.Id,
            ClasseSelectionnee.Id,
            MatiereSelectionnee.Id);

        var notesDict = notes.ToDictionary(n => (n.EleveId, n.TypeEval), n => n.Valeur);

        foreach (var el in eleves)
        {
            decimal? vInt;
            decimal? vDev;
            decimal? vSeq;
            if (EstAnglophone)
            {
                notesDict.TryGetValue((el.EleveId, TypeEval.Ca), out vInt);
                vDev = null;
                notesDict.TryGetValue((el.EleveId, TypeEval.Exam), out vSeq);
            }
            else
            {
                notesDict.TryGetValue((el.EleveId, TypeEval.Interrogation), out vInt);
                notesDict.TryGetValue((el.EleveId, TypeEval.Devoir), out vDev);
                notesDict.TryGetValue((el.EleveId, TypeEval.Sequentialle), out vSeq);
            }

            string sInt = FormaterNote(vInt);
            string sDev = FormaterNote(vDev);
            string sSeq = FormaterNote(vSeq);

            LignesGrille.Add(new LigneGrilleNoteItem(
                el.EleveId,
                el.InscriptionId,
                el.Matricule,
                el.NomComplet,
                sInt,
                sDev,
                sSeq,
                EstVerrouillee));
        }

        OnPropertyChanged(nameof(TEleves));
        OnPropertyChanged(nameof(TTotal));
    }

    [RelayCommand]
    public void EnregistrerGrille()
    {
        EffacerStatut();

        if (SequenceSelectionnee is null || ClasseSelectionnee is null || MatiereSelectionnee is null)
        {
            SignalerErreur("Veuillez sélectionner une séquence, une classe et une matière.");
            return;
        }

        if (EstVerrouillee)
        {
            SignalerErreur("La séquence est verrouillée. Saisie interdite.");
            return;
        }

        var notesAEnregistrer = new List<(string EleveId, string TypeEval, decimal? Note)>();

        try
        {
            foreach (var ligne in LignesGrille)
            {
                if (EstAnglophone)
                {
                    if (!string.IsNullOrWhiteSpace(ligne.NoteInt))
                        notesAEnregistrer.Add((ligne.EleveId, TypeEval.Ca, ParserNote(ligne.NoteInt, ligne.NomComplet, "CA")));
                    if (!string.IsNullOrWhiteSpace(ligne.NoteSeq))
                        notesAEnregistrer.Add((ligne.EleveId, TypeEval.Exam, ParserNote(ligne.NoteSeq, ligne.NomComplet, "Exam")));
                }
                else
                {
                    if (!string.IsNullOrWhiteSpace(ligne.NoteInt))
                        notesAEnregistrer.Add((ligne.EleveId, TypeEval.Interrogation, ParserNote(ligne.NoteInt, ligne.NomComplet, "Interrogation")));
                    if (!string.IsNullOrWhiteSpace(ligne.NoteDev))
                        notesAEnregistrer.Add((ligne.EleveId, TypeEval.Devoir, ParserNote(ligne.NoteDev, ligne.NomComplet, "Devoir")));
                    if (!string.IsNullOrWhiteSpace(ligne.NoteSeq))
                        notesAEnregistrer.Add((ligne.EleveId, TypeEval.Sequentialle, ParserNote(ligne.NoteSeq, ligne.NomComplet, "Séquentielle")));
                }
            }

            _evaluationService.EnregistrerGrille(
                SequenceSelectionnee.Id,
                MatiereSelectionnee.Id,
                ClasseSelectionnee.Id,
                notesAEnregistrer,
                _sessionCourante);

            var matNom = MatiereSelectionnee.LibelleCourant;
            var perNom = SequenceSelectionnee.LibelleCourant;
            SignalerSucces(EstAnglophone
                ? $"{notesAEnregistrer.Count} marks saved for {matNom}, {ClasseSelectionnee.Libelle}, {perNom}."
                : $"{notesAEnregistrer.Count} notes enregistrées pour {matNom}, {ClasseSelectionnee.Libelle}, {perNom}.");
            ChargerJournal();
        }
        catch (Exception ex)
        {
            SignalerErreur(ex.Message);
        }
    }

    private void ChargerJournal()
    {
        JournalAudit.Clear();
        try
        {
            foreach (var ligne in _evaluationService.ListerJournalAudit())
                JournalAudit.Add(ligne);
        }
        catch
        {
            // Journal toujours affichable
        }
    }

    [RelayCommand]
    public void VerrouillerSequence()
    {
        EffacerStatut();
        if (SequenceSelectionnee is null) return;

        try
        {
            _evaluationService.VerrouillerSequence(SequenceSelectionnee.Id, _sessionCourante);
            MettreAJourEtatVerrouillage();
            SignalerSucces($"La {SequenceSelectionnee.Libelle} a été verrouillée avec succès.");
        }
        catch (Exception ex)
        {
            SignalerErreur(ex.Message);
        }
    }

    [RelayCommand]
    public void DeverrouillerSequence()
    {
        EffacerStatut();
        if (SequenceSelectionnee is null) return;

        try
        {
            _evaluationService.DeverrouillerSequence(SequenceSelectionnee.Id, _sessionCourante);
            MettreAJourEtatVerrouillage();
            SignalerSucces($"La {SequenceSelectionnee.Libelle} a été déverrouillée avec succès.");
        }
        catch (Exception ex)
        {
            SignalerErreur(ex.Message);
        }
    }

    [RelayCommand]
    public async Task ExporterFeuilleCsvAsync()
    {
        EffacerStatut();

        if (SequenceSelectionnee is null || ClasseSelectionnee is null || MatiereSelectionnee is null)
        {
            SignalerErreur("Veuillez sélectionner la séquence, la classe et la matière à exporter.");
            return;
        }

        try
        {
            var pdf = _evaluationService.ExporterFeuilleNotesPdf(
                SequenceSelectionnee.Id,
                ClasseSelectionnee.Id,
                MatiereSelectionnee.Id);

            string nomFichierSuggere = $"feuille_{ClasseSelectionnee.Libelle.Replace(' ', '_')}_{MatiereSelectionnee.Code}_{SequenceSelectionnee.Libelle.Replace(' ', '_')}.pdf";

            string? destination = null;
            if (DialogueSauvegardeFichier is not null)
                destination = await DialogueSauvegardeFichier(nomFichierSuggere);

            if (string.IsNullOrWhiteSpace(destination))
            {
                var dossierFeuilles = Path.Combine(
                    Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                    "NsandaGest",
                    "FeuillesNotes");
                Directory.CreateDirectory(dossierFeuilles);
                destination = Path.Combine(dossierFeuilles, nomFichierSuggere);
            }

            if (!destination.EndsWith(".pdf", StringComparison.OrdinalIgnoreCase))
                destination += ".pdf";

            await File.WriteAllBytesAsync(destination, pdf);
            SignalerSucces($"Feuille de notes exportée en PDF : {Path.GetFileName(destination)}");
            try
            {
                Process.Start(new ProcessStartInfo { FileName = destination, UseShellExecute = true });
            }
            catch
            {
                // Le fichier est déjà enregistré
            }
        }
        catch (Exception ex)
        {
            SignalerErreur($"Erreur lors de l'exportation PDF : {ex.Message}");
        }
    }

    [RelayCommand]
    public async Task ImporterFeuilleCsvAsync()
    {
        EffacerStatut();

        string? cheminFichier = null;
        if (DialogueSelectionFichier is not null)
        {
            try
            {
                cheminFichier = await DialogueSelectionFichier();
            }
            catch (Exception ex)
            {
                SignalerErreur($"Impossible d'ouvrir le sélecteur de fichier : {ex.Message}");
                return;
            }
        }

        if (string.IsNullOrWhiteSpace(cheminFichier))
            return;

        try
        {
            var contenu = LecteurTableImport.LireCommeTexte(cheminFichier);
            var (importees, erreurs) = _evaluationService.ImporterFeuilleNotesCsv(contenu, _sessionCourante);

            if (erreurs.Count > 0)
            {
                RapportErreursImport.Clear();
                foreach (var err in erreurs)
                {
                    RapportErreursImport.Add(err);
                }
                ARapportErreurs = true;
                SignalerErreur($"L'importation a été refusée ({erreurs.Count} anomalie(s)). Aucune note n'a été modifiée.");
            }
            else
            {
                SignalerSucces($"{importees} note(s) importée(s) avec succès depuis le fichier.");
                RechargerGrille();
            }
        }
        catch (Exception ex)
        {
            SignalerErreur($"Erreur lors de l'importation : {ex.Message}");
        }
    }

    [RelayCommand]
    public void FermerRapportErreurs()
    {
        RapportErreursImport.Clear();
        ARapportErreurs = false;
    }

    [RelayCommand]
    public void CalculerClasse()
    {
        EffacerStatut();
        _tousBulletins.Clear();
        BulletinsClasse.Clear();

        if (SequenceSelectionnee is null || ClasseSelectionnee is null)
        {
            SignalerErreur("Veuillez choisir une séquence et une classe pour calculer les bulletins.");
            return;
        }

        try
        {
            var bulletins = _evaluationService.CalculerBulletinsClasse(
                ClasseSelectionnee.Id,
                SequenceSelectionnee.Id);

            _tousBulletins.AddRange(bulletins.OrderBy(b => b.NonClasse).ThenBy(b => b.Rang ?? 999));
            AppliquerFiltreClassement();

            SignalerSucces($"Moyennes et rangs calculés pour {_tousBulletins.Count} élève(s) de {ClasseSelectionnee.Libelle}.");
        }
        catch (Exception ex)
        {
            SignalerErreur($"Erreur lors du calcul des bulletins : {ex.Message}");
        }
    }

    partial void OnFiltreClassementChanged(string value) => AppliquerFiltreClassement();

    partial void OnFiltreMentionChanged(string value) => AppliquerFiltreClassement();

    [RelayCommand]
    public void AppliquerFiltreClassement()
    {
        BulletinsClasse.Clear();
        var terme = (FiltreClassement ?? string.Empty).Trim();
        var mention = string.IsNullOrWhiteSpace(FiltreMention)
            ? (EstAnglophone ? "All" : "Toutes")
            : FiltreMention.Trim();

        foreach (var b in _tousBulletins)
        {
            if (!string.Equals(mention, "Toutes", StringComparison.OrdinalIgnoreCase)
                && !string.Equals(mention, "All", StringComparison.OrdinalIgnoreCase)
                && !string.Equals(b.Mention, mention, StringComparison.OrdinalIgnoreCase))
                continue;

            if (!string.IsNullOrEmpty(terme))
            {
                var haystack = $"{b.Matricule} {b.Nom} {b.Prenoms} {b.NomComplet}";
                if (haystack.IndexOf(terme, StringComparison.OrdinalIgnoreCase) < 0)
                    continue;
            }

            BulletinsClasse.Add(b);
        }

        ResumeFiltreClassement = _tousBulletins.Count == 0
            ? string.Empty
            : $"{BulletinsClasse.Count} / {_tousBulletins.Count} élève(s)";
    }

    [RelayCommand]
    public void ImprimerBulletinEleve(BulletinSynthese? bulletin)
    {
        EffacerStatut();
        if (bulletin is null) return;

        try
        {
            _impressionService.BulletinPdf(bulletin.InscriptionId, bulletin.SequenceId);
            var chemin = _impressionService.DernierFichierGenere;
            OuvrirPdf(chemin);
            SignalerSucces(EstAnglophone
                ? $"Report card for {bulletin.NomComplet} opened. Print it from the PDF viewer."
                : $"Bulletin de {bulletin.NomComplet} ouvert. Imprimez-le depuis le lecteur PDF.");
        }
        catch (Exception ex)
        {
            SignalerErreur(EstAnglophone
                ? $"Could not print the report card: {ex.Message}"
                : $"Impossible d'imprimer le bulletin : {ex.Message}");
        }
    }

    [RelayCommand]
    public async Task TelechargerBulletinEleve(BulletinSynthese? bulletin)
    {
        EffacerStatut();
        if (bulletin is null) return;

        try
        {
            var pdf = _impressionService.BulletinPdf(bulletin.InscriptionId, bulletin.SequenceId);
            var nom = NomFichierPropre($"bulletin_{bulletin.Nom}_{bulletin.Matricule}_{bulletin.SequenceId}.pdf");
            var destination = await ChoisirDestinationPdf(nom);
            if (string.IsNullOrWhiteSpace(destination))
                return;
            await File.WriteAllBytesAsync(destination, pdf);
            SignalerSucces(EstAnglophone
                ? $"Report card saved: {destination}"
                : $"Bulletin enregistré : {destination}");
        }
        catch (Exception ex)
        {
            SignalerErreur(EstAnglophone
                ? $"Could not download the report card: {ex.Message}"
                : $"Impossible de télécharger le bulletin : {ex.Message}");
        }
    }

    [RelayCommand]
    public void ImprimerTousLesBulletins()
    {
        EffacerStatut();
        if (BulletinsClasse.Count == 0)
        {
            SignalerErreur(EstAnglophone
                ? "Compute the class ranking first."
                : "Calculez d'abord le classement de la classe.");
            return;
        }

        try
        {
            var cibles = BulletinsClasse.Select(b => (b.InscriptionId, b.SequenceId)).ToList();
            _impressionService.BulletinsClassePdf(cibles);
            var chemin = _impressionService.DernierFichierGenere;
            OuvrirPdf(chemin);
            SignalerSucces(EstAnglophone
                ? $"{cibles.Count} report card(s) opened. Print the whole class from the PDF viewer."
                : $"{cibles.Count} bulletin(s) ouvert(s). Imprimez la classe depuis le lecteur PDF.");
        }
        catch (Exception ex)
        {
            SignalerErreur(EstAnglophone
                ? $"Could not print the report cards: {ex.Message}"
                : $"Impossible d'imprimer les bulletins : {ex.Message}");
        }
    }

    [RelayCommand]
    public async Task TelechargerTousLesBulletins()
    {
        EffacerStatut();
        if (BulletinsClasse.Count == 0)
        {
            SignalerErreur(EstAnglophone
                ? "Compute the class ranking first."
                : "Calculez d'abord le classement de la classe.");
            return;
        }

        try
        {
            var cibles = BulletinsClasse.Select(b => (b.InscriptionId, b.SequenceId)).ToList();
            var pdf = _impressionService.BulletinsClassePdf(cibles);
            var classe = ClasseSelectionnee?.Libelle ?? "classe";
            var seq = SequenceSelectionnee?.Libelle ?? "sequence";
            var nom = NomFichierPropre($"bulletins_{classe}_{seq}.pdf");
            var destination = await ChoisirDestinationPdf(nom);
            if (string.IsNullOrWhiteSpace(destination))
                return;
            await File.WriteAllBytesAsync(destination, pdf);
            SignalerSucces(EstAnglophone
                ? $"{cibles.Count} report card(s) saved: {destination}"
                : $"{cibles.Count} bulletin(s) enregistré(s) : {destination}");
        }
        catch (Exception ex)
        {
            SignalerErreur(EstAnglophone
                ? $"Could not download the report cards: {ex.Message}"
                : $"Impossible de télécharger les bulletins : {ex.Message}");
        }
    }

    [RelayCommand]
    public void ImprimerCarnetEleve(BulletinSynthese? bulletin)
    {
        EffacerStatut();
        if (bulletin is null) return;

        try
        {
            _impressionService.CarnetCompletPdf(bulletin.InscriptionId, bulletin.SequenceId);
            var chemin = _impressionService.DernierFichierGenere;
            OuvrirPdf(chemin);
            SignalerSucces(EstAnglophone
                ? $"Official booklet for {bulletin.NomComplet} opened. Print it from the PDF viewer."
                : $"Carnet officiel de {bulletin.NomComplet} ouvert. Imprimez-le depuis le lecteur PDF.");
        }
        catch (Exception ex)
        {
            SignalerErreur(EstAnglophone
                ? $"Could not print the booklet: {ex.Message}"
                : $"Impossible d'imprimer le carnet : {ex.Message}");
        }
    }

    [RelayCommand]
    public async Task TelechargerCarnetEleve(BulletinSynthese? bulletin)
    {
        EffacerStatut();
        if (bulletin is null) return;

        try
        {
            var pdf = _impressionService.CarnetCompletPdf(bulletin.InscriptionId, bulletin.SequenceId);
            var prefix = bulletin.Cycle == CycleScolaire.Maternelle ? "carnet_maternelle" : "carnet_secondaire";
            var nom = NomFichierPropre($"{prefix}_{bulletin.Nom}_{bulletin.Matricule}_{bulletin.SequenceId}.pdf");
            var destination = await ChoisirDestinationPdf(nom);
            if (string.IsNullOrWhiteSpace(destination))
                return;
            await File.WriteAllBytesAsync(destination, pdf);
            SignalerSucces(EstAnglophone
                ? $"Official booklet saved: {destination}"
                : $"Carnet officiel enregistré : {destination}");
        }
        catch (Exception ex)
        {
            SignalerErreur(EstAnglophone
                ? $"Could not download the booklet: {ex.Message}"
                : $"Impossible de télécharger le carnet : {ex.Message}");
        }
    }

    [RelayCommand]
    public void ImprimerTousLesCarnets()
    {
        EffacerStatut();
        if (BulletinsClasse.Count == 0)
        {
            SignalerErreur(EstAnglophone
                ? "Compute the class ranking first."
                : "Calculez d'abord le classement de la classe.");
            return;
        }

        try
        {
            var cibles = BulletinsClasse.Select(b => (b.InscriptionId, b.SequenceId)).ToList();
            _impressionService.CarnetsClassePdf(cibles);
            var chemin = _impressionService.DernierFichierGenere;
            OuvrirPdf(chemin);
            SignalerSucces(EstAnglophone
                ? $"{cibles.Count} official booklet(s) opened. Print the whole class from the PDF viewer."
                : $"{cibles.Count} carnet(s) officiel(s) ouvert(s). Imprimez la classe depuis le lecteur PDF.");
        }
        catch (Exception ex)
        {
            SignalerErreur(EstAnglophone
                ? $"Could not print the booklets: {ex.Message}"
                : $"Impossible d'imprimer les carnets : {ex.Message}");
        }
    }

    [RelayCommand]
    public async Task TelechargerTousLesCarnets()
    {
        EffacerStatut();
        if (BulletinsClasse.Count == 0)
        {
            SignalerErreur(EstAnglophone
                ? "Compute the class ranking first."
                : "Calculez d'abord le classement de la classe.");
            return;
        }

        try
        {
            var cibles = BulletinsClasse.Select(b => (b.InscriptionId, b.SequenceId)).ToList();
            var pdf = _impressionService.CarnetsClassePdf(cibles);
            var classe = ClasseSelectionnee?.Libelle ?? "classe";
            var seq = SequenceSelectionnee?.Libelle ?? "sequence";
            var nom = NomFichierPropre($"carnets_{classe}_{seq}.pdf");
            var destination = await ChoisirDestinationPdf(nom);
            if (string.IsNullOrWhiteSpace(destination))
                return;
            await File.WriteAllBytesAsync(destination, pdf);
            SignalerSucces(EstAnglophone
                ? $"{cibles.Count} official booklet(s) saved: {destination}"
                : $"{cibles.Count} carnet(s) officiel(s) enregistré(s) : {destination}");
        }
        catch (Exception ex)
        {
            SignalerErreur(EstAnglophone
                ? $"Could not download the booklets: {ex.Message}"
                : $"Impossible de télécharger les carnets : {ex.Message}");
        }
    }

    private async Task<string?> ChoisirDestinationPdf(string nomSuggere)
    {
        if (DialogueSauvegardeFichier is not null)
        {
            var choisi = await DialogueSauvegardeFichier(nomSuggere);
            if (string.IsNullOrWhiteSpace(choisi))
                return null;
            return choisi.EndsWith(".pdf", StringComparison.OrdinalIgnoreCase)
                ? choisi
                : choisi + ".pdf";
        }

        var dossier = Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.UserProfile),
            "Downloads");
        if (!Directory.Exists(dossier))
            dossier = Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);
        Directory.CreateDirectory(dossier);
        return Path.Combine(dossier, nomSuggere);
    }

    private static string NomFichierPropre(string nom)
    {
        foreach (var c in Path.GetInvalidFileNameChars())
            nom = nom.Replace(c, '_');
        return nom;
    }

    private static void OuvrirPdf(string? chemin)
    {
        if (string.IsNullOrWhiteSpace(chemin) || !File.Exists(chemin))
            return;
        try
        {
            Process.Start(new ProcessStartInfo { FileName = chemin, UseShellExecute = true });
        }
        catch
        {
            // Le fichier reste consultable depuis le dossier local
        }
    }

    [RelayCommand]
    public void OuvrirSaisieEnseignantsHotspot()
    {
        try
        {
            // Vérification si LocalWeb tourne ou démarrage silencieux
            var psi = new ProcessStartInfo
            {
                FileName = "dotnet",
                Arguments = "run --project src/NsandaGest.LocalWeb",
                UseShellExecute = false,
                CreateNoWindow = true
            };
            Process.Start(psi);
            SignalerSucces(
                "Saisie enseignants ouverte. Sur le téléphone, même Wi-Fi que ce PC, ouvrir "
                + AdressesAccessiblesTelephone() + " .");
        }
        catch (Exception ex)
        {
            SignalerErreur($"Saisie enseignants : {AdressesAccessiblesTelephone()} ({ex.Message}).");
        }
    }

    private static string AdressesAccessiblesTelephone()
    {
        var ips = new List<string>();
        foreach (var carte in NetworkInterface.GetAllNetworkInterfaces())
        {
            if (carte.OperationalStatus != OperationalStatus.Up)
                continue;
            if (carte.NetworkInterfaceType == NetworkInterfaceType.Loopback)
                continue;
            foreach (var adresse in carte.GetIPProperties().UnicastAddresses)
            {
                if (adresse.Address.AddressFamily != AddressFamily.InterNetwork)
                    continue;
                var ip = adresse.Address.ToString();
                if (ip.StartsWith("172.17.", StringComparison.Ordinal)
                    || ip.StartsWith("172.18.", StringComparison.Ordinal))
                    continue;
                ips.Add($"http://{ip}:8443");
            }
        }

        return ips.Count == 0 ? "http://127.0.0.1:8443" : string.Join(" ou ", ips);
    }

    private static string FormaterNote(decimal? n)
    {
        if (n is null) return "";
        return n.Value.ToString("0.##", CultureInfo.InvariantCulture);
    }

    private static decimal? ParserNote(string raw, string nomEleve, string evalNom)
    {
        var s = raw.Trim();
        if (string.Equals(s, "ABS", StringComparison.OrdinalIgnoreCase)) return 0m;
        if (string.Equals(s, "ABJ", StringComparison.OrdinalIgnoreCase)) return null;

        var norm = s.Replace(',', '.');
        if (decimal.TryParse(norm, NumberStyles.Number, CultureInfo.InvariantCulture, out var val))
        {
            if (val < 0 || val > 20)
                throw new InvariantException("I6", $"Pour {nomEleve} ({evalNom}) : la note {s} doit être comprise entre 0 et 20.");
            return val;
        }

        throw new InvariantException("I6", $"Pour {nomEleve} ({evalNom}) : note invalide '{s}'.");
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
