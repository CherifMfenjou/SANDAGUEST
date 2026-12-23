using NsandaGest.Core.Calculs;
using NsandaGest.Core.Domain;

namespace NsandaGest.Tests;

public class FinanceTests
{
    [Fact]
    public void Imputation_annexe_B4()
    {
        var lignes = new[]
        {
            new EcheancierLigne("ins", "i1", "INSCRIPTION", 10000, 10000),
            new EcheancierLigne("ape", "i1", "APEE", 8000, 0),
            new EcheancierLigne("t1", "i1", "PENSION", 30000, 5000),
            new EcheancierLigne("t2", "i1", "PENSION", 30000, 0),
            new EcheancierLigne("t3", "i1", "PENSION", 30000, 0)
        };
        var r = Finance.Imputer(40000, lignes);
        Assert.Equal(8000, r.Single(x => x.EcheancierId == "ape").Montant);
        Assert.Equal(25000, r.Single(x => x.EcheancierId == "t1").Montant);
        Assert.Equal(7000, r.Single(x => x.EcheancierId == "t2").Montant);
        Assert.DoesNotContain(r, x => x.EcheancierId == "t3");
    }
}
