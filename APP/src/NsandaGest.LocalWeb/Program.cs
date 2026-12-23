using System.Collections.Concurrent;
using System.Globalization;
using System.Net;
using System.Text;
using Microsoft.AspNetCore.Http;
using NsandaGest.Core.Calculs;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;
using NsandaGest.Data;

var builder = WebApplication.CreateBuilder(args);
builder.WebHost.UseUrls("http://0.0.0.0:8443");

var app = builder.Build();

var dataDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "NsandaGest");
var dbPath = Path.Combine(dataDir, "nsanda.db");
var db = File.Exists(dbPath) ? new Database(dbPath) : new Database("nsanda.db");

var svgDummy = new SauvegardeService(db);
var etablissementService = new EtablissementService(db, svgDummy);
var scolariteService = new ScolariteService(db);
var impressionService = new ImpressionService(db, etablissementService);
var evalService = new EvaluationService(db, impressionService);
var paieService = new PaieService(db);
var authService = new AuthService(db);
authService.CreerComptesDemonstrationSiAbsents();
impressionService.ConfigurerServices(db, etablissementService, evalService);

var sessions = new ConcurrentDictionary<string, SessionUtilisateur>();

app.MapGet("/", (HttpContext ctx) =>
{
    if (ObtenirSession(ctx, sessions) is not null)
        return Results.Redirect("/saisie");
    var html = GenererPageConnexion(null, etablissementService);
    return Results.Content(html, "text/html; charset=utf-8");
});

app.MapPost("/connexion", async (HttpContext ctx) =>
{
    var form = await ctx.Request.ReadFormAsync();
    var identifiant = form["identifiant"].ToString();
    var motDePasse = form["motDePasse"].ToString();
    try
    {
        var session = authService.Connecter(identifiant, motDePasse);
        var role = session.Utilisateur.Role;
        if (role is not (Roles.Enseignant or Roles.Censeur or Roles.Principal))
            throw new InvariantException("AUTH", "Ce compte ne saisit pas les notes sur le téléphone.");

        var token = Guid.NewGuid().ToString("N");
        sessions[token] = session;
        ctx.Response.Cookies.Append("nsanda_localweb_session", token, new CookieOptions
        {
            HttpOnly = true,
            SameSite = SameSiteMode.Lax
        });
        return Results.Redirect("/saisie");
    }
    catch (Exception ex)
    {
        var message = ex is InvariantException inv ? inv.Message : "Identifiant ou mot de passe incorrect.";
        var html = GenererPageConnexion(message, etablissementService);
        return Results.Content(html, "text/html; charset=utf-8");
    }
});

app.MapGet("/deconnexion", (HttpContext ctx) =>
{
    if (ctx.Request.Cookies.TryGetValue("nsanda_localweb_session", out var token) && token is not null)
        sessions.TryRemove(token, out _);
    ctx.Response.Cookies.Delete("nsanda_localweb_session");
    return Results.Redirect("/");
});

app.MapGet("/saisie", (HttpContext ctx) =>
{
    var session = ObtenirSession(ctx, sessions);
    if (session is null)
        return Results.Redirect("/");

    var seqId = ctx.Request.Query["seqId"].ToString();
    var clsId = ctx.Request.Query["clsId"].ToString();
    var matId = ctx.Request.Query["matId"].ToString();

    var classes = scolariteService.ListerClasses().Where(ContexteSession.ClasseVisible).ToList();
    var sousSystemeGet = classes.FirstOrDefault(c => c.Id == clsId)?.SousSysteme
        ?? ContexteSession.Courant?.SousSysteme
        ?? classes.FirstOrDefault()?.SousSysteme;
    var sequences = SequenceInfo.PeriodesPour(evalService.ListerSequences(), sousSystemeGet).ToList();
    var matieres = evalService.ListerMatieres();
    if (classes.FirstOrDefault(c => c.Id == clsId) is { } classeGet)
        matieres = matieres.Where(m => m.AdmisePour(classeGet)).ToList();

    if (session.Utilisateur.Role == Roles.Enseignant)
    {
        var affectations = paieService.ListerAffectationsEnseignant(session.Utilisateur.Id, session.Utilisateur.NomComplet);
        var classeIds = affectations.Select(a => a.ClasseId).ToHashSet();
        var matiereIds = affectations.Select(a => a.MatiereId).ToHashSet();
        classes = classes.Where(c => classeIds.Contains(c.Id)).ToList();
        matieres = matieres.Where(m => matiereIds.Contains(m.Id)).ToList();
    }

    seqId = string.IsNullOrWhiteSpace(seqId) ? sequences.FirstOrDefault()?.Id : seqId;
    clsId = string.IsNullOrWhiteSpace(clsId) ? classes.FirstOrDefault()?.Id : clsId;
    matId = string.IsNullOrWhiteSpace(matId) ? matieres.FirstOrDefault()?.Id : matId;

    var estVerrouillee = sequences.FirstOrDefault(s => s.Id == seqId)?.Verrouillee ?? false;
    var eleves = string.IsNullOrWhiteSpace(clsId)
        ? Array.Empty<EleveInscrit>()
        : scolariteService.Rechercher(classeId: clsId);
    var notes = (string.IsNullOrWhiteSpace(seqId) || string.IsNullOrWhiteSpace(clsId) || string.IsNullOrWhiteSpace(matId))
        ? Array.Empty<NoteSaisie>()
        : evalService.ObtenirNotesClasseMatiere(seqId, clsId, matId);

    var html = GenererPageSaisie(session, etablissementService.ObtenirEtablissement(), sequences, classes, matieres, seqId, clsId, matId, estVerrouillee, eleves, notes, null, null);
    return Results.Content(html, "text/html; charset=utf-8");
});

app.MapPost("/saisie", async (HttpContext ctx) =>
{
    var session = ObtenirSession(ctx, sessions);
    if (session is null)
        return Results.Redirect("/");

    var form = await ctx.Request.ReadFormAsync();
    var seqId = form["seqId"].ToString();
    var clsId = form["clsId"].ToString();
    var matId = form["matId"].ToString();

    var classes = scolariteService.ListerClasses().Where(ContexteSession.ClasseVisible).ToList();
    var sousSystemePost = classes.FirstOrDefault(c => c.Id == clsId)?.SousSysteme
        ?? ContexteSession.Courant?.SousSysteme
        ?? classes.FirstOrDefault()?.SousSysteme;
    var sequences = SequenceInfo.PeriodesPour(evalService.ListerSequences(), sousSystemePost).ToList();
    var matieres = evalService.ListerMatieres();
    if (classes.FirstOrDefault(c => c.Id == clsId) is { } classeFiltree)
        matieres = matieres.Where(m => m.AdmisePour(classeFiltree)).ToList();
    var estVerrouillee = sequences.FirstOrDefault(s => s.Id == seqId)?.Verrouillee ?? false;
    var eleves = scolariteService.Rechercher(classeId: clsId);

    if (estVerrouillee)
    {
        var notesLues = evalService.ObtenirNotesClasseMatiere(seqId, clsId, matId);
        var htmlVerrou = GenererPageSaisie(session, etablissementService.ObtenirEtablissement(), sequences, classes, matieres, seqId, clsId, matId, true, eleves, notesLues, null, "La séquence est verrouillée. Saisie interdite.");
        return Results.Content(htmlVerrou, "text/html; charset=utf-8");
    }

    string? erreur = null;
    var lignes = new List<(string EleveId, string TypeEval, decimal? Note)>();
    try
    {
        foreach (var el in eleves)
        {
            var classePost = scolariteService.ListerClasses().FirstOrDefault(c => c.Id == clsId);
            if (classePost is not null && Pedagogie.EstAnglophone(classePost.SousSysteme))
            {
                lignes.Add((el.EleveId, TypeEval.Ca, LireNote(form[$"note_{el.EleveId}_CA"].ToString())));
                lignes.Add((el.EleveId, TypeEval.Exam, LireNote(form[$"note_{el.EleveId}_EXAM"].ToString())));
            }
            else
            {
                lignes.Add((el.EleveId, TypeEval.Interrogation, LireNote(form[$"note_{el.EleveId}_INT"].ToString())));
                lignes.Add((el.EleveId, TypeEval.Devoir, LireNote(form[$"note_{el.EleveId}_DEV"].ToString())));
                lignes.Add((el.EleveId, TypeEval.Sequentialle, LireNote(form[$"note_{el.EleveId}_SEQ"].ToString())));
            }
        }

        evalService.EnregistrerGrille(seqId, matId, clsId, lignes, session);
    }
    catch (Exception ex)
    {
        erreur = ex.Message;
    }

    var notes = evalService.ObtenirNotesClasseMatiere(seqId, clsId, matId);
    var html = GenererPageSaisie(
        session,
        etablissementService.ObtenirEtablissement(),
        sequences,
        classes,
        matieres,
        seqId,
        clsId,
        matId,
        estVerrouillee,
        eleves,
        notes,
        erreur is null ? "Grille enregistrée." : null,
        erreur);
    return Results.Content(html, "text/html; charset=utf-8");
});

app.Run();

static SessionUtilisateur? ObtenirSession(HttpContext ctx, ConcurrentDictionary<string, SessionUtilisateur> sessions)
{
    if (!ctx.Request.Cookies.TryGetValue("nsanda_localweb_session", out var token) || token is null)
        return null;
    return sessions.TryGetValue(token, out var session) ? session : null;
}

static decimal? LireNote(string? raw)
{
    if (string.IsNullOrWhiteSpace(raw))
        return null;
    if (!decimal.TryParse(raw.Replace(',', '.'), NumberStyles.Number, CultureInfo.InvariantCulture, out var v))
        throw new InvariantException("I6", $"Note invalide : {raw}");
    if (v < 0 || v > 20)
        throw new InvariantException("I6", $"Note invalide : {raw}");
    return v;
}

static string GenererPageConnexion(string? erreur, IEtablissementService etbService)
{
    var etb = etbService.ObtenirEtablissement();
    var errHtml = string.IsNullOrWhiteSpace(erreur) ? "" :
        $"<div class='alerte-err'>{WebUtility.HtmlEncode(erreur)}</div>";

    return $$"""
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>NSANDA-GEST — Saisie enseignants</title>
        <style>
            * { box-sizing: border-box; }
            body { margin: 0; font-family: Inter, Ubuntu, 'Noto Sans', sans-serif; background: linear-gradient(135deg,#C9C4F0,#E8E4FF 50%,#B8C4FF); min-height: 100vh; display: grid; place-items: center; padding: 20px; }
            .cadre { width: min(880px, 100%); display: grid; grid-template-columns: 1.1fr 0.9fr; background: #fff; border-radius: 32px; overflow: hidden; box-shadow: 0 28px 70px rgba(11,11,24,.18); min-height: 520px; }
            .gauche { background: linear-gradient(160deg,#07070C,#141836 45%,#2F5CFF); color: #fff; padding: 36px 32px; display: flex; flex-direction: column; justify-content: space-between; }
            .marque { width: 48px; height: 48px; border-radius: 16px; background: #2F5CFF; display: grid; place-items: center; font-weight: 800; font-size: 1.4rem; }
            h1 { margin: 14px 0 8px; font-size: 2rem; }
            .gauche p { color: #C7D2FE; margin: 0 0 10px; }
            .point { background: rgba(255,255,255,.12); border-radius: 16px; padding: 12px 14px; margin-top: 10px; color: #E0E7FF; }
            .droite { background: #F6F5FF; padding: 36px 28px; }
            label { font-weight: 700; display: block; margin: 16px 0 6px; color: #374151; }
            input { width: 100%; min-height: 48px; border: 0; border-radius: 24px; background: #F7F7FB; padding: 12px 16px; font-size: 16px; font-family: inherit; }
            .champ-mdp { display: flex; gap: 8px; }
            .btn-mdp { min-width: 104px; min-height: 48px; border: 0; border-radius: 24px; background: #EEF0FF; font-weight: 600; cursor: pointer; }
            button.entrer { width: 100%; min-height: 50px; margin-top: 22px; border: 0; border-radius: 26px; background: #2F5CFF; color: #fff; font-weight: 700; font-size: 1.05rem; cursor: pointer; }
            .alerte-err { background: #FEF2F2; color: #DC2626; padding: 12px; border-radius: 16px; font-weight: 600; }
            @media (max-width: 720px) { .cadre { grid-template-columns: 1fr; } .gauche { min-height: 220px; } }
        </style>
    </head>
    <body>
        <div class="cadre">
            <div class="gauche">
                <div>
                    <div class="marque">N</div>
                    <h1>NSANDA-GEST</h1>
                    <p>Saisie des notes sur le hotspot du collège.</p>
                    <p style="color:#fff;font-weight:700;">{{WebUtility.HtmlEncode(etb.Denomination)}}</p>
                </div>
                <div>
                    <div class="point">1 · Interrogation, devoir, séquentielle.</div>
                    <div class="point">2 · Une case vide n'est pas un zéro.</div>
                    <div class="point">3 · Hors ligne, sur le réseau du poste.</div>
                </div>
            </div>
            <div class="droite">
                <div style="color:#2F5CFF;font-weight:700;font-size:.9rem;">Mode B · Téléphone</div>
                <h2 style="margin:6px 0 8px;">Ouvrir la session</h2>
                <p style="color:#9CA3AF;margin-top:0;">Identifiant personnel. On ne partage pas un mot de passe.</p>
                {{errHtml}}
                <form action="/connexion" method="post">
                    <label for="identifiant">Identifiant</label>
                    <input type="text" id="identifiant" name="identifiant" required autofocus>
                    <label for="motDePasse">Mot de passe</label>
                    <div class="champ-mdp">
                        <input type="password" id="motDePasse" name="motDePasse" required>
                        <button type="button" class="btn-mdp" onclick="basculerMotDePasse('motDePasse', this)">Afficher</button>
                    </div>
                    <button type="submit" class="entrer">Entrer dans NSANDA-GEST</button>
                </form>
                <script>
                    function basculerMotDePasse(id, bouton) {
                        var champ = document.getElementById(id);
                        var visible = champ.type === 'text';
                        champ.type = visible ? 'password' : 'text';
                        bouton.textContent = visible ? 'Afficher' : 'Masquer';
                    }
                </script>
            </div>
        </div>
    </body>
    </html>
    """;
}

static string GenererPageSaisie(
    SessionUtilisateur session,
    Etablissement etb,
    IReadOnlyList<SequenceInfo> sequences,
    IReadOnlyList<ClasseInfo> classes,
    IReadOnlyList<MatiereInfo> matieres,
    string? seqId,
    string? clsId,
    string? matId,
    bool estVerrouillee,
    IReadOnlyList<EleveInscrit> eleves,
    IReadOnlyList<NoteSaisie> notes,
    string? message,
    string? erreur)
{
    var notesMap = notes.ToDictionary(n => (n.EleveId, n.TypeEval), n => n.Valeur);
    var classeSel = classes.FirstOrDefault(c => c.Id == clsId);
    var anglo = classeSel is not null && Pedagogie.EstAnglophone(classeSel.SousSysteme);

    var seqOptions = new StringBuilder();
    foreach (var s in sequences)
    {
        var sel = s.Id == seqId ? "selected" : "";
        var lockSuffix = s.Verrouillee ? (anglo ? " (Locked)" : " (Verrouillée)") : "";
        seqOptions.AppendLine($"<option value='{s.Id}' {sel}>{WebUtility.HtmlEncode(s.LibellePour(classeSel?.SousSysteme))}{lockSuffix}</option>");
    }

    var clsOptions = new StringBuilder();
    foreach (var c in classes)
    {
        var sel = c.Id == clsId ? "selected" : "";
        clsOptions.AppendLine($"<option value='{c.Id}' {sel}>{WebUtility.HtmlEncode(c.Libelle)}</option>");
    }

    var matOptions = new StringBuilder();
    foreach (var m in matieres)
    {
        var sel = m.Id == matId ? "selected" : "";
        matOptions.AppendLine($"<option value='{m.Id}' {sel}>{WebUtility.HtmlEncode(m.Libelle)} (coeff {m.Coefficient})</option>");
    }

    var rows = new StringBuilder();
    foreach (var el in eleves)
    {
        string ro = estVerrouillee ? "readonly disabled" : "";
        if (anglo)
        {
            notesMap.TryGetValue((el.EleveId, TypeEval.Ca), out var vCa);
            notesMap.TryGetValue((el.EleveId, TypeEval.Exam), out var vEx);
            string sCa = vCa.HasValue ? vCa.Value.ToString("0.##", CultureInfo.InvariantCulture) : "";
            string sEx = vEx.HasValue ? vEx.Value.ToString("0.##", CultureInfo.InvariantCulture) : "";
            rows.AppendLine($"""
            <div class="eleve">
                <div class="eleve-id">
                    <strong>{WebUtility.HtmlEncode(el.Matricule)}</strong>
                    <span>{WebUtility.HtmlEncode(el.NomComplet)}</span>
                </div>
                <div class="eleve-notes">
                    <label>CA <input type="text" inputmode="decimal" name="note_{el.EleveId}_CA" value="{sCa}" class="note-input" {ro}></label>
                    <label>Exam <input type="text" inputmode="decimal" name="note_{el.EleveId}_EXAM" value="{sEx}" class="note-input" {ro}></label>
                </div>
            </div>
            """);
        }
        else
        {
            notesMap.TryGetValue((el.EleveId, TypeEval.Interrogation), out var vInt);
            notesMap.TryGetValue((el.EleveId, TypeEval.Devoir), out var vDev);
            notesMap.TryGetValue((el.EleveId, TypeEval.Sequentialle), out var vSeq);
            string sInt = vInt.HasValue ? vInt.Value.ToString("0.##", CultureInfo.InvariantCulture) : "";
            string sDev = vDev.HasValue ? vDev.Value.ToString("0.##", CultureInfo.InvariantCulture) : "";
            string sSeq = vSeq.HasValue ? vSeq.Value.ToString("0.##", CultureInfo.InvariantCulture) : "";
            rows.AppendLine($"""
            <div class="eleve">
                <div class="eleve-id">
                    <strong>{WebUtility.HtmlEncode(el.Matricule)}</strong>
                    <span>{WebUtility.HtmlEncode(el.NomComplet)}</span>
                </div>
                <div class="eleve-notes">
                    <label>INT <input type="text" inputmode="decimal" name="note_{el.EleveId}_INT" value="{sInt}" class="note-input" {ro}></label>
                    <label>DEV <input type="text" inputmode="decimal" name="note_{el.EleveId}_DEV" value="{sDev}" class="note-input" {ro}></label>
                    <label>SEQ <input type="text" inputmode="decimal" name="note_{el.EleveId}_SEQ" value="{sSeq}" class="note-input" {ro}></label>
                </div>
            </div>
            """);
        }
    }

    string msgHtml = string.IsNullOrWhiteSpace(message) ? "" :
        $"<div class='alerte-ok'>{WebUtility.HtmlEncode(message)}</div>";
    string errHtml = string.IsNullOrWhiteSpace(erreur) ? "" :
        $"<div class='alerte-err'>{WebUtility.HtmlEncode(erreur)}</div>";
    string verrouilleHtml = estVerrouillee
        ? "<div class='alerte-warn'>La séquence est verrouillée. Saisie interdite.</div>"
        : "";

    return $$"""
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Saisie des notes - NSANDA-GEST</title>
        <style>
            * { box-sizing: border-box; }
            body { font-family: Inter, Ubuntu, 'Noto Sans', sans-serif; background: #ECEAFF; color: #111; margin: 0; padding: 16px; }
            .header { display: flex; flex-direction: column; gap: 10px; background: linear-gradient(90deg,#0B0B12,#1D3BFF 62%,#6D7CFF); color: white; padding: 18px; margin: -16px -16px 16px; border-radius: 0 0 22px 22px; }
            .user-info { font-size: 1rem; color: #C7D2FE; }
            .user-info a { color: #fff; text-decoration: none; font-weight: 700; margin-left: 12px; }
            .kpis { display: grid; grid-template-columns: repeat(3,1fr); gap: 8px; margin-bottom: 14px; }
            .kpi { background: #fff; border-radius: 16px; padding: 12px; box-shadow: 0 8px 24px rgba(11,11,11,.06); }
            .kpi b { display: block; font-size: 1.2rem; }
            .kpi span { color: #9CA3AF; font-size: .85rem; }
            .card { background: #fff; padding: 18px; border-radius: 20px; box-shadow: 0 8px 24px rgba(11,11,11,.06); margin-bottom: 16px; }
            .filters { display: flex; flex-direction: column; gap: 12px; }
            .field { display: flex; flex-direction: column; gap: 6px; font-weight: 700; }
            select { min-height: 48px; padding: 10px 16px; border-radius: 24px; border: 0; font-size: 16px; font-family: inherit; background: #F7F7FB; }
            .eleve { display: flex; flex-direction: column; gap: 10px; padding: 14px 0; border-bottom: 1px solid #F0F0F5; }
            .eleve-id strong { color: #2F5CFF; }
            .eleve-id span { display: block; font-size: 1.15rem; font-weight: 700; }
            .eleve-notes { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; }
            .eleve-notes label { font-size: .9rem; color: #6B7280; display: flex; flex-direction: column; gap: 6px; }
            .note-input { width: 100%; min-height: 48px; text-align: center; border: 0; border-radius: 16px; font-size: 20px; font-weight: 700; font-family: inherit; background: #F7F7FB; }
            .btn-primary { background: #2F5CFF; color: white; border: 0; min-height: 48px; padding: 12px 20px; border-radius: 26px; font-weight: 700; font-size: 1.05rem; cursor: pointer; width: 100%; }
            .alerte-ok { background: #ECFDF3; color: #16A34A; padding: 12px; border-radius: 14px; margin-bottom: 12px; font-weight: 600; }
            .alerte-err { background: #FEF2F2; color: #DC2626; padding: 12px; border-radius: 14px; margin-bottom: 12px; font-weight: 600; }
            .alerte-warn { background: #FFFBEB; color: #B45309; padding: 12px; border-radius: 14px; margin-bottom: 12px; font-weight: 700; }
            @media (min-width: 720px) {
                .header { flex-direction: row; justify-content: space-between; align-items: center; }
                .filters { flex-direction: row; align-items: flex-end; }
                .field { flex: 1; }
                .eleve { flex-direction: row; align-items: center; justify-content: space-between; }
                .eleve-notes { width: 380px; }
                .btn-primary { width: auto; }
            }
        </style>
    </head>
    <body>
        <div class="header">
            <div>
                <h1 style="margin:0;font-size:1.6rem;color:#fff;">Saisie des notes</h1>
                <div style="color:#C7D2FE;">{{WebUtility.HtmlEncode(etb.Denomination)}}</div>
            </div>
            <div class="user-info">
                {{WebUtility.HtmlEncode(session.Utilisateur.NomComplet)}}
                <a href="/deconnexion">Sortir</a>
            </div>
        </div>
        <div class="kpis">
            <div class="kpi"><span>Élèves</span><b>{{eleves.Count}}</b></div>
            <div class="kpi"><span>Séquence</span><b>{{(estVerrouillee ? "Verrouillée" : "Ouverte")}}</b></div>
            <div class="kpi"><span>Barème</span><b>INT · DEV · SEQ</b></div>
        </div>
        {{msgHtml}}
        {{errHtml}}
        {{verrouilleHtml}}
        <div class="card">
            <form method="get" action="/saisie" class="filters">
                <div class="field"><label>Séquence</label><select name="seqId" onchange="this.form.submit()">{{seqOptions}}</select></div>
                <div class="field"><label>Classe</label><select name="clsId" onchange="this.form.submit()">{{clsOptions}}</select></div>
                <div class="field"><label>Matière</label><select name="matId" onchange="this.form.submit()">{{matOptions}}</select></div>
            </form>
        </div>
        <form method="post" action="/saisie">
            <input type="hidden" name="seqId" value="{{seqId}}">
            <input type="hidden" name="clsId" value="{{clsId}}">
            <input type="hidden" name="matId" value="{{matId}}">
            <div class="card">
                <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:10px;">
                    <strong>Grille de la classe</strong>
                    {{(estVerrouillee ? "" : "<button type='submit' class='btn-primary'>Enregistrer la grille</button>")}}
                </div>
                {{rows}}
            </div>
        </form>
    </body>
    </html>
    """;
}


