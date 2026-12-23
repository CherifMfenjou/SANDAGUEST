using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Langue;
using NsandaGest.Core.Services;

namespace NsandaGest.App.ViewModels;

public partial class ChoixEtablissementViewModel : ViewModelBase
{
    private SessionUtilisateur? _session;
    private Action<SessionUtilisateur, ContexteScolaire>? _surChoix;

    [ObservableProperty]
    private string _etape = "etablissement";

    [ObservableProperty]
    private string? _etablissementChoisi;

    [ObservableProperty]
    private string? _filiereChoisie;

    [ObservableProperty]
    private string _message = string.Empty;

    public bool PeutPrimaire => _session is not null && AccesMetier.PeutOuvrirPrimaire(_session.Utilisateur.Role);
    public bool PeutSecondaire => _session is not null && AccesMetier.PeutOuvrirSecondaire(_session.Utilisateur.Role);
    public bool EtapeEtablissement => Etape == "etablissement";
    public bool EtapeFiliere => Etape == "filiere";
    public bool EtapeSousSysteme => Etape == "soussysteme";

    public string NomUtilisateur => _session?.Utilisateur.NomComplet ?? _session?.Utilisateur.Identifiant ?? "";
    public string RoleUtilisateur => _session?.Utilisateur.Role ?? "";

    public int NumeroEtape => Etape switch
    {
        "filiere" => 2,
        "soussysteme" => EtablissementChoisi == EtablissementOuvert.Primaire ? 2 : 3,
        _ => 1
    };

    public int TotalEtapes => EtablissementChoisi == EtablissementOuvert.Primaire ? 2 : 3;

    public bool Etape1Active => Etape == "etablissement";
    public bool Etape2Active => Etape == "filiere";
    public bool Etape3Active => Etape == "soussysteme";
    public bool Etape1Terminee => Etape != "etablissement";
    public bool Etape2Terminee => Etape == "soussysteme";

    public string LibelleLangueBouton => LangueUi.EstAnglais ? "FR" : "EN";

    public string Etape1Libelle => LangueUi.EstAnglais ? "1. Section" : "1. Ordre d'enseignement";
    public string Etape2Libelle => LangueUi.EstAnglais ? "2. Track" : "2. Filière";
    public string Etape3Libelle => LangueUi.EstAnglais ? "3. Subsystem" : "3. Sous-système";

    public string Titre => Etape switch
    {
        "filiere" => LangueUi.EstAnglais
            ? "Select Academic Track"
            : "Choisissez la filière d'enseignement",
        "soussysteme" => LangueUi.EstAnglais
            ? "Select Official Subsystem"
            : "Choisissez le sous-système officiel",
        _ => LangueUi.EstAnglais
            ? "Select Educational Section"
            : "Choisissez l'ordre d'enseignement"
    };

    public string TitreBilingue => string.Empty;

    public string SousTitre => Etape switch
    {
        "filiere" => LangueUi.EstAnglais
            ? "Choose between General (ESG) and Technical (EST) education."
            : "Choisissez entre l'Enseignement Général (ESG) et l'Enseignement Technique (EST).",
        "soussysteme" => LangueUi.EstAnglais
            ? "Choose between Francophone (6 sequences) and Anglophone (3 terms) system."
            : "Choisissez entre le sous-système Francophone (6 séquences) et Anglophone (3 terms).",
        _ => LangueUi.EstAnglais
            ? "Choose between Primary / Nursery school and Secondary college."
            : "Choisissez entre la section Primaire / Maternelle et le Collège Secondaire."
    };

    public string FilAriane => Etape switch
    {
        "filiere" => "Secondaire  ›  Filière",
        "soussysteme" when EtablissementChoisi == EtablissementOuvert.Primaire => "Primaire  ›  Sous-système",
        "soussysteme" when FiliereChoisie == FiliereScolaire.Technique => "Secondaire  ›  Technique  ›  Sous-système",
        "soussysteme" => "Secondaire  ›  Général  ›  Sous-système",
        _ => "Étape 1  ›  Ordre"
    };

    public void Initialiser(SessionUtilisateur session, Action<SessionUtilisateur, ContexteScolaire> surChoix)
    {
        _session = session;
        _surChoix = surChoix;
        Etape = "etablissement";
        EtablissementChoisi = null;
        FiliereChoisie = null;
        Message = string.Empty;
        OnPropertyChanged(nameof(PeutPrimaire));
        OnPropertyChanged(nameof(PeutSecondaire));
        OnPropertyChanged(nameof(NomUtilisateur));
        OnPropertyChanged(nameof(RoleUtilisateur));
        OnPropertyChanged(nameof(LibelleLangueBouton));
        NotifierEtapes();

        if (PeutPrimaire && !PeutSecondaire)
            ChoisirPrimaire();
        else if (PeutSecondaire && !PeutPrimaire)
            ChoisirSecondaire();
    }

    [RelayCommand]
    private void BasculerLangue()
    {
        LangueUi.Basculer();
        OnPropertyChanged(nameof(LibelleLangueBouton));
        NotifierEtapes();
    }

    [RelayCommand]
    private void ChoisirPrimaire()
    {
        EtablissementChoisi = EtablissementOuvert.Primaire;
        Etape = "soussysteme";
        NotifierEtapes();
    }

    [RelayCommand]
    private void ChoisirSecondaire()
    {
        EtablissementChoisi = EtablissementOuvert.Secondaire;
        Etape = "filiere";
        NotifierEtapes();
    }

    [RelayCommand]
    private void ChoisirGenerale()
    {
        FiliereChoisie = FiliereScolaire.Generale;
        Etape = "soussysteme";
        NotifierEtapes();
    }

    [RelayCommand]
    private void ChoisirTechnique()
    {
        FiliereChoisie = FiliereScolaire.Technique;
        Etape = "soussysteme";
        NotifierEtapes();
    }

    [RelayCommand]
    private void ChoisirFrancophone() => Confirmer(SousSystemeScolaire.Francophone);

    [RelayCommand]
    private void ChoisirAnglophone() => Confirmer(SousSystemeScolaire.Anglophone);

    [RelayCommand]
    private void Retour()
    {
        if (Etape == "soussysteme" && EtablissementChoisi == EtablissementOuvert.Secondaire)
            Etape = "filiere";
        else
            Etape = "etablissement";
        NotifierEtapes();
    }

    private void Confirmer(string sousSysteme)
    {
        if (_session is null || _surChoix is null || string.IsNullOrWhiteSpace(EtablissementChoisi))
            return;
        var ctx = new ContexteScolaire(
            EtablissementChoisi,
            sousSysteme,
            EtablissementChoisi == EtablissementOuvert.Secondaire ? FiliereChoisie : null);
        LangueUi.Definir(sousSysteme == SousSystemeScolaire.Anglophone ? LangueUi.Anglais : LangueUi.Francais);
        ContexteSession.Courant = ctx;
        _surChoix(_session, ctx);
    }

    private void NotifierEtapes()
    {
        OnPropertyChanged(nameof(EtapeEtablissement));
        OnPropertyChanged(nameof(EtapeFiliere));
        OnPropertyChanged(nameof(EtapeSousSysteme));
        OnPropertyChanged(nameof(Etape1Active));
        OnPropertyChanged(nameof(Etape2Active));
        OnPropertyChanged(nameof(Etape3Active));
        OnPropertyChanged(nameof(Etape1Terminee));
        OnPropertyChanged(nameof(Etape1Libelle));
        OnPropertyChanged(nameof(Etape2Libelle));
        OnPropertyChanged(nameof(Etape3Libelle));
        OnPropertyChanged(nameof(Titre));
        OnPropertyChanged(nameof(TitreBilingue));
        OnPropertyChanged(nameof(SousTitre));
        OnPropertyChanged(nameof(NumeroEtape));
        OnPropertyChanged(nameof(TotalEtapes));
        OnPropertyChanged(nameof(FilAriane));
    }
}
