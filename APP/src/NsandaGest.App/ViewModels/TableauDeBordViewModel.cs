using System.Collections.ObjectModel;
using System.Globalization;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using NsandaGest.Core;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Langue;
using NsandaGest.Core.Services;

namespace NsandaGest.App.ViewModels;

public sealed record EffectifClasseItem(string Classe, int Effectif, int Filles = 0, int Garcons = 0, int LargeurBarre = 24);

public partial class TableauDeBordViewModel : ViewModelBase
{
    private static readonly CultureInfo Fr = CultureInfo.GetCultureInfo("fr-FR");
    private static readonly string[] CouleursBandes =
        { "#E65A1F", "#0E1726", "#16A34A" };

    private readonly IEtablissementService _etablissementService;
    private readonly IScolariteService? _scolariteService;
    private readonly ICaisseService? _caisseService;
    private readonly IVieScolaireService? _vieScolaireService;
    private readonly IEvaluationService? _evaluationService;

    [ObservableProperty] private string _denominationEtablissement = string.Empty;
    [ObservableProperty] private string _sigleEtablissement = string.Empty;
    [ObservableProperty] private string _deviseEtablissement = string.Empty;
    [ObservableProperty] private string _codeAnneeScolaire = string.Empty;
    [ObservableProperty] private string _nomUtilisateur = string.Empty;
    [ObservableProperty] private string _libelleRole = string.Empty;
    [ObservableProperty] private int _totalUtilisateurs;
    [ObservableProperty] private int _totalElevesInscrits;
    [ObservableProperty] private string _localite = string.Empty;
    [ObservableProperty] private string _dateJour = string.Empty;
    [ObservableProperty] private string _derniereSauvegardeTexte = "Aucune copie de sécurité";
    [ObservableProperty] private bool _afficherRappelSauvegarde;
    [ObservableProperty] private string _caisseJourFormate = "0 FCFA";
    [ObservableProperty] private string _caisseEspecesFormate = "0 FCFA";
    [ObservableProperty] private string _caisseMobileFormate = "0 FCFA";
    [ObservableProperty] private int _totalImpayes;
    [ObservableProperty] private string _sequenceEnCours = "Aucune";
    [ObservableProperty] private int _absencesAujourdhui;
    [ObservableProperty] private int _totalFilles;
    [ObservableProperty] private int _totalGarcons;
    [ObservableProperty] private int _impayesMontant;
    [ObservableProperty] private int _sanctionsEnregistrees;
    [ObservableProperty] private bool _peutInscriptions;
    [ObservableProperty] private bool _peutCaisse;
    [ObservableProperty] private bool _peutNotes;
    [ObservableProperty] private bool _peutPaie;
    [ObservableProperty] private bool _peutVieScolaire;
    [ObservableProperty] private bool _peutEmploiDuTemps;
    [ObservableProperty] private bool _peutPortail;
    [ObservableProperty] private bool _peutParametrage;
    [ObservableProperty] private bool _peutCartes;
    [ObservableProperty] private bool _peutVoirFinances;
    [ObservableProperty] private string _caEncaisseFormate = "0 FCFA";
    [ObservableProperty] private string _tauxRecouvrementTexte = "—";
    [ObservableProperty] private double _largeurRecouvrement;
    [ObservableProperty] private string _syntheseTexte = string.Empty;
    [ObservableProperty] private string _courbeCaisseLigne = string.Empty;
    [ObservableProperty] private string _courbeCaisseAire = string.Empty;
    [ObservableProperty] private string _courbeAbsencesLigne = string.Empty;
    [ObservableProperty] private string _courbeAbsencesAire = string.Empty;
    [ObservableProperty] private int _absences14Jours;
    [ObservableProperty] private int _absencesJustifiees;
    [ObservableProperty] private int _encaissements14Jours;
    [ObservableProperty] private string _encaissements14JoursFormate = "0 FCFA";

    public Action<string>? NaviguerVers { get; set; }

    public ObservableCollection<EffectifClasseItem> EffectifsParClasse { get; } = new();
    public ObservableCollection<BandeVerticale> BandesEffectifs { get; } = new();
    public ObservableCollection<PartCamembert> PartsModes { get; } = new();
    public ObservableCollection<PartCamembert> PartsSexe { get; } = new();
    public ObservableCollection<PartCamembert> PartsPresence { get; } = new();
    public ObservableCollection<MarqueurCourbe> PointsCourbeCaisse { get; } = new();
    public ObservableCollection<MarqueurCourbe> PointsCourbeAbsences { get; } = new();

    public bool AucunEffectif => EffectifsParClasse.Count == 0;

    private bool EstAnglophone => ContexteSession.Courant?.SousSysteme == SousSystemeScolaire.Anglophone;

    public string BienvenueTexte => string.IsNullOrWhiteSpace(NomUtilisateur)
        ? (EstAnglophone ? "Welcome" : "Bienvenue")
        : (EstAnglophone ? $"Good morning, {NomUtilisateur}" : $"Bienvenue, {NomUtilisateur}");

    public string LibelleKpiEleves => EstAnglophone ? "Pupils" : "Élèves";
    public string LibelleKpiSequence => EstAnglophone ? "Term" : "Séquence";
    public string LibelleKpiAbsences => EstAnglophone ? "Absences today" : "Absences aujourd'hui";
    public string LibelleKpiSanctions => EstAnglophone ? "Sanctions" : "Sanctions";

    public string SessionRoleTexte => string.IsNullOrWhiteSpace(LibelleRole)
        ? "Session ouverte"
        : LibelleRole;

    public string TotalUtilisateursTexte => EstAnglophone
        ? (TotalUtilisateurs <= 1 ? $"{TotalUtilisateurs} active account" : $"{TotalUtilisateurs} active accounts")
        : (TotalUtilisateurs <= 1 ? $"{TotalUtilisateurs} compte actif" : $"{TotalUtilisateurs} comptes actifs");

    public string CaisseEspecesTexte => EstAnglophone
        ? $"Cash {CaisseEspecesFormate}"
        : $"Espèces {CaisseEspecesFormate}";

    public string DerniereSauvegardeAffichee => DerniereSauvegardeTexte;

    public string EffectifTexte => EstAnglophone
        ? (TotalElevesInscrits <= 1 ? $"{TotalElevesInscrits} pupil enrolled" : $"{TotalElevesInscrits} pupils enrolled")
        : (TotalElevesInscrits <= 1 ? $"{TotalElevesInscrits} élève inscrit" : $"{TotalElevesInscrits} élèves inscrits");

    public string ImpayesTexte => EstAnglophone
        ? (TotalImpayes <= 1 ? $"{TotalImpayes} pupil" : $"{TotalImpayes} pupils")
        : (TotalImpayes <= 1 ? $"{TotalImpayes} élève" : $"{TotalImpayes} élèves");

    public string AbsencesTexte => AbsencesAujourdhui <= 1
        ? $"{AbsencesAujourdhui} absence"
        : $"{AbsencesAujourdhui} absences";

    public bool AImpayes => TotalImpayes > 0;
    public bool AAbsences => AbsencesAujourdhui > 0;

    public string EffectifDetailTexte => EstAnglophone
        ? $"{TotalFilles} girl{(TotalFilles == 1 ? "" : "s")} · {TotalGarcons} boy{(TotalGarcons == 1 ? "" : "s")}"
        : $"{TotalFilles} fille{(TotalFilles > 1 ? "s" : "")} · {TotalGarcons} garçon{(TotalGarcons > 1 ? "s" : "")}";

    public string ImpayesMontantFormate => FormaterFcfa(ImpayesMontant);

    public string SanctionsTexte => SanctionsEnregistrees <= 1
        ? $"{SanctionsEnregistrees} sanction"
        : $"{SanctionsEnregistrees} sanctions";

    public string Absences14JoursTexte => Absences14Jours <= 1
        ? $"{Absences14Jours} absence / 14 j"
        : $"{Absences14Jours} absences / 14 j";

    public bool ARaccourcis =>
        PeutInscriptions || PeutCaisse || PeutNotes || PeutPaie || PeutVieScolaire || PeutEmploiDuTemps
        || PeutPortail || PeutParametrage || PeutCartes;

    public TableauDeBordViewModel(
        IEtablissementService etablissementService,
        IScolariteService? scolariteService = null,
        ICaisseService? caisseService = null,
        IVieScolaireService? vieScolaireService = null,
        IEvaluationService? evaluationService = null)
    {
        _etablissementService = etablissementService;
        _scolariteService = scolariteService;
        _caisseService = caisseService;
        _vieScolaireService = vieScolaireService;
        _evaluationService = evaluationService;
    }

    public void Charger(Utilisateur utilisateur)
    {
        NomUtilisateur = utilisateur.NomComplet;
        LibelleRole = Roles.Libelle(utilisateur.Role, LangueUi.Code);
        AfficherRappelSauvegarde = AccesMetier.Sauvegarde(utilisateur.Role);
        DateJour = DateTime.Now.ToString("dddd d MMMM yyyy",
            EstAnglophone ? CultureInfo.GetCultureInfo("en-GB") : Fr);
        PeutInscriptions = AccesMetier.Inscriptions(utilisateur.Role);
        PeutCaisse = AccesMetier.Finances(utilisateur.Role);
        PeutNotes = AccesMetier.Notes(utilisateur.Role);
        PeutPaie = AccesMetier.Paie(utilisateur.Role);
        PeutVieScolaire = AccesMetier.VieScolaire(utilisateur.Role);
        PeutEmploiDuTemps = AccesMetier.EmploiDuTemps(utilisateur.Role);
        PeutPortail = utilisateur.Role is Roles.Principal or Roles.Promoteur or Roles.DirecteurPrimaire;
        PeutParametrage = AccesMetier.Parametrage(utilisateur.Role);
        PeutCartes = AccesMetier.CartesIdentite(utilisateur.Role);
        PeutVoirFinances = AccesMetier.Finances(utilisateur.Role);

        try
        {
            var etb = _etablissementService.ObtenirEtablissement();
            DenominationEtablissement = etb.Denomination;
            SigleEtablissement = etb.Sigle;
            DeviseEtablissement = etb.Devise.Replace('–', '-');
            Localite = etb.Localite;

            var annee = _etablissementService.ObtenirAnneeEnCours();
            CodeAnneeScolaire = annee.Code;

            var stats = _etablissementService.ObtenirStatistiquesAccueil();
            TotalUtilisateurs = stats.TotalUtilisateurs;
            TotalElevesInscrits = stats.TotalElevesInscrits;
            DerniereSauvegardeTexte = stats.DerniereSauvegarde.HasValue
                ? stats.DerniereSauvegarde.Value.ToString(EstAnglophone ? "dd/MM/yyyy HH:mm" : "dd/MM/yyyy à HH:mm",
                    EstAnglophone ? CultureInfo.GetCultureInfo("en-GB") : Fr)
                : (EstAnglophone ? "No backup yet" : "Aucune copie de sécurité");
        }
        catch
        {
            DenominationEtablissement = "COLLÈGE POLYVALENT BILINGUE NSANDAMOUN";
            SigleEtablissement = "CPB NSANDAMOUN";
            DeviseEtablissement = "Excellence - Discipline - Reussite";
            Localite = LocaliteEcole.Affichee;
            CodeAnneeScolaire = "2026-2027";
        }

        ChargerEffectifs();
        ChargerCaisseEtImpayes();
        ChargerPedagogieEtAbsences();
        ConstruireSynthese();
        NotifierTextes();
    }

    private void ChargerEffectifs()
    {
        EffectifsParClasse.Clear();
        BandesEffectifs.Clear();
        PartsSexe.Clear();
        if (_scolariteService is null) return;

        try
        {
            var filles = 0;
            var garcons = 0;
            var lots = new List<(string Libelle, int Total, int Filles, int Garcons)>();
            foreach (var classe in _scolariteService.ListerClasses().Where(ContexteSession.ClasseVisible))
            {
                var eleves = _scolariteService.Rechercher(classeId: classe.Id);
                var nFilles = eleves.Count(e => e.Sexe == "F");
                var nGarcons = eleves.Count - nFilles;
                filles += nFilles;
                garcons += nGarcons;
                lots.Add((classe.Libelle, eleves.Count, nFilles, nGarcons));
            }

            var plafond = Math.Max(1, lots.Count == 0 ? 1 : lots.Max(l => l.Total));
            var bandes = new List<(string, int, string)>();
            for (var i = 0; i < lots.Count; i++)
            {
                var lot = lots[i];
                var largeur = 16 + (int)Math.Round(148.0 * lot.Total / plafond);
                EffectifsParClasse.Add(new EffectifClasseItem(lot.Libelle, lot.Total, lot.Filles, lot.Garcons, largeur));
                bandes.Add((lot.Libelle, lot.Total, CouleursBandes[i % CouleursBandes.Length]));
            }

            foreach (var bande in Graphiques.Bandes(bandes))
                BandesEffectifs.Add(bande);

            TotalFilles = filles;
            TotalGarcons = garcons;
            foreach (var part in Graphiques.Camembert(new (string, int, string)[]
                     {
                         (EstAnglophone ? "Girls" : "Filles", filles, "#E65A1F"),
                         (EstAnglophone ? "Boys" : "Garçons", garcons, "#0E1726")
                     }))
                PartsSexe.Add(part);
        }
        catch
        {
            // Accueil toujours affichable
        }
    }

    private void ChargerCaisseEtImpayes()
    {
        PointsCourbeCaisse.Clear();
        PartsModes.Clear();
        CourbeCaisseLigne = string.Empty;
        CourbeCaisseAire = string.Empty;
        CaEncaisseFormate = "0 FCFA";
        Encaissements14Jours = 0;
        Encaissements14JoursFormate = "0 FCFA";
        TauxRecouvrementTexte = "—";
        LargeurRecouvrement = 8;

        if (!PeutVoirFinances || _caisseService is null)
        {
            CaisseJourFormate = "0 FCFA";
            CaisseEspecesFormate = "0 FCFA";
            CaisseMobileFormate = "0 FCFA";
            TotalImpayes = 0;
            ImpayesMontant = 0;
            return;
        }

        try
        {
            var etat = _caisseService.ObtenirEtatDuJour();
            CaisseJourFormate = FormaterFcfa(etat.TotalGeneral);
            CaisseEspecesFormate = FormaterFcfa(etat.TotalEspeces);
            CaisseMobileFormate = FormaterFcfa(etat.TotalMobileMoney);
            var impayes = _caisseService.Impayes();
            TotalImpayes = impayes.Count;
            ImpayesMontant = impayes.Sum(i => i.Solde);

            var ecritures = _caisseService.ListerEcritures();
            var netTotal = 0;
            var especes = 0;
            var mobile = 0;
            var cheque = 0;
            var parJour = new Dictionary<string, int>(StringComparer.Ordinal);

            foreach (var e in ecritures)
            {
                var signe = e.Type is TypeEcriture.ContrePassation or TypeEcriture.Sortie ? -e.Montant : e.Montant;
                netTotal += signe;
                if (!parJour.ContainsKey(e.DateOperation))
                    parJour[e.DateOperation] = 0;
                parJour[e.DateOperation] += signe;

                if (e.Type != TypeEcriture.Encaissement) continue;
                switch (e.ModeReglement)
                {
                    case "MOBILE_MONEY":
                    case "MOBILE MONEY":
                        mobile += e.Montant;
                        break;
                    case "CHEQUE":
                        cheque += e.Montant;
                        break;
                    default:
                        especes += e.Montant;
                        break;
                }
            }

            CaEncaisseFormate = FormaterFcfa(Math.Max(0, netTotal));
            var baseRecouvrement = Math.Max(0, netTotal) + ImpayesMontant;
            if (baseRecouvrement > 0)
            {
                var taux = 100.0 * Math.Max(0, netTotal) / baseRecouvrement;
                TauxRecouvrementTexte = EstAnglophone ? $"{taux:0} % collected" : $"{taux:0} % recouvré";
                LargeurRecouvrement = Math.Max(8, Math.Round(220 * taux / 100));
            }
            else
            {
                TauxRecouvrementTexte = EstAnglophone ? "No movement" : "Aucun mouvement";
                LargeurRecouvrement = 8;
            }

            var serieCaisse = SerieQuatorzeJours(parJour);
            Encaissements14Jours = serieCaisse.Sum(s => s.Valeur);
            Encaissements14JoursFormate = FormaterFcfa(Encaissements14Jours);
            var (ligne, aire, points) = Graphiques.Courbe(serieCaisse);
            CourbeCaisseLigne = ligne;
            CourbeCaisseAire = aire;
            foreach (var p in points)
                PointsCourbeCaisse.Add(p);

            foreach (var part in Graphiques.Camembert(new (string, int, string)[]
                     {
                         (EstAnglophone ? "Cash" : "Espèces", especes, "#16A34A"),
                         ("Mobile money", mobile, "#E65A1F"),
                         (EstAnglophone ? "Cheque" : "Chèque", cheque, "#0E1726")
                     }))
                PartsModes.Add(part);
        }
        catch
        {
            CaisseJourFormate = "0 FCFA";
            TotalImpayes = 0;
            ImpayesMontant = 0;
        }
    }

    private void ChargerPedagogieEtAbsences()
    {
        PointsCourbeAbsences.Clear();
        PartsPresence.Clear();
        CourbeAbsencesLigne = string.Empty;
        CourbeAbsencesAire = string.Empty;
        Absences14Jours = 0;
        AbsencesJustifiees = 0;

        var aujourdHui = DateTime.Today.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture);

        if (_evaluationService is not null)
        {
            try
            {
                var sequences = _evaluationService.ListerSequences();
                var periodes = SequenceInfo.PeriodesPour(sequences, ContexteSession.Courant?.SousSysteme);
                var courantePeriode = periodes.FirstOrDefault(s =>
                    string.Compare(aujourdHui, s.DateDebut, StringComparison.Ordinal) >= 0
                    && string.Compare(aujourdHui, s.DateFin, StringComparison.Ordinal) <= 0);
                SequenceEnCours = (courantePeriode ?? periodes.FirstOrDefault(s => !s.Verrouillee) ?? periodes.FirstOrDefault())
                    ?.LibelleCourant
                    ?? (EstAnglophone ? "None" : "Aucune");
            }
            catch
            {
                SequenceEnCours = EstAnglophone ? "None" : "Aucune";
            }
        }

        if (_vieScolaireService is null) return;

        try
        {
            var debut = DateTime.Today.AddDays(-13).ToString("yyyy-MM-dd", CultureInfo.InvariantCulture);
            var absences = _vieScolaireService.ListerAbsences(null, debut, aujourdHui);
            AbsencesAujourdhui = absences.Count(a => a.DateAbsence == aujourdHui);
            Absences14Jours = absences.Count;
            AbsencesJustifiees = absences.Count(a => a.Justifiee);
            SanctionsEnregistrees = _vieScolaireService.ListerSanctions().Count;

            var parJour = absences
                .GroupBy(a => a.DateAbsence)
                .ToDictionary(g => g.Key, g => g.Count(), StringComparer.Ordinal);
            var serie = SerieQuatorzeJours(parJour);
            var (ligne, aire, points) = Graphiques.Courbe(serie);
            CourbeAbsencesLigne = ligne;
            CourbeAbsencesAire = aire;
            foreach (var p in points)
                PointsCourbeAbsences.Add(p);

            foreach (var part in Graphiques.Camembert(new (string, int, string)[]
                     {
                         (EstAnglophone ? "Excused" : "Justifiées", AbsencesJustifiees, "#16A34A"),
                         (EstAnglophone ? "Unexcused" : "Non justifiées", Math.Max(0, Absences14Jours - AbsencesJustifiees), "#0B0B0B")
                     }))
                PartsPresence.Add(part);
        }
        catch
        {
            AbsencesAujourdhui = 0;
            SanctionsEnregistrees = 0;
        }
    }

    private void ConstruireSynthese()
    {
        if (PeutVoirFinances)
        {
            SyntheseTexte = EstAnglophone
                ? $"{EffectifTexte}  ·  {CaEncaisseFormate} collected  ·  {ImpayesTexte} outstanding  ·  {AbsencesTexte} today"
                : $"{EffectifTexte}  ·  {CaEncaisseFormate} encaissés  ·  {ImpayesTexte} en impayé  ·  {AbsencesTexte} aujourd'hui";
        }
        else
        {
            SyntheseTexte = EstAnglophone
                ? $"{EffectifTexte}  ·  {SequenceEnCours}  ·  {AbsencesTexte} today  ·  {SanctionsTexte}"
                : $"{EffectifTexte}  ·  {SequenceEnCours}  ·  {AbsencesTexte} aujourd'hui  ·  {SanctionsTexte}";
        }
    }

    private static List<(string Libelle, int Valeur)> SerieQuatorzeJours(IReadOnlyDictionary<string, int> parJour)
    {
        var serie = new List<(string, int)>(14);
        for (var i = 13; i >= 0; i--)
        {
            var jour = DateTime.Today.AddDays(-i);
            var cle = jour.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture);
            parJour.TryGetValue(cle, out var valeur);
            serie.Add((jour.ToString("dd/MM", Fr), Math.Max(0, valeur)));
        }

        return serie;
    }

    [RelayCommand]
    private void AllerInscriptions() => NaviguerVers?.Invoke("inscriptions");

    [RelayCommand]
    private void AllerCaisse() => NaviguerVers?.Invoke("caisse");

    [RelayCommand]
    private void AllerNotes() => NaviguerVers?.Invoke("notes");

    [RelayCommand]
    private void AllerPaie() => NaviguerVers?.Invoke("paie");

    [RelayCommand]
    private void AllerVieScolaire() => NaviguerVers?.Invoke("viescolaire");

    [RelayCommand]
    private void AllerEmploiDuTemps() => NaviguerVers?.Invoke("edt");

    [RelayCommand]
    private void AllerPortail() => NaviguerVers?.Invoke("portail");

    [RelayCommand]
    private void AllerParametrage() => NaviguerVers?.Invoke("parametrage");

    [RelayCommand]
    private void AllerCartes() => NaviguerVers?.Invoke("cartes");

    private void NotifierTextes()
    {
        OnPropertyChanged(nameof(BienvenueTexte));
        OnPropertyChanged(nameof(LibelleKpiEleves));
        OnPropertyChanged(nameof(LibelleKpiSequence));
        OnPropertyChanged(nameof(LibelleKpiAbsences));
        OnPropertyChanged(nameof(LibelleKpiSanctions));
        OnPropertyChanged(nameof(SessionRoleTexte));
        OnPropertyChanged(nameof(TotalUtilisateursTexte));
        OnPropertyChanged(nameof(DerniereSauvegardeAffichee));
        OnPropertyChanged(nameof(EffectifTexte));
        OnPropertyChanged(nameof(ImpayesTexte));
        OnPropertyChanged(nameof(AbsencesTexte));
        OnPropertyChanged(nameof(AImpayes));
        OnPropertyChanged(nameof(AAbsences));
        OnPropertyChanged(nameof(AucunEffectif));
        OnPropertyChanged(nameof(EffectifDetailTexte));
        OnPropertyChanged(nameof(ImpayesMontantFormate));
        OnPropertyChanged(nameof(SanctionsTexte));
        OnPropertyChanged(nameof(Absences14JoursTexte));
        OnPropertyChanged(nameof(ARaccourcis));
        OnPropertyChanged(nameof(CaisseEspecesTexte));
    }

    private static string FormaterFcfa(int montant)
        => montant.ToString("#,##0", CultureInfo.InvariantCulture).Replace(',', ' ') + " FCFA";
}
