using System.Globalization;
using System.Net;
using System.Text;
using NsandaGest.Core.Domain;

namespace NsandaGest.Portail;

public sealed record EspaceParent(
    Utilisateur Utilisateur,
    Etablissement Etb,
    AnneeScolaire Annee,
    IReadOnlyList<EleveInscrit> Enfants,
    Dictionary<string, IReadOnlyList<LigneEcheancierInfo>> Echeanciers,
    IReadOnlyList<SequenceInfo> SequencesVerrouillees,
    Dictionary<string, IReadOnlyList<AbsenceInfo>> Absences,
    Dictionary<string, IReadOnlyList<SanctionInfo>> Sanctions,
    Dictionary<string, IReadOnlyList<BulletinSynthese>> NotesParEnfant,
    Dictionary<string, GrilleEdt> EdtParClasse,
    Dictionary<string, SuiviTransportEnfant>? Transports = null,
    string Langue = "fr");

public static class PortailParent
{
    public const string PageAccueil = "accueil";
    public const string PageDossier = "dossier";
    public const string PageNotes = "notes";
    public const string PageScolarite = "scolarite";
    public const string PageEdt = "edt";
    public const string PageVie = "vie";
    public const string PageTransport = "transport";

    public static IReadOnlyList<(string Cle, string Libelle, string Chemin)> SousMenus => SousMenusPour("fr");

    public static IReadOnlyList<(string Cle, string Libelle, string Chemin)> SousMenusPour(string langue) =>
    [
        (PageDossier, Tx(langue, "Dossier", "File"), ""),
        (PageNotes, Tx(langue, "Notes", "Marks"), "/notes"),
        (PageScolarite, Tx(langue, "Scolarité", "Fees"), "/scolarite"),
        (PageEdt, Tx(langue, "Emploi du temps", "Timetable"), "/edt"),
        (PageVie, Tx(langue, "Vie scolaire", "School life"), "/vie"),
        (PageTransport, Tx(langue, "Transport", "Transport"), "/transport")
    ];

    public static EleveInscrit? ChoisirEnfant(IReadOnlyList<EleveInscrit> enfants, string? inscriptionId)
    {
        if (enfants.Count == 0) return null;
        if (!string.IsNullOrWhiteSpace(inscriptionId))
        {
            var trouve = enfants.FirstOrDefault(e => e.InscriptionId == inscriptionId);
            if (trouve is not null) return trouve;
        }
        return enfants[0];
    }

    public static EleveInscrit? EnfantSuivant(IReadOnlyList<EleveInscrit> enfants, string inscriptionId)
    {
        if (enfants.Count < 2) return null;
        var i = enfants.ToList().FindIndex(e => e.InscriptionId == inscriptionId);
        if (i < 0) return enfants[0];
        return enfants[(i + 1) % enfants.Count];
    }

    public static EleveInscrit? EnfantPrecedent(IReadOnlyList<EleveInscrit> enfants, string inscriptionId)
    {
        if (enfants.Count < 2) return null;
        var i = enfants.ToList().FindIndex(e => e.InscriptionId == inscriptionId);
        if (i < 0) return enfants[^1];
        return enfants[(i - 1 + enfants.Count) % enfants.Count];
    }

    public static string UrlEnfant(string inscriptionId, string suffixe = "")
        => $"/parent/enfant/{Uri.EscapeDataString(inscriptionId)}{suffixe}";

    public static string Accueil(EspaceParent espace, string? inscriptionId = null)
    {
        var enfant = ChoisirEnfant(espace.Enfants, inscriptionId);
        var corps = new StringBuilder();
        corps.Append($"""
            <section class="hero">
                <p class="rubrique">{Tx(espace, "Espace familles", "Family space")}</p>
                <h1>{Tx(espace, "Bienvenue", "Welcome")}, {H(espace.Utilisateur.NomComplet)}</h1>
                <p class="lead">{Tx(espace, "Un dossier à la fois. Vous ouvrez l'enfant, puis ses notes, sa scolarité, son emploi du temps, sa vie scolaire ou son transport.", "One child at a time. Open the file, then marks, fees, timetable, school life or transport.")}</p>
            </section>
            """);

        if (enfant is null)
        {
            corps.Append("""
                <section class="carte">
                    <h2>Aucun enfant rattaché</h2>
                    <p class="muet">Le secrétariat peut lier les dossiers à ce compte.</p>
                </section>
                """);
            return Cadre(espace, null, PageAccueil, "Accueil", corps.ToString());
        }

        var suivant = EnfantSuivant(espace.Enfants, enfant.InscriptionId);
        var badge = enfant.Solde == 0
            ? "<span class=\"badge vert\">Scolarité à jour</span>"
            : $"<span class=\"badge bleu\">Reste dû : {Fcfa(enfant.Solde)}</span>";
        var suivantHtml = suivant is null
            ? ""
            : $"""<a class="btn-ligne" href="/parent?e={Uri.EscapeDataString(suivant.InscriptionId)}">{Tx(espace, "Voir le suivant", "See next child")}</a>""";

        corps.Append($"""
            <section class="carte dossier">
                <p class="rubrique">Enfant {IndexEnfant(espace.Enfants, enfant.InscriptionId)} / {espace.Enfants.Count}</p>
                <h2>{H(enfant.NomComplet)}</h2>
                <p class="muet">{H(enfant.Matricule)} · {H(enfant.ClasseLibelle)}</p>
                <div class="actions">{badge}</div>
                <div class="actions">
                    <a class="btn" href="{UrlEnfant(enfant.InscriptionId)}">{Tx(espace, "Ouvrir le dossier", "Open the file")}</a>
                    {suivantHtml}
                </div>
            </section>
            """);

        return Cadre(espace, null, PageAccueil, "Accueil", corps.ToString());
    }

    public static string Dossier(EspaceParent espace, string inscriptionId)
    {
        var enfant = ChoisirEnfant(espace.Enfants, inscriptionId);
        if (enfant is null || enfant.InscriptionId != inscriptionId)
            return Accueil(espace);

        var corps = new StringBuilder();
        corps.Append(EnteteEnfant(espace, enfant, "Dossier"));
        corps.Append("""
            <p class="fil">Accueil / Dossier</p>
            <section class="sous-menu-grille">
            """);

        foreach (var (cle, libelle, chemin) in SousMenusPour(espace.Langue).Where(s => s.Cle != PageDossier))
        {
            var texte = cle switch
            {
                PageNotes => Tx(espace, "Moyennes et bulletins dès la clôture de séquence.", "Averages and reports once the sequence is closed."),
                PageScolarite => Tx(espace, "Versements, échéancier et reste dû.", "Payments, instalments and remaining balance."),
                PageEdt => Tx(espace, "La grille de la semaine, lundi à vendredi.", "The weekly grid, Monday to Friday."),
                PageVie => Tx(espace, "Absences et sanctions enregistrées.", "Recorded absences and sanctions."),
                PageTransport => Tx(espace, "Circuit, arrêt, horaires et statut du bus aujourd'hui.", "Route, stop, times and today's bus status."),
                _ => ""
            };
            corps.Append($"""
                <a class="tuile" href="{UrlEnfant(enfant.InscriptionId, chemin)}">
                    <strong>{H(libelle)}</strong>
                    <span>{texte}</span>
                </a>
                """);
        }

        corps.Append("</section>");
        corps.Append($"""
            <section class="carte">
                <h3>Identité</h3>
                <dl class="fiche">
                    <div><dt>Nom</dt><dd>{H(enfant.NomComplet)}</dd></div>
                    <div><dt>Matricule</dt><dd>{H(enfant.Matricule)}</dd></div>
                    <div><dt>Classe</dt><dd>{H(enfant.ClasseLibelle)}</dd></div>
                    <div><dt>Tuteur</dt><dd>{H(enfant.TuteurNom)}</dd></div>
                </dl>
                <p class="muet">Ce dossier n'est visible que par le parent lié. Lecture seule.</p>
            </section>
            """);

        return Cadre(espace, enfant, PageDossier, $"Dossier · {enfant.NomComplet}", corps.ToString());
    }

    public static string Notes(EspaceParent espace, string inscriptionId)
    {
        var enfant = ChoisirEnfant(espace.Enfants, inscriptionId);
        if (enfant is null || enfant.InscriptionId != inscriptionId)
            return Accueil(espace);

        var sb = new StringBuilder();
        sb.Append(EnteteEnfant(espace, enfant, "Notes"));
        sb.Append("<p class=\"fil\">Accueil / Dossier / Notes</p>");

        if (espace.NotesParEnfant.TryGetValue(enfant.InscriptionId, out var bulletins) && bulletins.Count > 0)
        {
            foreach (var bulletin in bulletins)
            {
                sb.Append($"""
                    <section class="carte">
                        <h3>{H(bulletin.SequenceLibelle)}</h3>
                        <p>Moyenne {Note(bulletin.MoyenneGenerale)} / 20
                        {(bulletin.Rang is int rang ? $" · rang {rang}/{bulletin.EffectifClasse}" : "")}
                        {(string.IsNullOrWhiteSpace(bulletin.Mention) ? "" : $" · {H(bulletin.Mention)}")}</p>
                        <div class="table-scroll"><table>
                            <thead><tr><th>Matière</th><th>INT</th><th>DEV</th><th>SEQ</th><th>Moy.</th><th>Coef.</th></tr></thead>
                            <tbody>
                    """);
                foreach (var ligne in bulletin.LignesMatieres)
                {
                    sb.Append($"""
                        <tr>
                            <td>{H(ligne.MatiereLibelle)}</td>
                            <td>{Note(ligne.NoteInt)}</td>
                            <td>{Note(ligne.NoteDev)}</td>
                            <td>{Note(ligne.NoteSeq)}</td>
                            <td><strong>{Note(ligne.Moyenne)}</strong></td>
                            <td>{ligne.Coefficient}</td>
                        </tr>
                        """);
                }
                sb.Append("</tbody></table></div>");
                sb.Append($"""
                    <a class="btn" href="/parent/bulletin?inscriptionId={Uri.EscapeDataString(enfant.InscriptionId)}&sequenceId={Uri.EscapeDataString(bulletin.SequenceId)}">Télécharger le bulletin PDF</a>
                    </section>
                    """);
            }
        }
        else
        {
            sb.Append("<section class=\"carte\"><p class=\"muet\">Les notes apparaissent ici dès qu'une séquence est clôturée. Une case vide n'est pas un zéro.</p></section>");
        }

        return Cadre(espace, enfant, PageNotes, $"Notes · {enfant.NomComplet}", sb.ToString());
    }

    public static string Scolarite(EspaceParent espace, string inscriptionId)
    {
        var enfant = ChoisirEnfant(espace.Enfants, inscriptionId);
        if (enfant is null || enfant.InscriptionId != inscriptionId)
            return Accueil(espace);

        var sb = new StringBuilder();
        sb.Append(EnteteEnfant(espace, enfant, "Scolarité"));
        sb.Append("<p class=\"fil\">Accueil / Dossier / Scolarité</p>");
        var badge = enfant.Solde == 0
            ? "<span class=\"badge vert\">Scolarité à jour</span>"
            : $"<span class=\"badge bleu\">Reste dû : {Fcfa(enfant.Solde)}</span>";
        sb.Append($"""
            <section class="carte">
                <div class="actions">{badge}</div>
                <h3>Échéancier</h3>
                <div class="table-scroll"><table>
                    <thead><tr><th>Poste</th><th>Dû</th><th>Réglé</th><th>Solde</th></tr></thead>
                    <tbody>
            """);

        if (espace.Echeanciers.TryGetValue(enfant.InscriptionId, out var lignes))
        {
            foreach (var ligne in lignes)
            {
                var couleur = ligne.Solde > 0 ? "#E65A1F" : "#16A34A";
                sb.Append($"""
                    <tr>
                        <td>{H(ligne.PosteLibelle)}</td>
                        <td>{Fcfa(ligne.MontantDu)}</td>
                        <td>{Fcfa(ligne.MontantRegle)}</td>
                        <td style="color:{couleur};font-weight:700">{Fcfa(ligne.Solde)}</td>
                    </tr>
                    """);
            }
        }

        sb.Append("</tbody></table></div></section>");
        return Cadre(espace, enfant, PageScolarite, $"Scolarité · {enfant.NomComplet}", sb.ToString());
    }

    public static string EmploiDuTemps(EspaceParent espace, string inscriptionId)
    {
        var enfant = ChoisirEnfant(espace.Enfants, inscriptionId);
        if (enfant is null || enfant.InscriptionId != inscriptionId)
            return Accueil(espace);

        var sb = new StringBuilder();
        sb.Append(EnteteEnfant(espace, enfant, "Emploi du temps"));
        sb.Append("<p class=\"fil\">Accueil / Dossier / Emploi du temps</p>");
        sb.Append("<section class=\"carte\">");
        sb.Append(HtmlEdt(espace.EdtParClasse.GetValueOrDefault(enfant.ClasseId), enfant.ClasseLibelle, espace.Langue));
        sb.Append("</section>");
        return Cadre(espace, enfant, PageEdt, $"Emploi du temps · {enfant.NomComplet}", sb.ToString());
    }

    public static string VieScolaire(EspaceParent espace, string inscriptionId)
    {
        var enfant = ChoisirEnfant(espace.Enfants, inscriptionId);
        if (enfant is null || enfant.InscriptionId != inscriptionId)
            return Accueil(espace);

        var sb = new StringBuilder();
        sb.Append(EnteteEnfant(espace, enfant, "Vie scolaire"));
        sb.Append("<p class=\"fil\">Accueil / Dossier / Vie scolaire</p>");

        sb.Append("<section class=\"carte\"><h3>Absences</h3>");
        if (espace.Absences.TryGetValue(enfant.InscriptionId, out var abs) && abs.Count > 0)
        {
            sb.Append("<div class=\"table-scroll\"><table><thead><tr><th>Date</th><th>Justifiée</th><th>Motif</th></tr></thead><tbody>");
            foreach (var a in abs)
            {
                sb.Append($"<tr><td>{H(a.DateAbsence)}</td><td>{(a.Justifiee ? "Oui" : "Non")}</td><td>{H(a.Motif ?? "")}</td></tr>");
            }
            sb.Append("</tbody></table></div>");
        }
        else
        {
            sb.Append("<p class=\"muet\">Aucune absence enregistrée.</p>");
        }
        sb.Append("</section>");

        sb.Append("<section class=\"carte\"><h3>Sanctions</h3>");
        if (espace.Sanctions.TryGetValue(enfant.InscriptionId, out var san) && san.Count > 0)
        {
            sb.Append("<div class=\"table-scroll\"><table><thead><tr><th>Date</th><th>Nature</th><th>Motif</th></tr></thead><tbody>");
            foreach (var s in san)
            {
                sb.Append($"<tr><td>{H(s.DateSanction)}</td><td>{H(s.NatureLibelle)}</td><td>{H(s.Motif)}</td></tr>");
            }
            sb.Append("</tbody></table></div>");
        }
        else
        {
            sb.Append("<p class=\"muet\">Aucune sanction enregistrée.</p>");
        }
        sb.Append("</section>");

        return Cadre(espace, enfant, PageVie, $"Vie scolaire · {enfant.NomComplet}", sb.ToString());
    }

    public static string Transport(EspaceParent espace, string inscriptionId)
    {
        var enfant = ChoisirEnfant(espace.Enfants, inscriptionId);
        if (enfant is null || enfant.InscriptionId != inscriptionId)
            return Accueil(espace);

        var suivi = SuiviDe(espace, enfant.InscriptionId);
        var sb = new StringBuilder();
        sb.Append(EnteteEnfant(espace, enfant, Tx(espace, "Transport", "Transport")));
        sb.Append($"<p class=\"fil\">{Tx(espace, "Accueil / Dossier / Transport", "Home / File / Transport")}</p>");

        if (!suivi.Inscrit)
        {
            sb.Append($"""
                <section class="carte">
                    <h3>{Tx(espace, "Pas encore inscrit au bus", "Not yet on a school bus")}</h3>
                    <p class="muet">{Tx(espace, "Le secrétariat peut inscrire l'enfant sur un circuit et un arrêt.", "The office can enrol the child on a route and a stop.")}</p>
                </section>
                """);
            return Cadre(espace, enfant, PageTransport, $"Transport · {enfant.NomComplet}", sb.ToString());
        }

        var statut = string.IsNullOrWhiteSpace(suivi.StatutDuJour)
            ? Tx(espace, "Pas de pointage aujourd'hui", "No update today")
            : StatutTransport.Libelle(suivi.StatutDuJour, espace.Langue);
        var badge = string.IsNullOrWhiteSpace(suivi.StatutDuJour)
            ? "bleu"
            : suivi.StatutDuJour == StatutTransport.Absent ? "bleu" : "vert";

        sb.Append($"""
            <section class="carte dossier">
                <p class="rubrique">{Tx(espace, "Statut du jour", "Today's status")}</p>
                <h2><span class="badge {badge}">{H(statut)}</span></h2>
                <p class="muet">{(string.IsNullOrWhiteSpace(suivi.HeureStatut) ? "" : $"{Tx(espace, "Dernière mise à jour", "Last update")} : {H(suivi.HeureStatut)}")}</p>
                <dl class="fiche">
                    <div><dt>{Tx(espace, "Circuit", "Route")}</dt><dd>{H(suivi.CircuitLibelle)}</dd></div>
                    <div><dt>{Tx(espace, "Arrêt", "Stop")}</dt><dd>{H(suivi.ArretLibelle)}</dd></div>
                    <div><dt>{Tx(espace, "Aller", "Morning")}</dt><dd>{H(suivi.HeureAller)}</dd></div>
                    <div><dt>{Tx(espace, "Retour", "Afternoon")}</dt><dd>{H(suivi.HeureRetour)}</dd></div>
                    <div><dt>{Tx(espace, "Véhicule", "Vehicle")}</dt><dd>{H(suivi.Vehicule ?? "—")}</dd></div>
                    <div><dt>{Tx(espace, "Chauffeur", "Driver")}</dt><dd>{H(suivi.Chauffeur ?? "—")} {H(suivi.TelephoneChauffeur ?? "")}</dd></div>
                    <div><dt>{Tx(espace, "Tarif", "Fee")}</dt><dd>{Tx(espace, "5 000 FCFA / mois, payé par trimestre (15 000 FCFA)", "5,000 FCFA / month, paid each term (15,000 FCFA)")}</dd></div>
                </dl>
            </section>
            """);

        sb.Append($"<section class=\"carte\"><h3>{Tx(espace, "Historique récent", "Recent history")}</h3>");
        if (suivi.Historique.Count == 0)
        {
            sb.Append($"<p class=\"muet\">{Tx(espace, "Aucun pointage pour le moment.", "No tracking yet.")}</p>");
        }
        else
        {
            sb.Append("<div class=\"table-scroll\"><table><thead><tr>");
            sb.Append($"<th>{Tx(espace, "Date", "Date")}</th><th>{Tx(espace, "Heure", "Time")}</th><th>{Tx(espace, "Statut", "Status")}</th></tr></thead><tbody>");
            foreach (var p in suivi.Historique)
            {
                sb.Append($"<tr><td>{H(p.DateIso)}</td><td>{H(p.Heure ?? "")}</td><td>{H(StatutTransport.Libelle(p.Statut, espace.Langue))}</td></tr>");
            }
            sb.Append("</tbody></table></div>");
        }
        sb.Append("</section>");

        return Cadre(espace, enfant, PageTransport, $"Transport · {enfant.NomComplet}", sb.ToString());
    }

    public static string Cadre(EspaceParent espace, EleveInscrit? enfant, string page, string titre, string corps)
    {
        var suivant = enfant is null ? null : EnfantSuivant(espace.Enfants, enfant.InscriptionId);
        var precedent = enfant is null ? null : EnfantPrecedent(espace.Enfants, enfant.InscriptionId);
        var navEnfant = "";
        if (enfant is not null)
        {
            var liens = new StringBuilder();
            foreach (var (cle, libelle, chemin) in SousMenusPour(espace.Langue))
            {
                var actif = page == cle ? " actif" : "";
                liens.Append($"<a class=\"sous{actif}\" href=\"{UrlEnfant(enfant.InscriptionId, chemin)}\">{H(libelle)}</a>");
            }
            navEnfant = $"<nav class=\"sous-nav\" aria-label=\"Dossier de {H(enfant.NomComplet)}\">{liens}</nav>";
        }

        var btnSuiv = suivant is null
            ? ""
            : $"<a class=\"btn-ligne\" href=\"{UrlEnfant(suivant.InscriptionId, SuffixePage(page))}\">{Tx(espace, "Voir le suivant", "See next child")}</a>";
        var btnPrec = precedent is null
            ? ""
            : $"<a class=\"btn-ligne\" href=\"{UrlEnfant(precedent.InscriptionId, SuffixePage(page))}\">{Tx(espace, "Voir le précédent", "See previous child")}</a>";

        return $$"""
<!DOCTYPE html>
<html lang="{{espace.Langue}}">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
    <meta name="theme-color" content="#0B0B0B">
    <title>{{H(titre)}} · {{H(espace.Etb.Sigle)}}</title>
    <link rel="icon" type="image/x-icon" href="/favicon.ico">
    <link rel="apple-touch-icon" href="/logo.png">
    <link rel="manifest" href="/manifest.json">
    <style>{{Css()}}</style>
</head>
<body class="site-parent">
    <header class="haut">
        <div class="haut-inner">
            <a class="logo" href="/parent"><span><img src="/logo.png" alt="CSPBN" style="width:100%;height:100%;object-fit:contain;padding:2px;" /></span> NSANDA-GEST</a>
            <nav class="menu" aria-label="{{Tx(espace, "Navigation principale", "Main navigation")}}">
                <a href="/parent" class="{{(page == PageAccueil ? "actif" : "")}}">{{Tx(espace, "Accueil", "Home")}}</a>
                {{(enfant is null ? "" : $"<a href=\"{UrlEnfant(enfant.InscriptionId)}\" class=\"{(page != PageAccueil ? "actif" : "")}\">{Tx(espace, "Dossier", "File")}</a>")}}
            </nav>
            <div class="haut-droite">
                <span class="langues"><a href="?lang=fr">FR</a> · <a href="?lang=en">EN</a></span>
                <span class="session">{{H(espace.Utilisateur.NomComplet)}}</span>
                <a class="btn-ligne clair" href="/deconnexion">{{Tx(espace, "Déconnexion", "Sign out")}}</a>
            </div>
        </div>
        {{navEnfant}}
    </header>
    <main class="contenu">
        <div class="nav-enfants">{{btnPrec}}{{btnSuiv}}</div>
        {{corps}}
    </main>
    <footer class="pied">
        <div class="pied-grille">
            <div>
                <strong>{{H(espace.Etb.Sigle)}}</strong>
                <p>{{H(espace.Etb.Denomination)}}</p>
                <p>{{H(espace.Etb.Localite)}} · Année {{H(espace.Annee.Code)}}</p>
            </div>
            <nav aria-label="{{Tx(espace, "Pied de page", "Footer")}}">
                <a href="/parent">{{Tx(espace, "Accueil", "Home")}}</a>
                {{(enfant is null ? "" : $"<a href=\"{UrlEnfant(enfant.InscriptionId, "/notes")}\">{Tx(espace, "Notes", "Marks")}</a><a href=\"{UrlEnfant(enfant.InscriptionId, "/scolarite")}\">{Tx(espace, "Scolarité", "Fees")}</a><a href=\"{UrlEnfant(enfant.InscriptionId, "/edt")}\">{Tx(espace, "Emploi du temps", "Timetable")}</a><a href=\"{UrlEnfant(enfant.InscriptionId, "/transport")}\">{Tx(espace, "Transport", "Transport")}</a>")}}
            </nav>
            <div>
                <p>{{Tx(espace, "Lecture seule. Publié depuis le poste de l'école.", "Read-only. Published from the school desk.")}}</p>
                <p>{{Tx(espace, "Hors ligne dès que la copie est sur cet appareil.", "Works offline once the copy is on this device.")}}</p>
            </div>
        </div>
        <p class="copie">© {{H(espace.Etb.Sigle)}} · Portail parents</p>
    </footer>
</body>
</html>
""";
    }

    private static string EnteteEnfant(EspaceParent espace, EleveInscrit enfant, string rubrique)
    {
        var suivant = EnfantSuivant(espace.Enfants, enfant.InscriptionId);
        var suivantHtml = suivant is null
            ? ""
            : $"""<a class="btn-ligne" href="{UrlEnfant(suivant.InscriptionId, SuffixePage(rubrique))}">{Tx(espace, "Voir le suivant", "See next child")}</a>""";
        return $"""
            <section class="bande-enfant">
                <div>
                    <p class="rubrique">{H(rubrique)} · enfant {IndexEnfant(espace.Enfants, enfant.InscriptionId)} / {espace.Enfants.Count}</p>
                    <h1>{H(enfant.NomComplet)}</h1>
                    <p class="muet">{H(enfant.Matricule)} · {H(enfant.ClasseLibelle)}</p>
                </div>
                {suivantHtml}
            </section>
            """;
    }

    private static string SuffixePage(string page) => page switch
    {
        PageNotes or "Notes" => "/notes",
        PageScolarite or "Scolarité" => "/scolarite",
        PageEdt or "Emploi du temps" => "/edt",
        PageVie or "Vie scolaire" or "School life" => "/vie",
        PageTransport or "Transport" => "/transport",
        _ => ""
    };

    private static SuiviTransportEnfant SuiviDe(EspaceParent espace, string inscriptionId)
    {
        if (espace.Transports is not null && espace.Transports.TryGetValue(inscriptionId, out var suivi))
            return suivi;
        return SuiviTransportEnfant.Vide;
    }

    private static string Tx(EspaceParent espace, string fr, string en) => Tx(espace.Langue, fr, en);

    private static string Tx(string langue, string fr, string en)
        => langue == "en" ? en : fr;

    private static int IndexEnfant(IReadOnlyList<EleveInscrit> enfants, string id)
    {
        var i = enfants.ToList().FindIndex(e => e.InscriptionId == id);
        return i < 0 ? 1 : i + 1;
    }

    private static string HtmlEdt(GrilleEdt? grille, string classeLibelle, string langue = "fr")
    {
        if (grille is null || grille.Creneaux.Count == 0)
            return $"<p class=\"muet\">{Tx(langue, $"L'emploi du temps de {H(classeLibelle)} n'est pas encore disponible.", $"The timetable for {H(classeLibelle)} is not available yet.")}</p>";

        var parCellule = grille.Seances.ToDictionary(s => (s.Jour, s.CreneauId));
        var sb = new StringBuilder();
        sb.Append($"<div class=\"table-scroll\"><table class=\"edt\"><thead><tr><th>{Tx(langue, "Horaire", "Time")}</th>");
        for (var j = 1; j <= 5; j++)
            sb.Append($"<th>{H(JourSemaine.Libelle(j, langue))}</th>");
        sb.Append("</tr></thead><tbody>");
        foreach (var creneau in grille.Creneaux)
        {
            sb.Append($"<tr><td class=\"heure\">{H(creneau.Plage)}<br><span class=\"muet\">{H(creneau.LibellePour(langue))}</span></td>");
            for (var jour = 1; jour <= 5; jour++)
            {
                if (creneau.EstPause) { sb.Append($"<td class=\"pause\">{Tx(langue, "Pause", "Break")}</td>"); continue; }
                if (parCellule.TryGetValue((jour, creneau.Id), out var seance))
                {
                    var salle = string.IsNullOrWhiteSpace(seance.Salle) ? "" : $"<span class=\"prof\">{H(seance.Salle)}</span>";
                    sb.Append($"<td><span class=\"matiere\">{H(seance.MatiereLibelle)}</span><span class=\"prof\">{H(seance.AgentNomComplet)}</span>{salle}</td>");
                }
                else sb.Append("<td></td>");
            }
            sb.Append("</tr>");
        }
        sb.Append("</tbody></table></div>");
        return sb.ToString();
    }

    private static string H(string texte) => WebUtility.HtmlEncode(texte);
    private static string Fcfa(int montant) => $"{montant.ToString("N0", new CultureInfo("fr-FR"))} FCFA";
    private static string Note(decimal? note) =>
        note.HasValue ? note.Value.ToString("0.0", CultureInfo.GetCultureInfo("fr-FR")) : "—";

    private static string Css() => """
        :root { --encre:#0E1726; --bleu:#E65A1F; --vert:#16A34A; --papier:#F1F5F9; --muet:#94A3B8; --police:Inter,Ubuntu,"Noto Sans",sans-serif; }
        * { box-sizing:border-box; margin:0; padding:0; }
        body.site-parent { font-family:var(--police); background:var(--papier); color:#1E293B; min-height:100vh; display:flex; flex-direction:column; }
        a { color:var(--bleu); }
        .haut { background:var(--encre); color:#fff; }
        .haut-inner { max-width:1080px; margin:0 auto; padding:16px 22px; display:flex; align-items:center; gap:22px; flex-wrap:wrap; }
        .logo { color:#fff; text-decoration:none; font-weight:800; letter-spacing:0.04em; display:flex; align-items:center; gap:10px; }
        .logo span { width:36px; height:36px; border-radius:10px; background:#fff; display:grid; place-items:center; overflow:hidden; }
        .menu { display:flex; gap:6px; }
        .menu a, .sous-nav a { color:#FED7AA; text-decoration:none; padding:8px 14px; border-radius:18px; font-weight:600; }
        .menu a.actif, .sous-nav a.actif, .menu a:hover, .sous-nav a:hover { background:var(--bleu); color:#fff; }
        .haut-droite { margin-left:auto; display:flex; align-items:center; gap:12px; }
        .session { color:#FED7AA; font-size:0.9rem; }
        .langues { font-weight:700; font-size:0.85rem; }
        .langues a { color:#fff; text-decoration:none; }
        .sous-nav { max-width:1080px; margin:0 auto; padding:0 22px 14px; display:flex; gap:6px; flex-wrap:wrap; border-top:1px solid #162032; }
        .contenu { flex:1; max-width:1080px; width:100%; margin:0 auto; padding:28px 22px 48px; }
        .nav-enfants { display:flex; gap:10px; justify-content:flex-end; margin-bottom:12px; }
        .hero { background:linear-gradient(90deg,#0E1726,#162032 55%,#E65A1F); color:#fff; border-radius:24px; padding:32px 28px; margin-bottom:22px; }
        .hero h1, .bande-enfant h1 { color:#fff; font-size:2rem; margin:6px 0 8px; }
        .lead { color:#FED7AA; max-width:36rem; }
        .rubrique { text-transform:uppercase; letter-spacing:0.08em; font-size:0.75rem; font-weight:700; color:#FED7AA; }
        .bande-enfant { background:var(--encre); color:#fff; border-radius:22px; padding:22px 24px; display:flex; justify-content:space-between; align-items:flex-end; gap:16px; margin-bottom:16px; }
        .carte, .dossier { background:#fff; border-radius:22px; padding:22px; margin-bottom:16px; box-shadow:0 10px 28px rgba(11,11,24,0.07); }
        .carte h2, .carte h3, .dossier h2 { margin-bottom:8px; }
        .muet { color:var(--muet); }
        .fil { font-size:0.85rem; color:var(--muet); margin:0 0 14px; }
        .badge { display:inline-block; border-radius:12px; padding:6px 10px; font-weight:700; font-size:0.9rem; }
        .badge.vert { background:#ECFDF3; color:var(--vert); }
        .badge.bleu { background:#FFF1EB; color:var(--bleu); }
        .actions { display:flex; gap:10px; flex-wrap:wrap; margin-top:14px; align-items:center; }
        .btn { display:inline-flex; align-items:center; justify-content:center; min-height:44px; padding:10px 18px; background:var(--bleu); color:#fff; border-radius:22px; text-decoration:none; font-weight:700; }
        .btn-ligne { display:inline-flex; align-items:center; min-height:40px; padding:8px 14px; border-radius:20px; text-decoration:none; font-weight:700; background:#FFF1EB; color:var(--encre); }
        .btn-ligne.clair { background:#1A1A22; color:#fff; }
        .sous-menu-grille { display:grid; grid-template-columns:repeat(2,1fr); gap:12px; margin-bottom:18px; }
        .tuile { background:#fff; border-radius:20px; padding:20px; text-decoration:none; color:inherit; box-shadow:0 10px 28px rgba(11,11,24,0.07); display:flex; flex-direction:column; gap:8px; min-height:120px; }
        .tuile strong { font-size:1.15rem; }
        .tuile span { color:var(--muet); }
        .fiche { display:grid; grid-template-columns:1fr 1fr; gap:12px; margin:14px 0; }
        .fiche dt { color:var(--muet); font-size:0.8rem; }
        .fiche dd { font-weight:700; }
        table { width:100%; border-collapse:collapse; font-size:0.95rem; }
        th { text-align:left; color:var(--muet); padding:8px; border-bottom:1px solid #F0F0F5; }
        td { padding:10px 8px; border-bottom:1px solid #F0F0F5; }
        .table-scroll { overflow-x:auto; }
        table.edt { min-width:640px; }
        table.edt th, table.edt td { border:1px solid #F0F0F5; vertical-align:top; }
        table.edt .heure { font-weight:700; background:#F7F7FB; }
        table.edt .pause { background:#F7F7FB; color:var(--muet); text-align:center; }
        .matiere { font-weight:700; display:block; }
        .prof { display:block; color:var(--muet); font-size:0.85rem; }
        .pied { background:var(--encre); color:#C7D2FE; padding:32px 22px 18px; margin-top:auto; }
        .pied-grille { max-width:1080px; margin:0 auto; display:grid; grid-template-columns:1.2fr 1fr 1fr; gap:24px; }
        .pied a { display:block; color:#fff; text-decoration:none; font-weight:600; margin:6px 0; }
        .pied strong { color:#fff; }
        .copie { max-width:1080px; margin:18px auto 0; font-size:0.8rem; color:#9CA3AF; }
        @media (max-width:800px) {
            .sous-menu-grille, .pied-grille, .fiche { grid-template-columns:1fr; }
            .haut-inner { flex-direction:column; align-items:flex-start; }
            .haut-droite { margin-left:0; }
            .bande-enfant { flex-direction:column; align-items:flex-start; }
        }
        """;
}
