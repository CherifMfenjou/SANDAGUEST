using NsandaGest.Core.Calculs;
using NsandaGest.Core.Domain;
using NsandaGest.Core.Invariants;

namespace NsandaGest.Tests;

public class PedagogieTests
{
    [Fact]
    public void Moyenne_matiere_annexe_B1()
    {
        var m = Pedagogie.MoyenneMatiere(new (string, decimal?)[]
        {
            (TypeEval.Interrogation, 12.50m),
            (TypeEval.Devoir, 14.00m),
            (TypeEval.Sequentialle, 11.00m)
        });
        Assert.Equal(12.50m, m);
    }

    [Fact]
    public void Moyenne_generale_exclut_matiere_non_evaluee()
    {
        var mats = new[]
        {
            new MoyenneMatiere(12.50m, 5, true),
            new MoyenneMatiere(11.00m, 5, true),
            new MoyenneMatiere(13.50m, 4, true),
            new MoyenneMatiere(9.50m, 3, true),
            new MoyenneMatiere(10.00m, 3, true),
            new MoyenneMatiere(14.00m, 2, true),
            new MoyenneMatiere(null, 2, false)
        };
        Assert.Equal(11.73m, Pedagogie.MoyenneGenerale(mats));
    }

    [Fact]
    public void Rang_ex_aequo()
    {
        var r = Pedagogie.Ranger(new (string, decimal?)[]
        {
            ("A", 15.20m), ("B", 13.45m), ("C", 13.45m), ("D", 13.45m), ("E", 11.73m), ("F", null)
        });
        Assert.Equal(1, r.Single(x => x.EleveId == "A").Rang);
        Assert.Equal(2, r.Single(x => x.EleveId == "B").Rang);
        Assert.Equal(5, r.Single(x => x.EleveId == "E").Rang);
        Assert.True(r.Single(x => x.EleveId == "F").NonClasse);
    }

    [Fact]
    public void Terme_anglophone_CA_30_Exam_70()
    {
        var m = Pedagogie.MoyenneMatiere(new (string, decimal?)[]
        {
            (TypeEval.Ca, 10.00m),
            (TypeEval.Exam, 16.00m)
        });
        Assert.Equal(14.20m, m);
        Assert.Equal("B", Pedagogie.Mention(m!.Value, SousSystemeScolaire.Anglophone));
        Assert.Equal("Very Good", Pedagogie.Appreciation(m.Value, SousSystemeScolaire.Anglophone));
        Assert.Equal("1st", Pedagogie.Ordinal(1, SousSystemeScolaire.Anglophone));
        Assert.Equal("2nd", Pedagogie.Ordinal(2, SousSystemeScolaire.Anglophone));
        Assert.Equal("1er", Pedagogie.Ordinal(1, SousSystemeScolaire.Francophone));
    }

    [Fact]
    public void Periodes_anglophones_sont_trois_trimestres()
    {
        var seqs = new[]
        {
            new SequenceInfo("SEQ1", "A", 1, 1, "S1", "2026-09-07", "2026-10-24", false),
            new SequenceInfo("SEQ2", "A", 2, 1, "S2", "2026-10-27", "2026-12-12", false),
            new SequenceInfo("SEQ3", "A", 3, 2, "S3", "2027-01-05", "2027-02-13", false),
            new SequenceInfo("SEQ4", "A", 4, 2, "S4", "2027-02-16", "2027-03-27", false),
            new SequenceInfo("SEQ5", "A", 5, 3, "S5", "2027-04-13", "2027-05-22", false),
            new SequenceInfo("SEQ6", "A", 6, 3, "S6", "2027-05-25", "2027-06-26", false),
        };
        var termes = SequenceInfo.PeriodesPour(seqs, SousSystemeScolaire.Anglophone);
        Assert.Equal(3, termes.Count);
        Assert.Equal("SEQ1", termes[0].Id);
        Assert.Equal("SEQ3", termes[1].Id);
        Assert.Equal("SEQ5", termes[2].Id);
        Assert.Equal("First Term", termes[0].LibellePour(SousSystemeScolaire.Anglophone));
        Assert.Equal("Séquence 1", seqs[0].LibellePour(SousSystemeScolaire.Francophone));
    }

    [Fact]
    public void Note_24_est_rejetee()
    {
        Assert.Throws<InvariantException>(() => Invariants.NoteBornee(24));
    }
}
