using NsandaGest.Core.Domain;
using NsandaGest.Core.Services;

namespace NsandaGest.Data;

public static class PreparationDemoPedagogie
{
    public static string DossierBulletinsVisible =>
        Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments),
            "NSANDA-GEST",
            "Bulletins");

    public static IReadOnlyList<string> RemplirNotesEtBulletins(
        Database db,
        IAuthService auth,
        IScolariteService scolarite,
        IEvaluationService evaluation,
        IImpressionService impression)
    {
        var produits = new List<string>();
        var sequences = evaluation.ListerSequences();
        var seq1 = sequences.FirstOrDefault(s => s.Numero == 1) ?? sequences.FirstOrDefault();
        if (seq1 is null)
            return produits;

        var parent = auth.ListerUtilisateurs().FirstOrDefault(u => u.Identifiant == "parent" && u.Role == Roles.Parent);
        if (parent is null)
            return produits;

        var eleveIds = auth.ObtenirEleveIdsParParent(parent.Id);
        var inscrits = scolarite.Rechercher().Where(e => eleveIds.Contains(e.EleveId)).ToList();
        if (inscrits.Count == 0)
            return produits;

        var classesCibles = inscrits.Select(e => e.ClasseId).Distinct().ToHashSet();
        var elevesClasses = scolarite.Rechercher().Where(e => classesCibles.Contains(e.ClasseId)).ToList();
        var matieres = evaluation.ListerMatieres();

        var censeur = auth.ListerUtilisateurs().FirstOrDefault(u => u.Role == Roles.Censeur)
                      ?? auth.ListerUtilisateurs().First(u => u.Role == Roles.Principal);
        var principal = auth.ListerUtilisateurs().First(u => u.Role == Roles.Principal);
        var sessionSaisie = new SessionUtilisateur(censeur);
        var sessionVerrou = new SessionUtilisateur(principal);

        var classes = scolarite.ListerClasses();
        var porteesDemo = classesCibles
            .Select(id => classes.FirstOrDefault(c => c.Id == id))
            .Where(c => c is not null)
            .Select(c => ContexteScolaire.DepuisClasse(c!))
            .Distinct()
            .ToList();
        var contexteSauve = ContexteSession.Courant;
        try
        {
            foreach (var ctx in porteesDemo)
            {
                ContexteSession.Courant = ctx;
                try { evaluation.DeverrouillerSequence(seq1.Id, sessionVerrou); }
                catch { /* déjà ouverte ou I8 */ }
            }
        }
        finally
        {
            ContexteSession.Courant = contexteSauve;
        }

        var types = new[] { TypeEval.Interrogation, TypeEval.Devoir, TypeEval.Sequentialle };
        foreach (var eleve in elevesClasses)
        {
            var baseHash = Math.Abs(HashCode.Combine(eleve.EleveId, seq1.Id));
            var i = 0;
            foreach (var matiere in matieres)
            {
                foreach (var type in types)
                {
                    var brut = 9 + ((baseHash + i * 7) % 10) + (i % 3) * 0.5m;
                    if (brut > 20) brut = 20;
                    evaluation.SaisirNote(
                        new NoteSaisie(seq1.Id, matiere.Id, eleve.EleveId, type, decimal.Round(brut, 1)),
                        sessionSaisie);
                    i++;
                }
            }
        }

        try
        {
            foreach (var ctx in porteesDemo)
            {
                ContexteSession.Courant = ctx;
                evaluation.VerrouillerSequence(seq1.Id, sessionVerrou);
            }
        }
        finally
        {
            ContexteSession.Courant = contexteSauve;
        }

        foreach (var eleve in elevesClasses)
        {
            impression.BulletinPdf(eleve.InscriptionId, seq1.Id);
            if (!string.IsNullOrWhiteSpace(impression.DernierFichierGenere))
                produits.Add(impression.DernierFichierGenere!);
        }

        return produits;
    }
}
