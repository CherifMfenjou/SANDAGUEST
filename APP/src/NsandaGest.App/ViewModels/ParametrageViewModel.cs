using System.Collections.ObjectModel;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Langue;
using NsandaGest.Core.Services;

namespace NsandaGest.App.ViewModels;

public sealed class TarifLigneItem : ObservableObject
{
    public TarifLigneItem(TarifClasseInfo tarif)
    {
        PosteId = tarif.PosteId;
        PosteCode = tarif.PosteCode;
        PosteLibelle = tarif.PosteLibelle;
        _montantTexte = tarif.Montant.ToString();
    }

    public string PosteId { get; }
    public string PosteCode { get; }
    public string PosteLibelle { get; }
    public string PosteLibelleAffiche => FraisScolaires.LibellePoste(PosteCode, LangueUi.Code);

    private string _montantTexte;
    public string MontantTexte
    {
        get => _montantTexte;
        set => SetProperty(ref _montantTexte, SaisieNombres.Entier(value));
    }
}

public partial class ParametrageViewModel : ViewModelBase
{
    private readonly IParametrageService _parametrage;
    private readonly IScolariteService _scolarite;

    public ObservableCollection<ClasseInfo> Classes { get; } = new();
    public ObservableCollection<TarifLigneItem> TarifsClasse { get; } = new();
    public ObservableCollection<PosteFraisInfo> Postes { get; } = new();
    public ObservableCollection<MatiereInfo> Matieres { get; } = new();
    public ObservableCollection<string> Cycles { get; } = new(CycleScolaire.Tous.Select(c => CycleScolaire.Libelle(c)));
    public ObservableCollection<string> CyclesMatiere { get; } = new() { "Collège", "Primaire", "Maternelle", "Commun" };
    public ObservableCollection<string> SousSystemes { get; } = new(SousSystemeScolaire.Tous.Select(s => SousSystemeScolaire.Libelle(s)));
    public ObservableCollection<string> Filieres { get; } = new() { "Général", "Technique" };
    public ObservableCollection<string> FilieresMatiere { get; } = new() { "Général", "Technique", "Commun" };

    [ObservableProperty] private ClasseInfo? _classeTarifs;
    [ObservableProperty] private string _nouvelleClasseNiveau = string.Empty;
    [ObservableProperty] private string _nouvelleClasseLibelle = string.Empty;
    [ObservableProperty] private string _nouveauCycle = "Collège";
    [ObservableProperty] private string _nouveauSousSysteme = "Francophone";
    [ObservableProperty] private string _nouvelleFiliere = "Général";
    [ObservableProperty] private string _nouveauPosteCode = string.Empty;
    [ObservableProperty] private string _nouveauPosteLibelle = string.Empty;
    [ObservableProperty] private string _nouveauPosteMontant = string.Empty;
    [ObservableProperty] private string _nouvelleMatiereCode = string.Empty;
    [ObservableProperty] private string _nouvelleMatiereLibelle = string.Empty;
    [ObservableProperty] private string _nouvelleMatiereLibelleEn = string.Empty;
    [ObservableProperty] private string _nouvelleMatiereCoeff = "1";
    [ObservableProperty] private string _nouvelleMatiereCycle = "Collège";
    [ObservableProperty] private string _nouvelleMatiereFiliere = "Commun";
    [ObservableProperty] private string _messageStatut = string.Empty;
    [ObservableProperty] private bool _estSucces;
    [ObservableProperty] private bool _estEchec;
    [ObservableProperty] private bool _peutClasses;
    [ObservableProperty] private bool _peutTarifs;
    [ObservableProperty] private bool _afficherChoixSousSysteme = true;
    [ObservableProperty] private bool _afficherChoixFiliere = true;
    [ObservableProperty] private bool _afficherChoixCycle = true;
    [ObservableProperty] private bool _aucuneClasse;
    [ObservableProperty] private string _resumeContexte = string.Empty;

    public ParametrageViewModel(IParametrageService parametrage, IScolariteService scolarite)
    {
        _parametrage = parametrage;
        _scolarite = scolarite;
    }

    public void Charger(SessionUtilisateur session)
    {
        PeutClasses = AccesMetier.ParametrageClasses(session.Utilisateur.Role);
        PeutTarifs = AccesMetier.Parametrage(session.Utilisateur.Role);
        AfficherChoixSousSysteme = ContexteSession.Courant is null;
        AfficherChoixFiliere = ContexteSession.Courant is null || string.IsNullOrWhiteSpace(ContexteSession.Courant.Filiere);
        AfficherChoixCycle = ContexteSession.Courant is null || ContexteSession.Courant.EstPrimaire;
        var langue = LangueUi.Code;
        Cycles.Clear();
        foreach (var c in CycleScolaire.Tous)
            Cycles.Add(CycleScolaire.Libelle(c, langue));
        SousSystemes.Clear();
        foreach (var s in SousSystemeScolaire.Tous)
            SousSystemes.Add(SousSystemeScolaire.Libelle(s, langue));
        Filieres.Clear();
        Filieres.Add(FiliereScolaire.Libelle(FiliereScolaire.Generale, langue));
        Filieres.Add(FiliereScolaire.Libelle(FiliereScolaire.Technique, langue));
        CyclesMatiere.Clear();
        foreach (var c in new[] { CycleScolaire.College, CycleScolaire.Primaire, CycleScolaire.Maternelle, CycleScolaire.Commun })
            CyclesMatiere.Add(CycleScolaire.Libelle(c, langue));
        FilieresMatiere.Clear();
        FilieresMatiere.Add(FiliereScolaire.Libelle(FiliereScolaire.Generale, langue));
        FilieresMatiere.Add(FiliereScolaire.Libelle(FiliereScolaire.Technique, langue));
        FilieresMatiere.Add(FiliereScolaire.Libelle(FiliereScolaire.Commun, langue));
        if (!CyclesMatiere.Contains(NouvelleMatiereCycle))
            NouvelleMatiereCycle = CycleScolaire.Libelle(CycleScolaire.College, langue);
        if (!FilieresMatiere.Contains(NouvelleMatiereFiliere))
            NouvelleMatiereFiliere = FiliereScolaire.Libelle(FiliereScolaire.Commun, langue);

        if (ContexteSession.Courant is { } ctx)
        {
            NouveauSousSysteme = SousSystemeScolaire.Libelle(ctx.SousSysteme, langue);
            if (!string.IsNullOrWhiteSpace(ctx.Filiere))
                NouvelleFiliere = FiliereScolaire.Libelle(ctx.Filiere, langue);
            if (ctx.EstSecondaire)
                NouveauCycle = CycleScolaire.Libelle(CycleScolaire.College, langue);
            ResumeContexte = ctx.Libelle(langue);
        }
        else
        {
            ResumeContexte = langue == "en" ? "Whole school" : "Toute l'école";
        }
        MessageStatut = string.Empty;
        EstSucces = false;
        EstEchec = false;
        Recharger();
    }

    private void Recharger()
    {
        Classes.Clear();
        foreach (var c in _scolarite.ListerClasses().Where(ContexteSession.ClasseVisible))
            Classes.Add(c);
        AucuneClasse = Classes.Count == 0;
        Postes.Clear();
        foreach (var p in _parametrage.ListerPostes())
            Postes.Add(p);
        Matieres.Clear();
        foreach (var m in _parametrage.ListerMatieres())
        {
            if (Classes.Count == 0 || Classes.Any(m.AdmisePour))
                Matieres.Add(m);
        }
        if (ClasseTarifs is null || Classes.All(c => c.Id != ClasseTarifs.Id))
            ClasseTarifs = Classes.FirstOrDefault();
        else
            ChargerTarifs();
    }

    partial void OnClasseTarifsChanged(ClasseInfo? value) => ChargerTarifs();

    private void ChargerTarifs()
    {
        TarifsClasse.Clear();
        if (ClasseTarifs is null) return;
        foreach (var t in _parametrage.ListerTarifs(ClasseTarifs.Id))
            TarifsClasse.Add(new TarifLigneItem(t));
    }

    [RelayCommand]
    private void CreerClasse()
    {
        if (!PeutClasses)
        {
            SignalerErreur("Seul le promoteur (ou le principal) peut créer une classe.");
            return;
        }
        try
        {
            var cycle = ContexteSession.Courant?.EstSecondaire == true
                ? CycleScolaire.College
                : DecoderCycle(NouveauCycle);
            var sousSysteme = ContexteSession.Courant?.SousSysteme
                ?? DecoderSousSysteme(NouveauSousSysteme);
            var filiere = !string.IsNullOrWhiteSpace(ContexteSession.Courant?.Filiere)
                ? ContexteSession.Courant.Filiere
                : NouvelleFiliere.StartsWith("Tech", StringComparison.OrdinalIgnoreCase)
                    ? FiliereScolaire.Technique
                    : FiliereScolaire.Generale;
            var creee = _parametrage.CreerClasse(
                NouvelleClasseNiveau,
                NouvelleClasseLibelle,
                cycle,
                sousSysteme,
                filiere);
            NouvelleClasseNiveau = string.Empty;
            NouvelleClasseLibelle = string.Empty;
            Recharger();
            ClasseTarifs = Classes.FirstOrDefault(c => c.Id == creee.Id);
            SignalerSucces($"Classe « {creee.Libelle} » ajoutée. Réglez ensuite sa pension.");
        }
        catch (InvariantException ex) { SignalerErreur(ex.Message); }
        catch (Exception ex) { SignalerErreur(ex.Message); }
    }

    [RelayCommand]
    private void EnregistrerTarifs()
    {
        if (!PeutTarifs || ClasseTarifs is null) return;
        try
        {
            foreach (var ligne in TarifsClasse)
            {
                if (!int.TryParse(ligne.MontantTexte.Replace(" ", ""), out var mt))
                    throw new InvariantException("I2", $"Montant invalide pour {ligne.PosteLibelle}.");
                _parametrage.EnregistrerTarif(ClasseTarifs.Id, ligne.PosteId, mt);
            }
            ChargerTarifs();
            var msgSucces = LangueUi.EstAnglais
                ? $"Fees for {ClasseTarifs.Libelle} saved. Enrolled files are updated (never below already paid amounts)."
                : $"Tarifs de {ClasseTarifs.Libelle} enregistrés. Les dossiers déjà inscrits sont mis à jour (jamais en dessous de ce qui est déjà versé).";
            SignalerSucces(msgSucces);
        }
        catch (InvariantException ex) { SignalerErreur(ex.Message); }
        catch (Exception ex) { SignalerErreur(ex.Message); }
    }

    [RelayCommand]
    private void AjouterPoste()
    {
        if (!PeutTarifs) return;
        try
        {
            if (!int.TryParse(NouveauPosteMontant.Replace(" ", ""), out var mt))
                throw new InvariantException("I2", "Saisissez un montant catalogue en FCFA.");
            var poste = _parametrage.EnregistrerPoste(new PosteFraisInfo(
                string.Empty, NouveauPosteCode, NouveauPosteLibelle, mt, DateTime.Today.ToString("yyyy-MM-dd")));
            NouveauPosteCode = string.Empty;
            NouveauPosteLibelle = string.Empty;
            NouveauPosteMontant = string.Empty;
            Recharger();
            SignalerSucces($"Poste « {poste.Libelle} » ajouté. Il s'applique aux nouvelles inscriptions et aux dossiers qui ne l'avaient pas.");
        }
        catch (InvariantException ex) { SignalerErreur(ex.Message); }
        catch (Exception ex) { SignalerErreur(ex.Message); }
    }

    [RelayCommand]
    private void EnregistrerPosteCatalogue(PosteFraisInfo? poste)
    {
        if (!PeutTarifs || poste is null) return;
        try
        {
            _parametrage.EnregistrerPoste(poste);
            Recharger();
            SignalerSucces($"Catalogue mis à jour pour {poste.Libelle}. Les classes avec un tarif propre ne bougent pas.");
        }
        catch (InvariantException ex) { SignalerErreur(ex.Message); }
        catch (Exception ex) { SignalerErreur(ex.Message); }
    }

    private static string DecoderCycle(string libelle) => libelle switch
    {
        "Nursery" or "Maternelle" => CycleScolaire.Maternelle,
        "Primary" or "Primaire" => CycleScolaire.Primaire,
        _ => CycleScolaire.College
    };

    [RelayCommand]
    private void AjouterMatiere()
    {
        if (!PeutClasses)
        {
            SignalerErreur("Seul le promoteur (ou le principal) peut ajouter une matière.");
            return;
        }
        try
        {
            if (!int.TryParse(NouvelleMatiereCoeff.Replace(" ", ""), out var coeff) || coeff <= 0)
                throw new InvariantException("I2", "Le coefficient doit être un entier positif.");
            var creee = _parametrage.EnregistrerMatiere(new MatiereInfo(
                string.Empty,
                NouvelleMatiereCode,
                NouvelleMatiereLibelle,
                "General",
                coeff,
                NouvelleMatiereLibelleEn,
                DecoderFiliereMatiere(NouvelleMatiereFiliere),
                DecoderCycleMatiere(NouvelleMatiereCycle)));
            NouvelleMatiereCode = string.Empty;
            NouvelleMatiereLibelle = string.Empty;
            NouvelleMatiereLibelleEn = string.Empty;
            NouvelleMatiereCoeff = "1";
            Recharger();
            SignalerSucces($"Matière « {creee.Libelle} » ajoutée ({creee.Code}). Elle apparaît dans les grilles du cycle et de la filière choisis.");
        }
        catch (InvariantException ex) { SignalerErreur(ex.Message); }
        catch (Exception ex) { SignalerErreur(ex.Message); }
    }

    private static string DecoderFiliereMatiere(string libelle)
    {
        if (libelle.StartsWith("Tech", StringComparison.OrdinalIgnoreCase)) return FiliereScolaire.Technique;
        if (libelle.StartsWith("Comm", StringComparison.OrdinalIgnoreCase)) return FiliereScolaire.Commun;
        return FiliereScolaire.Generale;
    }

    private static string DecoderCycleMatiere(string libelle) => libelle switch
    {
        "Nursery" or "Maternelle" => CycleScolaire.Maternelle,
        "Primary" or "Primaire" => CycleScolaire.Primaire,
        "Commun" or "Common" or "All" => CycleScolaire.Commun,
        _ => CycleScolaire.College
    };

    private static string DecoderSousSysteme(string libelle) =>
        libelle.Contains("Anglo", StringComparison.OrdinalIgnoreCase) || libelle.Contains("English", StringComparison.OrdinalIgnoreCase)
            ? SousSystemeScolaire.Anglophone
            : SousSystemeScolaire.Francophone;

    private void SignalerSucces(string m) { MessageStatut = m; EstSucces = true; EstEchec = false; }
    private void SignalerErreur(string m) { MessageStatut = m; EstSucces = false; EstEchec = true; }
}
