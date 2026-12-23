using System.Collections.Concurrent;
using System.Globalization;
using System.Net;
using System.Text;
using Microsoft.AspNetCore.Http;
using NsandaGest.Core;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;
using NsandaGest.Core.Services;
using NsandaGest.Data;
using ParentWeb = NsandaGest.Portail;

var builder = WebApplication.CreateBuilder(args);
builder.WebHost.UseUrls("http://127.0.0.1:8080");

var app = builder.Build();

var dataDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "NsandaGest");
var dbPath = Path.Combine(dataDir, "nsanda.db");

// Connexion en lecture seule
Database db;
bool baseExiste = File.Exists(dbPath);
if (baseExiste)
{
    db = new Database(dbPath);
}
else
{
    db = new Database("nsanda.db");
    baseExiste = File.Exists("nsanda.db");
}

var svgDummy = new SauvegardeService(db);
var etablissementService = new EtablissementService(db, svgDummy);
var scolariteService = new ScolariteService(db);
var impressionService = new ImpressionService(db, etablissementService);
var caisseService = new CaisseService(db, impressionService);
var evalService = new EvaluationService(db, impressionService);
var authService = new AuthService(db);
authService.CreerComptesDemonstrationSiAbsents();
var vieScolaireService = new VieScolaireService(db);
var edtService = new EmploiDuTempsService(db);
var transportService = new TransportService(db);
if (baseExiste) transportService.AssurerInscriptionDemonstration();
impressionService.ConfigurerServices(db, etablissementService, evalService);

var sessions = new ConcurrentDictionary<string, SessionUtilisateur>();

// -----------------------------------------------------------------------------
// Fichiers statiques et Logo officiel
// -----------------------------------------------------------------------------

app.MapGet("/logo.png", () =>
{
    var logoBytes = RessourcesEcole.LogoPng();
    if (logoBytes is not null)
        return Results.File(logoBytes, "image/png");

    var cheminWww = Path.Combine(AppContext.BaseDirectory, "wwwroot", "logo.png");
    if (File.Exists(cheminWww))
        return Results.File(cheminWww, "image/png");

    return Results.NotFound();
});

app.MapGet("/favicon.ico", () =>
{
    var cheminFavicon = Path.Combine(AppContext.BaseDirectory, "wwwroot", "favicon.ico");
    if (File.Exists(cheminFavicon))
        return Results.File(cheminFavicon, "image/x-icon");

    var logoBytes = RessourcesEcole.LogoPng();
    if (logoBytes is not null)
        return Results.File(logoBytes, "image/png");

    return Results.NotFound();
});

// -----------------------------------------------------------------------------
// PWA : manifest.json et sw.js
// -----------------------------------------------------------------------------

app.MapGet("/manifest.json", () => Results.Content("""
{
  "name": "NSANDA-GEST - Portail",
  "short_name": "NsandaPortail",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#F8FAFC",
  "theme_color": "#E65A1F",
  "icons": [
    {
      "src": "/logo.png",
      "sizes": "192x192 512x512",
      "type": "image/png"
    }
  ]
}
""", "application/manifest+json"));

app.MapGet("/sw.js", () => Results.Content("""
const CACHE_NAME = 'nsanda-portail-v3';
self.addEventListener('install', (e) => {
    self.skipWaiting();
});
self.addEventListener('activate', (e) => {
    e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE_NAME).map(k => caches.delete(k)))).then(() => clients.claim()));
});
self.addEventListener('fetch', (e) => {
    if (e.request.method !== 'GET') return;
    e.respondWith(
        fetch(e.request).then(response => {
            const clone = response.clone();
            caches.open(CACHE_NAME).then(cache => cache.put(e.request, clone));
            return response;
        }).catch(() => caches.match(e.request))
    );
});
""", "application/javascript"));

// -----------------------------------------------------------------------------
// Routes
// -----------------------------------------------------------------------------

app.MapGet("/", (HttpContext ctx) =>
{
    var session = ObtenirSession(ctx, sessions);
    if (session is not null)
    {
        return session.Utilisateur.Role == Roles.Promoteur
            ? Results.Redirect("/promoteur")
            : Results.Redirect("/parent");
    }

    if (!baseExiste)
    {
        return Results.Content(GenererPageAucuneCopie(), "text/html; charset=utf-8");
    }

    var html = GenererPageConnexion(null, etablissementService);
    return Results.Content(html, "text/html; charset=utf-8");
});

app.MapPost("/connexion", async (HttpContext ctx) =>
{
    var form = await ctx.Request.ReadFormAsync();
    var identifiant = form["identifiant"].ToString().Trim();
    var motDePasse = form["motDePasse"].ToString();

    try
    {
        var session = authService.Connecter(identifiant, motDePasse);
        var role = session.Utilisateur.Role;

        // Contrôle d'accès strict au portail : seuls PROMOTEUR et PARENT sont autorisés
        if (role != Roles.Promoteur && role != Roles.Parent)
        {
            return Results.Content(GenererPageConnexion("Ce portail en lecture est réservé aux parents d'élèves et au promoteur.", etablissementService), "text/html; charset=utf-8");
        }

        var token = Guid.NewGuid().ToString("N");
        sessions[token] = session;

        ctx.Response.Cookies.Append("nsanda_portail_session", token, new CookieOptions
        {
            HttpOnly = true,
            SameSite = SameSiteMode.Lax,
            Expires = DateTimeOffset.UtcNow.AddDays(7)
        });

        return role == Roles.Promoteur
            ? Results.Redirect("/promoteur")
            : Results.Redirect("/parent");
    }
    catch (InvariantException ex)
    {
        return Results.Content(GenererPageConnexion(ex.Message, etablissementService), "text/html; charset=utf-8");
    }
    catch (Exception)
    {
        return Results.Content(GenererPageConnexion("Identifiant ou mot de passe incorrect.", etablissementService), "text/html; charset=utf-8");
    }
});

app.MapGet("/deconnexion", (HttpContext ctx) =>
{
    if (ctx.Request.Cookies.TryGetValue("nsanda_portail_session", out var token) && token is not null)
    {
        sessions.TryRemove(token, out _);
    }
    ctx.Response.Cookies.Delete("nsanda_portail_session");
    return Results.Redirect("/");
});

// -----------------------------------------------------------------------------
// Espace Promoteur (Lecture seule : caisse du jour + impayés)
// -----------------------------------------------------------------------------
app.MapGet("/promoteur", (HttpContext ctx) =>
{
    var session = ObtenirSession(ctx, sessions);
    if (session is null || session.Utilisateur.Role != Roles.Promoteur)
    {
        return Results.Redirect("/");
    }

    var etb = etablissementService.ObtenirEtablissement();
    var annee = etablissementService.ObtenirAnneeEnCours();
    var caisse = caisseService.ObtenirEtatDuJour();
    var impayes = caisseService.Impayes();
    var eleves = scolariteService.Rechercher();
    var classes = scolariteService.ListerClasses();
    var ecritures = caisseService.ListerEcritures();
    var debut = DateTime.Today.AddDays(-13).ToString("yyyy-MM-dd", CultureInfo.InvariantCulture);
    var fin = DateTime.Today.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture);
    var absences = vieScolaireService.ListerAbsences(null, debut, fin);

    var html = GenererPagePromoteur(session.Utilisateur, etb, annee, caisse, impayes, eleves, classes, ecritures, absences);
    return Results.Content(html, "text/html; charset=utf-8");
});

// -----------------------------------------------------------------------------
// Espace Parent (Lecture seule : enfants liés, soldes, bulletins verrouillés)
// -----------------------------------------------------------------------------
app.MapGet("/parent", (HttpContext ctx) =>
{
    var espace = ChargerEspaceParent(ctx, sessions, authService, etablissementService, scolariteService, caisseService, evalService, vieScolaireService, edtService, transportService);
    if (espace is null) return Results.Redirect("/");
    return Results.Content(ParentWeb.PortailParent.Accueil(espace, ctx.Request.Query["e"]), "text/html; charset=utf-8");
});

app.MapGet("/parent/enfant/{id}", (HttpContext ctx, string id) =>
{
    var espace = ChargerEspaceParent(ctx, sessions, authService, etablissementService, scolariteService, caisseService, evalService, vieScolaireService, edtService, transportService);
    if (espace is null) return Results.Redirect("/");
    if (ParentWeb.PortailParent.ChoisirEnfant(espace.Enfants, id)?.InscriptionId != id)
        return Results.Redirect("/parent");
    return Results.Content(ParentWeb.PortailParent.Dossier(espace, id), "text/html; charset=utf-8");
});

app.MapGet("/parent/enfant/{id}/notes", (HttpContext ctx, string id) =>
{
    var espace = ChargerEspaceParent(ctx, sessions, authService, etablissementService, scolariteService, caisseService, evalService, vieScolaireService, edtService, transportService);
    if (espace is null) return Results.Redirect("/");
    if (ParentWeb.PortailParent.ChoisirEnfant(espace.Enfants, id)?.InscriptionId != id)
        return Results.Redirect("/parent");
    return Results.Content(ParentWeb.PortailParent.Notes(espace, id), "text/html; charset=utf-8");
});

app.MapGet("/parent/enfant/{id}/scolarite", (HttpContext ctx, string id) =>
{
    var espace = ChargerEspaceParent(ctx, sessions, authService, etablissementService, scolariteService, caisseService, evalService, vieScolaireService, edtService, transportService);
    if (espace is null) return Results.Redirect("/");
    if (ParentWeb.PortailParent.ChoisirEnfant(espace.Enfants, id)?.InscriptionId != id)
        return Results.Redirect("/parent");
    return Results.Content(ParentWeb.PortailParent.Scolarite(espace, id), "text/html; charset=utf-8");
});

app.MapGet("/parent/enfant/{id}/edt", (HttpContext ctx, string id) =>
{
    var espace = ChargerEspaceParent(ctx, sessions, authService, etablissementService, scolariteService, caisseService, evalService, vieScolaireService, edtService, transportService);
    if (espace is null) return Results.Redirect("/");
    if (ParentWeb.PortailParent.ChoisirEnfant(espace.Enfants, id)?.InscriptionId != id)
        return Results.Redirect("/parent");
    return Results.Content(ParentWeb.PortailParent.EmploiDuTemps(espace, id), "text/html; charset=utf-8");
});

app.MapGet("/parent/enfant/{id}/vie", (HttpContext ctx, string id) =>
{
    var espace = ChargerEspaceParent(ctx, sessions, authService, etablissementService, scolariteService, caisseService, evalService, vieScolaireService, edtService, transportService);
    if (espace is null) return Results.Redirect("/");
    if (ParentWeb.PortailParent.ChoisirEnfant(espace.Enfants, id)?.InscriptionId != id)
        return Results.Redirect("/parent");
    return Results.Content(ParentWeb.PortailParent.VieScolaire(espace, id), "text/html; charset=utf-8");
});

app.MapGet("/parent/enfant/{id}/transport", (HttpContext ctx, string id) =>
{
    var espace = ChargerEspaceParent(ctx, sessions, authService, etablissementService, scolariteService, caisseService, evalService, vieScolaireService, edtService, transportService);
    if (espace is null) return Results.Redirect("/");
    if (ParentWeb.PortailParent.ChoisirEnfant(espace.Enfants, id)?.InscriptionId != id)
        return Results.Redirect("/parent");
    return Results.Content(ParentWeb.PortailParent.Transport(espace, id), "text/html; charset=utf-8");
});

// Téléchargement sécurisé du bulletin (vérification d'isolation parent stricte)
app.MapGet("/parent/bulletin", (HttpContext ctx, string inscriptionId, string sequenceId) =>
{
    var session = ObtenirSession(ctx, sessions);
    if (session is null || session.Utilisateur.Role != Roles.Parent)
    {
        return Results.Unauthorized();
    }

    // 1. Contrôle d'isolation strict : vérifier que cet élève appartient au parent
    var eleveIds = authService.ObtenirEleveIdsParParent(session.Utilisateur.Id);
    var fiche = scolariteService.ObtenirFiche(inscriptionId);
    if (fiche is null || !eleveIds.Contains(fiche.EleveId))
    {
        // Tentative d'accès au bulletin d'un tiers -> 404, zéro fuite
        return Results.NotFound();
    }

    // 2. Vérifier que la séquence est bien verrouillée
    var seq = evalService.ListerSequences().FirstOrDefault(s => s.Id == sequenceId);
    if (seq is null || !seq.Verrouillee)
    {
        return Results.NotFound();
    }

    try
    {
        var pdfBytes = impressionService.BulletinPdf(inscriptionId, sequenceId);
        return Results.File(pdfBytes, "application/pdf", $"Bulletin_{fiche.Matricule}_{seq.Libelle.Replace(" ", "_")}.pdf");
    }
    catch
    {
        return Results.NotFound();
    }
});

app.Run();

// -----------------------------------------------------------------------------
// Fonctions d'aide et génération HTML
// -----------------------------------------------------------------------------

static SessionUtilisateur? ObtenirSession(HttpContext ctx, ConcurrentDictionary<string, SessionUtilisateur> sessions)
{
    if (ctx.Request.Cookies.TryGetValue("nsanda_portail_session", out var token) && token is not null)
    {
        if (sessions.TryGetValue(token, out var session))
        {
            return session;
        }
    }
    return null;
}

static string FormatFcfa(int montant) =>
    $"{montant.ToString("N0", new CultureInfo("fr-FR"))} FCFA";

static string GenererStylesCss() => """
    :root {
        --encre: #0E1726;
        --or: #E65A1F;
        --papier: #F1F5F9;
        --surface: #FFFFFF;
        --bordure: #E2E8F0;
        --texte: #1E293B;
        --muet: #94A3B8;
        --succes: #16A34A;
        --danger: #DC2626;
        --police: Inter, "Inter Display", Ubuntu, "Noto Sans", "DejaVu Sans", sans-serif;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html { font-size: 17px; -webkit-text-size-adjust: 100%; }
    body {
        font-family: var(--police);
        background-color: var(--papier);
        color: var(--texte);
        line-height: 1.55;
        padding-bottom: 48px;
        -webkit-font-smoothing: antialiased;
    }
    .header {
        background-color: var(--encre);
        color: white;
        padding: max(16px, env(safe-area-inset-top)) 16px 16px;
    }
    .header h1 { font-size: 1.35rem; font-weight: 700; color: white; line-height: 1.25; }
    .header p { font-size: 0.95rem; color: #FED7AA; margin-top: 4px; }
    .nav-bar {
        background-color: #E65A1F;
        padding: 12px 16px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 12px;
        flex-wrap: wrap;
        font-size: 0.95rem;
        color: #FFF1EB;
    }
    .nav-bar a {
        color: white;
        text-decoration: none;
        font-weight: 700;
        min-height: 44px;
        display: inline-flex;
        align-items: center;
    }
    .container { width: 100%; max-width: 1120px; margin: 0 auto; padding: 16px; }
    .login-ecran {
        min-height: 100vh;
        display: grid;
        place-items: center;
        padding: 24px;
        background: linear-gradient(135deg, #0E1726, #1E293B 50%, #2A1B16);
    }
    .login-carte {
        width: min(920px, 100%);
        display: grid;
        grid-template-columns: 1.1fr 0.9fr;
        background: white;
        border-radius: 32px;
        overflow: hidden;
        box-shadow: 0 28px 70px rgba(11,11,24,0.18);
        min-height: 520px;
    }
    .login-gauche {
        background: linear-gradient(160deg, #070A12, #162032 45%, #E65A1F);
        color: white;
        padding: 40px 36px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .login-gauche h1 { color: white; font-size: 2rem; margin: 12px 0 8px; }
    .login-gauche p { color: #FED7AA; }
    .login-point { background: rgba(255,255,255,0.12); border-radius: 16px; padding: 12px 14px; margin-top: 10px; }
    .login-droite { padding: 40px 32px; background: #F8FAFC; }
    .login-droite .carte { box-shadow: none; border: 0; margin: 0; }
    .dash-kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 16px; }
    .dash-grille { display: grid; grid-template-columns: 1.3fr 0.7fr; gap: 14px; }
    .legende { display: flex; flex-direction: column; gap: 8px; justify-content: center; }
    .legende span { display: flex; align-items: center; gap: 8px; font-size: 0.92rem; }
    .pastille { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
    @media (max-width: 800px) {
        .login-carte { grid-template-columns: 1fr; }
        .login-gauche { min-height: 220px; }
        .dash-kpis, .dash-grille, .tuiles { grid-template-columns: 1fr; }
    }
    .carte {
        background-color: var(--surface);
        border: 1px solid var(--bordure);
        border-radius: 20px;
        padding: 16px;
        margin-bottom: 16px;
        box-shadow: 0 8px 24px rgba(11,11,11,0.06);
    }
    .carte h2 {
        font-size: 1.15rem;
        font-weight: 700;
        color: var(--encre);
        margin-bottom: 12px;
        border-bottom: 1px solid var(--bordure);
        padding-bottom: 8px;
    }
    .carte h3 { font-size: 1.05rem; font-weight: 700; margin: 18px 0 8px; color: var(--encre); }
    .texte-muet { color: var(--muet); font-size: 0.95rem; }
    .champ { margin-bottom: 16px; }
    .champ label { display: block; font-size: 0.95rem; font-weight: 600; margin-bottom: 6px; color: var(--texte); }
    .champ input {
        width: 100%;
        min-height: 48px;
        padding: 12px 14px;
        border: none;
        border-radius: 24px;
        font-size: 16px;
        font-family: var(--police);
        background-color: #F7F7FB;
        color: var(--texte);
    }
    .champ-mdp { display: flex; gap: 8px; align-items: stretch; }
    .champ-mdp input { flex: 1; }
    .btn-mdp {
        min-height: 48px;
        min-width: 104px;
        padding: 10px 12px;
        background: #F7F7FB;
        color: var(--texte);
        border: none;
        border-radius: 24px;
        font-size: 0.95rem;
        font-family: var(--police);
        font-weight: 600;
        cursor: pointer;
    }
    .btn {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 100%;
        min-height: 48px;
        padding: 12px 16px;
        background-color: var(--or);
        color: white;
        border: none;
        border-radius: 24px;
        font-size: 1.05rem;
        font-family: var(--police);
        font-weight: 700;
        text-align: center;
        cursor: pointer;
        text-decoration: none;
    }
    .btn:active { background-color: #1E48F0; }
    .btn-pdf {
        display: flex;
        align-items: center;
        justify-content: center;
        width: 100%;
        min-height: 48px;
        padding: 12px 16px;
        background-color: var(--or);
        color: white;
        border-radius: 24px;
        text-decoration: none;
        font-size: 1rem;
        font-weight: 700;
        margin-top: 8px;
    }
    .grille-chiffres {
        display: grid;
        grid-template-columns: 1fr;
        gap: 10px;
        margin-bottom: 14px;
    }
    .case-chiffre {
        background-color: var(--papier);
        border: 1px solid var(--bordure);
        border-radius: 16px;
        padding: 14px 10px;
        text-align: center;
    }
    .case-chiffre .titre { font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muet); font-weight: 700; }
    .case-chiffre .valeur { font-size: 1.2rem; font-weight: 800; color: var(--encre); margin-top: 4px; }
    .erreur {
        background-color: #EEF0FF;
        border: 1px solid var(--or);
        color: var(--encre);
        padding: 12px 14px;
        border-radius: 16px;
        font-size: 0.95rem;
        font-weight: 600;
        margin-bottom: 14px;
    }
    .table-scroll { overflow-x: auto; -webkit-overflow-scrolling: touch; margin-top: 8px; }
    table.edt { min-width: 640px; border-collapse: collapse; font-size: 0.82rem; }
    table.edt th, table.edt td { border: 1px solid var(--bordure); padding: 6px 7px; vertical-align: top; }
    table.edt th { background: var(--papier); color: var(--muet); text-align: center; font-weight: 700; }
    table.edt td.heure { width: 88px; font-weight: 700; background: var(--papier); white-space: nowrap; }
    table.edt td.pause { background: #F3F4F6; color: var(--muet); text-align: center; }
    table.edt .matiere { font-weight: 700; color: var(--encre); }
    table.edt .prof { color: var(--muet); display: block; margin-top: 2px; }
    table { width: 100%; border-collapse: collapse; font-size: 0.95rem; }
    th { text-align: left; background-color: var(--papier); padding: 10px 8px; border-bottom: 1px solid var(--bordure); color: var(--muet); }
    td { padding: 10px 8px; border-bottom: 1px solid #E5E7EB; }
    .badge { display: inline-block; padding: 6px 10px; border-radius: 4px; font-size: 0.95rem; font-weight: 700; }
    .badge-solde-zero { background-color: #ECFDF3; color: var(--succes); }
    .badge-solde-du { background-color: #EEF0FF; color: var(--or); }
    .nav-parent {
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
        align-items: center;
    }
    .nav-parent a {
        color: #E0E7FF;
        text-decoration: none;
        font-weight: 600;
        min-height: 40px;
        padding: 8px 14px;
        border-radius: 20px;
        display: inline-flex;
        align-items: center;
    }
    .nav-parent a.actif, .nav-parent a:hover { background: #E65A1F; color: white; }
    .hero-parent {
        background: linear-gradient(90deg, #0E1726, #162032 55%, #E65A1F);
        color: white;
        border-radius: 24px;
        padding: 28px 24px;
        margin-bottom: 18px;
        box-shadow: 0 12px 32px rgba(230,90,31,0.22);
    }
    .hero-parent h2 { color: white; border: 0; margin: 0 0 8px; padding: 0; font-size: 1.7rem; }
    .hero-parent p { color: #FED7AA; margin: 0; }
    .tuiles { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-bottom: 18px; }
    .tuile {
        display: flex;
        flex-direction: column;
        gap: 8px;
        background: white;
        border-radius: 22px;
        padding: 22px 20px;
        text-decoration: none;
        color: inherit;
        box-shadow: 0 10px 28px rgba(11,11,24,0.08);
        min-height: 168px;
    }
    .tuile .marque {
        width: 44px; height: 44px; border-radius: 14px;
        background: #E65A1F; color: white;
        display: grid; place-items: center;
        font-weight: 800; font-size: 1.1rem;
    }
    .tuile.vert .marque { background: #16A34A; }
    .tuile.noir .marque { background: #0E1726; }
    .tuile h3 { margin: 0; font-size: 1.2rem; color: var(--encre); }
    .tuile p { margin: 0; color: var(--muet); font-size: 0.95rem; flex: 1; }
    .tuile .suite { color: #E65A1F; font-weight: 700; font-size: 0.92rem; }
    .enfant-chip {
        background: white;
        border-radius: 18px;
        padding: 14px 16px;
        box-shadow: 0 8px 24px rgba(11,11,24,0.06);
    }
    table.cartes thead { display: none; }
    table.cartes, table.cartes tbody, table.cartes tr, table.cartes td { display: block; width: 100%; }
    table.cartes tr {
        border: 1px solid var(--bordure);
        border-radius: 6px;
        margin-bottom: 10px;
        padding: 10px 12px;
        background: var(--papier);
    }
    table.cartes td {
        display: flex;
        justify-content: space-between;
        align-items: baseline;
        gap: 12px;
        border: 0;
        padding: 6px 0;
    }
    table.cartes td::before { content: attr(data-label); font-weight: 700; color: var(--muet); flex: 0 0 42%; }
    @media (min-width: 640px) {
        html { font-size: 16px; }
        .header { padding: 20px 24px 18px; }
        .nav-bar { padding: 12px 24px; }
        .container { padding: 20px 24px; }
        .carte { padding: 20px; }
        .grille-chiffres { grid-template-columns: 1fr 1fr; }
        .btn-pdf { width: auto; display: inline-flex; }
        table.cartes thead { display: table-header-group; }
        table.cartes, table.cartes tbody { display: table; width: 100%; }
        table.cartes tr { display: table-row; border: 0; border-radius: 0; margin: 0; padding: 0; background: transparent; }
        table.cartes td { display: table-cell; border-bottom: 1px solid #E5E7EB; padding: 10px 8px; }
        table.cartes td::before { content: none; }
    }
    @media (min-width: 900px) {
        .grille-chiffres { grid-template-columns: 1fr 1fr 1fr; }
        .header h1 { font-size: 1.5rem; }
    }
""";

static string GenererPageAucuneCopie() => $"""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
    <meta name="theme-color" content="#E65A1F">
    <title>Portail - Collège Polyvalent Bilingue NSANDAMOUN</title>
    <link rel="manifest" href="/manifest.json">
    <style>{GenererStylesCss()}</style>
</head>
<body>
    <div class="header">
        <h1>CPB NSANDAMOUN</h1>
        <p>Portail de consultation</p>
    </div>
    <div class="container" style="margin-top: 40px; text-align: center;">
        <div class="carte">
            <h2>Information</h2>
            <p class="texte-muet" style="padding: 20px 0; font-size: 1.05rem;">
                Aucune copie n'a encore été publiée.
            </p>
            <p class="texte-muet">
                Veuillez réessayer dès que l'administration aura synchronisé les informations.
            </p>
        </div>
    </div>
</body>
</html>
""";

static string GenererPageConnexion(string? messageErreur, IEtablissementService etbService)
{
    var etb = etbService.ObtenirEtablissement();
    var blocErreur = string.IsNullOrEmpty(messageErreur)
        ? ""
        : $"<div class=\"erreur\">{WebUtility.HtmlEncode(messageErreur)}</div>";

    return $$"""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
    <meta name="theme-color" content="#E65A1F">
    <title>Connexion - {{WebUtility.HtmlEncode(etb.Sigle)}}</title>
    <link rel="manifest" href="/manifest.json">
    <script>
        if ('serviceWorker' in navigator) {
            navigator.serviceWorker.register('/sw.js');
        }
    </script>
    <style>{{GenererStylesCss()}}</style>
</head>
<body class="login-ecran">
    <div class="login-carte">
        <div class="login-gauche">
            <div>
                <div style="width:68px;height:68px;border-radius:18px;background:#ffffff;display:grid;place-items:center;box-shadow:0 8px 24px rgba(0,0,0,0.25);overflow:hidden;margin-bottom:14px;">
                    <img src="/logo.png" alt="Logo CSPBN" style="width:100%;height:100%;object-fit:contain;padding:4px;" />
                </div>
                <h1>NSANDA-GEST</h1>
                <p>Le portail du collège — promoteur et parents.</p>
                <p style="color:white;font-weight:700;margin-top:10px;">{{WebUtility.HtmlEncode(etb.Denomination)}}</p>
            </div>
            <div>
                <div class="login-point">Bulletins verrouillés, soldes et emploi du temps.</div>
                <div class="login-point">Caisse du jour et impayés pour le promoteur.</div>
                <div class="login-point">Consultation hors ligne dès que la copie est publiée.</div>
            </div>
        </div>
        <div class="login-droite">
            <div class="carte">
                <h2>Ouvrir la session</h2>
                {{blocErreur}}
                <form method="post" action="/connexion">
                    <div class="champ">
                        <label for="identifiant">Numéro de téléphone ou identifiant</label>
                        <input type="text" id="identifiant" name="identifiant" required autocomplete="username" placeholder="Ex. 677000000">
                    </div>
                    <div class="champ">
                        <label for="motDePasse">Mot de passe</label>
                        <div class="champ-mdp">
                            <input type="password" id="motDePasse" name="motDePasse" required autocomplete="current-password">
                            <button type="button" class="btn-mdp" onclick="basculerMotDePasse('motDePasse', this)">Afficher</button>
                        </div>
                    </div>
                    <button type="submit" class="btn">Entrer dans le portail</button>
                </form>
                <script>
                    function basculerMotDePasse(id, bouton) {
                        var champ = document.getElementById(id);
                        var visible = champ.type === 'text';
                        champ.type = visible ? 'password' : 'text';
                        bouton.textContent = visible ? 'Afficher' : 'Masquer';
                    }
                </script>
                <p class="texte-muet" style="margin-top: 16px; text-align: center;">
                    Lecture seule. Le mot de passe initial est remis par le secrétariat.
                </p>
            </div>
        </div>
    </div>
</body>
</html>
""";
}

static string GenererPagePromoteur(
    Utilisateur utilisateur,
    Etablissement etb,
    AnneeScolaire annee,
    EtatJourCaisse caisse,
    IReadOnlyList<EleveInscrit> impayes,
    IReadOnlyList<EleveInscrit> eleves,
    IReadOnlyList<ClasseInfo> classes,
    IReadOnlyList<EcritureCaisse> ecritures,
    IReadOnlyList<AbsenceInfo> absences)
{
    var sbImpayes = new StringBuilder();
    foreach (var imp in impayes.OrderByDescending(i => i.Solde).Take(50))
    {
        sbImpayes.Append($"""
            <tr>
                <td data-label="Matricule"><strong>{WebUtility.HtmlEncode(imp.Matricule)}</strong></td>
                <td data-label="Élève">{WebUtility.HtmlEncode(imp.NomComplet)}<br><small class="texte-muet">{WebUtility.HtmlEncode(imp.ClasseLibelle)}</small></td>
                <td data-label="Reste dû" style="text-align: right; color: var(--danger); font-weight: bold;">{FormatFcfa(imp.Solde)}</td>
            </tr>
        """);
    }

    var couleurs = new[] { "#E65A1F", "#0E1726", "#16A34A" };
    var bandesClasses = classes
        .Select((c, i) => (c.Libelle, eleves.Count(e => e.ClasseId == c.Id), couleurs[i % couleurs.Length]))
        .ToList();
    var filles = eleves.Count(e => e.Sexe == "F");
    var garcons = eleves.Count - filles;
    var netTotal = 0;
    var especes = 0;
    var mobile = 0;
    var cheque = 0;
    var parJour = new Dictionary<string, int>(StringComparer.Ordinal);
    foreach (var e in ecritures)
    {
        var signe = e.Type is TypeEcriture.ContrePassation or TypeEcriture.Sortie ? -e.Montant : e.Montant;
        netTotal += signe;
        if (!parJour.ContainsKey(e.DateOperation)) parJour[e.DateOperation] = 0;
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

    var serieCaisse = new List<(string, int)>();
    var serieAbs = new List<(string, int)>();
    var absParJour = absences.GroupBy(a => a.DateAbsence).ToDictionary(g => g.Key, g => g.Count(), StringComparer.Ordinal);
    for (var i = 13; i >= 0; i--)
    {
        var jour = DateTime.Today.AddDays(-i);
        var cle = jour.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture);
        var lib = jour.ToString("dd/MM", CultureInfo.GetCultureInfo("fr-FR"));
        parJour.TryGetValue(cle, out var vCaisse);
        absParJour.TryGetValue(cle, out var vAbs);
        serieCaisse.Add((lib, Math.Max(0, vCaisse)));
        serieAbs.Add((lib, vAbs));
    }

    var svgCaisse = Graphiques.SvgCourbe(serieCaisse, "#E65A1F");
    var svgAbs = Graphiques.SvgCourbe(serieAbs, "#0E1726");
    var svgBandes = Graphiques.SvgBandes(bandesClasses);
    var svgSexe = Graphiques.SvgCamembert(new (string, int, string)[] { ("Filles", filles, "#E65A1F"), ("Garçons", garcons, "#0E1726") });
    var svgModes = Graphiques.SvgCamembert(new (string, int, string)[]
    {
        ("Espèces", especes, "#16A34A"),
        ("Mobile money", mobile, "#E65A1F"),
        ("Chèque", cheque, "#0E1726")
    });
    var soldeImpayes = impayes.Sum(i => i.Solde);

    return $"""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
    <meta name="theme-color" content="#E65A1F">
    <title>Pilotage promoteur - {WebUtility.HtmlEncode(etb.Sigle)}</title>
    <link rel="manifest" href="/manifest.json">
    <style>{GenererStylesCss()}</style>
</head>
<body>
    <div class="header" style="display:flex;align-items:center;gap:18px;">
        <div style="width:58px;height:58px;border-radius:16px;background:#fff;display:grid;place-items:center;box-shadow:0 6px 18px rgba(0,0,0,0.18);overflow:hidden;flex-shrink:0;">
            <img src="/logo.png" alt="Logo CSPBN" style="width:100%;height:100%;object-fit:contain;padding:3px;" />
        </div>
        <div>
            <h1 style="margin:0;">{WebUtility.HtmlEncode(etb.Sigle)} — Pilotage</h1>
            <p style="margin:4px 0 0 0;">{WebUtility.HtmlEncode(etb.Denomination)} · Année {WebUtility.HtmlEncode(annee.Code)}</p>
        </div>
    </div>
    <div class="nav-bar">
        <span>Connecté : {WebUtility.HtmlEncode(utilisateur.NomComplet)}</span>
        <a href="/deconnexion">Déconnexion</a>
    </div>

    <div class="container">
        <div class="dash-kpis">
            <div class="case-chiffre"><div class="titre">Élèves</div><div class="valeur">{eleves.Count}</div></div>
            <div class="case-chiffre"><div class="titre">Encaissé</div><div class="valeur">{FormatFcfa(Math.Max(0, netTotal))}</div></div>
            <div class="case-chiffre"><div class="titre">Caisse du jour</div><div class="valeur">{FormatFcfa(caisse.TotalGeneral)}</div></div>
            <div class="case-chiffre"><div class="titre">Impayés</div><div class="valeur" style="color:var(--danger)">{FormatFcfa(soldeImpayes)}</div></div>
        </div>

        <div class="dash-grille">
            <div class="carte">
                <h2>Encaissements — 14 jours</h2>
                {svgCaisse}
            </div>
            <div class="carte">
                <h2>Modes de règlement</h2>
                <div style="display:flex;gap:16px;align-items:center;flex-wrap:wrap;">
                    {svgModes}
                    <div class="legende">
                        <span><i class="pastille" style="background:#16A34A"></i> Espèces · {FormatFcfa(especes)}</span>
                        <span><i class="pastille" style="background:#E65A1F"></i> Mobile · {FormatFcfa(mobile)}</span>
                        <span><i class="pastille" style="background:#0E1726"></i> Chèque · {FormatFcfa(cheque)}</span>
                    </div>
                </div>
            </div>
        </div>

        <div class="dash-grille">
            <div class="carte">
                <h2>Effectifs par classe</h2>
                {svgBandes}
            </div>
            <div class="carte">
                <h2>Filles / garçons</h2>
                <div style="display:flex;gap:16px;align-items:center;flex-wrap:wrap;">
                    {svgSexe}
                    <div class="legende">
                        <span><i class="pastille" style="background:#E65A1F"></i> Filles · {filles}</span>
                        <span><i class="pastille" style="background:#0E1726"></i> Garçons · {garcons}</span>
                    </div>
                </div>
            </div>
        </div>

        <div class="carte">
            <h2>Absences — 14 jours ({absences.Count})</h2>
            {svgAbs}
        </div>

        <div class="carte">
            <h2>Élèves avec impayés ({impayes.Count})</h2>
            <div class="table-scroll">
            <table class="cartes">
                <thead>
                    <tr>
                        <th>Matricule</th>
                        <th>Élève</th>
                        <th style="text-align: right;">Reste dû</th>
                    </tr>
                </thead>
                <tbody>
                    {sbImpayes}
                </tbody>
            </table>
            </div>
        </div>
    </div>
</body>
</html>
""";
}

static string LireLangue(HttpContext ctx)
{
    var q = ctx.Request.Query["lang"].ToString();
    if (q is "en" or "fr")
    {
        ctx.Response.Cookies.Append("nsanda_langue", q, new CookieOptions
        {
            Path = "/",
            MaxAge = TimeSpan.FromDays(365)
        });
        return q;
    }
    return ctx.Request.Cookies["nsanda_langue"] == "en" ? "en" : "fr";
}

static ParentWeb.EspaceParent? ChargerEspaceParent(
    HttpContext ctx,
    ConcurrentDictionary<string, SessionUtilisateur> sessions,
    IAuthService authService,
    IEtablissementService etablissementService,
    IScolariteService scolariteService,
    ICaisseService caisseService,
    IEvaluationService evalService,
    IVieScolaireService vieScolaireService,
    IEmploiDuTempsService edtService,
    ITransportService transportService)
{
    var session = ObtenirSession(ctx, sessions);
    if (session is null || session.Utilisateur.Role != Roles.Parent)
        return null;

    var etb = etablissementService.ObtenirEtablissement();
    var annee = etablissementService.ObtenirAnneeEnCours();
    var eleveIds = authService.ObtenirEleveIdsParParent(session.Utilisateur.Id);
    var enfants = scolariteService.Rechercher().Where(e => eleveIds.Contains(e.EleveId)).ToList();
    var sequencesVerrouillees = evalService.ListerSequences().Where(s => s.Verrouillee).ToList();

    var echeanciers = new Dictionary<string, IReadOnlyList<LigneEcheancierInfo>>();
    foreach (var enf in enfants)
        echeanciers[enf.InscriptionId] = caisseService.ObtenirEcheancier(enf.InscriptionId);

    var absences = vieScolaireService.ListerAbsences();
    var sanctions = vieScolaireService.ListerSanctions();
    var absencesParEnfant = enfants.ToDictionary(
        e => e.InscriptionId,
        e => (IReadOnlyList<AbsenceInfo>)absences.Where(a => a.InscriptionId == e.InscriptionId).Take(12).ToList());
    var sanctionsParEnfant = enfants.ToDictionary(
        e => e.InscriptionId,
        e => (IReadOnlyList<SanctionInfo>)sanctions.Where(s => s.InscriptionId == e.InscriptionId).Take(12).ToList());

    var notesParEnfant = new Dictionary<string, IReadOnlyList<BulletinSynthese>>();
    foreach (var enf in enfants)
    {
        var bulletins = new List<BulletinSynthese>();
        foreach (var seq in sequencesVerrouillees)
        {
            try { bulletins.Add(evalService.CalculerBulletin(enf.InscriptionId, seq.Id)); }
            catch { /* notes absentes */ }
        }
        notesParEnfant[enf.InscriptionId] = bulletins;
    }

    var edtParClasse = new Dictionary<string, GrilleEdt>();
    foreach (var classeId in enfants.Select(e => e.ClasseId).Distinct())
    {
        try { edtParClasse[classeId] = edtService.ObtenirGrille(classeId); }
        catch { /* grille encore vide */ }
    }

    var langue = LireLangue(ctx);
    var transports = enfants.ToDictionary(
        e => e.InscriptionId,
        e => transportService.ObtenirSuivi(e.InscriptionId, langue: langue));

    return new ParentWeb.EspaceParent(session.Utilisateur, etb, annee, enfants, echeanciers, sequencesVerrouillees, absencesParEnfant, sanctionsParEnfant, notesParEnfant, edtParClasse, transports, langue);
}
