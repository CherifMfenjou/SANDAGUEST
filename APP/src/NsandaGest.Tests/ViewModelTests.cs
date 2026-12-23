using NsandaGest.App.ViewModels;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Langue;
using NsandaGest.Core.Services;
using NsandaGest.Data;

namespace NsandaGest.Tests;

public class ViewModelTests : IDisposable
{
    private readonly string _tempDbPath;
    private readonly Database _db;
    private readonly AuthService _authService;
    private readonly SauvegardeService _sauvegardeService;
    private readonly EtablissementService _etablissementService;

    public ViewModelTests()
    {
        LangueUi.Definir("fr");
        ContexteSession.Courant = null;
        _tempDbPath = Path.Combine(Path.GetTempPath(), $"nsanda_vm_test_{Guid.NewGuid():N}.db");
        _db = new Database(_tempDbPath);

        var racine = TrouverRacine();
        var schema = Path.Combine(racine, "sql", "schema.sql");
        var seed = Path.Combine(racine, "sql", "seed_parametrage.sql");
        _db.InitialiserSiVide(schema, seed, "Admin123456!");

        _authService = new AuthService(_db);
        _sauvegardeService = new SauvegardeService(_db);
        _etablissementService = new EtablissementService(_db, _sauvegardeService);
    }

    [Fact]
    public void ConnexionViewModel_champ_vide_affiche_erreur()
    {
        SessionUtilisateur? session = null;
        var vm = new ConnexionViewModel(_authService, _etablissementService, s => session = s);

        vm.Identifiant = "";
        vm.MotDePasse = "";
        vm.SeConnecterCommand.Execute(null);

        Assert.Null(session);
        Assert.True(vm.AErreur);
        Assert.Contains("Veuillez renseigner", vm.MessageErreur);
    }

    [Fact]
    public void ConnexionViewModel_succes_appelle_callback()
    {
        SessionUtilisateur? session = null;
        var vm = new ConnexionViewModel(_authService, _etablissementService, s => session = s);

        vm.Identifiant = "admin";
        vm.MotDePasse = "Admin123456!";
        vm.SeConnecterCommand.Execute(null);

        Assert.NotNull(session);
        Assert.Equal("admin", session.Utilisateur.Identifiant);
        Assert.False(vm.AErreur);
        Assert.Contains("NSANDAMOUN", vm.Denomination, StringComparison.OrdinalIgnoreCase);
    }

    [Fact]
    public void TableauDeBordViewModel_charge_les_indicateurs_operationnels()
    {
        var scolarite = new ScolariteService(_db);
        var impression = new ImpressionService();
        var caisse = new CaisseService(_db, impression);
        var vie = new VieScolaireService(_db);
        var eval = new EvaluationService(_db, impression);
        var vm = new TableauDeBordViewModel(_etablissementService, scolarite, caisse, vie, eval);

        var session = _authService.Connecter("admin", "Admin123456!");
        vm.Charger(session.Utilisateur);

        Assert.Equal("2026-2027", vm.CodeAnneeScolaire);
        Assert.NotEqual("Aucune", vm.SequenceEnCours);
        Assert.Contains("Bienvenue", vm.BienvenueTexte);
        Assert.NotEmpty(vm.EffectifsParClasse);
        Assert.False(vm.AucunEffectif);
        Assert.Equal("0 FCFA", vm.CaisseJourFormate);
        Assert.Equal("0 FCFA", vm.CaEncaisseFormate);
        Assert.Equal(14, vm.PointsCourbeCaisse.Count);
        Assert.Equal(14, vm.PointsCourbeAbsences.Count);
        Assert.NotEmpty(vm.PartsSexe);
        Assert.NotEmpty(vm.BandesEffectifs);
        Assert.Equal(0, vm.TotalImpayes);
        Assert.Equal(0, vm.AbsencesAujourdhui);
        Assert.True(vm.PeutVoirFinances);
        Assert.True(vm.PeutCaisse);
        Assert.Contains("élève", vm.SyntheseTexte, StringComparison.OrdinalIgnoreCase);
    }

    [Fact]
    public void TableauDeBord_cache_les_montants_au_surveillant_general()
    {
        var scolarite = new ScolariteService(_db);
        var impression = new ImpressionService();
        var caisse = new CaisseService(_db, impression);
        var vie = new VieScolaireService(_db);
        var eval = new EvaluationService(_db, impression);
        var vm = new TableauDeBordViewModel(_etablissementService, scolarite, caisse, vie, eval);

        var surv = _authService.CreerUtilisateur("surv_finance", "M. Le Surveillant", "SurvGen123!", Roles.SurvGen);
        vm.Charger(surv);

        Assert.False(vm.PeutVoirFinances);
        Assert.False(vm.PeutCaisse);
        Assert.True(vm.PeutVieScolaire);
    }

    [Fact]
    public void ChangerMotDePasseViewModel_valide_differenciation_et_longueur()
    {
        var sessionInit = _authService.Connecter("admin", "Admin123456!");
        SessionUtilisateur? sessionApres = null;
        var vm = new ChangerMotDePasseViewModel(_authService, s => sessionApres = s);
        vm.Initialiser(sessionInit.Utilisateur);

        // Mot de passe trop court
        vm.AncienMotDePasse = "Admin123456!";
        vm.NouveauMotDePasse = "123";
        vm.ConfirmationMotDePasse = "123";
        vm.ValiderCommand.Execute(null);
        Assert.True(vm.AErreur);
        Assert.Contains("au moins 6 caractères", vm.MessageErreur);

        // Mot de passe identique
        vm.NouveauMotDePasse = "Admin123456!";
        vm.ConfirmationMotDePasse = "Admin123456!";
        vm.ValiderCommand.Execute(null);
        Assert.True(vm.AErreur);
        Assert.Contains("différent", vm.MessageErreur);

        // Mot de passe valide
        vm.NouveauMotDePasse = "NouveauCodeSecurise!";
        vm.ConfirmationMotDePasse = "NouveauCodeSecurise!";
        vm.ValiderCommand.Execute(null);
        Assert.False(vm.AErreur);
        Assert.NotNull(sessionApres);
        Assert.False(sessionApres.Utilisateur.DoitChangerMdp);
    }

    [Fact]
    public void ShellViewModel_filtre_menu_selon_role()
    {
        var scolariteService = new ScolariteService(_db);
        var impressionService = new ImpressionService();
        var caisseService = new CaisseService(_db, impressionService);
        var tdb = new TableauDeBordViewModel(_etablissementService);
        var svg = new SauvegardeViewModel(_sauvegardeService, _tempDbPath);
        var users = new UtilisateursViewModel(_authService);
        var scol = new ScolariteViewModel(scolariteService);
        var caisse = new CaisseViewModel(caisseService, scolariteService, _authService);
        var evalService = new EvaluationService(_db, impressionService);
        var notes = new NotesViewModel(evalService, scolariteService, impressionService);
        var paieService = new PaieService(_db);
        var paie = new PaieViewModel(paieService, scolariteService, evalService, _authService);
        var vieScolService = new VieScolaireService(_db);
        var vieScol = new VieScolaireViewModel(vieScolService, scolariteService);
        var edt = new EmploiDuTempsViewModel(new EmploiDuTempsService(_db), scolariteService, paieService, impressionService);
        var parametrage = new ParametrageViewModel(new ParametrageService(_db), scolariteService);

        var shell = new ShellViewModel(tdb, svg, users, scol, caisse, notes, paie, vieScol, edt, _etablissementService, () => { }, () => { },
            parametrageVm: parametrage);

        // Admin (Principal) : pédagogie, inscriptions, encaissements. Tarifs/matières restent au paramétrage.
        var sessionAdmin = _authService.Connecter("admin", "Admin123456!");
        shell.Initialiser(sessionAdmin);

        Assert.Contains(shell.MenuItems, m => m.Libelle == "Tableau de bord");
        Assert.Contains(shell.MenuItems, m => m.Libelle == "Inscriptions");
        Assert.Contains(shell.MenuItems, m => m.Libelle == "Encaissements et reçus");
        Assert.Contains(shell.MenuItems, m => m.Libelle == "Classes, tarifs, matières");
        Assert.Contains(shell.MenuItems, m => m.Libelle == "Notes et bulletins");
        Assert.Contains(shell.MenuItems, m => m.Libelle == "Emploi du temps");
        Assert.DoesNotContain(shell.MenuItems, m => m.Libelle == "Heures et paie");
        Assert.Contains(shell.MenuItems, m => m.Libelle == "Assiduité et discipline");
        Assert.Contains(shell.MenuItems, m => m.Libelle == "Comptes utilisateurs");
        Assert.Contains(shell.MenuItems, m => m.Libelle == "Sauvegarde des données");
        Assert.True(shell.TableauDeBordVm.PeutVoirFinances);

        // Censeur : accès au tableau de bord, Notes et bulletins, Heures et paie, et Assiduité et discipline
        var censeurUser = _authService.CreerUtilisateur("censeur_menu", "M. Le Censeur", "CenseurPass123", Roles.Censeur);
        var sessionCenseur = new SessionUtilisateur(censeurUser);
        shell.Initialiser(sessionCenseur);

        Assert.Contains(shell.MenuItems, m => m.Libelle == "Tableau de bord");
        Assert.Contains(shell.MenuItems, m => m.Libelle == "Notes et bulletins");
        Assert.Contains(shell.MenuItems, m => m.Libelle == "Emploi du temps");
        Assert.Contains(shell.MenuItems, m => m.Libelle == "Heures et paie");
        Assert.Contains(shell.MenuItems, m => m.Libelle == "Assiduité et discipline");
        Assert.DoesNotContain(shell.MenuItems, m => m.Libelle == "Inscriptions");
        Assert.DoesNotContain(shell.MenuItems, m => m.Libelle == "Encaissements et reçus");

        // Surveillant général : accès au tableau de bord et Assiduité et discipline
        var survGenUser = _authService.CreerUtilisateur("survgen_menu", "M. Le Surveillant", "SurvGenPass123", Roles.SurvGen);
        var sessionSurvGen = new SessionUtilisateur(survGenUser);
        shell.Initialiser(sessionSurvGen);

        Assert.Contains(shell.MenuItems, m => m.Libelle == "Tableau de bord");
        Assert.Contains(shell.MenuItems, m => m.Libelle == "Assiduité et discipline");
        Assert.Contains(shell.MenuItems, m => m.Libelle == "Emploi du temps");
        Assert.DoesNotContain(shell.MenuItems, m => m.Libelle == "Inscriptions");
        Assert.DoesNotContain(shell.MenuItems, m => m.Libelle == "Encaissements et reçus");
        Assert.DoesNotContain(shell.MenuItems, m => m.Libelle == "Notes et bulletins");
        Assert.DoesNotContain(shell.MenuItems, m => m.Libelle == "Heures et paie");

        // Créer et connecter un Économe : accès au tableau de bord, à la caisse, à Heures et paie et à la sauvegarde
        var ecoUser = _authService.CreerUtilisateur("eco_test", "M. Kamga", "EconomePass123", Roles.Econome);
        var sessionEco = new SessionUtilisateur(ecoUser);
        shell.Initialiser(sessionEco);

        Assert.Contains(shell.MenuItems, m => m.Libelle == "Tableau de bord");
        Assert.DoesNotContain(shell.MenuItems, m => m.Libelle == "Inscriptions");
        Assert.Contains(shell.MenuItems, m => m.Libelle == "Encaissements et reçus");
        Assert.DoesNotContain(shell.MenuItems, m => m.Libelle == "Notes et bulletins");
        Assert.DoesNotContain(shell.MenuItems, m => m.Libelle == "Emploi du temps");
        Assert.Contains(shell.MenuItems, m => m.Libelle == "Heures et paie");
        Assert.DoesNotContain(shell.MenuItems, m => m.Libelle == "Comptes utilisateurs");
        Assert.Contains(shell.MenuItems, m => m.Libelle == "Sauvegarde des données");

        // Enseignant : notes et appel, pas le tableau de bord ni les finances
        var ensUser = _authService.CreerUtilisateur("ens_test", "Mme Njoya", "Enseignant123", Roles.Enseignant);
        var sessionEns = new SessionUtilisateur(ensUser);
        shell.Initialiser(sessionEns);

        Assert.DoesNotContain(shell.MenuItems, m => m.Libelle == "Tableau de bord");
        Assert.Contains(shell.MenuItems, m => m.Libelle == "Notes et bulletins");
        Assert.Contains(shell.MenuItems, m => m.Libelle == "Emploi du temps");
        Assert.Contains(shell.MenuItems, m => m.Libelle == "Assiduité et discipline");
        Assert.DoesNotContain(shell.MenuItems, m => m.Libelle == "Inscriptions");
        Assert.DoesNotContain(shell.MenuItems, m => m.Libelle == "Encaissements et reçus");
        Assert.DoesNotContain(shell.MenuItems, m => m.Libelle == "Heures et paie");
        Assert.DoesNotContain(shell.MenuItems, m => m.Libelle == "Comptes utilisateurs");
        Assert.DoesNotContain(shell.MenuItems, m => m.Libelle == "Sauvegarde des données");
        Assert.IsType<NotesViewModel>(shell.VueCourante);
        Assert.False(shell.TableauDeBordVm.PeutVoirFinances);
    }

    [Fact]
    public void NotesViewModel_enseignant_ne_voit_que_ses_classes()
    {
        var scolarite = new ScolariteService(_db);
        var impression = new ImpressionService();
        var eval = new EvaluationService(_db, impression);
        var paie = new PaieService(_db);
        var ens = _authService.CreerUtilisateur("ens_classe", "M. TCHINDA Paul", "Enseignant123", Roles.Enseignant);
        var agent = paie.EnregistrerAgent(new AgentInfo("", "TCHINDA", "Paul", null, "VACATAIRE", 0, 1200, ens.Id));
        paie.Affecter(agent.Id, "MMA", "CLS6A");

        var notes = new NotesViewModel(eval, scolarite, impression, paie);
        notes.Charger(new SessionUtilisateur(ens));

        Assert.False(notes.PeutVoirOngletsDirection);
        Assert.True(notes.EstPorteeRestreinte);
        Assert.All(notes.Classes, c => Assert.Equal("CLS6A", c.Id));
        Assert.All(notes.Matieres, m => Assert.Equal("MMA", m.Id));
        Assert.DoesNotContain(notes.Classes, c => c.Id == "CLS5A");
    }

    [Fact]
    public void EmploiDuTempsViewModel_enseignant_ne_voit_que_ses_classes()
    {
        var scolarite = new ScolariteService(_db);
        var paie = new PaieService(_db);
        var edt = new EmploiDuTempsService(_db);
        var impression = new ImpressionService();
        var ens = _authService.CreerUtilisateur("ens_edt_vm", "M. TCHINDA Paul", "Enseignant123", Roles.Enseignant);
        var agent = paie.EnregistrerAgent(new AgentInfo("", "TCHINDA", "Paul", null, "VACATAIRE", 0, 1200, ens.Id));
        paie.Affecter(agent.Id, "MMA", "CLS6A");

        var vm = new EmploiDuTempsViewModel(edt, scolarite, paie, impression);
        vm.Charger(new SessionUtilisateur(ens));

        Assert.False(vm.PeutModifier);
        Assert.True(vm.EstPorteeRestreinte);
        Assert.All(vm.Classes, c => Assert.Equal("CLS6A", c.Id));
        Assert.DoesNotContain(vm.Classes, c => c.Id == "CLS5A");
        Assert.NotEmpty(vm.Lignes);
    }

    [Fact]
    public void UtilisateursViewModel_charge_et_cree_avec_role_francais()
    {
        var vm = new UtilisateursViewModel(_authService);
        vm.Charger();

        Assert.NotEmpty(vm.RolesDisponibles);
        Assert.Contains(vm.RolesDisponibles, r => r.Libelle == "Économe");
        Assert.DoesNotContain(vm.RolesDisponibles, r => r.Code == Roles.Secretaire);

        vm.NouvelIdentifiant = "surv_test";
        vm.NouveauNomComplet = "Mme Mfomo";
        vm.NouveauMotDePasse = "Secret123456";
        vm.RoleSelectionne = vm.RolesDisponibles.First(r => r.Code == Roles.SurvGen);
        vm.CreerCommand.Execute(null);

        Assert.True(vm.EstSucces);
        Assert.Contains(vm.Utilisateurs, u => u.Identifiant == "surv_test" && u.RoleLibelle == "Surveillant général");

        var compte = vm.Utilisateurs.First(u => u.Identifiant == "surv_test");
        Assert.False(vm.FicheOuverte);
        vm.SelectionnerUtilisateurCommand.Execute(compte);
        Assert.True(vm.FicheOuverte);
        Assert.Equal("Mme Mfomo", vm.UtilisateurSelectionne?.NomComplet);
        Assert.False(vm.UtilisateurSelectionne?.EstParent);
        vm.FermerFicheCommand.Execute(null);
        Assert.False(vm.FicheOuverte);
    }

    [Fact]
    public void SauvegardeViewModel_sauvegarde_et_actualise_historique()
    {
        var backupDir = Path.Combine(Path.GetTempPath(), $"nsanda_vm_backups_{Guid.NewGuid():N}");
        var vm = new SauvegardeViewModel(_sauvegardeService, _tempDbPath);
        vm.DossierCible = backupDir;

        vm.SauvegarderCommand.Execute(null);

        Assert.True(vm.EstSucces);
        Assert.NotEmpty(vm.Sauvegardes);
        Assert.Contains(vm.Sauvegardes, s => s.Nom.StartsWith("nsanda_backup_"));

        try { Directory.Delete(backupDir, true); } catch { }
    }

    [Fact]
    public void ScolariteViewModel_charge_inscrit_et_mute()
    {
        var scolariteService = new ScolariteService(_db);
        var vm = new ScolariteViewModel(scolariteService);
        vm.Charger();

        Assert.True(vm.AucunEleve);
        Assert.NotEmpty(vm.ClassesDisponibles);

        // Inscription
        vm.FormulaireNom = "MOUAFO";
        vm.FormulairePrenoms = "Cédric";
        vm.FormulaireSexe = "Garçon";
        vm.FormulaireDateNaissance = "15/04/2012";
        vm.FormulaireTuteurNom = "MOUAFO Papa";
        vm.FormulaireTuteurTelephone = "699887766";
        vm.FormulaireClasse = vm.ClassesDisponibles.First(c => c.Libelle == "6eme A");
        vm.FormulaireTypeInscription = "Nouveau";

        vm.InscrireCommand.Execute(null);

        Assert.True(vm.EstSucces);
        Assert.False(vm.AucunEleve);
        Assert.Single(vm.Eleves);

        var eleve = vm.Eleves[0];
        Assert.Equal("MOUAFO", eleve.Nom);
        Assert.Equal("6eme A", eleve.ClasseLibelle);
        Assert.StartsWith("CPBN-26-", eleve.Matricule);

        // Sélectionner fiche
        vm.SelectionnerEleveCommand.Execute(eleve);
        Assert.True(vm.EstModeFiche);
        Assert.Equal("MOUAFO", vm.FormulaireNom);

        // Muter vers 6eme B
        vm.MutationNouvelleClasse = vm.ClassesDisponibles.First(c => c.Libelle == "6eme B");
        vm.ChangerClasseCommand.Execute(null);

        Assert.True(vm.EstSucces);
        Assert.Equal("6eme B", vm.EleveSelectionne?.ClasseLibelle);
    }

    [Fact]
    public void CaisseViewModel_encaisser_et_afficher_journal()
    {
        var scolariteService = new ScolariteService(_db);
        var impressionService = new ImpressionService();
        var caisseService = new CaisseService(_db, impressionService);

        var classes = scolariteService.ListerClasses();
        var cls6A = classes.First(c => c.Libelle == "6eme A");
        var nouveauEleve = new Eleve(string.Empty, string.Empty, "FOTSO", "Armel", "M", "2011-03-01", "FOTSO Jean", "677112233");
        var eleve = scolariteService.Inscrire(nouveauEleve, cls6A.Id, "NOUVEAU", 0);

        var ecoUser = _authService.CreerUtilisateur("eco_caisse", "M. Kamga Économe", "P@ssword123", Roles.Econome);
        var sessionEco = new SessionUtilisateur(ecoUser);

        var vm = new CaisseViewModel(caisseService, scolariteService, _authService);
        vm.Initialiser(sessionEco);

        // Recherche élève
        vm.TermeRecherche = "FOTSO";
        vm.RechercherCommand.Execute(null);

        Assert.Single(vm.ResultatsRecherche);
        var row = vm.ResultatsRecherche[0];
        Assert.Equal("FOTSO", row.Nom);
        Assert.Equal("FOTSO Armel", row.NomComplet);
        Assert.Equal(108000, row.Solde);

        // Sélection élève
        vm.SelectionnerEleveCommand.Execute(row);
        Assert.NotNull(vm.EleveSelectionne);
        Assert.Equal(108000, vm.EleveSelectionne.Solde);
        Assert.Equal(3, vm.EcheancierEleve.Count);

        // Encaissement 40 000 FCFA
        vm.MontantSaisi = "40000";
        vm.ModeSelectionne = "Espèces";
        vm.NomPayeur = "M. FOTSO Jean";
        vm.EncaisserCommand.Execute(null);

        Assert.True(vm.EstSucces);
        Assert.Contains("40 000 FCFA", vm.MessageSucces);
        Assert.Contains("68 000 FCFA", vm.MessageSucces);
        Assert.Equal(68000, vm.EleveSelectionne.Solde);

        // Journal
        Assert.Equal(40000, vm.TotalEncaisse);
        Assert.Single(vm.JournalPieces);
        Assert.Equal("26-000001", vm.JournalPieces[0].NumeroPiece);

        // Impayés
        vm.ChargerImpayesCommand.Execute(null);
        Assert.Contains(vm.ListeImpayes, i => i.Matricule == eleve.Matricule && i.Solde == 68000 && i.NomComplet == "FOTSO Armel");
    }

    [Fact]
    public void PaieViewModel_flux_complet_agent_affectation_seances_visa_calcul_validation_tierce()
    {
        var scolariteService = new ScolariteService(_db);
        var evalService = new EvaluationService(_db, new ImpressionService());
        var paieService = new PaieService(_db);
        var vm = new PaieViewModel(paieService, scolariteService, evalService, _authService);

        // 1. Initialiser avec compte Principal
        var admin = _authService.Connecter("admin", "Admin123456!");
        vm.Initialiser(admin);

        // 2. Créer un vacataire à 2 000 FCFA/h
        vm.NouveauAgentCommand.Execute(null);
        vm.AgentNom = "TCHAMBA";
        vm.AgentPrenoms = "Jean";
        vm.AgentTypeContrat = "VACATAIRE";
        vm.AgentSalaireOuTaux = "2000";
        vm.EnregistrerAgentCommand.Execute(null);

        Assert.True(vm.EstSucces);
        var agent = Assert.Single(vm.Agents, a => a.Nom == "TCHAMBA");
        Assert.Equal(2000, agent.TauxHoraire);

        // 3. Affecter le cours (Mathématiques en 6ème A)
        vm.AfficherOngletAffectationsCommand.Execute(null);
        vm.AffectationAgentChoisi = agent;
        vm.AffectationMatiereChoisie = vm.MatieresDisponibles.First(m => m.Code == "MATH");
        vm.AffectationClasseChoisie = vm.ClassesDisponibles.First(c => c.Libelle.Contains("6eme A"));
        vm.AffecterCommand.Execute(null);

        Assert.True(vm.EstSucces);
        var aff = Assert.Single(vm.Affectations, a => a.AgentId == agent.Id);

        // 4. Saisir 2 séances
        vm.AfficherOngletSeancesCommand.Execute(null);
        vm.SeanceAffectationChoisie = aff;
        vm.SeanceDateIso = "2026-11-04";
        vm.SeanceDureeHeures = "2";
        vm.SeanceFaite = true;
        vm.SeanceContenuLecon = "Notion de fraction";
        vm.EnregistrerSeanceCommand.Execute(null);
        Assert.True(vm.EstSucces);

        vm.SeanceAffectationChoisie = aff;
        vm.SeanceDateIso = "2026-11-11";
        vm.SeanceDureeHeures = "3";
        vm.SeanceFaite = true;
        vm.SeanceContenuLecon = "Simplification et comparaison";
        vm.EnregistrerSeanceCommand.Execute(null);
        Assert.True(vm.EstSucces);

        // 5. Connecter le Censeur pour viser les séances
        _authService.CreerUtilisateur("censeur_paie", "M. Censeur", "Censeur123456!", Roles.Censeur);
        var censeur = _authService.Connecter("censeur_paie", "Censeur123456!");
        vm.Initialiser(censeur);
        vm.AfficherOngletSeancesCommand.Execute(null);
        vm.FiltreSeanceMois = "2026-11";
        vm.FiltrerSeancesCommand.Execute(null);

        Assert.Equal(2, vm.Seances.Count);
        foreach (var s in vm.Seances.ToList())
        {
            Assert.True(s.PeutEtreVisee);
            vm.ViserSeanceCommand.Execute(s.Id);
            Assert.True(vm.EstSucces);
        }

        // Vérifier que toutes les séances sont maintenant visées
        Assert.All(vm.Seances, s => Assert.True(s.Visee));

        // 6. Connecter l'Économe pour calculer la paie
        _authService.CreerUtilisateur("econome_paie", "M. Econome", "Econome123456!", Roles.Econome);
        var econome = _authService.Connecter("econome_paie", "Econome123456!");
        vm.Initialiser(econome);
        vm.AfficherOngletPaieCommand.Execute(null);

        vm.PeriodePaie = "2026-11";
        vm.RetenuesFixes = "1000";
        vm.CalculerPaieCommand.Execute(null);
        Assert.True(vm.EstSucces);

        var bulletin = Assert.Single(vm.Bulletins, b => b.AgentId == agent.Id);
        Assert.Equal(5m, bulletin.Heures); // 2h + 3h = 5h
        Assert.Equal(10000, bulletin.Brut); // 5h * 2000 = 10000
        Assert.Equal(1000, bulletin.Retenues);
        Assert.Equal(9000, bulletin.Net);
        Assert.Equal("econome_paie", bulletin.CalculePar);
        Assert.False(bulletin.EstValide);

        // 7. L'Économe tente de valider la paie -> la modale tiers I8 s'ouvre
        vm.DemanderValidationPaieCommand.Execute(null);
        Assert.True(vm.EstModaleValidationVisible);

        // Tentative avec le même compte économiste -> refus I8
        vm.IdentifiantSecondCompte = "econome_paie";
        vm.MotDePasseSecondCompte = "Econome123456!";
        vm.ConfirmerValidationSecondCompteCommand.Execute(null);
        Assert.True(vm.EstModaleValidationVisible);
        Assert.NotNull(vm.MessageErreurModale);

        // Validation avec un compte Promoteur distinct
        _authService.CreerUtilisateur("promoteur_paie", "M. Promoteur", "Promoteur123456!", Roles.Promoteur);
        vm.IdentifiantSecondCompte = "promoteur_paie";
        vm.MotDePasseSecondCompte = "Promoteur123456!";
        vm.ConfirmerValidationSecondCompteCommand.Execute(null);

        Assert.False(vm.EstModaleValidationVisible);
        Assert.True(vm.PeriodeEstValidee);
        Assert.Contains("promoteur_paie", vm.EtatPeriode);

        // Bulletin désormais validé
        var bulletinValide = Assert.Single(vm.Bulletins, b => b.AgentId == agent.Id);
        Assert.True(bulletinValide.EstValide);
        Assert.Equal("promoteur_paie", bulletinValide.ValidePar);
    }

    [Fact]
    public void VieScolaireViewModel_Appel_Justification_Sanction_FluxComplet()
    {
        var scolariteService = new ScolariteService(_db);
        var vieScolService = new VieScolaireService(_db);
        var vm = new VieScolaireViewModel(vieScolService, scolariteService);

        // Inscrire deux élèves en 6eme A
        var el1 = scolariteService.Inscrire(
            new Eleve("", "", "TOUKAM", "Pierre", "M", "2012-05-05", "TOUKAM Père", "699112233"),
            "CLS6A", "NOUVEAU", 0);
        var el2 = scolariteService.Inscrire(
            new Eleve("", "", "MEKONTCHOU", "Brice", "M", "2012-06-06", "MEKONTCHOU Père", "699445566"),
            "CLS6A", "NOUVEAU", 0);

        // 1. Initialiser avec compte Surveillant général
        var survUser = _authService.CreerUtilisateur("surv_vm", "M. Le Surveillant", "Surv123456!", Roles.SurvGen);
        var sessionSurv = new SessionUtilisateur(survUser);
        vm.Initialiser(sessionSurv);

        Assert.False(vm.EstPrincipal);
        Assert.NotEmpty(vm.Classes);
        // Les sanctions lourdes ne doivent pas apparaître pour le surveillant général
        Assert.DoesNotContain(vm.NaturesSanction, n => n.EstLourde);

        // Choisir la classe 6eme A et la date
        vm.ClasseSelectionnee = vm.Classes.First(c => c.Id == "CLS6A");
        vm.DateAppelIso = "2026-10-14";
        vm.ChargerAppelCommand.Execute(null);

        Assert.Equal(2, vm.ElevesAppel.Count);
        Assert.All(vm.ElevesAppel, e => Assert.False(e.EstAbsent));

        // 2. Marquer le premier élève absent et enregistrer l'appel
        var eleve1Appel = vm.ElevesAppel.First(e => e.NomComplet.Contains("TOUKAM"));
        vm.BasculerEleveAbsentCommand.Execute(eleve1Appel);
        Assert.True(eleve1Appel.EstAbsent);

        vm.EnregistrerAppelCommand.Execute(null);
        Assert.NotNull(vm.MessageSucces);
        Assert.Contains("1 absent", vm.MessageSucces);

        // 3. Vérifier la liste des absences et justifier
        vm.ActualiserAbsencesCommand.Execute(null);
        var absence = Assert.Single(vm.AbsencesRecentes);
        Assert.Equal(eleve1Appel.InscriptionId, absence.InscriptionId);
        Assert.False(absence.Justifiee);

        // Ouvrir panneau de justification
        vm.OuvrirJustificationCommand.Execute(absence);
        Assert.True(vm.AfficherPanneauJustification);
        Assert.Equal(absence.Id, vm.AbsenceSelectionnee?.Id);

        // Valider avec motif
        vm.MotifJustification = "Raison médicale justifiée";
        vm.ValiderJustificationCommand.Execute(null);

        Assert.False(vm.AfficherPanneauJustification);
        Assert.NotNull(vm.MessageSucces);
        Assert.NotNull(vm.InformationBulletin); // Message conseillant la réédition du bulletin

        var absenceJustifiee = Assert.Single(vm.AbsencesRecentes);
        Assert.True(absenceJustifiee.Justifiee);
        Assert.Equal("Raison médicale justifiée", absenceJustifiee.Motif);

        // 4. Sanction : les absents du jour s'affichent sans recherche
        vm.AfficherSanctionsCommand.Execute(null);
        var absentDuJour = Assert.Single(vm.AbsentsPourSanction);
        Assert.Contains("TOUKAM", absentDuJour.NomEleve);
        vm.ChoisirAbsentPourSanctionCommand.Execute(absentDuJour);
        Assert.NotNull(vm.EleveSanctionSelectionne);
        Assert.Contains("TOUKAM", vm.EleveSanctionSelectionne.NomComplet);

        vm.NatureSanctionSelectionnee = vm.NaturesSanction.First(n => n.Code == NatureSanction.Avertissement);
        vm.DateSanctionIso = "2026-10-14";
        vm.MotifSanction = "Bavardage répété en classe";
        vm.EnregistrerSanctionCommand.Execute(null);

        Assert.NotNull(vm.MessageSucces);
        var sanction = Assert.Single(vm.SanctionsRecentes);
        Assert.Equal("Avertissement", sanction.NatureLibelle);
        Assert.Equal("Bavardage répété en classe", sanction.Motif);

        // 5. Initialiser avec compte Principal : les sanctions lourdes doivent maintenant être disponibles
        var princUser = _authService.CreerUtilisateur("princ_vm", "M. Le Principal", "Princ123456!", Roles.Principal);
        var sessionPrinc = new SessionUtilisateur(princUser);
        vm.Initialiser(sessionPrinc);

        Assert.True(vm.EstPrincipal);
        Assert.Contains(vm.NaturesSanction, n => n.Code == NatureSanction.ExclusionTemp);
        Assert.Contains(vm.NaturesSanction, n => n.Code == NatureSanction.Conseil);
    }

    [Fact]
    public void ShellViewModel_synchronisation_autorisee_uniquement_principal_et_promoteur()
    {
        var scolariteService = new ScolariteService(_db);
        var impressionService = new ImpressionService();
        var caisseService = new CaisseService(_db, impressionService);
        var tdb = new TableauDeBordViewModel(_etablissementService);
        var svg = new SauvegardeViewModel(_sauvegardeService, _tempDbPath);
        var users = new UtilisateursViewModel(_authService, scolariteService);
        var scol = new ScolariteViewModel(scolariteService);
        var caisse = new CaisseViewModel(caisseService, scolariteService, _authService);
        var evalService = new EvaluationService(_db, impressionService);
        var notes = new NotesViewModel(evalService, scolariteService, impressionService);
        var paieService = new PaieService(_db);
        var paie = new PaieViewModel(paieService, scolariteService, evalService, _authService);
        var vieScolService = new VieScolaireService(_db);
        var vieScol = new VieScolaireViewModel(vieScolService, scolariteService);
        var edt = new EmploiDuTempsViewModel(new EmploiDuTempsService(_db), scolariteService, paieService, impressionService);

        var synchroService = new SynchroService(
            _db,
            _etablissementService,
            scolariteService,
            caisseService,
            evalService,
            impressionService,
            _tempDbPath);

        var shell = new ShellViewModel(
            tdb, svg, users, scol, caisse, notes, paie, vieScol, edt, _etablissementService, () => { }, () => { }, synchroService);

        // 1. Censeur ne peut pas synchroniser
        var censeur = _authService.CreerUtilisateur("censeur_sync", "M. Le Censeur", "Censeur123456!", Roles.Censeur);
        shell.Initialiser(new SessionUtilisateur(censeur));
        Assert.False(shell.PeutSynchroniser);

        // 2. Économe ne peut pas synchroniser
        var econome = _authService.CreerUtilisateur("econome_sync", "M. L'Econome", "Econome123456!", Roles.Econome);
        shell.Initialiser(new SessionUtilisateur(econome));
        Assert.False(shell.PeutSynchroniser);

        // 3. Promoteur peut synchroniser
        var promoteur = _authService.CreerUtilisateur("promoteur_sync", "M. Le Promoteur", "Promoteur123456!", Roles.Promoteur);
        shell.Initialiser(new SessionUtilisateur(promoteur));
        Assert.True(shell.PeutSynchroniser);

        // 4. Principal peut synchroniser et lancer l'export local
        var admin = _authService.Connecter("admin", "Admin123456!");
        shell.Initialiser(admin);
        Assert.True(shell.PeutSynchroniser);
        Assert.Equal("Aucune copie publiée", shell.TexteDerniereSynchro);

        shell.SynchroniserCommand.Execute(null);

        Assert.True(shell.EstSuccesSynchro);
        Assert.Contains("Copie enregistrée", shell.MessageSynchro);
        Assert.StartsWith("Dernière copie :", shell.TexteDerniereSynchro);
        Assert.NotNull(synchroService.DerniereExportation);
    }

    public void Dispose()

    {
        _db.Dispose();
        try
        {
            if (File.Exists(_tempDbPath)) File.Delete(_tempDbPath);
            var wal = _tempDbPath + "-wal";
            if (File.Exists(wal)) File.Delete(wal);
            var shm = _tempDbPath + "-shm";
            if (File.Exists(shm)) File.Delete(shm);
        }
        catch { }
    }

    private static string TrouverRacine()
    {
        var d = new DirectoryInfo(AppContext.BaseDirectory);
        while (d is not null)
        {
            if (File.Exists(Path.Combine(d.FullName, "sql", "schema.sql"))) return d.FullName;
            d = d.Parent;
        }
        throw new InvalidOperationException("Racine introuvable.");
    }
}
