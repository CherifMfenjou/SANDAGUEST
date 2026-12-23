using System.Collections.ObjectModel;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Langue;
using NsandaGest.Core.Services;

namespace NsandaGest.App.ViewModels;

public sealed record CircuitOptionItem(string Id, string Libelle);
public sealed record ArretOptionItem(string Id, string Libelle);
public sealed record EleveTransportItem(
    string TransportInscriptionId,
    string InscriptionId,
    string NomComplet,
    string ClasseLibelle,
    string ArretLibelle,
    string Horaires,
    string StatutDuJour,
    string StatutLibelle,
    string SoldeTransport);

public partial class TransportViewModel : ViewModelBase
{
    private readonly ITransportService _transport;
    private readonly IScolariteService _scolarite;
    private SessionUtilisateur? _session;

    public ObservableCollection<CircuitOptionItem> Circuits { get; } = new();
    public ObservableCollection<ArretOptionItem> Arrets { get; } = new();
    public ObservableCollection<EleveTransportItem> Inscrits { get; } = new();
    public ObservableCollection<ClasseOptionItem> ElevesDisponibles { get; } = new();

    [ObservableProperty]
    private CircuitOptionItem? _circuitSelectionne;

    [ObservableProperty]
    private ArretOptionItem? _arretSelectionne;

    [ObservableProperty]
    private ClasseOptionItem? _eleveAInscrire;

    [ObservableProperty]
    private EleveTransportItem? _eleveSelectionne;

    [ObservableProperty]
    private string _resume = string.Empty;

    [ObservableProperty]
    private string _tarifMensuel = string.Empty;

    [ObservableProperty]
    private string _tarifTrimestre = string.Empty;

    [ObservableProperty]
    private string _tarifAnnuel = string.Empty;

    [ObservableProperty]
    private string _message = string.Empty;

    [ObservableProperty]
    private bool _estSucces;

    public string TitreHero => LangueUi.T("tr.hero");
    public string LeadHero => LangueUi.T("tr.lead");

    public TransportViewModel(ITransportService transport, IScolariteService scolarite)
    {
        _transport = transport;
        _scolarite = scolarite;
    }

    public void Charger(SessionUtilisateur? session = null)
    {
        if (session is not null) _session = session;
        Message = string.Empty;
        var tarif = _transport.ObtenirTarif();
        TarifMensuel = TarifsTransport.Formater(tarif.Mensuel);
        TarifTrimestre = TarifsTransport.Formater(tarif.Trimestre);
        TarifAnnuel = TarifsTransport.Formater(tarif.Annuel);
        Circuits.Clear();
        foreach (var c in _transport.ListerCircuits())
            Circuits.Add(new CircuitOptionItem(c.Id, $"{c.Libelle(LangueUi.Code)} · {c.Vehicule}"));

        if (Circuits.Count > 0 && CircuitSelectionne is null)
            CircuitSelectionne = Circuits[0];
        else
            RechargerCircuit();

        ElevesDisponibles.Clear();
        foreach (var e in _scolarite.Rechercher())
            ElevesDisponibles.Add(new ClasseOptionItem(e.InscriptionId, $"{e.NomComplet} · {e.ClasseLibelle}"));
        if (ElevesDisponibles.Count > 0)
            EleveAInscrire = ElevesDisponibles[0];
    }

    partial void OnCircuitSelectionneChanged(CircuitOptionItem? value) => RechargerCircuit();

    private void RechargerCircuit()
    {
        Arrets.Clear();
        Inscrits.Clear();
        if (CircuitSelectionne is null)
        {
            Resume = "0";
            return;
        }

        foreach (var a in _transport.ListerArrets(CircuitSelectionne.Id))
            Arrets.Add(new ArretOptionItem(a.Id, $"{a.Libelle(LangueUi.Code)}  {a.HeureAller} / {a.HeureRetour}"));
        if (Arrets.Count > 0)
            ArretSelectionne = Arrets[0];

        foreach (var i in _transport.ListerInscrits(CircuitSelectionne.Id))
        {
            var suivi = _transport.ObtenirSuivi(i.InscriptionId, langue: LangueUi.Code);
            Inscrits.Add(new EleveTransportItem(
                i.Id, i.InscriptionId, i.EleveNom, i.ClasseLibelle, i.ArretLibelle,
                $"{i.HeureAller} → {i.HeureRetour}",
                suivi.StatutDuJour,
                StatutTransport.Libelle(suivi.StatutDuJour, LangueUi.Code),
                i.TransportSolde <= 0
                    ? (LangueUi.EstAnglais ? "Transport paid" : "Transport soldé")
                    : (LangueUi.EstAnglais
                        ? $"Due {TarifsTransport.Formater(i.TransportSolde)}"
                        : $"Reste {TarifsTransport.Formater(i.TransportSolde)}")));
        }

        Resume = LangueUi.EstAnglais
            ? $"{Inscrits.Count} pupil(s) · {Arrets.Count} stop(s)"
            : $"{Inscrits.Count} élève(s) · {Arrets.Count} arrêt(s)";

        if (Inscrits.Count > 0)
            EleveSelectionne = Inscrits.FirstOrDefault(i => i.TransportInscriptionId == EleveSelectionne?.TransportInscriptionId) ?? Inscrits[0];
        else
            EleveSelectionne = null;
    }

    [RelayCommand]
    private void Inscrire()
    {
        if (EleveAInscrire is null || CircuitSelectionne is null || ArretSelectionne is null) return;
        try
        {
            _transport.InscrireEleve(EleveAInscrire.Id, CircuitSelectionne.Id, ArretSelectionne.Id);
            EstSucces = true;
            Message = LangueUi.EstAnglais
                ? "Pupil enrolled. 15,000 FCFA per term (5,000/month) added to the fee schedule."
                : "Élève inscrit. 15 000 FCFA par trimestre (5 000 F/mois) ajoutés à l'échéancier.";
            RechargerCircuit();
        }
        catch (InvariantException ex)
        {
            EstSucces = false;
            Message = ex.Message;
        }
    }

    [RelayCommand]
    private void Retirer()
    {
        if (EleveSelectionne is null) return;
        _transport.RetirerEleve(EleveSelectionne.TransportInscriptionId);
        EstSucces = true;
        Message = LangueUi.EstAnglais
            ? "Pupil removed. Unpaid remaining terms were cancelled."
            : "Élève retiré. Les trimestres impayés restants ont été annulés.";
        RechargerCircuit();
    }

    [RelayCommand]
    private void PointerEmbarque() => Pointer(StatutTransport.Embarque);

    [RelayCommand]
    private void PointerALecole() => Pointer(StatutTransport.ALecole);

    [RelayCommand]
    private void PointerRetour() => Pointer(StatutTransport.Retour);

    [RelayCommand]
    private void PointerDepose() => Pointer(StatutTransport.Depose);

    [RelayCommand]
    private void PointerAbsent() => Pointer(StatutTransport.Absent);

    private void Pointer(string statut)
    {
        if (EleveSelectionne is null || _session is null) return;
        try
        {
            _transport.Pointer(EleveSelectionne.TransportInscriptionId, DateTime.Today.ToString("yyyy-MM-dd"), statut, _session);
            EstSucces = true;
            Message = StatutTransport.Libelle(statut, LangueUi.Code);
            RechargerCircuit();
        }
        catch (InvariantException ex)
        {
            EstSucces = false;
            Message = ex.Message;
        }
    }
}
